"""Contrôle les huit flux, les soldes et les lacunes par rapport au CSV ogd101."""
import csv
import json
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import duckdb

from scripts.ingestion.build_ofen_gas_flows import RAW_PATH, build
from scripts.ingestion.weather_storage import ROOT, digest


def check():
    source = ROOT / RAW_PATH
    checksum = digest(source)
    replay = build()
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        flows = db.execute("""
            SELECT observation_date, from_country, to_country, source_column, value_raw, flow_gwh,
                   raw_path, source_row, sha256, source_id, data_type, available_at
            FROM ofen_gas_border_flows_daily
        """).fetchall()
        balances = db.execute("""
            SELECT observation_date, geography, source_column, value_raw, published_net_gwh,
                   imports_gwh, exports_gwh, calculated_net_gwh, difference_gwh,
                   raw_path, source_row, sha256, source_id, data_type, available_at
            FROM ofen_gas_balance_daily
        """).fetchall()
        for name, path in replay.items():
            difference = db.execute(f"""
                (SELECT * FROM {name} EXCEPT ALL SELECT * FROM read_parquet(?))
                UNION ALL
                (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM {name})
            """, [str(path), str(path)]).fetchone()
            if difference:
                raise ValueError(f"Le rejeu diffère de la vue {name}")
    actual_flows = set(flows)
    actual_balances = set(balances)
    if len(actual_flows) != len(flows) or len(actual_balances) != len(balances):
        raise ValueError("Doublon physique dans le catalogue")
    dates, negative_flows, negative_balances = set(), [], []
    differences = Counter()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            day = date.fromisoformat(row.pop("Datum"))
            if day in dates:
                raise ValueError(f"Date dupliquée dans le brut : {day}")
            dates.add(day)
            provenance = (str(RAW_PATH), line, checksum, "SRC-06", "observation", None)
            published_raw = row.pop("Nettoimport_CH_GWh")
            published = Decimal(published_raw)
            inbound = outbound = Decimal(0)
            for column, raw in row.items():
                origin, dest, unit = column.split("_")
                amount = Decimal(raw)
                expected = (day, origin, dest, column, raw, amount, *provenance)
                if unit != "GWh" or expected not in actual_flows:
                    raise ValueError(f"Écart avec le flux source à la ligne {line}, colonne {column}")
                actual_flows.remove(expected)
                if origin == "CH":
                    outbound += amount
                else:
                    inbound += amount
                if amount < 0:
                    negative_flows.append(dict(day=day, column=column, gwh=amount))
            net = inbound - outbound
            delta = published - net
            expected = (day, "CH", "Nettoimport_CH_GWh", published_raw, published,
                        inbound, outbound, net, delta, *provenance)
            if expected not in actual_balances:
                raise ValueError(f"Écart avec le bilan journalier à la ligne {line}")
            actual_balances.remove(expected)
            differences[delta] += 1
            if published < 0:
                negative_balances.append(dict(day=day, gwh=published))
    if actual_flows or actual_balances:
        raise ValueError("Observations excédentaires dans le catalogue")
    first, last = date(2022, 12, 1), date(2026, 12, 4)
    gaps = {first + timedelta(days=i) for i in range((last - first).days + 1)} - dates
    if gaps != {date(2026, 11, 22)} or len(flows) != 11712 or len(balances) != 1464:
        raise ValueError("Couverture différente de l’édition qualifiée")
    return {"verified_at": datetime.now(UTC), "raw_path": str(RAW_PATH), "bytes": source.stat().st_size,
            "sha256": checksum, "first_day": min(dates), "last_day": max(dates), "missing_days": sorted(gaps),
            "flow_cells_verified": len(flows), "daily_balances_verified": len(balances),
            "negative_directional_flows": negative_flows, "negative_published_balances": negative_balances,
            "published_minus_calculated_gwh_counts": {str(k): v for k, v in sorted(differences.items())},
            "replayed_parquets": {k: {"path": str(p.relative_to(ROOT)), "sha256": digest(p)} for k, p in replay.items()}}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
