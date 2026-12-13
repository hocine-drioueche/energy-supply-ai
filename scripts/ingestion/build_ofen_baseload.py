"""Intègre l'édition auditée du prix spot Base suisse publié par l'OFEN."""
import csv
import io
import re
from datetime import date, timedelta
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd106_preise_strom_boerse.csv")
PRICE_COLUMN = "Baseload_EUR_MWh"
FIRST, LAST = date(2017, 1, 1), date(2026, 12, 6)
DAY = timedelta(days=1)
SCHEMA = pa.schema([
    ("source_id", pa.string()), ("geography", pa.string()), ("data_type", pa.string()),
    ("period_start", pa.date32()), ("period_end", pa.date32()), ("price_eur_mwh", pa.int64()),
    ("value_raw", pa.string()), ("raw_path", pa.string()), ("source_row", pa.int32()),
    ("sha256", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"producer": "OFEN", "source": "https://energiedashboard.admin.ch/preise/strom",
             "series": PRICE_COLUMN, "unit": "EUR/MWh", "calendar": "Europe/Zurich",
             "product": "Day Ahead Base Switzerland", "license": "Redistribution à qualifier"})


def read_prices(raw, checksum, first, last):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != ["Datum", PRICE_COLUMN]:
        raise ValueError("En-tête inattendu pour le Baseload OFEN")
    expected = first
    for row in reader:
        if len(row) != 2 or row[0] != expected.isoformat() or expected > last:
            raise ValueError(f"Date ou structure inattendue à la ligne {reader.line_num}, date attendue {expected}")
        price = row[1]
        if price and not re.fullmatch(r"-?[0-9]+", price):
            raise ValueError(f"Prix OFEN invalide à la ligne {reader.line_num}")
        yield {"source_id": "SRC-06", "geography": "CH", "data_type": "observation",
               "period_start": expected, "period_end": expected + DAY,
               "price_eur_mwh": int(price) if price else None, "value_raw": price,
               "raw_path": str(RAW_PATH), "source_row": reader.line_num,
               "sha256": checksum, "available_at": None}
        expected += DAY
    if expected != last + DAY:
        raise ValueError(f"Couverture incomplète du Baseload OFEN, prochaine date attendue {expected}")


def build():
    raw, checksum = read_audited_raw(RAW_PATH)
    table = pa.Table.from_pylist(list(read_prices(raw, checksum, FIRST, LAST)), schema=SCHEMA)
    return publish(table, "baseload_daily", family="ofen")
