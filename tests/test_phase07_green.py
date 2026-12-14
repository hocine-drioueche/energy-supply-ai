"""Échéances GO, refus d’entrées invalides et conservation des volumes fictifs."""
import calendar
import unittest
from datetime import date
from decimal import Decimal

from scripts.green.engine import allocate, direct_indicators, expiry_date, quantity


def lot(identifier='SIM_A', quarter=1, **changes):
    month = 3 * quarter
    result = dict(lot_id=identifier, production_start=date(2027, month-2, 1),
                  production_end=date(2027, month, calendar.monthrange(2027, month)[1]),
                  received_on=date(2027, month, calendar.monthrange(2027, month)[1]),
                  mwh='100.125', renewable=True, already_cancelled=False,
                  country='CH', is_simulated=True)
    result.update(changes)
    return result


class GreenTests(unittest.TestCase):
    def allocation(self, lots, **changes):
        params = dict(delivery_year=2027, cancellation_on=date(2028, 5, 31))
        params.update(changes)
        return allocate(lots, {1: 100, 2: 100, 3: 100, 4: 100}, **params)

    def test_monthly_exception_and_leap_february(self):
        for month in range(1, 13):
            end = date(2027, month, calendar.monthrange(2027, month)[1])
            expected = date(2028, 5, 31) if month <= 4 else date(2028, month, calendar.monthrange(2028, month)[1])
            self.assertEqual(expiry_date(date(2027, month, 1), end), expected)
        self.assertEqual(expiry_date(date(2028, 2, 1), date(2028, 2, 29)), date(2029, 5, 31))

    def test_quarter_expiry_and_inclusive_last_day(self):
        for quarter, expected in [(1, date(2028, 5, 31)), (2, date(2028, 6, 30)),
                                  (3, date(2028, 9, 30)), (4, date(2028, 12, 31))]:
            item = lot(quarter=quarter)
            self.assertEqual(expiry_date(item['production_start'], item['production_end']), expected)
            detail, _ = self.allocation([item], cancellation_on=expected)
            self.assertEqual(detail[0]['allocated_mwh'], '100')
        detail, _ = self.allocation([lot()], cancellation_on=date(2028, 6, 1))
        self.assertEqual(detail[0]['eligibility'], 'expired')

    def test_partial_or_cross_year_production_refused(self):
        for start, end in [(date(2027, 1, 2), date(2027, 3, 31)),
                           (date(2027, 1, 1), date(2027, 3, 30)),
                           (date(2027, 2, 1), date(2027, 4, 30)),
                           (date(2027, 12, 1), date(2028, 2, 29))]:
            with self.assertRaises(ValueError):
                expiry_date(start, end)

    def test_surplus_never_covers_other_quarter(self):
        detail, totals = self.allocation([lot(mwh=400)])
        self.assertEqual(Decimal(detail[0]['unused_mwh']), 300)
        self.assertEqual([Decimal(r['deficit_mwh']) for r in totals], [0, 100, 100, 100])

    def test_multiple_lots_no_reuse_and_stable_order(self):
        items = [lot('SIM_B', mwh='70.125'), lot('SIM_A', mwh='60.25')]
        detail, _ = self.allocation(items)
        self.assertEqual(detail, self.allocation(list(reversed(items)))[0])
        self.assertEqual([Decimal(r['allocated_mwh']) for r in detail], [Decimal('60.25'), Decimal('39.75')])
        for row in detail:
            self.assertEqual(Decimal(row['allocated_mwh']) + Decimal(row['unused_mwh']), Decimal(row['available_mwh']))

    def test_duplicate_lot_refused(self):
        with self.assertRaises(ValueError):
            self.allocation([lot(), lot()])

    def test_received_on_cancellation_allowed_and_later_excluded(self):
        detail, _ = self.allocation([lot(received_on=date(2028, 5, 31))])
        self.assertEqual(detail[0]['eligibility'], 'eligible')
        detail, _ = self.allocation([lot(received_on=date(2028, 6, 1))])
        self.assertEqual(detail[0]['eligibility'], 'not_received')

    def test_prior_cancellation_and_nonrenewable_excluded(self):
        for changes, reason in [(dict(already_cancelled=True), 'already_cancelled'),
                                 (dict(renewable=False), 'outside_renewable_target')]:
            detail, _ = self.allocation([lot(**changes)])
            self.assertEqual(detail[0]['eligibility'], reason)
            self.assertEqual(Decimal(detail[0]['allocated_mwh']), 0)

    def test_foreign_go_depends_on_explicit_domestic_target(self):
        item = lot(country='NO')
        self.assertEqual(self.allocation([item])[0][0]['eligibility'], 'eligible')
        self.assertEqual(self.allocation([item], domestic_only=True)[0][0]['eligibility'], 'outside_domestic_target')

    def test_wrong_year_not_reassigned(self):
        item = lot(production_start=date(2026, 1, 1), production_end=date(2026, 3, 31))
        self.assertEqual(self.allocation([item])[0][0]['eligibility'], 'wrong_production_year')

    def test_simulation_and_boolean_status_required(self):
        for changes in [dict(lot_id='REAL_A'), dict(is_simulated=False), dict(renewable='True'), dict(already_cancelled=0)]:
            with self.assertRaises(ValueError):
                self.allocation([lot(**changes)])

    def test_unmodeled_calendar_and_receipt_refused(self):
        with self.assertRaises(ValueError):
            self.allocation([lot(received_on=date(2027, 1, 1))])
        with self.assertRaises(ValueError):
            self.allocation([lot()], cancellation_on=date(2027, 12, 31))
        with self.assertRaises(ValueError):
            self.allocation([lot()], delivery_year=2026)
        with self.assertRaises(ValueError):
            allocate([], {1: 100}, delivery_year=2027, cancellation_on=date(2028, 5, 31))

    def test_invalid_volumes_and_negative_demand_refused(self):
        for value in ('NaN', 'Infinity', '-Infinity', '-0.001'):
            with self.assertRaises(ValueError):
                quantity(value)
        with self.assertRaises(ValueError):
            allocate([], {1: -1, 2: 0, 3: 0, 4: 0}, delivery_year=2027, cancellation_on=date(2028, 5, 31))

    def test_zero_demand_has_no_fabricated_coverage_percentage(self):
        _, totals = allocate([lot()], dict.fromkeys(range(1, 5), 0), delivery_year=2027,
                            cancellation_on=date(2028, 5, 31))
        self.assertTrue(all(row['coverage_pct'] is None for row in totals))
        self.assertEqual(Decimal(totals[0]['surplus_mwh']), Decimal('100.125'))

    def test_direct_factor_weighting_keeps_rounding_without_normalization(self):
        factors = {'hydro': dict(co2_g_kwh=0, waste_mg_kwh=0),
                   'gas': dict(co2_g_kwh=400, waste_mg_kwh=0)}
        self.assertEqual(direct_indicators({'hydro': '69.95', 'gas': 30}, factors)['co2_g_kwh'], 120)
        for shares in [{'hydro': 69, 'gas': 30}, {'hydro': 100}, {'hydro': 101, 'gas': -1}]:
            with self.assertRaises(ValueError):
                direct_indicators(shares, factors)


if __name__ == '__main__':
    unittest.main()
