"""Contrôle les deux vues mensuelles contre les deux CSV sources de l'OFEN."""
import calendar
import csv
import io
import json
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import duckdb

from scripts.ingestion import build_ofen_gas_flows as daily
from scripts.ingestion import build_ofen_gas_monthly as monthly
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw


def check():
    monthly_raw, monthly_hash = read_audited_raw(monthly.RAW_PATH)
    daily_raw, daily_hash = read_audited_raw(daily.RAW_PATH)
    daily_values = defaultdict(dict)
    for row in csv.DictReader(io.StringIO(daily_raw.decode("utf-8-sig"))):
        day = date.fromisoformat(row["Datum"])
        days = daily_values[day.replace(day=1)]
        if day in days:
            raise ValueError(f"Solde quotidien dupliqué le {day}")
        value = row["Nettoimport_CH_GWh"]
        days[day] = Decimal(value) if value else None

    expected_months, expected_comparisons = [], []
    for line, row in enumerate(csv.DictReader(io.StringIO(monthly_raw.decode("utf-8-sig"))), 2):
        start = date(int(row["Jahr"]), int(row["Monat"]), 1)
        n_days = calendar.monthrange(start.year, start.month)[1]
        end = start + timedelta(days=n_days)
        raw_value = row["Importierte_Energie_GWh"]
        monthly_net = Decimal(raw_value) if raw_value else None
        expected_months.append((start, end, monthly_net, raw_value, line, str(monthly.RAW_PATH), monthly_hash,
                                "Importierte_Energie_GWh", "SRC-06", "observation", "CH", None))
        days = daily_values.get(start, {})
        if monthly_net is not None and len(days) == n_days and None not in days.values():
            total = sum(days.values())
            expected_comparisons.append((start, end, "CH", n_days, monthly_net, total, monthly_net - total))

    replay = monthly.build()
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        records = db.execute("""
            SELECT period_start, period_end, published_net_gwh, value_raw, source_row, raw_path, sha256,
                   source_column, source_id, data_type, geography, available_at
            FROM ofen_gas_net_import_monthly ORDER BY source_row
        """).fetchall()
        comparisons = db.execute("""
            SELECT period_start, period_end, geography, days_present, monthly_net_gwh, daily_sum_gwh, difference_gwh
            FROM ofen_gas_monthly_comparison ORDER BY period_start
        """).fetchall()
        differences = db.execute("""
            (SELECT * FROM ofen_gas_net_import_monthly EXCEPT ALL SELECT * FROM read_parquet(?))
            UNION ALL
            (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM ofen_gas_net_import_monthly)
        """, [str(replay), str(replay)]).fetchone()
    if differences or records != expected_months or len(records) != 322:
        raise ValueError("Écart avec les 322 observations mensuelles du brut ou avec le rejeu")
    if comparisons != expected_comparisons or len(comparisons) != 47:
        raise ValueError("Écart avec la comparaison indépendante sur les mois communs complets")

    labels = ("period_start", "period_end", "geography", "days", "monthly_net_gwh", "daily_sum_gwh", "difference_gwh")
    return {"verified_at": datetime.now(UTC), "inputs": {
                str(monthly.RAW_PATH): {"sha256": monthly_hash, "bytes": len(monthly_raw)},
                str(daily.RAW_PATH): {"sha256": daily_hash, "bytes": len(daily_raw)}},
            "monthly_rows_verified": len(records), "first_month": records[0][0], "last_month": records[-1][0],
            "missing_monthly_values": sum(row[2] is None for row in records),
            "complete_common_months": len(comparisons),
            "comparisons": [dict(zip(labels, row, strict=True)) for row in comparisons],
            "replayed_parquet": str(replay.relative_to(ROOT)), "parquet_sha256": digest(replay)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
