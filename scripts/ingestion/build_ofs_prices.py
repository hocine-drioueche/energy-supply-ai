"""Transforme les prix moyens mensuels OFS de l'édition DAM auditée."""
import argparse
import csv
import hashlib
import io
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "reports/audit/ofs"
SHEET = "Monat - Mois"
FIRST = date(2015, 1, 1)


def next_month(period):
    return (period.replace(day=28) + timedelta(days=4)).replace(day=1)


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def transform(payload, series, asset):
    last = date.fromisoformat(asset["expected_latest_period"] + "-01")
    rows = []
    expected = FIRST
    with io.BytesIO(payload) as stream:
        book = load_workbook(stream, read_only=True, data_only=True)
        try:
            sheet = book[SHEET]
            source = iter(sheet.values)
            headers = [next(source) for _ in range(6)]
            if sheet.max_column != len(series) + 1:
                raise ValueError("Changement de largeur du tableau OFS")
            for item in series:
                index = int(item["column_number"]) - 1
                if (headers[4][index], headers[5][index]) != (item["source_label"], item["source_unit_header"]):
                    raise ValueError(f"En-tête OFS divergent : {item['series_id']}")
            for row_number, row in enumerate(source, start=7):
                if not isinstance(row[0], datetime):
                    continue
                period = row[0].date()
                if not FIRST <= period <= last:
                    continue
                if period != expected:
                    raise ValueError(f"Mois inattendu : {period}, attendu {expected}")
                expected = next_month(period)
                for item in series:
                    value = row[int(item["column_number"]) - 1]
                    if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                        raise ValueError(f"Valeur non qualifiée ligne {row_number}, {item['series_id']}")
                    unit = item["header_unit"]
                    rows.append({
                        "source_id": "SRC-15", "series_id": item["series_id"], "business_id": item["business_id"],
                        "period_start": period, "period_end": expected, "value": value, "unit": unit,
                        "price_chf_mwh": value * 1000 if value is not None and unit == "CHF/kWh" else None,
                        "quality_flag": "empty" if value is None else "numeric",
                        "source_location": f"{SHEET}!{item['excel_column']}{row_number}",
                        "raw_path": asset["relative_path"], "sha256": asset["sha256"],
                        "vintage": asset["expected_latest_period"], "asset_id": asset["asset_id"],
                        "published_date": date.fromisoformat(asset["publication_date"]),
                        "retrieved_at": datetime.fromisoformat(asset["retrieved_at_utc"]),
                        "data_type": "observation", "geography": "CH",
                    })
        finally:
            book.close()
    if expected != next_month(last):
        raise ValueError("Couverture mensuelle incomplète")
    return pa.Table.from_pylist(rows)


def build(snapshot=None):
    asset, = [r for r in records(AUDIT / "updated_source_download_inventory.csv") if r["reference"] == "su-f-05.02.91"]
    path = ROOT / asset["relative_path"]
    if snapshot is not None:
        snapshot = snapshot.resolve()
        allowed = ROOT / "data/raw/ofs/dam_versions/su-f-05.02.91"
        if not snapshot.is_relative_to(allowed):
            raise ValueError("Le snapshot doit provenir des archives de la référence su-f-05.02.91")
        receipt = json.loads((snapshot / "receipt.json").read_bytes())
        if (receipt["asset_id"], receipt["sha256"]) != (asset["asset_id"], asset["sha256"]):
            raise ValueError("Nouvelle édition archivée : réconcilier avant activation analytique")
        path = snapshot / "master.xlsx"
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != asset["sha256"]:
        raise ValueError("Le classeur diffère du téléchargement DAM audité")
    series = [r for r in records(AUDIT / "energy_prices_ter_series_catalogue.csv") if r["frequency"] == "monthly"]
    table = transform(payload, series, asset)
    table = table.replace_schema_metadata({"producer": "Office fédéral de la statistique",
                                           "license": asset["license"], "source": asset["official_page"],
                                           "dataset": "Prix moyens de l'énergie, Suisse"})
    # Réconciliation indépendante par cellule, période et unité, y compris les valeurs absentes.
    reference = records(AUDIT / "energy_prices_ter_target_observations.csv")
    expected = {(r["source_cell"], r["series_id"], r["period"], r["unit_original"]):
                float(r["price_original"]) if r["price_original"] else None for r in reference}
    for r in table.to_pylist():
        key = (r["source_location"].split("!")[-1], r["series_id"], r["period_start"].strftime("%Y-%m"), r["unit"])
        if r["value"] != expected.pop(key):
            raise ValueError(f"Valeur OFS divergente : {key}")
    if expected or table.num_rows != len(reference):
        raise ValueError("Nombre de cellules différent de l’audit")
    folder = ROOT / "data/processed/ofs/energy_prices"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as temp:
        candidate = Path(temp) / "prices.parquet"
        pq.write_table(table, candidate, compression="zstd")
        with duckdb.connect() as db:
            total, numeric, unique = db.execute("""
                SELECT count(*), count(value), count(DISTINCT (period_start, series_id))
                FROM read_parquet(?)
            """, [str(candidate)]).fetchone()
        if total != unique or not pq.read_table(candidate).equals(table, check_metadata=True):
            raise ValueError("Échec du contrôle de relecture")
        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
        final = folder / f"{asset['asset_id']}-{digest}.parquet"
        try:
            final.hardlink_to(candidate)
        except FileExistsError:
            if hashlib.sha256(final.read_bytes()).hexdigest() != digest:
                raise ValueError("Version Parquet existante altérée")
    print(json.dumps({"path": str(final.relative_to(ROOT)), "rows": total, "numeric": numeric,
                      "missing": total - numeric, "unique_keys": unique}))
    return final


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Version DAM à rapprocher du classeur audité")
    build(parser.parse_args().snapshot)
