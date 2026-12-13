"""Vérifie la précision et la provenance des énergies électriques signées."""
import unittest
from datetime import date
from decimal import Decimal

from scripts.ingestion.build_ofen_electricity_flows import PRODUCT
from scripts.ingestion.ofen_border_flows import read_flows


class ElectricityFlowTests(unittest.TestCase):
    def parse(self, body):
        header = "Date,AT_CH_GWh,DE_CH_GWh,FR_CH_GWh,IT_CH_GWh,CH_AT_GWh,CH_DE_GWh,CH_FR_GWh,CH_IT_GWh,Nettoimport"
        raw = (header + "\n2026-12-05," + body).encode("utf-8-sig")
        day = date(2026, 12, 5)
        return read_flows(PRODUCT, raw, "test", day, day, set())

    def test_rounding_and_signed_zero(self):
        flows, (balance,) = self.parse("-0.00,-0.00,38.88,73.92,45.97,47.60,0.00,0.00,54.73")
        self.assertEqual((flows[0]["value_raw"], flows[0]["flow_gwh"]), ("-0.00", Decimal(0)))
        self.assertEqual(balance["calculated_net_gwh"], Decimal("19.23"))
        self.assertEqual(balance["difference_gwh"], Decimal("35.50"))
        self.assertEqual(balance["published_net_gwh"], Decimal("54.73"))

    def test_unqualified_precision_is_refused(self):
        with self.assertRaisesRegex(ValueError, "AT_CH_GWh"):
            self.parse("0.001,0,0,0,0,0,0,0,0")
