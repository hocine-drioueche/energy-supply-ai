"""Contrôles des clés régionales et des taux publiés pour le stockage gazier."""
import unittest
from datetime import date
from decimal import Decimal

from scripts.ingestion.build_ofen_gas_storage import read_storage

SAMPLE = """Datum,Speicherregion,Speicherstand_TWh,Lagerkapazitaet_prozent
2024-02-29,Italy,92.0,100.8
2024-02-29,Austria,0,0
2024-02-29,EU,100.0,60.0
2024-02-29,Germany,2.4,
2024-02-29,France,,90.0
"""


class GasStorageTests(unittest.TestCase):
    def parse(self, sample):
        day = date(2024, 2, 29)
        return list(read_storage(sample.encode("utf-8-sig"), "test", day, day))

    def test_fill_rates_scopes_and_missing_cells(self):
        rows = {r["geography"]: r for r in self.parse(SAMPLE)}
        self.assertEqual(rows["IT"]["fill_percent"], Decimal("100.8"))
        self.assertTrue(rows["IT"]["above_100_percent"])
        self.assertEqual(rows["AT"]["storage_twh"], 0)
        self.assertIsNone(rows["DE"]["above_100_percent"])
        self.assertIsNone(rows["FR"]["storage_twh"])
        self.assertEqual(rows["EU"]["geography_level"], "aggregate")
        self.assertEqual(rows["IT"]["geography_level"], "country")

    def test_rejects_missing_region_duplicate_and_invalid_measure(self):
        for sample, reason in [
            (SAMPLE.rsplit("2024-02-29,France", 1)[0], "France.*absents"),
            (SAMPLE.replace("France", "Italy"), "dupliquée"),
            (SAMPLE.replace("100.8", "NaN"), "Mesure"),
            (SAMPLE.replace("Germany", "Switzerland"), "Région inconnue"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                self.parse(sample)
