"""Vérifie les stocks gaziers du catalogue contre le CSV brut, région par région."""
import csv
import json
from datetime import UTC, date, datetime
from decimal import Decimal

import duckdb

from scripts.audit.check_entsoe_load_catalog import query
from scripts.ingestion.build_ofen_gas_storage import RAW_PATH, build
from scripts.ingestion.weather_storage import ROOT, digest


def check():
    source = ROOT / RAW_PATH
    checksum = digest(source)
    replay = build()
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        records = db.execute("""
            SELECT source_row, observation_date, source_region, geography, geography_level,
                   storage_raw, fill_raw, storage_twh, fill_percent, above_100_percent,
                   raw_path, sha256, source_id, data_type, available_at
            FROM ofen_gas_storage_daily ORDER BY source_row
        """).fetchall()
        codes = {"EU": "EU", "Austria": "AT", "Germany": "DE", "France": "FR", "Italy": "IT"}
        with source.open(encoding="utf-8-sig", newline="") as stream:
            for line, (row, actual) in enumerate(zip(csv.DictReader(stream), records, strict=True), 2):
                region = row["Speicherregion"]
                stock_raw, fill_raw = row["Speicherstand_TWh"], row["Lagerkapazitaet_prozent"]
                stock = Decimal(stock_raw) if stock_raw else None
                fill = Decimal(fill_raw) if fill_raw else None
                expected = (line, date.fromisoformat(row["Datum"]), region, codes[region],
                            "aggregate" if region == "EU" else "country", stock_raw, fill_raw, stock, fill,
                            None if fill is None else fill > 100, str(RAW_PATH), checksum,
                            "SRC-06", "observation", None)
                if actual != expected:
                    raise ValueError(f"Écart avec le CSV gazier à la ligne {line}")
        regions = query(db, """
            SELECT geography, min(observation_date) AS first_day, max(observation_date) AS last_day,
                   count(*) AS observations, count(*) - count(DISTINCT observation_date) AS duplicate_days,
                   max(observation_date) - min(observation_date) + 1 - count(DISTINCT observation_date) AS missing_days,
                   count(*) - count(storage_twh) AS missing_stocks, count(*) - count(fill_percent) AS missing_rates,
                   countif(above_100_percent) AS above_100, max(fill_percent) AS max_fill_percent
            FROM ofen_gas_storage_daily GROUP BY geography ORDER BY geography
        """)
        if {row["geography"] for row in regions} != set(codes.values()):
            raise ValueError("Périmètre géographique incomplet")
        for row in regions:
            if (row["first_day"] != date(2011, 1, 1) or row["last_day"] != date(2026, 12, 5)
                    or row["observations"] != 5818 or any(row[key] for key in
                    ("duplicate_days", "missing_days", "missing_stocks", "missing_rates"))):
                raise ValueError(f"Couverture différente de l'édition auditée : {row}")
        difference = db.execute("""
            (SELECT * FROM ofen_gas_storage_daily EXCEPT ALL SELECT * FROM read_parquet(?))
            UNION ALL
            (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM ofen_gas_storage_daily)
        """, [str(replay), str(replay)]).fetchone()
        if difference:
            raise ValueError("Écart entre le rejeu hors ligne et le catalogue")
    return {"verified_at": datetime.now(UTC), "raw_path": str(RAW_PATH), "bytes": source.stat().st_size,
            "sha256": checksum, "csv_rows_verified": len(records), "regions": regions,
            "replayed_parquet": str(replay.relative_to(ROOT)), "parquet_sha256": digest(replay)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
