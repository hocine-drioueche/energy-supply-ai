"""Contrôle ogd103 et recalcule les sommes journalières depuis les Parquet Swissgrid audités."""
import csv
import io
import json
import math
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import duckdb
import pyarrow.parquet as pq

from scripts.ingestion import build_ofen_consumption as consumption
from scripts.ingestion import build_swissgrid
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw

ZONE = ZoneInfo("Europe/Zurich")
STEP = timedelta(minutes=15)
DAY = timedelta(days=1)
SERIES = {"Landesverbrauch_GWh": "C3", "Endverbrauch_GWh": "C1"}


def daily_totals(folder, manifest, first, last):
    groups = {zone: defaultdict(list) for zone in (ZONE, UTC)}
    sources = {}
    for year in manifest["years"]:
        if first.year <= year["year"] <= last.year:
            path = year["raw_path"]
            sources[year["year"]] = (path, manifest["identity"]["inputs"][path])
            table = pq.read_table(folder / f"{year['year']}.parquet",
                                  columns=["period_start", "period_end", "C1", "C3"])
            for batch in table.to_batches(max_chunksize=4096):
                for row in batch.to_pylist():
                    start = row["period_start"]
                    if row["period_end"] != start + STEP:
                        raise ValueError(f"Durée Swissgrid invalide à {start}")
                    for zone, days in groups.items():
                        day = start.astimezone(zone).date()
                        if first <= day <= last:
                            days[day].append((start, row["C1"], row["C3"]))
    sums = {}
    for zone, days in groups.items():
        sums[zone] = {}
        for day, slots in days.items():
            start = datetime.combine(day, time.min, tzinfo=zone).astimezone(UTC)
            end = datetime.combine(day + DAY, time.min, tzinfo=zone).astimezone(UTC)
            expected = (end - start) // STEP
            if len(slots) != expected or any(t[0] != start + i * STEP for i, t in enumerate(slots)):
                continue
            sums[zone][day] = (expected, {"C1": math.fsum(t[1] for t in slots) / 1e6,
                                          "C3": math.fsum(t[2] for t in slots) / 1e6})
    return sums, sources


def check():
    raw, checksum = read_audited_raw(consumption.RAW_PATH)
    replay = consumption.build()
    folder = build_swissgrid.build()
    manifest = json.loads((folder / "manifest.json").read_text())
    first, last = date(2017, 1, 1), date(2026, 10, 31)
    sums, sources = daily_totals(folder, manifest, first, last)
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        records = db.execute("""
            SELECT observation_date, source_column, value_raw, consumption_gwh, geography, data_type,
                   source_id, raw_path, source_row, sha256, available_at
            FROM ofen_electricity_consumption_daily ORDER BY source_row, source_column
        """).fetchall()
        comparisons = db.execute("""
            SELECT observation_date, source_column, swissgrid_column, slots, ofen_gwh, swissgrid_gwh,
                   difference_gwh, swissgrid_raw_path, swissgrid_sha256, ofen_raw_path, ofen_source_row, ofen_sha256
            FROM ofen_consumption_swissgrid_comparison ORDER BY observation_date, source_column
        """).fetchall()
        mismatch = db.execute("""
            (SELECT * FROM ofen_electricity_consumption_daily EXCEPT ALL SELECT * FROM read_parquet(?))
            UNION ALL
            (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM ofen_electricity_consumption_daily)
        """, [str(replay), str(replay)]).fetchone()
        if mismatch:
            raise ValueError("Écart avec le rejeu hors ligne")
    results = {column: {"local_within_half_gwh": 0, "common_days_local_within_half_gwh": 0,
                        "common_days_utc_within_half_gwh": 0} for column in SERIES}
    calendar = Counter()
    comparable_days = 0
    expected_records = []
    compare = iter(comparisons)
    for line, row in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        day = date.fromisoformat(row["Datum"])
        slots, local_sums = sums[ZONE][day]
        calendar[slots] += 1
        utc = sums[UTC].get(day)
        comparable_days += int(utc is not None)
        for column, grid_column in sorted(SERIES.items()):
            value = int(row[column])
            provenance = (str(consumption.RAW_PATH), line, checksum)
            expected_records.append((day, column, row[column], value, "CH", "observation", "SRC-06", *provenance, None))
            grid = local_sums[grid_column]
            diff = value - grid
            actual = next(compare, None)
            if (actual is None or actual[:5] != (day, column, grid_column, slots, value)
                    or actual[7:] != (*sources[day.year], *provenance)
                    or not math.isclose(actual[5], grid, rel_tol=0, abs_tol=1e-9)
                    or not math.isclose(actual[6], diff, rel_tol=0, abs_tol=1e-9)):
                raise ValueError(f"Écart avec la somme Swissgrid indépendante pour {day}, {column}")
            result = results[column]
            result["local_within_half_gwh"] += int(abs(diff) <= 0.5)
            if utc:
                result["common_days_local_within_half_gwh"] += int(abs(diff) <= 0.5)
                result["common_days_utc_within_half_gwh"] += int(abs(value - utc[1][grid_column]) <= 0.5)
            if "largest_difference" not in result or abs(diff) > abs(result["largest_difference"]["difference_gwh"]):
                result["largest_difference"] = dict(day=day, ofen_gwh=value, swissgrid_gwh=grid, difference_gwh=diff)
    if records != expected_records or next(compare, None) is not None or len(records) != 7182:
        raise ValueError("Observations ou comparaisons différentes de l'édition qualifiée")
    return {"verified_at": datetime.now(UTC), "raw_path": str(consumption.RAW_PATH), "sha256": checksum,
            "bytes": len(raw), "first_day": first, "last_day": last, "verified_observations": len(records),
            "local_day_counts_by_slots": dict(sorted(calendar.items())), "local_comparisons": len(comparisons),
            "days_complete_in_both_timezones": comparable_days, "series": results,
            "swissgrid_manifest": str((folder / "manifest.json").relative_to(ROOT)),
            "swissgrid_manifest_sha256": digest(folder / "manifest.json"),
            "replayed_parquet": str(replay.relative_to(ROOT)), "parquet_sha256": digest(replay)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
