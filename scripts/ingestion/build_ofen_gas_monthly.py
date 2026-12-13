"""Intègre les importations nettes mensuelles de gaz et les rapproche des soldes quotidiens."""
import csv
import io
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.build_ofs_prices import next_month
from scripts.ingestion.weather_storage import publish, read_audited_raw

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd111_gas_nettoimport.csv")
VALUE_COLUMN = "Importierte_Energie_GWh"
FIRST, END = date(2000, 1, 1), date(2026, 11, 1)
SCHEMA = pa.schema([
    ("source_id", pa.string()), ("data_type", pa.string()), ("geography", pa.string()),
    ("period_start", pa.date32()), ("period_end", pa.date32()), ("published_net_gwh", pa.decimal128(16, 3)),
    ("value_raw", pa.string()), ("source_column", pa.string()), ("raw_path", pa.string()),
    ("source_row", pa.int32()), ("sha256", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"publisher": "OFEN", "provider": "ASIG/VSG", "unit": "GWh",
             "source": "https://energiedashboard.admin.ch/gas/import", "license": "Redistribution à qualifier"})


def read_months(raw, checksum, first, end):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != ["Jahr", "Monat", VALUE_COLUMN]:
        raise ValueError("En-tête inattendu pour les importations nettes mensuelles de gaz")
    expected = first
    for row in reader:
        if len(row) != 3:
            raise ValueError(f"Structure inattendue à la ligne {reader.line_num}")
        year, month, value = row
        start = date(int(year), int(month), 1)
        if start != expected or start >= end:
            raise ValueError(f"Mois inattendu à la ligne {reader.line_num} : {start}")
        if value and not re.fullmatch(r"-?[0-9]+(?:\.[0-9]{1,3})?", value):
            raise ValueError(f"Mesure mensuelle invalide à la ligne {reader.line_num}")
        expected = next_month(start)
        yield dict(source_id="SRC-06", data_type="observation", geography="CH", period_start=start,
                   period_end=expected, published_net_gwh=Decimal(value) if value else None,
                   value_raw=value, source_column=VALUE_COLUMN, raw_path=str(RAW_PATH),
                   source_row=reader.line_num, sha256=checksum, available_at=None)
    if expected != end:
        raise ValueError("Couverture mensuelle incomplète")


def build():
    raw, checksum = read_audited_raw(RAW_PATH)
    rows = list(read_months(raw, checksum, FIRST, END))
    return publish(pa.Table.from_pylist(rows, schema=SCHEMA), "gas_net_import_monthly", family="ofen")


def register(connection, path):
    connection.read_parquet(str(path)).create_view("ofen_gas_net_import_monthly", replace=True)
    connection.execute("""
        CREATE OR REPLACE VIEW ofen_gas_monthly_comparison AS
        WITH daily AS (
            SELECT geography, date_trunc('month', observation_date)::DATE AS period_start,
                   count(*) AS rows_present, count(DISTINCT observation_date) AS days_present,
                   count(published_net_gwh) AS days_with_value, sum(published_net_gwh) AS daily_sum_gwh
            FROM ofen_gas_balance_daily GROUP BY geography, period_start
        )
        SELECT m.geography, m.period_start, m.period_end, d.days_present,
               m.published_net_gwh AS monthly_net_gwh, d.daily_sum_gwh,
               m.published_net_gwh - d.daily_sum_gwh AS difference_gwh
        FROM ofen_gas_net_import_monthly m JOIN daily d USING (geography, period_start)
        WHERE d.days_present = m.period_end - m.period_start AND d.rows_present = d.days_present
          AND d.days_with_value = d.days_present AND m.published_net_gwh IS NOT NULL
    """)
