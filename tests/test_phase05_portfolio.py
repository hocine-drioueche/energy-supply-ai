"""Vérifications financières : signes, monnaies, masse de queue, dépendance et Excel."""
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from openpyxl import load_workbook

from scripts.analysis.phase03 import Outputs
from scripts.portfolio.export import SHEETS,export_workbook
from scripts.portfolio.ledger import analytic_sensitivities,build_portfolio,settlement
from scripts.portfolio.market import normal_score_from_calibration
from scripts.portfolio.protocol import PROTOCOL
from scripts.portfolio.risk import risk_measures,shapley_cost_attribution,tail_weights
from scripts.portfolio.scenarios import generate_paths,volume_factor
from scripts.ingestion.weather_storage import digest


def schedule(quantity,eur=None,chf=None,notional=None):
    n=len(quantity)
    return pd.DataFrame(dict(fixed_mwh=quantity,fixed_eur=np.zeros(n) if eur is None else eur,
                             fixed_chf=np.zeros(n) if chf is None else chf,
                             fx_hedge_eur=np.zeros(n) if notional is None else notional,fx_lock_rate=.95))


class PortfolioTests(unittest.TestCase):
    def test_calendar_contracts_and_overcoverage_are_explicit(self):
        calendar,contracts,schedules=build_portfolio()
        self.assertEqual(len(calendar),365)
        self.assertTrue(calendar.is_simulated.all() and contracts.is_simulated.all())
        self.assertEqual(contracts.contract_id.nunique(),5)
        self.assertEqual(calendar.loc["2025-03-30","hours"],23)
        self.assertEqual(calendar.loc["2025-10-26","hours"],25)
        base=contracts.loc[contracts.contract_id.eq("SIM_EUR_BASE")].set_index("date")
        self.assertAlmostEqual(base.loc["2025-03-30","quantity_mwh"],.6*23)
        self.assertAlmostEqual(base.loc["2025-10-26","quantity_mwh"],.6*25)
        self.assertGreater(schedules["high_cover"].fixed_mwh.sum()/calendar.demand_mwh.sum(),1.)
        self.assertGreater(schedules["balanced"].long_mwh.sum(),0)
        for frame in schedules.values():
            np.testing.assert_allclose(frame.fixed_mwh+frame.short_mwh-frame.long_mwh,frame.demand_mwh)

    def test_currency_and_fx_payoff_reconcile_with_decimal(self):
        book=schedule([5.,10.],eur=[350.,800.],chf=[100.,200.],notional=[0.,400.])
        result=settlement(book,[8.,7.],[75.,100.],[.95,1.05])
        first=Decimal('100')+(Decimal('350')+Decimal('3')*Decimal('75'))*Decimal('.95')
        second=Decimal('200')+(Decimal('800')-Decimal('3')*Decimal('100'))*Decimal('1.05')-Decimal('400')*(Decimal('1.05')-Decimal('.95'))
        self.assertEqual(float(first+second),1331.25)
        self.assertAlmostEqual(result.sum(),float(first+second))

    def test_negative_prices_keep_economic_direction(self):
        self.assertEqual(settlement(schedule([10.]),[0.],[-50.],[1.])[0],500.)
        self.assertEqual(settlement(schedule([0.]),[10.],[-50.],[1.])[0],-500.)

    def test_full_fx_hedge_cancels_known_currency_obligation(self):
        book=schedule([10.],eur=[100.],notional=[100.])
        for fx in (.8,1.,1.3):
            self.assertAlmostEqual(settlement(book,[10.],[500.],[fx])[0],95.)

    def test_no_netting_between_days_before_pricing(self):
        book=schedule([0.,10.])
        self.assertEqual(sum(np.array([10.,0.])-book.fixed_mwh),0.)
        self.assertEqual(settlement(book,[10.,0.],[100.,10.],[1.,1.]).sum(),900.)

    def test_supply_failure_keeps_take_or_pay_obligation(self):
        book=schedule([10.],chf=[100.])
        self.assertEqual(settlement(book,[10.],[50.],[1.])[0],100.)
        self.assertEqual(settlement(book,[10.],[50.],[1.],delivered_fraction=.8)[0],200.)

    def test_sensitivities_and_missing_currency_refusal(self):
        book=schedule([5.],eur=[200.],chf=[100.])
        calendar=pd.DataFrame(dict(demand_mwh=[8.],budget_price_eur_mwh=[50.],budget_chf_per_eur=[1.]))
        values=analytic_sensitivities(book,calendar)
        self.assertEqual(values['parallel_price_chf_per_eur_mwh'],3.)
        self.assertEqual(values['parallel_fx_chf_per_chf_eur'],350.)
        self.assertEqual(values['volume_multiplier_chf'],400.)
        with self.assertRaises(ValueError):settlement(book,[8.],[50.],[0.])
        with self.assertRaises(ValueError):settlement(book,[-1.],[50.],[1.])


