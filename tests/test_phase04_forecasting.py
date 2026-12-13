"""Contrats anti-fuite, intervalles, versions et refus de prévisions non qualifiées."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analysis.core import ZONE
from scripts.forecasting.estimators import fit_model,predict_power
from scripts.forecasting.features import feature_columns,feature_frame
from scripts.forecasting.metrics import bounds,conformal_radius,interval_metrics,point_metrics
from scripts.forecasting.monitoring import population_stability,rolling_watch
from scripts.forecasting.pipeline import calibrate,retraining_candidates,with_intervals
from scripts.forecasting.predict import forecast
from scripts.forecasting.protocol import boundaries
from scripts.ingestion.weather_storage import digest


def daily_fixture():
    index=pd.date_range("2021-01-01","2023-12-31",name="delivery_date")
    from scripts.analysis.core import civil_bounds
    hours=np.array([(civil_bounds(d.date())[1]-civil_bounds(d.date())[0]).total_seconds()/3600 for d in index])
    power=50+5*np.sin(np.arange(len(index))/20)+index.day_of_week.to_numpy()
    frame=pd.DataFrame(dict(hours=hours,ne_mwh=power*hours,ch_mwh=power*hours*100,
                            temperature_neu=10+np.cos(np.arange(len(index))/15)),index=index)
    return frame


class FeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily=daily_fixture()

    def test_latest_load_is_complete_before_issue(self):
        for horizon in (1,2,7):
            frame=feature_frame(self.daily,"ne",horizon)
            date=pd.Timestamp("2023-06-15")
            source=date-pd.Timedelta(days=horizon+1)
            row=frame.loc[date]
            self.assertAlmostEqual(row.load_last_known_mw,self.daily.loc[source,"ne_mwh"]/self.daily.loc[source,"hours"])
            self.assertEqual(row.latest_source_end,row.issue_at)
            self.assertEqual(row.latest_source_day,source)

    def test_horizon_seven_does_not_use_unfinished_last_week(self):
        frame=feature_frame(self.daily,"ne",7)
        date=pd.Timestamp("2023-06-15")
        source=date-pd.Timedelta(days=14)
        self.assertAlmostEqual(frame.loc[date,"load_week_1_mw"],self.daily.loc[source,"ne_mwh"]/self.daily.loc[source,"hours"])

    def test_future_and_target_day_mutations_do_not_change_predictors(self):
        date=pd.Timestamp("2023-06-15")
        original=feature_frame(self.daily,"ne",2)
        changed=self.daily.copy()
        changed.loc[date-pd.Timedelta(days=2):,"ne_mwh"]*=20
        changed.loc[date-pd.Timedelta(days=2):,"temperature_neu"]+=200
        result=feature_frame(changed,"ne",2)
        columns=feature_columns(original,True)
        pd.testing.assert_series_equal(original.loc[date,columns],result.loc[date,columns])

    def test_gap_is_not_replaced_by_previous_row(self):
        gap=pd.Timestamp("2023-06-10")
        frame=feature_frame(self.daily.drop(index=gap),"ne",1)
        self.assertTrue(np.isnan(frame.loc["2023-06-12","load_last_known_mw"]))
        self.assertFalse(frame.loc["2023-06-12","history_ready"])

    def test_dst_delivery_duration_and_elapsed_horizon(self):
        frame=feature_frame(self.daily,"ne",1)
        self.assertEqual(frame.loc["2023-03-26","target_hours"],23)
        self.assertEqual(frame.loc["2023-03-27","elapsed_lead_hours"],23)
        self.assertEqual(frame.loc["2023-10-29","target_hours"],25)
        self.assertEqual(frame.loc["2023-10-30","elapsed_lead_hours"],25)


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daily=daily_fixture()
        cls.frame=feature_frame(cls.daily,"ne",1)

    def test_imputation_and_coefficients_ignore_future_rows(self):
        first=fit_model("ridge_weather",self.frame,"2023-01-01","ne",1)
        changed=self.daily.copy()
        changed.loc["2023-01-01":,"temperature_neu"]+=500
        changed.loc["2023-01-01":,"ne_mwh"]*=100
        second=fit_model("ridge_weather",feature_frame(changed,"ne",1),"2023-01-01","ne",1)
        self.assertEqual(first["fill_values"],second["fill_values"])
        self.assertEqual(first["coefficients"],second["coefficients"])
        self.assertLessEqual(pd.Timestamp(first["training_latest_label_end"]),pd.Timestamp(first["fit_at"]))

    def test_serialization_roundtrip_ridge_and_lightgbm(self):
        sample=self.frame.loc["2023-02-01":"2023-02-03"]
        for recipe in ("ridge_weather","lgb_load"):
            model=fit_model(recipe,self.frame,"2023-01-01","ne",1)
            expected=predict_power(model,sample)[0]
            loaded=json.loads(json.dumps(model,allow_nan=False))
            actual=predict_power(loaded,sample)[0]
            np.testing.assert_array_equal(expected,actual)

    def test_model_after_issue_and_incomplete_history_are_refused(self):
        model=fit_model("ridge_load",self.frame,"2023-01-01","ne",1)
        with self.assertRaises(ValueError):
            predict_power(model,self.frame.loc["2022-12-01":"2022-12-02"])
        sample=self.frame.loc["2023-02-01":"2023-02-02"].copy()
        sample["history_ready"]=False
        with self.assertRaises(ValueError):
            predict_power(model,sample)

    def test_missing_weather_uses_training_fill_and_is_counted(self):
        model=fit_model("ridge_weather",self.frame,"2023-01-01","ne",1)
        changed=self.daily.copy()
        changed.loc["2023-01-30","temperature_neu"]=np.nan
        sample=feature_frame(changed,"ne",1).loc["2023-02-01":"2023-02-01"]
        self.assertTrue(sample.history_ready.all())
        point,missing,_=predict_power(model,sample)
        self.assertTrue(np.isfinite(point).all())
        self.assertGreater(missing[0],0)


class IntervalTests(unittest.TestCase):
    def test_finite_sample_rank_and_small_sample_refusal(self):
        self.assertEqual(conformal_radius(np.arange(1,10),.8),8.)
        with self.assertRaises(ValueError):conformal_radius([1,2,3],.95)
        with self.assertRaises(ValueError):conformal_radius([1,np.nan],.5)

    def test_interval_energy_respects_dst_and_nonnegative_lower(self):
        lower,upper=bounds([1.,1.],[23.,25.],2.)
        np.testing.assert_array_equal(lower,[0.,0.])
        np.testing.assert_array_equal(upper,[47.,51.])
        radii=[conformal_radius(np.arange(1,101),level) for level in (.8,.9,.95)]
        self.assertEqual(radii,sorted(radii))

    def test_selection_and_calibration_boundaries_are_purged(self):
        for horizon in (1,2,7):
            window=boundaries(horizon)
            self.assertEqual(window["selection_end"],window["calibration_start"]-pd.Timedelta(days=horizon))
            self.assertEqual(window["calibration_end"],window["test_start"]-pd.Timedelta(days=horizon))
            self.assertEqual(window["calibration_end"],window["interval_ready_at"])

    def test_interval_ready_after_issue_is_rejected(self):
        frame=pd.DataFrame(dict(predicted_mwh=[100.],target_hours=[24.],issue_at=[pd.Timestamp("2023-01-01",tz="UTC")]))
        calibration=dict(ready_at="2023-01-02T00:00:00+00:00",radii_mw={str(v):1. for v in (.8,.9,.95)},latest_label_end="2023-01-02T00:00:00+00:00")
        with self.assertRaises(ValueError):with_intervals(frame,calibration)

    def test_energy_metrics_and_interval_score(self):
        result=point_metrics([10,20],[12,16])
        self.assertEqual(result["bias_mwh"],-1.)
        self.assertEqual(result["mae_mwh"],3.)
        self.assertEqual(result["wape_pct"],20.)
        self.assertIsNone(point_metrics([0],[1])["wape_pct"])
        stats=interval_metrics([5,12],[0,0],[10,10],.8)
        self.assertEqual(stats["empirical_coverage"],.5)
        self.assertAlmostEqual(stats["mean_interval_score_mwh"],20.)


class MonitoringTests(unittest.TestCase):
    def test_psi_qualification_and_shift(self):
        values=np.linspace(0,1,100)
        self.assertEqual(population_stability(values,values),0.)
        self.assertGreater(population_stability(values,values+10),.25)
        self.assertIsNone(population_stability(values,values[:19]))
        self.assertIsNone(population_stability(np.ones(100),np.ones(40)))

    def sample(self):
        dates=pd.date_range("2026-01-01",periods=40)
        selected=pd.DataFrame(dict(delivery_date=dates,actual_mwh=100.,predicted_mwh=105.,lower_90_mwh=104.,upper_90_mwh=106.))
        reference=pd.DataFrame(dict(delivery_date=dates,predicted_mwh=101.))
        return selected,reference

    def test_rolling_watch_requires_full_calendar(self):
        selected,reference=self.sample()
        watch=rolling_watch(selected,reference)
        self.assertFalse(watch.qualified.iloc[:27].any())
        self.assertTrue(watch.error_watch.iloc[27:].all())
        self.assertTrue(watch.coverage_watch.iloc[27:].all())
        selected.loc[20,"predicted_mwh"]=np.nan
        self.assertFalse(rolling_watch(selected,reference).qualified.any())

    def test_candidate_cannot_precede_recipe_selection(self):
        daily=daily_fixture()
        frame=feature_frame(daily,"ne",1)
        choices=[dict(target="ne",horizon=1,selected_recipe="persistence",selection_locked_at="2024-06-30T00:00:00+00:00")]
        with self.assertRaises(ValueError):
            retraining_candidates(None,{("ne",1):frame},choices,start="2022-05-01",end="2022-11-01")


class InferenceTests(unittest.TestCase):
    def make_run(self,path):
        daily=daily_fixture()
        frame=feature_frame(daily,"ne",1)
        model=fit_model("persistence",frame,"2022-06-30","ne",1)
        calibration,_=calibrate(model,frame,"2022-07-01","2023-01-01")
        daily.to_parquet(path/"daily_data.parquet")
        payload=dict(model=model,calibration=calibration,availability_proven=False,promotion_allowed=False)
        (path/"model.json").write_text(json.dumps(payload))
        entry=dict(target="ne",horizon=1,family="frozen",is_selected=True,path="model.json",model_sha256="test")
        (path/"registry.json").write_text(json.dumps([entry]))
        (path/"manifest.json").write_text(json.dumps(dict(artifacts={p:digest(path/p) for p in ("daily_data.parquet","model.json","registry.json")})))

    def test_operational_refusal_and_retrospective_prediction(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            self.make_run(path)
            blocked=forecast(path,"ne",1,"2024-01-02")
            self.assertEqual(blocked["status"],"blocked_unproven_availability_or_unpromoted_model")
            self.assertNotIn("predicted_mwh",blocked)
            result=forecast(path,"ne",1,"2024-01-02",mode="retrospective")
            self.assertGreater(result["predicted_mwh"],0)
            self.assertEqual(result["target_hours"],24)

    def test_stale_history_and_future_calibration_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            self.make_run(path)
            self.assertEqual(forecast(path,"ne",1,"2024-02-01",mode="retrospective")["status"],"blocked_insufficient_recent_history")
            self.assertEqual(forecast(path,"ne",1,"2022-10-01",mode="retrospective")["status"],"blocked_model_or_calibration_after_decision")
            (path/"model.json").write_text("{}")
            with self.assertRaises(ValueError):forecast(path,"ne",1,"2024-01-02")


if __name__=="__main__":unittest.main()
