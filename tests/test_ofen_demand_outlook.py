"""Empêche l'admission de dates ambiguës, lacunes et bornes inversées."""
import unittest

from scripts.ingestion.build_ofen_demand_outlook import transform


class OutlookTests(unittest.TestCase):
    def parse(self, body):
        return transform(body.encode(), "hash", "local.csv", ["min", "middle", "max"], "forecast", "final")

    def test_traceability_and_unknown_availability(self):
        rows = self.parse("Datum,min,middle,max\n2026-12-01,01,2,3\n").to_pylist()
        self.assertEqual(rows[0]["value_raw"], "01")
        self.assertEqual(rows[0]["consumption_gwh"], 1)
        self.assertEqual(rows[0]["source_row"], 2)
        self.assertTrue(all(r["available_at"] is None and r["issued_at"] is None for r in rows))

    def test_invalid_calendar_and_values(self):
        for body in (
            "2026-12-01,1,2,3\n2026-12-03,1,2,3\n",
            "2026-12-01,1,2,3\n2026-12-01,1,2,3\n",
            "2026-12-1,1,2,3\n", "2026-12-01,3,2,4\n",
            "2026-12-01,1,,3\n", "2026-12-01,1,2,2147483648\n",
        ):
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.parse("Datum,min,middle,max\n" + body)
