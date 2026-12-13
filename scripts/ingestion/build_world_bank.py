"""Pink Sheet : éditions et unités séparées, aucune conversion énergétique implicite."""
import io
import math
import re
from datetime import date
from pathlib import Path

import pyarrow as pa
from openpyxl import load_workbook

from scripts.ingestion.weather_storage import publish, read_audited_raw

FILES = [Path("data/raw/world_bank") / name for name in (
    "CMO-Historical-Data-Monthly.xlsx", "CMO-Historical-Data-Monthly_2026-12.xlsx")]
SCHEMA = pa.schema([
    ("period_start", pa.date32()), ("period_end", pa.date32()), ("series_name", pa.string()),
    ("value", pa.float64()), ("value_raw", pa.string()), ("unit_raw", pa.string()),
    ("source_sheet", pa.string()), ("source_row", pa.int32()), ("source_column", pa.int32()),
    ("raw_path", pa.string()), ("sha256", pa.string()), ("edition_label", pa.string()),
    ("geography", pa.string()), ("source_id", pa.string()), ("missing_value", pa.bool_()),
    ("source_error", pa.bool_()),
    ("available_at", pa.timestamp("us", tz="UTC")),
])


def transform(raw, checksum, path):
    rows = []
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        for sheet_name, series_count in [("Monthly Prices", 71), ("Monthly Indices", 16)]:
            data = list(book[sheet_name].values)
            start = next(i for i, row in enumerate(data) if re.fullmatch(r"\d{4}M\d{2}", str(row[0])))
            if len(data[start]) < series_count + 1 or any(
                cell not in (None, "") for cell in data[start][series_count + 1:]
            ):
                raise ValueError("Schéma Pink Sheet différent")
            headers = []
            for col in range(1, series_count + 1):
                if sheet_name == "Monthly Prices":
                    name, unit = data[4][col], data[5][col]
                else:
                    name = next((str(data[i][col]).strip() for i in range(start - 1, 4, -1)
                                 if data[i][col] is not None and str(data[i][col]).strip()), "")
                    unit = "2010=100"
                if not name or not unit:
                    raise ValueError("Nom ou unité Pink Sheet absent")
                headers.append((name, unit))
            previous = None
            for number, row in enumerate(data[start:], start + 1):
                if all(cell in (None, "") for cell in row):
                    continue  # Lignes de mise en forme au-delà des données.
                if any(cell not in (None, "") for cell in row[series_count + 1:]):
                    raise ValueError("Nouvelle série Pink Sheet hors schéma")
                if not re.fullmatch(r"\d{4}M\d{2}", str(row[0])):
                    raise ValueError("Période Pink Sheet inattendue")
                year, month = map(int, row[0].split("M"))
                period = date(year, month, 1)
                end = date(year + (month == 12), month % 12 + 1, 1)
                if previous is not None and period != previous:
                    raise ValueError("Calendrier Pink Sheet incomplet")
                previous = end
                for col, (name, unit) in enumerate(headers, 1):
                    cell = row[col]
                    error = cell in ("#VALUE!", "#N/A", "#REF!", "#DIV/0!", "#NAME?", "#NUM!", "#NULL!")
                    missing = cell in (None, "", "…", "...", "..") or error
                    if not missing and (type(cell) not in (int, float) or not math.isfinite(cell)):
                        raise ValueError("Valeur Pink Sheet invalide")
                    rows.append(dict(period_start=period, period_end=end, series_name=name,
                                     value=None if missing else float(cell), value_raw=None if cell is None else str(cell), unit_raw=unit,
                                     source_sheet=sheet_name, source_row=number, source_column=col + 1,
                                     raw_path=str(path), sha256=checksum, edition_label=str(data[3][0]),
                                     geography="international", source_id="SRC-11", missing_value=missing, source_error=error,
                                     available_at=None))
    finally:
        book.close()
    return pa.Table.from_pylist(rows, schema=SCHEMA)


def build():
    paths = []
    for path in FILES:
        raw, checksum = read_audited_raw(path)
        paths.append(publish(transform(raw, checksum, path), "monthly_versions", family="world_bank"))
    return paths


def register(connection, paths):
    connection.read_parquet([str(p) for p in paths]).create_view("world_bank_monthly_versions", replace=True)
    # L'édition activée est explicite, sans fusion de cellules entre éditions.
    connection.read_parquet(str(paths[-1])).create_view("world_bank_monthly", replace=True)
