"""Archive un document de charge suisse sur une fenêtre civile Europe/Zurich."""
import argparse
import hashlib
import json
from datetime import UTC, date, datetime, time
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

import requests

from scripts.audit.check_entsoe import CH, token

ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "data/raw/entsoe/load"
API = "https://web-api.tp.entsoe.eu/api"
PRODUCTS = {"actual": "A16", "day_ahead": "A01"}


def capture(product, start, end):
    zone = ZoneInfo("Europe/Zurich")
    if not 0 < (end - start).days <= 365:
        raise ValueError("Fenêtre attendue de 1 à 365 jours civils")
    bounds = [datetime.combine(d, time.min, zone).astimezone(UTC) for d in (start, end)]
    params = {"documentType": "A65", "processType": PRODUCTS[product], "outBiddingZone_Domain": CH,
              "periodStart": bounds[0].strftime("%Y%m%d%H%M"), "periodEnd": bounds[1].strftime("%Y%m%d%H%M")}
    key = token()
    if not key:
        raise ValueError("Configuration ENTSO-E absente")
    try:
        response = requests.get(API, params={**params, "securityToken": key}, timeout=(12, 65),
                                allow_redirects=False)
    except requests.RequestException as exc:
        raise RuntimeError(f"Lecture ENTSO-E interrompue ({type(exc).__name__})") from None
    if response.status_code != 200:
        raise RuntimeError(f"Lecture ENTSO-E : HTTP {response.status_code}")
    content = response.content
    received = datetime.now(UTC)
    if key.encode() in content:
        raise ValueError("Réponse non archivable")
    document = ET.fromstring(content)
    if (document.tag.split("}")[-1] != "GL_MarketDocument" or
            document.findtext("{*}type") != "A65" or
            document.findtext("{*}process.processType") != PRODUCTS[product] or
            document.find("{*}TimeSeries") is None):
        raise ValueError("Aucun document de charge conforme pour cette fenêtre")
    receipt = {"source_id": "SRC-04", "product": product, "params": params,
               "retrieved_at": received.isoformat(), "sha256": hashlib.sha256(content).hexdigest(),
               "endpoint": API, "bytes": len(content)}
    manifest = json.dumps(receipt, sort_keys=True, indent=2).encode()
    STORE.mkdir(parents=True, exist_ok=True)
    target = STORE / hashlib.sha256(manifest).hexdigest()
    with TemporaryDirectory(dir=STORE, prefix=".capture-") as temp:
        stage = Path(temp) / "document"
        stage.mkdir()
        (stage / "load.xml").write_bytes(content)
        (stage / "receipt.json").write_bytes(manifest)
        stage.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product", choices=[*PRODUCTS, "both"], default="both")
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True, help="Date de fin exclue")
    args = parser.parse_args()
    for product in PRODUCTS if args.product == "both" else [args.product]:
        print(capture(product, args.start, args.end).relative_to(ROOT), flush=True)
