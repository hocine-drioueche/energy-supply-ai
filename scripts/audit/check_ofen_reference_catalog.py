"""Contrôle du catalogue OFEN contre les CSV, le PDF 2026 et les agrégats mensuels."""
import csv
import io
import json
import re
import subprocess
from datetime import UTC, date, datetime
from decimal import Decimal

import duckdb

from scripts.audit.check_entsoe_load_catalog import query
from scripts.ingestion.build_ofen_reference import FILES, FOLDER, REPORT, ROOT, TECHNOLOGIES, audited_inputs, build
from scripts.ingestion.weather_storage import digest


def pdf_values(payload):
    output = subprocess.run(["pdftotext", "-layout", "-", "-"], input=payload, capture_output=True, check=True)
    pages = output.stdout.decode().split("\f")
    observations = {}
    pattern = (r"\s*2026\s+(\d+)\s+([\d.]+)\s+([\d']+)"
               r"(?:\s+Q([1-4])\s+([\d.]+)\s+([\d']+))?\s*")
    for technology, page in zip(TECHNOLOGIES, pages[1:5], strict=True):
        for line in page.splitlines():
            match = re.fullmatch(pattern, line)
            if match:
                month, price, volume, quarter, q_price, q_volume = match.groups()
                observations["monthly", technology, date(2026, int(month), 1)] = (
                    Decimal(price), int(volume.replace("'", "")))
                if quarter:
                    observations["quarterly", technology, date(2026, int(quarter) * 3 - 2, 1)] = (
                        Decimal(q_price), int(q_volume.replace("'", "")))
    return observations


def check():
    inputs = audited_inputs()
    report = {"verified_at": datetime.now(UTC), "inputs": {
        name: {"bytes": len(content), "sha256": checksum} for name, (content, checksum) in inputs.items()
    }}
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        records = query(db, "SELECT * FROM ofen_reference_prices")
        report["coverage"] = query(db, """
            SELECT frequency, min(period_start) AS first_start, max(period_end) AS end_exclusive,
                   count(DISTINCT technology) AS technologies, count(DISTINCT period_start) AS periods,
                   count(*) AS observations FROM ofen_reference_prices GROUP BY frequency ORDER BY frequency
        """)
        source_rows = {freq: list(csv.DictReader(io.StringIO(inputs[name][0].decode("utf-8-sig"))))
                       for freq, name in FILES.items()}
        keys = set()
        pdf = pdf_values(inputs[REPORT][0])
        pdf_count = len(pdf)
        for record in records:
            frequency, tech, start = key = (record["frequency"], record["technology"], record["period_start"])
            filename = FILES[frequency]
            row = source_rows[frequency][record["source_row"] - 2]
            label = str(start.month) if frequency == "monthly" else f"Q{(start.month - 1) // 3 + 1}"
            values = record["price_chf_mwh"], record["volume_mwh"]
            if (key in keys or record["sha256"] != inputs[filename][1] or record["raw_path"] != str(FOLDER / filename)
                    or record["available_at"] is not None or int(row["Year"]) != start.year
                    or row.get("Month", row.get("Period")) != label
                    or values != (Decimal(row[f"Price_{tech}_CHF_MWh"]), int(row[f"Volume_{tech}_MWh"]))):
                raise ValueError(f"Écart avec le CSV ou sa provenance pour {key}")
            keys.add(key)
            if start.year == 2026 and pdf.pop(key, None) != values:
                raise ValueError(f"Écart avec le PDF pour {key}")
        if len(keys) != 208 or pdf or pdf_count != 48:
            raise ValueError("Couverture de la réconciliation CSV/PDF incomplète")
        report.update(csv_pairs_verified=len(keys), pdf_2026_pairs_verified=pdf_count)
        stats, = query(db, """
            SELECT count(*) AS comparisons,
                   count(*) FILTER (WHERE months <> 3 OR weighted_price_chf_mwh IS NULL) AS incomplete,
                   count(*) FILTER (WHERE volume_difference_mwh <> 0) AS nonzero_volume_differences,
                   max(abs(volume_difference_mwh)) AS max_absolute_volume_difference_mwh,
                   max(abs(price_difference_chf_mwh)) AS max_absolute_price_difference_chf_mwh
            FROM ofen_reference_quarterly_check
        """)
        if (stats["comparisons"] != 52 or stats["incomplete"] or stats["max_absolute_volume_difference_mwh"] > 1
                or stats["max_absolute_price_difference_chf_mwh"] > 0.01):
            raise ValueError(f"Écarts hors des bornes observées pour cette édition : {stats}")
        report["quarterly_reconciliation"] = stats
        replay = build()
        different = db.execute("""
            (SELECT * FROM ofen_reference_prices EXCEPT ALL SELECT * FROM read_parquet(?))
            UNION ALL
            (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM ofen_reference_prices)
        """, [str(replay), str(replay)]).fetchone()
        if different:
            raise ValueError("Écart entre le rejeu hors ligne et le catalogue")
        report["replayed_parquet"] = {"path": str(replay.relative_to(ROOT)), "sha256": digest(replay)}
    return report


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
