"""Indices, poids et contributions OFS : éditions et mesures non additives séparées."""
import csv
import io
import math
from datetime import date, datetime
from pathlib import Path

import pyarrow as pa
from openpyxl import load_workbook

from scripts.ingestion.weather_storage import ROOT, publish, read_audited_raw

FILES = {"LIK20B20": Path("data/raw/ofs/su-f-05.02.67.xlsx"),
         "LIK25B25": Path("data/raw/ofs/su-f-05.02.66_LIK25B25_2026-11.xlsx")}
SCHEMA = pa.schema([
    ("business_id", pa.string()), ("code", pa.string()), ("label_fr", pa.string()),
    ("period_start", pa.date32()), ("frequency", pa.string()), ("measure", pa.string()),
    ("value", pa.float64()), ("value_raw", pa.string()), ("missing_value", pa.bool_()),
    ("unit", pa.string()), ("edition", pa.string()), ("index_base", pa.string()),
    ("source_sheet", pa.string()), ("source_row", pa.int32()), ("source_column", pa.int32()),
    ("raw_path", pa.string()), ("sha256", pa.string()), ("source_id", pa.string()),
    ("geography", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
])


def records(name):
    with (ROOT / "reports/audit/ofs" / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def numeric(cell):
    if cell in ("", "*", "…", "...", "-", None):
        return None
    if type(cell) not in (int, float) or not math.isfinite(cell):
        raise ValueError(f"Cellule OFS non qualifiée : {cell!r}")
    return float(cell)


def build():
    books, hashes = {}, {}
    for edition, path in FILES.items():
        raw, hashes[edition] = read_audited_raw(path)
        workbook = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            books[edition] = {name: list(workbook[name].values) for name in workbook.sheetnames}
        finally:
            workbook.close()
    products = {"ofs_energy_indices": [], "ofs_energy_weights": [], "ofs_energy_contributions": []}

    def append(product, item, sheet, row, column, period, frequency, measure, unit):
        edition = item["edition"]
        data = books[edition][sheet]
        cell = data[row - 1][column - 1] if row <= len(data) and column <= len(data[row - 1]) else ""
        value = numeric(cell)
        products[product].append(dict(
            business_id=item["business_id"], code=item["code"], label_fr=item["label_fr"],
            period_start=period, frequency=frequency, measure=measure, value=value,
            value_raw=None if cell is None else str(cell), missing_value=value is None, unit=unit, edition=edition,
            index_base="2025-12=100" if edition == "LIK25B25" else "2020-12=100",
            source_sheet=sheet, source_row=row, source_column=column,
            raw_path=str(FILES[edition]), sha256=hashes[edition], source_id="SRC-15",
            geography="CH", available_at=None))
        return value

    for item in records("energy_indices_catalogue.csv"):
        data = books[item["edition"]]["INDEX_m"]
        row = int(item["excel_row"])
        if str(data[row - 1][0]) != item["code"]:
            raise ValueError("Code OFS divergent du catalogue qualifié")
        for column, period in enumerate(data[3], 1):
            if isinstance(period, datetime):
                period = period.date()
            if isinstance(period, date) and date(2015, 1, 1) <= period <= date(2026, 11, 1):
                append("ofs_energy_indices", item, "INDEX_m", row, column, period, "monthly", "index", "index")

    for filename, product, field, measure, unit in [
        ("energy_weights_all_observations.csv", "ofs_energy_weights", "weight_pct", "weight", "%"),
        ("energy_contributions_all_observations.csv", "ofs_energy_contributions", "contribution_pp", "contribution", "pp"),
    ]:
        for item in records(filename):
            annual = measure == "weight"
            period = date(int(item["year"]), 1, 1) if annual else date.fromisoformat(item["period"] + "-01")
            value = append(product, item, item["source_sheet"], int(item["excel_row"]),
                           int(item["excel_column"]), period, "annual" if annual else "monthly", measure, unit)
            expected = None if item[field] == "" else float(item[field])
            if (value is None) != (expected is None) or (
                value is not None and not math.isclose(value, expected, rel_tol=0, abs_tol=1e-12)
            ):
                raise ValueError("Cellule OFS différente de l'audit qualifié")
    paths = {}
    for product, rows in products.items():
        keys = [(r["edition"], r["business_id"], r["period_start"]) for r in rows]
        if not rows or len(set(keys)) != len(keys):
            raise ValueError("Clé OFS vide ou dupliquée")
        if product == "ofs_energy_indices" and len(rows) != 27 * 143:
            raise ValueError("Couverture mensuelle OFS divergente")
        paths[product] = publish(pa.Table.from_pylist(rows, schema=SCHEMA), product, family="ofs")
    return paths
