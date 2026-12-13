"""Contrôles des dates ISO, des absences et des prix signés du Baseload OFEN."""
import unittest
from datetime import date

from scripts.ingestion.build_ofen_baseload import read_prices


class BaseloadTests(unittest.TestCase):
    def parse(self, body):
        raw = ("Datum,Baseload_EUR_MWh\n" + body).encode("utf-8-sig")
        return list(read_prices(raw, "example", date(2024, 3, 4), date(2024, 3, 6)))

    def test_calendar_and_source_values(self):
        rows = self.parse("2024-03-04,-7\n2024-03-05,\n2024-03-06,0\n")
        self.assertEqual([row["price_eur_mwh"] for row in rows], [-7, None, 0])
        self.assertEqual([row["value_raw"] for row in rows], ["-7", "", "0"])
        self.assertEqual(rows[0]["period_start"], date(2024, 3, 4))
        self.assertEqual(rows[-1]["source_row"], 4)

    def test_refuses_missing_day_duplicate_and_invalid_values(self):
        for body, reason in [
            ("2024-03-04,1\n2024-03-06,2", "Date ou structure"),
            ("2024-03-04,1\n2024-03-04,2", "Date ou structure"),
            ("2024-03-04,1", "Couverture incomplète"),
            ("2024-03-04,NaN", "Prix OFEN invalide"),
            ("2024-03-04,1,2", "Date ou structure"),
            ("2024-04-03,1", "Date ou structure"),
        ]:
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, reason):
                self.parse(body)
