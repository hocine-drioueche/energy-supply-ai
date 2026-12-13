"""Intègre la consommation déclarée à Swissgrid et compare les journées civiles suisses."""
import csv
import io
import re
from datetime import date, timedelta
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd103_stromverbrauch_swissgrid_lv_und_endv.csv")
FIRST, LAST = date(2017, 1, 1), date(2026, 10, 31)
COLUMNS = ["Landesverbrauch_GWh", "Endverbrauch_GWh"]
SCHEMA = pa.schema([
    ("observation_date", pa.date32()), ("source_column", pa.string()), ("value_raw", pa.string()),
    ("consumption_gwh", pa.int32()), ("geography", pa.string()), ("data_type", pa.string()),
    ("source_id", pa.string()), ("raw_path", pa.string()), ("source_row", pa.int32()),
    ("sha256", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"publisher": "OFEN", "provider": "Swissgrid", "source": "https://energiedashboard.admin.ch/strom",
             "unit": "GWh", "license": "Redistribution à qualifier"})


def build():
    raw, checksum = read_audited_raw(RAW_PATH)
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != ["Datum", *COLUMNS]:
        raise ValueError("En-tête inattendu pour la consommation électrique déclarée")
    rows = []
    expected = FIRST
    for row in reader:
        if len(row) != 3 or row[0] != expected.isoformat() or expected > LAST:
            raise ValueError(f"Structure ou date inattendue à la ligne {reader.line_num}")
        for column, value in zip(COLUMNS, row[1:], strict=True):
            if value and not re.fullmatch(r"[0-9]+", value):
                raise ValueError(f"Mesure invalide à la ligne {reader.line_num}, colonne {column}")
            rows.append(dict(observation_date=expected, source_column=column, value_raw=value,
                             consumption_gwh=int(value) if value else None, geography="CH", data_type="observation",
                             source_id="SRC-06", raw_path=str(RAW_PATH), source_row=reader.line_num,
                             sha256=checksum, available_at=None))
        expected += timedelta(days=1)
    if expected != LAST + timedelta(days=1):
        raise ValueError("Couverture incomplète du lot de consommation électrique")
    return publish(pa.Table.from_pylist(rows, schema=SCHEMA), "electricity_consumption_daily", family="ofen")


def register(connection, path):
    connection.read_parquet(str(path)).create_view("ofen_electricity_consumption_daily", replace=True)
    connection.execute("""
        CREATE OR REPLACE VIEW ofen_consumption_swissgrid_comparison AS
        WITH slots AS (
            SELECT timezone('Europe/Zurich', period_start)::DATE AS observation_date,
                   period_start, period_end, filename, C1, C3
            FROM swissgrid_quarter_hour
        ), days AS (
            SELECT observation_date, min(filename) AS filename, count(*) AS slots,
                   sum(C1) / 1000000 AS final_gwh, sum(C3) / 1000000 AS national_gwh,
                   countif(isfinite(C1)) AS final_slots, countif(isfinite(C3)) AS national_slots
            FROM slots GROUP BY observation_date
            HAVING count(DISTINCT filename) = 1 AND count(DISTINCT period_start) = count(*)
               AND count(*) = (epoch(timezone('Europe/Zurich', (observation_date + 1)::TIMESTAMP))
                             - epoch(timezone('Europe/Zurich', observation_date::TIMESTAMP))) / 900
               AND countif(epoch_us(period_start) % 900000000 = 0
                           AND period_end = period_start + INTERVAL '15 minutes') = count(*)
        )
        SELECT d.observation_date, o.geography, s.source_column, s.swissgrid_column, d.slots,
               o.consumption_gwh AS ofen_gwh, s.grid_gwh AS swissgrid_gwh,
               o.consumption_gwh - s.grid_gwh AS difference_gwh,
               o.raw_path AS ofen_raw_path, o.source_row AS ofen_source_row, o.sha256 AS ofen_sha256,
               p.raw_path AS swissgrid_raw_path, p.sha256 AS swissgrid_sha256
        FROM days d JOIN swissgrid_provenance p USING (filename)
        CROSS JOIN LATERAL (VALUES
            ('Landesverbrauch_GWh', 'C3', d.national_gwh, d.national_slots),
            ('Endverbrauch_GWh', 'C1', d.final_gwh, d.final_slots)
        ) AS s(source_column, swissgrid_column, grid_gwh, measured_slots)
        JOIN ofen_electricity_consumption_daily o ON o.observation_date = d.observation_date
                                                 AND o.source_column = s.source_column
        WHERE s.measured_slots = d.slots AND o.consumption_gwh IS NOT NULL
    """)
