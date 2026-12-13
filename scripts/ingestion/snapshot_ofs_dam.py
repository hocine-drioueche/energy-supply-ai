"""Archive les éditions courantes de trois publications publiques DAM/OFS."""
import hashlib
import io
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import requests

ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT / "data/raw/ofs/dam_versions"
API = "https://dam-api.bfs.admin.ch/hub/api/dam/assets"
REFERENCES = ("su-f-05.02.66", "su-f-05.02.91", "su-f-05.02.10")


def archive(folder, reference, metadata, payload):
    if reference not in REFERENCES:
        raise ValueError("Référence hors catalogue")
    asset_id = str(metadata["ids"]["damId"])
    if not re.fullmatch(r"[0-9]+", asset_id):
        raise ValueError("Identifiant DAM invalide")
    with ZipFile(io.BytesIO(payload)) as archive_file:
        if "xl/workbook.xml" not in archive_file.namelist() or archive_file.testzip() is not None:
            raise ValueError("Master XLSX invalide")
    digest = hashlib.sha256(payload).hexdigest()
    metadata_bytes = json.dumps(metadata, ensure_ascii=False, sort_keys=True).encode()
    metadata_hash = hashlib.sha256(metadata_bytes).hexdigest()
    version = folder / reference / asset_id / digest / metadata_hash
    version.parent.mkdir(parents=True, exist_ok=True)
    acquired = datetime.now(UTC).isoformat()
    if not version.exists():
        with TemporaryDirectory(dir=version.parent, prefix=".ingestion-") as temp:
            stage = Path(temp) / "snapshot"
            stage.mkdir()
            (stage / "master.xlsx").write_bytes(payload)
            (stage / "metadata.json").write_bytes(metadata_bytes)
            receipt = {"source_id": "SRC-15", "reference": reference, "asset_id": asset_id,
                       "url": f"{API}/{asset_id}/master", "sha256": digest, "metadata_sha256": metadata_hash,
                       "retrieved_at": acquired, "bytes": len(payload)}
            (stage / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
            try:
                stage.rename(version)
            except OSError:
                if not version.is_dir():
                    raise
    # Une relance vérifie les objets présents et garde la date de première récupération.
    receipt = json.loads((version / "receipt.json").read_bytes())
    if (hashlib.sha256((version / "master.xlsx").read_bytes()).hexdigest() != digest
            or (version / "metadata.json").read_bytes() != metadata_bytes
            or receipt["sha256"] != digest or receipt["metadata_sha256"] != metadata_hash
            or receipt["asset_id"] != asset_id or receipt["reference"] != reference):
        raise ValueError("La version DAM archivée a changé")
    return version


def capture(session, reference):
    request = session.get(API, params={"orderNr": reference, "lifecycleGroup": "CURRENT", "limit": 2},
                          timeout=25)
    request.raise_for_status()
    found = request.json()
    if found["total"] != 1 or len(found["data"]) != 1:
        raise ValueError(f"{reference} : édition courante ambiguë")
    asset_id = int(found["data"][0]["ids"]["damId"])
    response = session.get(f"{API}/{asset_id}", timeout=25)
    response.raise_for_status()
    metadata = response.json()
    if (metadata["shop"]["orderNr"] != reference or metadata["ids"]["damId"] != asset_id or metadata["bfs"]["lifecycleGroup"] != "CURRENT"
            or metadata["description"]["language"] not in ("fr", "FR")):
        raise ValueError(f"{reference} : métadonnées incompatibles")
    response = session.get(f"{API}/{asset_id}/master", timeout=60)
    response.raise_for_status()
    return archive(STORE, reference, metadata, response.content)


if __name__ == "__main__":
    with requests.Session() as session:
        session.headers["Accept-Language"] = "fr"
        for reference in REFERENCES:
            print(capture(session, reference).relative_to(ROOT))
