"""Archive les réponses publiques BNS et BCE depuis janvier 2015."""
import argparse
import hashlib
import json
from datetime import UTC, date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import requests

from scripts.ingestion.weather_storage import ROOT

URLS = {"snb": "https://data.snb.ch/api/cube/devkum/data/csv/fr",
        "ecb": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A"}


def capture(source, end):
    if end < date(2015, 1, 1):
        raise ValueError("Fin antérieure au début de la collecte")
    if source == "snb":
        params = {"dimSel": "D0(M0,M1),D1(EUR1,USD1,USD3M,USD6M)", "fromDate": "2015-01",
                  "toDate": end.strftime("%Y-%m")}
    else:
        params = {"startPeriod": "2015-01-01", "endPeriod": end.isoformat(), "format": "csvdata"}
    response = requests.get(URLS[source], params=params, timeout=(10, 60))
    response.raise_for_status()
    payload = response.content
    if "csv" not in response.headers.get("Content-Type", "").lower() or not payload.strip():
        raise ValueError(f"{source} : réponse CSV attendue")
    receipt = {"source": source, "endpoint": URLS[source], "params": params,
               "retrieved_at": datetime.now(UTC).isoformat(), "sha256": hashlib.sha256(payload).hexdigest(),
               "etag": response.headers.get("ETag"), "last_modified": response.headers.get("Last-Modified")}
    manifest = json.dumps(receipt, sort_keys=True, indent=2).encode()
    store = ROOT / "data/raw" / source / "fx_versions"
    store.mkdir(parents=True, exist_ok=True)
    target = store / hashlib.sha256(manifest).hexdigest()
    with TemporaryDirectory(dir=store, prefix=".capture-") as temp:
        stage = Path(temp) / "snapshot"
        stage.mkdir()
        (stage / "rates.csv").write_bytes(payload)
        (stage / "receipt.json").write_bytes(manifest)
        stage.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=("snb", "ecb", "both"), default="both")
    parser.add_argument("--end", type=date.fromisoformat, default=datetime.now(UTC).date())
    args = parser.parse_args()
    for source in URLS if args.source == "both" else [args.source]:
        print(capture(source, args.end).relative_to(ROOT), flush=True)
