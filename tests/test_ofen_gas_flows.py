"""Vérifie les signes, les lacunes et le calcul du solde gazier."""
import unittest
from datetime import date
from decimal import Decimal

from scripts.ingestion.build_ofen_gas_flows import HEADERS, read_flows


class GasFlowTests(unittest.TestCase):
    def parse(self, body, gaps=frozenset()):
        day = date(2024, 2, 29)
        raw = (",".join(HEADERS) + "\n" + body).encode("utf-8-sig")
        return read_flows(raw, "test", day, day, gaps)

    def test_signed_import_and_published_balance(self):
        flows, (balance,) = self.parse("2024-02-29,-0.3,1,1,2,0,1,1,3,-1.2")
        self.assertEqual((flows[0]["from_country"], flows[0]["to_country"], flows[0]["flow_gwh"]),
                         ("AT", "CH", Decimal("-0.3")))
        self.assertEqual(balance["calculated_net_gwh"], Decimal("-1.3"))
        self.assertEqual(balance["difference_gwh"], Decimal("0.1"))

    def test_missing_component_propagates_only_to_dependent_totals(self):
        _, (balance,) = self.parse("2024-02-29,,1,1,2,0,0,0,0,3.8")
        self.assertIsNone(balance["imports_gwh"])
        self.assertEqual(balance["exports_gwh"], 0)
        self.assertEqual(balance["published_net_gwh"], Decimal("3.8"))
        self.assertIsNone(balance["calculated_net_gwh"])
        self.assertIsNone(balance["difference_gwh"])

    def test_gap_is_not_materialized_as_zero(self):
        self.assertEqual(self.parse("", {date(2024, 2, 29)}), ([], []))
        with self.assertRaisesRegex(ValueError, "Lacunes"):
            self.parse("")
