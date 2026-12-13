"""Rapproche les cellules d'ogd107 et mesure les écarts de solde au centième de GWh."""
import csv
import io
import json
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import duckdb

from scripts.ingestion.build_ofen_electricity_flows import RAW_PATH, build
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw


def check():
    raw, checksum = read_audited_raw(RAW_PATH)
    replay = build()
    with duckdb.connect(str(ROOT / "data/processed/energy_supply.duckdb"), read_only=True) as db:
        flows = db.execute("""
            SELECT observation_date, from_country, to_country, source_column, value_raw, flow_gwh,
                   raw_path, source_row, sha256, source_id, data_type, available_at
            FROM ofen_electricity_border_flows_daily ORDER BY source_row, source_column
        """).fetchall()
        balances = db.execute("""
            SELECT observation_date, published_net_gwh, imports_gwh, exports_gwh, calculated_net_gwh,
                   difference_gwh, source_column, value_raw, geography, raw_path, source_row,
                   sha256, source_id, data_type, available_at
            FROM ofen_electricity_balance_daily ORDER BY source_row
        """).fetchall()
        for name, path in replay.items():
            mismatch = db.execute(f"""
                (SELECT * FROM {name} EXCEPT ALL SELECT * FROM read_parquet(?))
                UNION ALL
                (SELECT * FROM read_parquet(?) EXCEPT ALL SELECT * FROM {name})
            """, [str(path), str(path)]).fetchone()
            if mismatch:
                raise ValueError(f"Écart avec le rejeu hors ligne de {name}")
    differences = Counter()
    exceptions = []
    signed_zeros = 0
    days = set()
    flow_iter = iter(flows)
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    for line, (row, balance) in enumerate(zip(reader, balances, strict=True), 2):
        day = date.fromisoformat(row.pop("Date"))
        if day in days:
            raise ValueError(f"Date dupliquée dans le brut : {day}")
        days.add(day)
        net_raw = row.pop("Nettoimport")
        published = Decimal(net_raw)
        inbound = outbound = Decimal(0)
        provenance = (str(RAW_PATH), line, checksum, "SRC-06", "observation", None)
        for column, value in sorted(row.items()):
            origin, dest, unit = column.split("_")
            amount = Decimal(value)
            if unit != "GWh" or next(flow_iter, None) != (day, origin, dest, column, value, amount, *provenance):
                raise ValueError(f"Écart avec le flux publié ligne {line}, colonne {column}")
            if origin == "CH":
                outbound += amount
            else:
                inbound += amount
            if amount.is_zero() and amount.is_signed():
                signed_zeros += 1
        net = inbound - outbound
        difference = published - net
        if balance != (day, published, inbound, outbound, net, difference, "Nettoimport", net_raw, "CH", *provenance):
            raise ValueError(f"Écart avec le bilan électrique ligne {line}")
        differences[difference] += 1
        # Huit composantes et un solde arrondis au centième donnent une borne de 9 × 0,005.
        if abs(difference) > Decimal("0.045"):
            exceptions.append(dict(day=day, source_row=line, imports_gwh=inbound, exports_gwh=outbound,
                                   calculated_net_gwh=net, published_net_gwh=published, difference_gwh=difference))
    first, last = date(2017, 1, 1), date(2026, 12, 5)
    calendar = {first + timedelta(days=n) for n in range((last - first).days + 1)}
    if days != calendar or next(flow_iter, None) is not None or len(flows) != len(calendar) * 8:
        raise ValueError("Calendrier ou nombre de flux différent de l'édition auditée")
    if [(r["day"], r["difference_gwh"]) for r in exceptions] != [(last, Decimal("35.50"))]:
        raise ValueError("Écart avec l'anomalie de bilan identifiée en phase 01")
    return {"verified_at": datetime.now(UTC), "raw_path": str(RAW_PATH), "bytes": len(raw), "sha256": checksum,
            "first_day": first, "last_day": last, "missing_days": 0, "flow_cells_verified": len(flows),
            "daily_balances_verified": len(balances), "signed_zero_flow_cells": signed_zeros,
            "published_minus_calculated_gwh_counts": {str(k): v for k, v in sorted(differences.items())},
            "outside_rounding_bound": exceptions, "replayed_parquets": {
                name: {"path": str(path.relative_to(ROOT)), "sha256": digest(path)} for name, path in replay.items()}}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, default=str))
