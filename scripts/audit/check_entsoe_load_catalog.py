"""Contrôle hors ligne des vues de charge et des fenêtres disponibles."""
import json
from datetime import UTC, datetime, timedelta

import duckdb

from scripts.ingestion.capture_entsoe_load import PRODUCTS, ROOT


def query(connection, sql, args=()):
    cursor = connection.execute(sql, args)
    names = [entry[0] for entry in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def check():
    result = {}
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        for product in PRODUCTS:
            view = f"entsoe_{product}_load"
            intervals = db.execute(f"SELECT period_start,period_end FROM {view} ORDER BY period_start").fetchall()
            first, last = db.execute("SELECT min(window_start), max(window_end) FROM entsoe_load_versions "
                                     "WHERE product=?", [product]).fetchone()
            cursor, covered = first, timedelta()
            gaps = []
            for start, end in intervals:
                if not cursor <= start < end <= last:
                    raise ValueError(f"{product} : chevauchement ou bornes invalides")
                if cursor < start:
                    gaps.append([cursor, start])
                cursor = end
                covered += end - start
            if cursor < last:
                gaps.append([cursor, last])
            stats = query(db, f"""
                SELECT count(*) AS rows, count(DISTINCT period_start) AS distinct_starts,
                       count(*) FILTER (WHERE load_mw < 0) AS negative_values,
                       count(*) FILTER (WHERE load_mw IS NULL OR NOT isfinite(load_mw)) AS invalid_values,
                       count(*) FILTER (WHERE xml_position <> slot_position) AS repeated_a03_slots,
                       list(DISTINCT resolution ORDER BY resolution) AS resolutions FROM {view}
            """)[0]
            if stats["invalid_values"] or stats["rows"] != stats["distinct_starts"]:
                raise ValueError(f"{product} : valeurs ou clés invalides")
            result[product] = {**stats, "window_start": first, "window_end_exclusive": last,
                               "covered_hours": covered.total_seconds() / 3600,
                               "missing_hours": (last - first - covered).total_seconds() / 3600,
                               "gaps_utc": gaps}
        result["captures"] = query(db, """
            SELECT product, count(DISTINCT capture_id) AS versions, count(*) AS versioned_rows,
                   min(available_at) AS first_receipt, max(available_at) AS last_receipt
            FROM entsoe_load_versions GROUP BY product ORDER BY product
        """)
        before, = db.execute("SELECT min(available_at) - INTERVAL '1 microsecond' FROM entsoe_load_versions").fetchone()
        if db.execute("SELECT count(*) FROM entsoe_day_ahead_as_of(?)", [before]).fetchone()[0]:
            raise ValueError("Prévision disponible avant la première réception")
        result["forecast_checks"] = query(db, """
            WITH first_future AS (
                SELECT min(available_at) AS decision FROM entsoe_load_versions
                WHERE product='day_ahead' AND available_at < period_start
            )
            SELECT decision, (SELECT count(*) FROM entsoe_day_ahead_as_of(decision)) AS eligible
            FROM first_future
        """)
        result["october_dst"] = query(db, """
            SELECT count(*) AS matched_intervals FROM entsoe_actual_load a
            JOIN entsoe_day_ahead_load f USING (period_start, period_end)
            WHERE timezone('Europe/Zurich', a.period_start)::DATE = DATE '2026-10-25'
        """)[0]
    return {"verified_at": datetime.now(UTC), **result}


if __name__ == "__main__":
    print(json.dumps(check(), default=str, indent=2))
