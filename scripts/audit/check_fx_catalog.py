"""Contrôle du catalogue de change contre les exports et preuves de phase 01."""
import json
from datetime import UTC, datetime

import duckdb

from scripts.ingestion.build_fx import ECB_AUDIT, ROOT
from scripts.audit.check_entsoe_load_catalog import query


def check():
    report = {}
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        for source in ("ecb", "snb"):
            name = f"{source}_fx"
            report[source] = query(db, f"""
                SELECT series_key, unit, count(*) AS observations, count(rate) AS numeric_values,
                       min(reference_date) AS first_date, max(reference_date) AS last_date
                FROM {name} GROUP BY series_key, unit ORDER BY series_key""")
            dup = db.execute(f"SELECT count(*) - count(DISTINCT (reference_date, series_key)) FROM {name}").fetchone()[0]
            if dup:
                raise ValueError(f"{name} : doublons")
            flags = ("OR b.obs_conf IS DISTINCT FROM a.obs_conf OR b.obs_status IS DISTINCT FROM a.obs_status"
                     if source == "ecb" else "")
            report[f"{source}_reconciliation"] = query(db, f"""
                WITH baseline AS (SELECT * FROM {name}_versions WHERE snapshot_id='phase01')
                SELECT count(*) FILTER (WHERE b.series_key IS NOT NULL AND a.series_key IS NOT NULL) AS matched,
                       count(*) FILTER (WHERE b.series_key IS NULL) AS added,
                       count(*) FILTER (WHERE a.series_key IS NULL) AS removed,
                       count(*) FILTER (WHERE a.series_key IS NOT NULL AND b.series_key IS NOT NULL
                                       AND (b.rate IS DISTINCT FROM a.rate {flags})) AS revised_value_or_flag
                FROM baseline b FULL JOIN {name} a USING(reference_date,series_key)
            """)[0]
            first = db.execute(f"SELECT min(available_at) FROM {name}_versions").fetchone()[0]
            if first is None or db.execute(f"SELECT count(*) FROM {name}_as_of(?::TIMESTAMPTZ - "
                                           "INTERVAL '1 microsecond')", [first]).fetchone()[0]:
                raise ValueError(f"{name} : disponibilité incohérente")
            report[f"{source}_first_capture"] = first
            report[f"{source}_snapshots"] = query(db, f"""
                SELECT snapshot_id, raw_path, sha256, available_at, count(*) AS rows
                FROM {name}_versions GROUP BY ALL ORDER BY available_at NULLS FIRST, raw_path
            """)

        cross = query(db, """
            SELECT count(*) AS reference_days, count(r.chf_per_usd) AS matched,
                   max(abs(r.chf_per_usd - a.usd_chf)) AS max_absolute_difference
            FROM read_csv_auto(?) a LEFT JOIN ecb_chf_per_usd r ON a.date=r.reference_date
        """, [str(ECB_AUDIT / "derived_usd_chf_daily.csv")])[0]
        pairs = query(db, """
            SELECT count(*) AS reference_pairs, count(m.snb_rate) AS matched,
                   max(abs(m.snb_rate - a.snb_rate)) AS max_snb_difference,
                   max(abs(m.ecb_rate - a.ecb_rate)) AS max_ecb_difference
            FROM read_csv_auto(?) a LEFT JOIN fx_monthly_comparison m
              ON strftime(m.month_start,'%Y-%m')=a.month
             AND m.series_key=a.snb_aggregation || '_' || a.snb_currency
        """, [str(ECB_AUDIT / "ecb_snb_monthly_comparison.csv")])[0]
        # Les éditions courantes peuvent être révisées. Consigner les différences sans modifier les bruts.
        report.update(cross_reference=cross, monthly_reference=pairs,
                      cross_days=db.execute("SELECT count(*) FROM ecb_chf_per_usd").fetchone()[0],
                      snb_dictionary=db.execute("SELECT count(*) FROM snb_fx_dictionary").fetchone()[0])
    return {"verified_at": datetime.now(UTC), **report}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