class TailRiskTests(unittest.TestCase):
    def test_fractional_tail_mass(self):
        result=risk_measures([1.,2.,3.,4.],.625)
        self.assertEqual(result['var_chf'],3.)
        self.assertAlmostEqual(result['es_chf'],11/3)
        self.assertEqual(result['tail_mass'],1.5)

    def test_tied_quantile_weight_is_shared_symmetrically(self):
        quantile,weights=tail_weights([0.,0.,10.,10.],.75)
        self.assertEqual(quantile,10.)
        np.testing.assert_array_equal(weights,[0,0,.5,.5])
        self.assertEqual(risk_measures([0.,0.,10.,10.],.75)['es_chf'],10.)

    def test_negative_losses_are_not_floored(self):
        result=risk_measures([-10.,-5.,-1.],.5)
        self.assertEqual(result['var_chf'],-5.)
        self.assertAlmostEqual(result['es_chf'],-7/3)

    def test_translation_and_positive_homogeneity(self):
        values=np.array([-5.,0.,0.,2.,8.,12.])
        base=risk_measures(values,.8)
        changed=risk_measures(values*3+100,.8)
        self.assertAlmostEqual(changed['var_chf'],base['var_chf']*3+100)
        self.assertAlmostEqual(changed['es_chf'],base['es_chf']*3+100)
        with self.assertRaises(ValueError):risk_measures([1.,np.nan],.95)
        with self.assertRaises(ValueError):risk_measures([],1.)

    def test_var_not_additive_and_es_subadditive(self):
        first=np.zeros(100);second=np.zeros(100)
        first[:3]=100;second[3:6]=100
        a,b,joint=[risk_measures(v,.95) for v in (first,second,first+second)]
        self.assertGreater(joint['var_chf'],a['var_chf']+b['var_chf'])
        self.assertLessEqual(joint['es_chf'],a['es_chf']+b['es_chf'])

    def test_shapley_allocates_interaction_and_preserves_sign(self):
        corners={mask:np.array([100.+(24. if mask==7 else 0.)]) for mask in range(8)}
        values=shapley_cost_attribution(corners)
        for value in values.values():self.assertAlmostEqual(value[0],8.)
        corners={mask:np.array([100.-50*(bool(mask&1))+100*(bool(mask&2))+10*(bool(mask&4))]) for mask in range(8)}
        values=shapley_cost_attribution(corners)
        self.assertAlmostEqual(values[0][0],-50.)
        np.testing.assert_allclose(sum(values.values()),corners[7]-corners[0])


class ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calendar,_,cls.schedules=build_portfolio()
        cls.calendar['fx_publication_day']=cls.calendar.index.day_of_week<5
        dates=pd.date_range('2017-01-01','2024-12-31')
        rng=np.random.default_rng(42)
        cls.calibration=pd.DataFrame(dict(price_residual=rng.normal(0,20,len(dates)),
                 fx_log_innovation=np.where(dates.day_of_week<5,rng.normal(0,.001,len(dates)),0),
                 price_rank_normal=rng.normal(size=len(dates))),index=dates)

    def test_seed_and_common_scenarios_are_reproducible(self):
        first=generate_paths(self.calibration,self.calendar,count=50)
        second=generate_paths(self.calibration,self.calendar,count=50)
        for key in first:np.testing.assert_array_equal(first[key],second[key])
        copy=first['price'].copy()
        for book in self.schedules.values():settlement(book,first['demand'],first['price'],first['fx'])
        np.testing.assert_array_equal(first['price'],copy)

    def test_blocks_stay_in_calibration_and_match_calendar(self):
        paths=generate_paths(self.calibration,self.calendar,count=20)
        for block,offset in enumerate(range(0,len(self.calendar),14)):
            starts=paths['draw_starts'][:,block]
            length=min(14,len(self.calendar)-offset)
            self.assertTrue((starts+length<=len(self.calibration)).all())
            source=self.calibration.index[starts]
            target=self.calendar.index[offset]
            self.assertTrue((source.month==target.month).all())
            self.assertTrue((source.day_of_week==target.day_of_week).all())

    def test_nonpublication_fx_is_held_and_paths_positive(self):
        paths=generate_paths(self.calibration,self.calendar,count=20)
        returns=np.diff(np.log(paths['fx']),axis=1)
        nonpublication=~self.calendar.fx_publication_day.to_numpy()[1:]
        np.testing.assert_array_equal(returns[:,nonpublication],np.zeros_like(returns[:,nonpublication]))
        self.assertTrue((paths['fx']>0).all() and (paths['demand']>0).all())

    def test_zero_uncertainty_produces_zero_budget_risk(self):
        data=self.calibration.copy();data['price_residual']=0.;data['fx_log_innovation']=0.
        paths=generate_paths(data,self.calendar,count=20,cv=0.)
        book=self.schedules['balanced']
        budget=settlement(book,self.calendar.demand_mwh,self.calendar.budget_price_eur_mwh,self.calendar.budget_chf_per_eur).sum()
        cost=settlement(book,paths['demand'],paths['price'],paths['fx']).sum(axis=1)
        np.testing.assert_allclose(cost,budget,rtol=0,atol=1e-8)
        self.assertAlmostEqual(risk_measures(cost-budget,.95)['es_chf'],0.,places=7)

    def test_volume_zero_and_full_latent_dependence(self):
        rng=np.random.default_rng(42)
        price=rng.normal(size=(20,30));noise=rng.normal(size=(20,30))
        np.testing.assert_array_equal(volume_factor(price,noise,cv=0,persistence=.6,dependence=.35),np.ones((20,30)))
        first=volume_factor(price,noise,cv=.1,persistence=.6,dependence=1.)
        second=volume_factor(price,noise+100,cv=.1,persistence=.6,dependence=1.)
        np.testing.assert_array_equal(first,second)
        with self.assertRaises(ValueError):volume_factor(price,noise,cv=.1,persistence=1.,dependence=0.)

    def test_reference_cdf_handles_ties_without_future_ranking(self):
        reference=np.array([1.,2.,2.,3.])
        values=normal_score_from_calibration([0.,2.,4.],reference)
        self.assertEqual(values[1],0.)
        self.assertTrue(values[0]<0 and values[2]>0 and np.isfinite(values).all())


class ExcelTests(unittest.TestCase):
    def test_reproducible_workbook_keeps_signs_and_overcoverage(self):
        with tempfile.TemporaryDirectory() as temp:
            paths=[]
            for name in ('first','second'):
                path=Path(temp)/name;path.mkdir()
                out=Outputs(path)
                frame=pd.DataFrame(dict(coverage_ratio=[1.2],cost_chf=[-12.345],is_simulated=[True]))
                for table in SHEETS:out.table(table,frame)
                paths.append(export_workbook(out,PROTOCOL))
            self.assertEqual(digest(paths[0]),digest(paths[1]))
            with ZipFile(paths[0]) as archive:
                self.assertTrue(all(info.date_time==(2000,1,1,0,0,0) for info in archive.infolist()))
            book=load_workbook(paths[0],read_only=False,data_only=True)
            self.assertEqual(book['Budgets']['A2'].value,1.2)
            self.assertEqual(book['Budgets']['B2'].value,-12.345)
            self.assertEqual(book['Budgets']['A2'].number_format,'0.0%')
            self.assertEqual(book['Budgets'].freeze_panes,'A2')
            book.close()


if __name__=='__main__':unittest.main()
