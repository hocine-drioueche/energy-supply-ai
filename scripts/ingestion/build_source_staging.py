"""Archive locale interrogeable des tableaux complémentaires et pages PDF.

Les lignes de classeur conservent leurs types ; aucune unité, date d'effet,
clé métier ou formule n'est inférée. Le brut reste la référence documentaire.
"""
import csv
import hashlib
import io
import json
import math
import subprocess
from datetime import date, datetime, time
from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import load_workbook

from scripts.ingestion.weather_storage import ROOT, digest, publish, read_audited_raw

SOURCE_IDS = {"viteos": "SRC-01", "ofen": "SRC-05", "ofs": "SRC-15",
              "pronovo": "SRC-10", "world_bank": "SRC-11", "investing": "SRC-12"}
SCHEMA = pa.schema([
    ("source_id", pa.string()), ("raw_path", pa.string()), ("sha256", pa.string()),
    ("source_sheet", pa.string()), ("source_row", pa.int32()),
    ("first_column", pa.int32()), ("values_json", pa.string()),
    ("cell_types_json", pa.string()), ("data_type", pa.string()),
    ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"scope": "Source rows; business semantics require qualification",
             "license": "Local only; redistribution unqualified"})
PAGE_SCHEMA = pa.schema([
    ("source_id", pa.string()), ("raw_path", pa.string()), ("sha256", pa.string()),
    ("page_number", pa.int32()), ("text", pa.string()), ("empty_text", pa.bool_()),
    ("effective_from", pa.date32()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"scope": "PDF page text; layout and effective dates require source review",
             "license": "Local only; redistribution unqualified"})


def source_id(path):
    if str(path).startswith("data/raw/viteos/tariffs/"):
        return "SRC-02"
    if str(path).startswith("data/raw/ofen/energy_dashboard/"):
        return "SRC-06"
    if str(path).startswith("data/raw/ofen/reference_prices/"):
        return "SRC-07"
    return SOURCE_IDS[path.parts[2]]


def encode_cells(values):
    encoded, types = [], []
    for value in values:
        kind = type(value).__name__
        if isinstance(value, (datetime, date, time)):
            value = value.isoformat()
        elif isinstance(value, float) and not math.isfinite(value):
            raise ValueError("Cellule non finie")
        elif not isinstance(value, (str, int, float, bool, type(None))):
            raise ValueError(f"Type de cellule inconnu : {kind}")
        encoded.append(value)
        types.append(kind)
    return (json.dumps(encoded, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
            json.dumps(types, separators=(",", ":")))


def source_rows(path, raw, checksum):
    common = dict(source_id=source_id(path), raw_path=str(path), sha256=checksum,
                  data_type="source_staging", available_at=None)
    if path.suffix.lower() == ".csv":
        encoding = "cp1252" if path.parts[2] == "pronovo" else "utf-8-sig"
        delimiter = ";" if path.parts[2] == "pronovo" else ","
        reader = csv.reader(io.StringIO(raw.decode(encoding), newline=""), delimiter=delimiter, strict=True)
        width = None
        for number, values in enumerate(reader, 1):
            if width is None:
                width = len(values)
            if len(values) != width:
                raise ValueError(f"Largeur CSV différente : {path}:{number}")
            text, types = encode_cells(values)
            yield dict(common, source_sheet="CSV", source_row=number, first_column=1,
                       values_json=text, cell_types_json=types)
    else:
        workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            for sheet in workbook.worksheets:
                # openpyxl conserve les cellules d'erreur (#VALUE!, #N/A...),
                # que Calamine présente comme vides dans certaines éditions.
                for number, cells in enumerate(sheet.iter_rows(), 1):
                    text, _ = encode_cells([cell.value for cell in cells])
                    types = json.dumps([cell.data_type for cell in cells], separators=(",", ":"))
                    yield dict(common, source_sheet=sheet.title, source_row=number,
                               first_column=1, values_json=text, cell_types_json=types)
        finally:
            workbook.close()


def select_sources():
    with (ROOT / "reports/audit/phase01/raw_manifest.csv").open(newline="") as stream:
        paths = [Path(row["path"]) for row in csv.DictReader(stream)]
    selected = []
    for path in paths:
        family = path.parts[2]
        if path.suffix.lower() == ".pdf":
            selected.append(path)
        elif family in {"pronovo", "world_bank", "investing", "ofs"} and path.suffix in {".xlsx", ".csv"}:
            selected.append(path)
        elif str(path).startswith("data/raw/ofen/statistics/") and path.suffix == ".xlsx":
            selected.append(path)
    return sorted(selected)


def write_rows(path, raw, checksum, directory):
    """Écriture bornée en mémoire ; un échec ne publie aucun fichier final."""
    directory.mkdir(parents=True, exist_ok=True)
    count = 0
    with TemporaryDirectory(dir=directory) as temp:
        candidate = Path(temp) / "rows.parquet"
        with pq.ParquetWriter(candidate, SCHEMA, compression="zstd") as writer:
            batch = []
            for row in source_rows(path, raw, checksum):
                batch.append(row)
                if len(batch) == 25000:
                    writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
                    count += len(batch)
                    batch.clear()
            if batch:
                writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
                count += len(batch)
        if pq.read_metadata(candidate).num_rows != count:
            raise ValueError("Nombre de lignes Parquet divergent")
        target = directory / f"{digest(candidate)}.parquet"
        try:
            target.hardlink_to(candidate)
        except FileExistsError:
            if digest(target) != target.stem:
                raise ValueError("Parquet d'archive altéré")
    return target, count


def extract_pages(path, checksum):
    result = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(ROOT / path), "-"],
                            capture_output=True, check=True, timeout=90)
    pages = result.stdout.decode("utf-8").split("\f")
    if pages[-1] == "":
        pages.pop()
    # pdfinfo vérifie que les sauts de page couvrent le document entier.
    info = subprocess.run(["pdfinfo", str(ROOT / path)], capture_output=True, check=True, timeout=30)
    page_count = next(int(line.split(":", 1)[1]) for line in info.stdout.decode().splitlines()
                      if line.startswith("Pages:"))
    if len(pages) != page_count:
        raise ValueError(f"Nombre de pages divergent : {path}")
    return pa.Table.from_pylist([
        dict(source_id=source_id(path), raw_path=str(path), sha256=checksum, page_number=i + 1,
             text=text, empty_text=not text.strip(), effective_from=None, available_at=None)
        for i, text in enumerate(pages)
    ], schema=PAGE_SCHEMA)


