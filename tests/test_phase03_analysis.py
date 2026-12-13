"""Tests métier des calculs EDA : durée, absences, fuite temporelle et métriques."""
import unittest

import numpy as np
import pandas as pd

from scripts.analysis.core import (
    aggregate_daily, calendar_change, civil_bounds, forecast_metrics,
    lag_correlations, pair_correlations, seasonal_flags, weather_association,
)
from scripts.analysis.phase03 import complete_monthly_mean, monthly_power


class CivilEnergyTests(unittest.TestCase):
    def frame(self, day):
        start, end = civil_bounds(pd.Timestamp(day).date())
        stamps = pd.date_range(start, end, freq="15min", inclusive="left")
        return pd.DataFrame(dict(period_start=stamps, period_end=stamps + pd.Timedelta(minutes=15),
                                 energy=np.full(len(stamps), 1000.)))

    def test_spring_and_autumn_keep_real_energy(self):
        for day, slots, hours in [("2024-03-31", 92, 23), ("2024-10-27", 100, 25)]:
            data = self.frame(day)
            row = aggregate_daily(data, ["energy"], step_minutes=15, energy_kwh=True).iloc[0]
            self.assertEqual(row.expected_samples, slots)
            self.assertEqual(row.hours, hours)
            self.assertEqual(row.energy, slots)
            self.assertEqual(row.energy / row.hours, 4.)
            self.assertTrue(row.calendar_complete)

    def test_missing_interval_or_cell_does_not_become_zero(self):
        data = self.frame("2024-01-01")
        missing_slot = aggregate_daily(data.drop(index=1), ["energy"], step_minutes=15, energy_kwh=True).iloc[0]
        self.assertFalse(missing_slot.calendar_complete)
        self.assertTrue(np.isnan(missing_slot.energy))
        data.loc[1, "energy"] = np.nan
        missing_cell = aggregate_daily(data, ["energy"], step_minutes=15, energy_kwh=True).iloc[0]
        self.assertTrue(missing_cell.calendar_complete)
        self.assertTrue(np.isnan(missing_cell.energy))

    def test_duplicate_wrong_duration_and_infinity_refused(self):
        data = self.frame("2024-01-01")
        with self.assertRaises(ValueError):
            aggregate_daily(pd.concat([data, data.iloc[:1]]), ["energy"], step_minutes=15)
        data.loc[1, "period_end"] += pd.Timedelta(minutes=15)
        with self.assertRaises(ValueError):
            aggregate_daily(data, ["energy"], step_minutes=15)
        data = self.frame("2024-01-01")
        data.loc[1, "energy"] = np.inf
        with self.assertRaises(ValueError):
            aggregate_daily(data, ["energy"], step_minutes=15)

    def test_entire_missing_day_is_retained(self):
        data = pd.concat([self.frame("2024-01-01"), self.frame("2024-01-03")], ignore_index=True)
        result = aggregate_daily(data, ["energy"], step_minutes=15, energy_kwh=True)
        self.assertEqual(len(result), 3)
        self.assertEqual(result.loc["2024-01-02", "samples"], 0)
        self.assertTrue(np.isnan(result.loc["2024-01-02", "energy"]))

    def test_monthly_energy_divided_by_actual_duration(self):
        dates = pd.date_range("2024-03-01", "2024-03-31", freq="D")
        data = pd.DataFrame(dict(hours=24., energy=96.), index=dates)
        data.loc["2024-03-31"] = [23, 92]
        result = monthly_power(data, "energy").iloc[0]
        self.assertTrue(result.complete)
        self.assertEqual(result.mean_mw, 4.)
        data.loc["2024-03-05", "energy"] = np.nan
        self.assertTrue(np.isnan(monthly_power(data, "energy").iloc[0].mean_mw))


class TemporalStatisticsTests(unittest.TestCase):
    def test_returns_never_bridge_gaps_and_nonpositive_prices(self):
        series = pd.Series([10., 0., -5., 20., 30.],
                           index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-05", "2024-01-06"]))
        result = calendar_change(series, "D")
        self.assertTrue(result.loc[:"2024-01-05", "log_change"].isna().all())
        self.assertTrue(np.isnan(result.loc["2024-01-05", "delta"]))
        self.assertAlmostEqual(result.loc["2024-01-06", "log_change"], np.log(1.5))
        self.assertEqual(result.loc["2024-01-02", "delta"], -10.)

    def test_correlations_report_pairwise_counts(self):
        frame = pd.DataFrame(dict(a=[1., 2., np.nan, 4.], b=[2., 4., 6., 8.], c=[1., 1., 1., 1.]),
                             index=pd.date_range("2024-01-01", periods=4))
        result = pair_correlations(frame)
        ab = result.loc[result.left.eq("a") & result.right.eq("b")].iloc[0]
        self.assertEqual(ab.pairs, 3)
        self.assertAlmostEqual(ab.pearson, 1.)
        self.assertTrue(result.loc[result.right.eq("c"), "pearson"].isna().all())

    def test_lag_uses_calendar_not_previous_observed_row(self):
        series = pd.Series([1., 2., 4., 5.], index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-04", "2024-01-05"]))
        result = lag_correlations(series, [1])
        self.assertEqual(result.iloc[0].pairs, 2)

    def test_seasonal_reference_ignores_future_values(self):
        index = pd.date_range("2015-01-01", "2024-12-31")
        series = pd.Series(100. + np.sin(np.arange(len(index)) / 5.), index=index)
        original = seasonal_flags(series)
        changed = series.copy()
        changed.loc["2023-01-01":] += 500
        new = seasonal_flags(changed)
        pd.testing.assert_series_equal(original["median"], new["median"])
        pd.testing.assert_series_equal(original["mad"], new["mad"])
        self.assertGreater(new.loc["2023-01-01":, "flag"].sum(), 0)

    def test_weather_changes_cannot_jump_missing_day(self):
        index = pd.date_range("2024-01-01", periods=10)
        target = pd.Series(np.arange(10.) ** 2, index=index)
        weather = pd.Series(np.arange(10.) ** 3, index=index)
        weather.iloc[5] = np.nan
        result = weather_association(target, weather)
        self.assertEqual(result.loc[result.method.eq("levels"), "pairs"].iloc[0], 9)
        self.assertEqual(result.loc[result.method.eq("daily_changes"), "pairs"].iloc[0], 7)

    def test_month_requires_full_daily_calendar(self):
        frame = pd.DataFrame(dict(day=pd.date_range("2024-02-01", "2024-02-29"), value=1.))
        self.assertEqual(complete_monthly_mean(frame, "day", "value").iloc[0]["last"], 1.)
        self.assertTrue(np.isnan(complete_monthly_mean(frame.iloc[:-1], "day", "value").iloc[0]["mean"]))


class ForecastMetricTests(unittest.TestCase):
    def test_signed_bias_duration_weighting_and_energy_wape(self):
        result = forecast_metrics([10, 20], [12, 16], [1, .5])
        self.assertAlmostEqual(result["bias_mw"], 0.)
        self.assertAlmostEqual(result["mae_mw"], 4 / 1.5)
        self.assertAlmostEqual(result["signed_energy_error_mwh"], 0.)
        self.assertAlmostEqual(result["wape_pct"], 20.)

    def test_zero_denominator_is_undefined(self):
        result = forecast_metrics([0, 0], [1, 2], [1, 1])
        self.assertIsNone(result["wape_pct"])
        with self.assertRaises(ValueError):
            forecast_metrics([1], [1], [0])


if __name__ == "__main__":
    unittest.main()
