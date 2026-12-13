"""Vérifie la sélection des mois complets et le sens des écarts de gaz."""
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from scripts.ingestion import build_ofen_gas_monthly as monthly


class MonthlyGasTests(unittest.TestCase):
    def test_comparison_requires_every_day_once_with_value(self):
        raw = b"Jahr,Monat,Importierte_Energie_GWh\n2024,2,30.125\n2024,3,\n"
        rows = list(monthly.read_months(raw, "test", date(2024, 2, 1), date(2024, 4, 1)))
        self.assertIsNone(rows[1]["published_net_gwh"])
        with TemporaryDirectory() as tmp, duckdb.connect() as db:
            path = Path(tmp) / "monthly.parquet"
            pq.write_table(pa.Table.from_pylist(rows, schema=monthly.SCHEMA), path)
            db.execute("""
                CREATE TABLE ofen_gas_balance_daily AS
                SELECT 'CH' AS geography, d::DATE AS observation_date, 1.0::DECIMAL(12,1) AS published_net_gwh
                FROM generate_series(DATE '2024-02-01', DATE '2024-03-31', INTERVAL '1 day') AS days(d)
            """)
            monthly.register(db, path)
            query = "SELECT days_present, difference_gwh FROM ofen_gas_monthly_comparison"
            self.assertEqual(db.execute(query).fetchall(), [(29, Decimal("1.125"))])
            for change in [
                "DELETE FROM ofen_gas_balance_daily WHERE observation_date = '2024-02-29'",
                "UPDATE ofen_gas_balance_daily SET published_net_gwh = NULL WHERE observation_date = '2024-02-01'",
                "UPDATE ofen_gas_balance_daily SET observation_date = '2024-02-28' WHERE observation_date = '2024-02-29'",
                "INSERT INTO ofen_gas_balance_daily VALUES ('CH', '2024-02-01', 1.0)",
            ]:
                with self.subTest(change=change):
                    db.begin()
                    db.execute(change)
                    self.assertEqual(db.execute(query).fetchall(), [])
                    db.rollback()

    def test_rejects_month_gap_and_unrepresentable_precision(self):
        for body, reason in [("2024,2,1.2345", "Mesure"), ("2024,3,1", "Mois inattendu")]:
            raw = ("Jahr,Monat,Importierte_Energie_GWh\n" + body).encode()
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, reason):
                list(monthly.read_months(raw, "test", date(2024, 2, 1), date(2024, 3, 1)))