def build():
    # Une modification du transformateur ouvre une nouvelle génération d'archives.
    version = digest(Path(__file__))
    directory = ROOT / "data/processed/source_staging" / version
    directory.mkdir(parents=True, exist_ok=True)
    manifests = []
    for path in select_sources():
        raw, checksum = read_audited_raw(path)
        receipt_path = directory / f"{checksum}.json"
        identity = dict(raw_path=str(path), sha256=checksum, bytes=len(raw), transformer_sha256=version)
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_text())
            if receipt["identity"] != identity:
                raise ValueError("Identité d'archive différente")
            output = ROOT / receipt["parquet_path"]
            if digest(output) != receipt["parquet_sha256"]:
                raise ValueError(f"Archive altérée : {path}")
        else:
            if path.suffix.lower() == ".pdf":
                table = extract_pages(path, checksum)
                output = publish(table, "document_pages", family="source_staging")
                count, kind = len(table), "pdf_pages"
            else:
                output, count = write_rows(path, raw, checksum, directory / checksum)
                kind = "source_rows"
            receipt = dict(identity=identity, source_id=source_id(path), kind=kind, rows=count,
                           parquet_path=str(output.relative_to(ROOT)), parquet_sha256=digest(output))
            with TemporaryDirectory(dir=directory) as temp:
                candidate = Path(temp) / "receipt.json"
                candidate.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
                try:
                    receipt_path.hardlink_to(candidate)
                except FileExistsError:
                    if json.loads(receipt_path.read_text()) != receipt:
                        raise ValueError("Archives concurrentes différentes")
        manifests.append(receipt)
    return manifests


def register(connection, manifests):
    for kind, view in [("pdf_pages", "source_document_pages"), ("source_rows", "source_table_rows")]:
        paths = [str(ROOT / r["parquet_path"]) for r in manifests if r["kind"] == kind]
        connection.read_parquet(paths).create_view(view, replace=True)
    # Les cotations non qualifiées restent accessibles uniquement dans leur vue locale dédiée.
    connection.execute("CREATE OR REPLACE VIEW investing_source_rows_local AS "
                       "SELECT * FROM source_table_rows WHERE source_id='SRC-12'")
    for name, condition in [
        ("pronovo_source_rows", "source_id='SRC-10'"),
        ("ofs_source_rows", "source_id='SRC-15'"),
        ("ofen_statistics_source_rows", "source_id='SRC-05'"),
        ("viteos_tariff_pages", "source_id='SRC-02'"),
    ]:
        parent = "source_document_pages" if name.endswith("pages") else "source_table_rows"
        connection.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM {parent} WHERE {condition}")


if __name__ == "__main__":
    results = build()
    print(json.dumps({"sources": len(results), "rows": sum(r["rows"] for r in results)}))
