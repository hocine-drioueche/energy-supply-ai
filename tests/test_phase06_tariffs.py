"""Frontières de facturation, calendrier, TVA, versions et fidélité des sources."""
import unittest
from decimal import Decimal

import numpy as np
import pandas as pd

from scripts.tariffs.analysis import high_period, synthetic_load
from scripts.tariffs.engine import (ALLOWED_LOCATION, decimal, electric_bill, feed_in_credit,
                                    gas_bill, gas_documents, money, reconcile_unit_totals, summarize)
from scripts.tariffs.sources import Sources


class TariffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=Sources();cls.components=cls.sources.extract()

    def electric(self,year=2026,mode="simple",quantity=None,**kwargs):
        inputs=dict(fuse_a=35,location=ALLOWED_LOCATION,invoice_id="TEST",double_meter_ready=True)
        inputs.update(kwargs)
        return electric_bill(self.components,year,mode,{"ALL":4500} if quantity is None else quantity,**inputs)

    def feed(self,year=2027,**kwargs):
        inputs=dict(technology="solar",capacity_kva=10,injection_kwh=5000,go_delivered=True,
                    vat_registered=False,in_service_area=True,load_curve_meter=True,invoice_id="TEST")
        inputs.update(kwargs)
        return feed_in_credit(self.components,year,**inputs)

    def gas(self,year=2026,**kwargs):
        inputs=dict(reference_kwh=25000,reference_basis="explicit_simulated_annual_reference",bio10=False,invoice_id="TEST")
        inputs.update(kwargs)
        return gas_bill(self.components,year,"TGN1",{m:1000 for m in range(1,13)},**inputs)

    def test_inventory_all_documents_pages_and_scoped_dates(self):
        registry=self.sources.registry
        self.assertEqual(len(registry),29);self.assertEqual(registry.pages.sum(),110)
        self.assertEqual(registry.date_status.value_counts().to_dict(),{"source_explicit":26,"annual_cover_calendar_convention":2,"not_qualified":1})
        self.assertEqual(len(self.components),402)
        self.assertFalse(registry.historical_availability_proven.any())
        self.assertEqual(self.sources.registry.loc[self.sources.registry.document_id.eq("Tarifs-gaz_2026_vNovembre"),"effective_from"].iloc[0],"2026-01-01")
        self.assertEqual(registry.loc[registry.document_id.eq("Fiche-tarifaire-GAZ-2023"),"effective_to"].iloc[0],"2023-09-30")

    def test_manual_pdf_cells_preserve_units_and_price_structure(self):
        records=self.components.set_index(["document_id","profile","component","period"])
        fixtures=[("Tarifs-electriques-2023","B1_simple","energy","ALL","18.01"),
            ("Tarifs-electricite-2024","B1_double","energy","HC","12.89"),
            ("Tarifs-electriques_2025","PC_double","fixed_network","ALL","10.00"),
            ("Tarifs-electriques_2026","PCS","metering","ALL","5.80"),
            ("Tarfis-electriques-2027","PCS","metering","ALL","6.20"),
            ("Tarfis-electriques-2027","GC-BT","power","ALL","15.92"),
            ("Tarifs-gaz_2027","TGN1","co2_tax","ALL","2.160")]
        for document,profile,component,period,rate in fixtures:
            self.assertEqual(records.loc[(document,profile,component,period),"rate_ht"],rate)
        energy=self.components.loc[self.components.document_id.eq("Tarifs-de-reprise-renouvelable-2022")&self.components.component.eq("energy_export")].iloc[0]
        self.assertEqual(energy.rate_ht,"0.04919");self.assertEqual(energy.unit,"CHF/kWh")

    def test_saturday_half_hour_and_weekday_boundaries(self):
        dates=["2026-01-02 06:45","2026-01-02 07:00","2026-01-02 22:45","2026-01-02 23:00",
               "2026-01-03 06:45","2026-01-03 07:00","2026-01-03 13:15","2026-01-03 13:30","2026-01-04 12:00"]
        index=pd.DatetimeIndex(dates,tz="Europe/Zurich")
        np.testing.assert_array_equal(high_period(index),[False,True,True,False,False,True,True,False,False])
        np.testing.assert_array_equal(high_period(index),high_period(index.tz_convert("UTC")))
        with self.assertRaises(ValueError):high_period(index.tz_localize(None))

    def test_dst_leap_year_and_energy_conservation(self):
        load=synthetic_load(2024,"household")
        self.assertEqual(len(load),366*96)
        self.assertEqual(load.timestamp_utc.nunique(),len(load))
        daily=load.groupby("local_day").size()
        self.assertEqual(daily.loc["2024-03-31"],92)
        self.assertEqual(daily.loc["2024-10-27"],100)
        self.assertAlmostEqual(load.kwh.sum(),4500,places=9)
        self.assertTrue(load.is_simulated.all())

    def test_nonfinite_and_negative_inputs_refused(self):
        for value in ("NaN","Infinity","-Infinity",-1):
            with self.assertRaises(ValueError):decimal(value)
        with self.assertRaises(ValueError):self.electric(quantity={"ALL":-1})

    def test_centime_rounding_is_half_up(self):
        self.assertEqual(money("1.005"),Decimal("1.01"))
        self.assertEqual(money("1.004999"),Decimal("1.00"))

    def test_vat_exempt_levies_and_manual_2026_household_total(self):
        lines=self.electric()
        self.assertEqual(summarize(lines)["ttc_chf"],"1544.80")
        exempt=[r for r in lines if r["component"] in ("cantonal_energy","communal_energy")]
        self.assertEqual(sum(Decimal(r["ht_chf"]) for r in exempt),Decimal("36.00"))
        self.assertTrue(all(r["vat_chf"]=="0.00" for r in exempt))
        self.assertEqual([r["quantity"] for r in lines if r["component"]=="metering"],["12"])

    def test_zero_consumption_keeps_fixed_costs(self):
        total=summarize(self.electric(quantity={"ALL":0}))
        self.assertEqual(total["ttc_chf"],"172.53")

    def test_electric_eligibility_and_no_automatic_product_or_location(self):
        with self.assertRaises(ValueError):self.electric(2023,fuse_a=40)
        self.assertTrue(self.electric(2023,fuse_a=39))
        with self.assertRaises(ValueError):self.electric(quantity={"ALL":50000})
        with self.assertRaises(ValueError):self.electric(location="Valangin")
        with self.assertRaises(ValueError):self.electric(product="Neuchatelois")
        with self.assertRaises(ValueError):self.electric(mode="double",quantity={"HP":1000,"HC":3500},double_meter_ready=False)
        with self.assertRaises(ValueError):self.electric(mode="double",quantity={"HP":4500})

    def test_printed_source_anomaly_remains_unmodified(self):
        result=reconcile_unit_totals(self.components)
        anomalies=result.loc[result.status.eq("unreconciled_source_total")]
        self.assertEqual(len(anomalies),2)
        self.assertEqual(set(anomalies.profile),{"GC-MT"})
        self.assertEqual(set(anomalies.document_id),{"Tarifs-electriques_2026"})
        self.assertFalse(anomalies.is_source_correction.any())
        self.assertEqual(anomalies.loc[anomalies.period.eq("HP"),"gap_ttc"].iloc[0],"-0.40137")

    def test_gas_2026_duplicate_date_is_not_november_price_break(self):
        self.assertEqual(gas_documents(self.components,2026),["Tarifs-gaz_2026"])
        changed=self.components.copy()
        mask=changed.document_id.eq("Tarifs-gaz_2026_vNovembre")&changed.component.eq("co2_tax")
        changed.loc[mask,"rate_ht"]="9.99"
        with self.assertRaises(ValueError):gas_documents(changed,2026)

    def test_gas_2023_periods_and_fees_not_doubled(self):
        lines=self.gas(2023)
        self.assertEqual({r["months"] for r in lines},{"1,2,3,4,5,6,7,8,9","10,11,12"})
        self.assertEqual(sum(Decimal(r["quantity"]) for r in lines if r["component"]=="fixed_energy"),12)
        energy=[r for r in lines if r["component"]=="energy_network_power"]
        self.assertEqual(sorted(Decimal(r["unit_price_chf"]) for r in energy),[Decimal("0.1487"),Decimal("0.1679")])
        self.assertEqual(sum(Decimal(r["quantity"]) for r in energy),12000)

    def test_biogas_surcharge_full_volume_and_co2_only_natural_share(self):
        lines=self.gas(bio10=True)
        premium=next(r for r in lines if r["component"]=="biogas_premium")
        tax=next(r for r in lines if r["component"]=="co2_tax")
        self.assertEqual(Decimal(premium["quantity"]),12000)
        self.assertEqual(Decimal(premium["ht_chf"]),Decimal("144.00"))
        self.assertEqual(Decimal(tax["quantity"]),10800)
        with self.assertRaises(ValueError):self.gas(2025,bio10=True)
        self.assertTrue(self.gas(2025,bio10=True,allow_historical_biogas_assumption=True))

    def test_gas_reference_period_category_and_complete_months_required(self):
        with self.assertRaises(ValueError):self.gas(2027)
        self.assertTrue(self.gas(2027,reference_basis="previous_October_September"))
        with self.assertRaises(ValueError):self.gas(reference_kwh=50001)
        with self.assertRaises(ValueError):gas_bill(self.components,2026,"TGN1",{1:1000},reference_kwh=25000,reference_basis="explicit_simulated_annual_reference",bio10=False,invoice_id="TEST")

    def test_feed_in_capacity_boundary_moves_100_to_150(self):
        self.assertEqual(summarize(self.feed(2026,capacity_kva=100))["ht_chf"],"500.00")
        self.assertEqual(summarize(self.feed(2026,capacity_kva=101))["ht_chf"],"400.00")
        self.assertEqual(summarize(self.feed(capacity_kva=150))["ht_chf"],"400.00")
        self.assertEqual(summarize(self.feed(capacity_kva=151))["ht_chf"],"350.00")
        self.assertEqual(summarize(self.feed(capacity_kva="150.0000000000000001"))["ht_chf"],"350.00")

    def test_feed_in_go_delivery_small_capacity_and_ambiguous_two(self):
        self.assertEqual(summarize(self.feed(go_delivered=False))["ht_chf"],"375.00")
        self.assertEqual(summarize(self.feed(capacity_kva=1))["ht_chf"],"375.00")
        with self.assertRaises(ValueError):self.feed(2022,capacity_kva=2)
        self.assertEqual(summarize(self.feed(2022,capacity_kva=2,go_delivered=False))["ht_chf"],"245.95")

    def test_feed_in_2022_chf_unit_and_nonrenewable_go_preserved(self):
        self.assertEqual(summarize(self.feed(2022))["ht_chf"],"520.95")
        lines=self.feed(2022,technology="nonrenewable")
        self.assertEqual(summarize(lines)["ht_chf"],"246.40")
        self.assertEqual(next(r for r in lines if r["component"]=="guarantee_origin")["ht_chf"],"0.45")

    def test_feed_in_vat_is_seller_parameter(self):
        exempt=summarize(self.feed())
        liable=summarize(self.feed(vat_registered=True))
        self.assertEqual(exempt["vat_chf"],"0.00")
        self.assertEqual(liable["vat_chf"],"32.41")
        self.assertEqual(liable["ttc_chf"],"432.41")

    def test_feed_in_out_of_scope_not_silently_extrapolated(self):
        for kwargs in [dict(capacity_kva=1001),dict(capacity_kva=0),dict(in_service_area=False),
                       dict(capacity_kva=31,load_curve_meter=False),dict(technology="hydro")]:
            with self.assertRaises(ValueError):self.feed(**kwargs)

    def test_go_only_2023_not_combined_with_energy(self):
        lines=self.feed(2023,go_only=True)
        self.assertEqual({r["component"] for r in lines},{"guarantee_origin_only"})
        self.assertEqual(summarize(lines)["ht_chf"],"95.00")
        with self.assertRaises(ValueError):self.feed(2023,go_only=True,go_delivered=False)


if __name__=="__main__":unittest.main()
