"""Contrôles des bornes calendaires et de la pondération des prix OFEN."""
import unittest
from datetime import date
from decimal import Decimal
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.ingestion import build_ofen_reference as ofen


class ReferencePriceTests(unittest.TestCase):
    def test_leap_month_keeps_negative_price(self):
        headers = ["Year", "Month", "Days"]
        for tech in ofen.TECHNOLOGIES:
            headers.extend([f"Volume_{tech}_MWh", f"Price_{tech}_CHF_MWh"])
        data = (",".join(headers) + "\n2024,2,29" + ",0,-1.23" * 4).encode()
        with patch.object(ofen, "FIRST", date(2024, 2, 1)), patch.object(ofen, "END", date(2024, 3, 1)):
            rows = list(ofen.read_periods(data, "monthly", "example"))
            self.assertEqual(len(rows), 4)
            self.assertEqual(rows[0]["price_chf_mwh"], Decimal("-1.23"))
            with self.assertRaisesRegex(ValueError, "durée"):
                list(ofen.read_periods(data.replace(b",29,", b",28,"), "monthly", "example"))

    def test_quarterly_price_uses_volume_and_handles_zero_denominator(self):
        rows = []
        for tech, volumes in [("pv", (1, 0, 3)), ("biomasse", (0, 0, 0))]:
            for month, (volume, price) in enumerate(zip(volumes, (10, 90, 30), strict=True), 1):
                rows.append(dict(technology=tech, period_start=date(2026, month, 1), frequency="monthly",
                                 volume_mwh=volume, price_chf_mwh=Decimal(price)))
            rows.append(dict(technology=tech, period_start=date(2026, 1, 1), frequency="quarterly",
                             volume_mwh=sum(volumes), price_chf_mwh=Decimal(25)))
        with TemporaryDirectory() as folder, duckdb.connect() as db:
            path = Path(folder) / "prices.parquet"
            pq.write_table(pa.Table.from_pylist(rows, schema=ofen.SCHEMA), path)
            ofen.register(db, path)
            result = db.execute("SELECT technology, price_difference_chf_mwh "
                                "FROM ofen_reference_quarterly_check ORDER BY technology").fetchall()
        self.assertEqual(result, [("biomasse", None), ("pv", 0)])
