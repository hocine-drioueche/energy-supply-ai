"""Intègre les stocks de gaz par région de l'édition ogd102 auditée."""
import csv
import io
import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.weather_storage import publish, read_audited_raw

RAW_PATH = Path("data/raw/ofen/energy_dashboard/ogd102_fuellstand_gasspeicher.csv")
HEADERS = ["Datum", "Speicherregion", "Speicherstand_TWh", "Lagerkapazitaet_prozent"]
REGIONS = {"Austria": "AT", "EU": "EU", "France": "FR", "Germany": "DE", "Italy": "IT"}
FIRST, LAST = date(2011, 1, 1), date(2026, 12, 5)
MEASURE = pa.decimal128(12, 1)
SCHEMA = pa.schema([
    ("source_id", pa.string()), ("data_type", pa.string()), ("observation_date", pa.date32()),
    ("source_region", pa.string()), ("geography", pa.string()), ("geography_level", pa.string()),
    ("storage_twh", MEASURE), ("fill_percent", MEASURE), ("above_100_percent", pa.bool_()),
    ("storage_raw", pa.string()), ("fill_raw", pa.string()), ("raw_path", pa.string()),
    ("source_row", pa.int32()), ("sha256", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"publisher": "OFEN", "provider": "GIE AGSI",
             "source": "https://energiedashboard.admin.ch/gas/eu-gasspeicher",
             "energy_basis": "gross calorific value", "license": "Redistribution à qualifier"})


def measure(value, line):
    if value == "":
        return None
    if not re.fullmatch(r"[0-9]+(?:\.[0-9])?", value):
        raise ValueError(f"Mesure de stockage invalide à la ligne {line} : {value!r}")
    return Decimal(value)


def read_storage(raw, checksum, first, last):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != HEADERS:
        raise ValueError("En-tête inattendu pour le stockage gazier OFEN")
    dates_by_region = {region: set() for region in REGIONS}
    for row in reader:
        if len(row) != 4:
            raise ValueError(f"Structure inattendue à la ligne {reader.line_num}")
        label, region, stock_raw, fill_raw = row
        if region not in REGIONS:
            raise ValueError(f"Région inconnue à la ligne {reader.line_num} : {region!r}")
        day = date.fromisoformat(label)
        if label != day.isoformat() or not first <= day <= last or day in dates_by_region[region]:
            raise ValueError(f"Date hors périmètre, invalide ou dupliquée pour {region}, ligne {reader.line_num}")
        dates_by_region[region].add(day)
        stock = measure(stock_raw, reader.line_num)
        fill = measure(fill_raw, reader.line_num)
        yield {"source_id": "SRC-06", "data_type": "observation", "observation_date": day,
               "source_region": region, "geography": REGIONS[region],
               "geography_level": "aggregate" if region == "EU" else "country",
               "storage_twh": stock, "fill_percent": fill,
               "above_100_percent": None if fill is None else fill > 100,
               "storage_raw": stock_raw, "fill_raw": fill_raw, "raw_path": str(RAW_PATH),
               "source_row": reader.line_num, "sha256": checksum, "available_at": None}
    calendar = {first + timedelta(days=i) for i in range((last - first).days + 1)}
    for region, dates in dates_by_region.items():
        missing = calendar - dates
        if missing:
            raise ValueError(f"{region} : {len(missing)} jours absents, premier le {min(missing)}")


def build():
    raw, checksum = read_audited_raw(RAW_PATH)
    rows = list(read_storage(raw, checksum, FIRST, LAST))
    return publish(pa.Table.from_pylist(rows, schema=SCHEMA), "gas_storage_daily", family="ofen")
