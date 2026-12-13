"""Publication locale de tables Parquet immuables."""
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]


def read_audited_raw(path):
    raw = (ROOT / path).read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    with (ROOT / "reports/audit/phase01/raw_manifest.csv").open(newline="") as stream:
        matches = [row for row in csv.DictReader(stream) if row["path"] == str(path)]
    if len(matches) != 1 or checksum != matches[0]["sha256"] or len(raw) != int(matches[0]["bytes"]):
        raise ValueError(f"Brut différent du manifeste pour {path}")
    return raw, checksum


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def publish(table, product, *, family="weather"):
    folder = ROOT / "data/processed" / family / product
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        candidate = Path(temp) / "table.parquet"
        pq.write_table(table, candidate, compression="zstd")
        if not pq.read_table(candidate).equals(table, check_metadata=True):
            raise ValueError(f"{product} : échec du contrôle de relecture")
        checksum = digest(candidate)
        target = folder / f"{checksum}.parquet"
        try:
            target.hardlink_to(candidate)
        except FileExistsError:
            if digest(target) != checksum:
                raise ValueError(f"{product} : version locale altérée")
    return target
