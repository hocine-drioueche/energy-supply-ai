"""Intègre les deux séries de prix de marché de référence suisses auditées."""
import csv
import hashlib
import io
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pyarrow as pa

from scripts.ingestion.weather_storage import ROOT, publish

FOLDER = Path("data/raw/ofen/reference_prices")
FILES = {"monthly": "ogd60_rmp_monatspreise.csv", "quarterly": "ogd60_rmp_quartalspreise.csv"}
REPORT = "11515-rapport_rmp_FR.pdf"
TECHNOLOGIES = ("pv", "wasserkraft", "windenergie", "biomasse")
FIRST, END = date(2023, 7, 1), date(2026, 10, 1)
SCHEMA = pa.schema([
    ("source_id", pa.string()), ("geography", pa.string()), ("data_type", pa.string()),
    ("frequency", pa.string()), ("technology", pa.string()), ("period_start", pa.date32()),
    ("period_end", pa.date32()), ("days", pa.int16()), ("volume_mwh", pa.int64()),
    ("price_chf_mwh", pa.decimal128(18, 2)), ("raw_path", pa.string()),
    ("source_row", pa.int32()), ("sha256", pa.string()), ("available_at", pa.timestamp("us", tz="UTC")),
], metadata={"producer": "OFEN", "source": "https://www.bfe.admin.ch/fr/prix-de-marche-de-reference",
             "license": "Redistribution à qualifier", "price_basis": "CHF/MWh hors TVA"})


def audited_inputs():
    with (ROOT / "reports/audit/phase01/raw_manifest.csv").open(newline="") as stream:
        manifest = {row["path"]: row for row in csv.DictReader(stream)}
    inputs = {}
    for filename in (*FILES.values(), REPORT):
        path = FOLDER / filename
        raw = (ROOT / path).read_bytes()
        checksum = hashlib.sha256(raw).hexdigest()
        record = manifest[str(path)]
        if checksum != record["sha256"] or len(raw) != int(record["bytes"]):
            raise ValueError(f"{path} diffère du brut audité")
        inputs[filename] = (raw, checksum)
    return inputs


def read_periods(raw, frequency, checksum):
    monthly = frequency == "monthly"
    label = "Month" if monthly else "Period"
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    headers = ["Year", label, "Days"]
    for technology in TECHNOLOGIES:
        headers.extend([f"Volume_{technology}_MWh", f"Price_{technology}_CHF_MWh"])
    if reader.fieldnames != headers:
        raise ValueError(f"En-tête OFEN inattendu pour {frequency}")
    expected = FIRST
    for row in reader:
        if None in row or not all(row.values()):
            raise ValueError(f"Ligne CSV incomplète ou excédentaire, ligne {reader.line_num}")
        period = row[label]
        if not monthly and not re.fullmatch(r"Q[1-4]", period):
            raise ValueError(f"Trimestre OFEN invalide {period}")
        month = int(period) if monthly else 3 * int(period[1]) - 2
        start = date(int(row["Year"]), month, 1)
        next_month = month + (1 if monthly else 3)
        end = date(start.year + (next_month - 1) // 12, (next_month - 1) % 12 + 1, 1)
        days = int(row["Days"])
        if start != expected or days != (end - start).days:
            raise ValueError(f"Période ou durée OFEN incohérente {start}")
        expected = end
        for technology in TECHNOLOGIES:
            volume = int(row[f"Volume_{technology}_MWh"])
            price = Decimal(row[f"Price_{technology}_CHF_MWh"])
            if volume < 0 or not price.is_finite():
                raise ValueError(f"Valeur OFEN invalide, ligne {reader.line_num}, {technology}")
            yield {
                "source_id": "SRC-07", "geography": "CH", "data_type": "observation",
                "frequency": frequency, "technology": technology, "period_start": start,
                "period_end": end, "days": days, "volume_mwh": volume, "price_chf_mwh": price,
                "raw_path": str(FOLDER / FILES[frequency]), "source_row": reader.line_num,
                "sha256": checksum, "available_at": None,
            }
    if expected != END:
        raise ValueError(f"Couverture OFEN incomplète ou non qualifiée pour {frequency}")


def build():
    inputs = audited_inputs()
    rows = []
    for frequency, filename in FILES.items():
        raw, checksum = inputs[filename]
        rows.extend(read_periods(raw, frequency, checksum))
    return publish(pa.Table.from_pylist(rows, schema=SCHEMA), "reference_prices", family="ofen")


def register(connection, path):
    connection.read_parquet(str(path)).create_view("ofen_reference_prices", replace=True)
    connection.execute("""
        CREATE OR REPLACE VIEW ofen_reference_quarterly_check AS
        WITH months AS (
            SELECT technology, date_trunc('quarter', period_start)::DATE AS period_start,
                   count(*) AS months, sum(volume_mwh) AS monthly_volume_mwh,
                   sum(price_chf_mwh * volume_mwh) / nullif(sum(volume_mwh), 0) AS weighted_price_chf_mwh
            FROM ofen_reference_prices WHERE frequency = 'monthly' GROUP BY ALL
        )
        SELECT q.period_start, q.technology, m.months, q.volume_mwh, m.monthly_volume_mwh,
               q.volume_mwh - m.monthly_volume_mwh AS volume_difference_mwh,
               q.price_chf_mwh, m.weighted_price_chf_mwh,
               q.price_chf_mwh - m.weighted_price_chf_mwh AS price_difference_chf_mwh
        FROM ofen_reference_prices q
        JOIN months m USING (period_start, technology)
        WHERE q.frequency = 'quarterly'
    """)
