"""Rapproche le catalogue Baseload du CSV et du calendrier civil suisse."""
import csv
import json
from datetime import UTC, date, datetime, timedelta

import duckdb

from scripts.audit.check_entsoe_load_catalog import query
from scripts.ingestion.build_ofen_baseload import PRICE_COLUMN, RAW_PATH, build
from scripts.ingestion.weather_storage import ROOT, digest


def check():
    source = ROOT / RAW_PATH
    checksum = digest(source)
    replay = build()
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        records = db.execute("""
            SELECT period_start, period_end, value_raw, price_eur_mwh, source_row,
                   raw_path, sha256, source_id, geography, data_type, available_at
            FROM ofen_baseload_daily ORDER BY source_row
        """).fetchall()
        with source.open(encoding="utf-8-sig", newline="") as stream:
            for line, (row, actual) in enumerate(zip(csv.DictReader(stream), records, strict=True), 2):
                start = date.fromisoformat(row["Datum"])
                value = row[PRICE_COLUMN]
                expected = (start, start + timedelta(days=1), value, int(value) if value else None,
                            line, str(RAW_PATH), checksum, "SRC-06", "CH", "observation", None)
                if actual != expected:
                    raise ValueError(f"Écart avec le CSV à la ligne {line}")
        stats, = query(db, """
            SELECT min(period_start) AS first_day, max(period_start) AS last_day,
                   count(*) AS observations, count(*) - count(DISTINCT period_start) AS duplicate_days,
                   max(period_start) - min(period_start) + 1 - count(DISTINCT period_start) AS missing_days,
                   count(*) - count(price_eur_mwh) AS missing_prices,
                   count(*) FILTER (WHERE price_eur_mwh < 0) AS negative_prices
            FROM ofen_baseload_daily
        """)
        expected_stats = {"first_day": date(2017, 1, 1), "last_day": date(2026, 12, 6),
                          "observations": 3627, "duplicate_days": 0, "missing_days": 0,
                          "missing_prices": 0, "negative_prices": 6}
        if stats != expected_stats:
            raise ValueError(f"Écart avec les dates ISO et les effectifs qualifiés de phase 01 : {stats}")
        differences = db.execute("""
            (SELECT * FROM ofen_baseload_daily EXCEPT ALL SELECT * FROM read_parquet(?))
            UNION ALL
            (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM ofen_baseload_daily)
        """, [str(replay), str(replay)]).fetchone()
        if differences:
            raise ValueError("Écart entre le rejeu et la vue active")
    return {"verified_at": datetime.now(UTC), "raw_path": str(RAW_PATH), "bytes": source.stat().st_size,
            "sha256": checksum, "catalogue_rows_reconciled": len(records), **stats,
            "replayed_parquet": str(replay.relative_to(ROOT)), "parquet_sha256": digest(replay)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
