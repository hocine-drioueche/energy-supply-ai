"""Profils fictifs constants en volume, horloge civile réelle et rapports tabulaires."""
from decimal import Decimal

import numpy as np
import pandas as pd

from scripts.tariffs.engine import (ALLOWED_LOCATION, decimal, electric_bill, feed_in_credit,
                                    gas_bill, summarize)

PROFILES={"small_flat":1500,"household":4500,"heat_pump":12000,"small_business":35000}
PROTOCOL=dict(version=1,years=list(range(2023,2028)),feed_in_years=list(range(2022,2028)),
    is_simulated=True,zone="Europe/Zurich",step_minutes=15,annual_kwh=PROFILES,
    electric_location=ALLOWED_LOCATION,fuse_a=35,double_meter_ready=True,
    product="Base hors plus-value écologique avant 2026 ; Suisse dès 2026. Mix non constant.",
    rounding="Decimal ROUND_HALF_UP: annual component HT line to CHF 0.01; VAT on rounded HT line to CHF 0.01; sum lines.",
    partial_periods="Not implemented. Annual simulations only; gas 2023 uses explicit simulated monthly consumption, not legal rental weights.",
    gas_reference="Explicit supplied tier and fictional reference volume; 2027 reference October(previous year)-September.",
    historical_biogas="Before 2026 premium applied to entire consumption as explicit scenario assumption; 2026-2027 explicit in PDF.",
    feed_in="Net injected kWh only; local service area; capacity in kVA, no conversion to kW; GO only when delivered and eligible.",
    real_procurement_cost_known=False,certified_billing=False,automatic_tariff_change=False,
    source_availability="Archived documents; no historical availability proof. 2027 is an announced schedule, not realized consumption.",
    annual_dates="2026-2027 electricity dates derive from annual cover, calendar-year convention; all other simulated schedules have explicit dates.")

# Manual observation from the provider FAQ on 2026-12-13; not a new authoritative rate.
# This freezes the web check separately from the archived PDF used in simulations.
WEB_OBSERVATION=dict(observed_on="2026-12-13",url="https://www.viteos.ch/tarifs-gaz-naturel-biogaz/",
    year=2027,component="co2_tax",web_ct_kwh="2.158",pdf_document="Tarifs-gaz_2027",pdf_page=2,
    source_excerpt="Pour 2027, le taux officiel pour le gaz naturel correspond à 2,158 ct./kWh",
    observation_method="Manual reading of official FAQ through web tool; webpage not archived as a raw file.",
    status="unresolved_pdf_web_difference",simulation_authority="archived_pdf_no_override",
    real_billing_qualified=False)


def high_period(index):
    if index.tz is None:raise ValueError("Horloge sans fuseau interdite")
    local=index.tz_convert("Europe/Zurich")
    minutes=local.hour*60+local.minute
    return ((local.day_of_week<5)&(minutes>=420)&(minutes<1380)) | ((local.day_of_week==5)&(minutes>=420)&(minutes<810))


def synthetic_load(year,profile):
    if profile not in PROFILES:raise ValueError("Profil fictif inconnu")
    index=pd.date_range(f"{year}-01-01",f"{year+1}-01-01",freq="15min",tz="Europe/Zurich",inclusive="left").tz_convert("UTC")
    local=index.tz_convert("Europe/Zurich")
    hour=np.asarray(local.hour+local.minute/60)
    winter=1+(.5 if profile=="heat_pump" else .15)*np.cos(2*np.pi*(np.asarray(local.day_of_year)-15)/365.25)
    shape=(.7+.6*((hour>=7)&(hour<9))+.9*((hour>=17)&(hour<22)))
    if profile=="small_business":shape=.3+1.4*((np.asarray(local.day_of_week)<5)&(hour>=8)&(hour<18))
    weights=shape*winter
    load=weights/weights.sum()*PROFILES[profile]
    return pd.DataFrame(dict(timestamp_utc=index,month=local.month,local_day=local.strftime("%Y-%m-%d"),
        high_period=high_period(index),kwh=load,is_simulated=True))


def electric_scenarios(components):
    bills=[]; lines=[]; monthly=[]; days=[]
    for year in PROTOCOL["years"]:
        for profile,annual in PROFILES.items():
            load=synthetic_load(year,profile)
            hp=Decimal(str(load.loc[load.high_period,"kwh"].sum())).quantize(Decimal("0.000001"))
            hc=Decimal(annual)-hp
            month=load.groupby(["month","high_period"]).kwh.sum().reset_index()
            month["year"]=year; month["load_profile"]=profile; month["is_simulated"]=True
            monthly.extend(month.to_dict("records"))
            if profile=="household":
                day=load.groupby("local_day").agg(quarters=("kwh","size"),kwh=("kwh","sum")).reset_index()
                day["year"]=year; day["hours"]=day.quarters/4; day["is_simulated"]=True
                days.extend(day.to_dict("records"))
            for mode in ("simple","double"):
                identifier=f"SIM_E_{year}_{profile}_{mode}"
                detail=electric_bill(components,year,mode,{"ALL":annual} if mode=="simple" else {"HP":hp,"HC":hc},
                    fuse_a=35,location=ALLOWED_LOCATION,invoice_id=identifier,double_meter_ready=True)
                lines.extend(detail)
                bills.append(dict(invoice_id=identifier,energy="electricity",year=year,load_profile=profile,
                    tariff_mode=mode,annual_kwh=annual,hp_kwh=str(hp),hc_kwh=str(hc),
                    is_simulated=True,**summarize(detail)))
    return pd.DataFrame(bills),pd.DataFrame(lines),pd.DataFrame(monthly),pd.DataFrame(days)


def gas_scenarios(components):
    bills=[]; lines=[]; quantities=[]
    weights=[16,14,12,8,5,3,2,2,5,8,11,14] # Sum 100; scenario weights, not the rental-law method.
    for year in PROTOCOL["years"]:
        for tier,annual in [("TGN1",25000),("TGN2",250000),("TGN3",1000000)]:
            monthly={m+1:Decimal(annual)*Decimal(w)/100 for m,w in enumerate(weights)}
            basis="previous_October_September" if year==2027 else "explicit_simulated_annual_reference"
            for month,q in monthly.items():quantities.append(dict(year=year,tier=tier,month=month,kwh=str(q),is_simulated=True))
            for bio in (False,True):
                identifier=f"SIM_G_{year}_{tier}_{'BIO10' if bio else 'natural'}"
                detail=gas_bill(components,year,tier,monthly,reference_kwh=annual,reference_basis=basis,bio10=bio,
                    invoice_id=identifier,allow_historical_biogas_assumption=True)
                lines.extend(detail)
                bills.append(dict(invoice_id=identifier,energy="gas",year=year,tier=tier,bio10=bio,annual_kwh=annual,
                    category_reference_kwh=annual,reference_basis=basis,biogas_assiette_assumed=bool(bio and year<2026),
                    is_simulated=True,**summarize(detail)))
    return pd.DataFrame(bills),pd.DataFrame(lines),pd.DataFrame(quantities)


def feed_in_scenarios(components):
    bills=[]; lines=[]
    for year in PROTOCOL["feed_in_years"]:
        for capacity in (1,10,30,31,100,101,150,151,1000):
            for technology in ("solar","nonrenewable"):
                for delivered in (False,True):
                    for registered in (False,True):
                        identifier=f"SIM_R_{year}_{technology}_{capacity}_{int(delivered)}_{int(registered)}"
                        detail=feed_in_credit(components,year,technology=technology,capacity_kva=capacity,
                            injection_kwh=5000,go_delivered=delivered,vat_registered=registered,
                            in_service_area=True,load_curve_meter=True,invoice_id=identifier)
                        lines.extend(detail)
                        bills.append(dict(invoice_id=identifier,year=year,technology=technology,capacity_kva=capacity,
                            injection_kwh=5000,go_delivered=delivered,vat_registered=registered,
                            is_simulated=True,**summarize(detail)))
    return pd.DataFrame(bills),pd.DataFrame(lines)


def comparison_tables(electric,gas,lines):
    electric=electric.copy(); gas=gas.copy()
    for frame,keys in [(electric,["load_profile","tariff_mode"]),(gas,["tier","bio10"])]:
        frame["ttc_chf"]=pd.to_numeric(frame.ttc_chf)
        frame.sort_values(keys+["year"],inplace=True)
        previous=frame.groupby(keys).ttc_chf.shift()
        frame["previous_ttc_chf"]=previous
        frame["change_chf"]=frame.ttc_chf-previous
        frame["change_pct"]=(frame.ttc_chf/previous-1)*100
        frame["effective_ct_kwh_ttc"]=frame.ttc_chf/frame.annual_kwh*100
    lines=lines.copy()
    for col in ("ht_chf","vat_chf","ttc_chf"):lines[col]=pd.to_numeric(lines[col])
    breakdown=lines.groupby(["invoice_id","component"],as_index=False)[["ht_chf","vat_chf","ttc_chf"]].sum()
    simple=electric.loc[electric.tariff_mode.eq("simple")].set_index(["year","load_profile"])
    double=electric.loc[electric.tariff_mode.eq("double")].set_index(["year","load_profile"])
    choice=simple[["annual_kwh","hp_kwh","hc_kwh"]].copy()
    choice["simple_ttc_chf"]=simple.ttc_chf; choice["double_ttc_chf"]=double.ttc_chf
    choice["double_minus_simple_chf"]=double.ttc_chf-simple.ttc_chf
    choice["is_simulated"]=True
    choice["requires_qualified_meter"]=True
    return electric,gas,breakdown,choice.reset_index()


def coverage_table(registry):
    rows=[]
    for r in registry.itertuples():
        if r.category=="electricity":
            detail="Petits consommateurs: composantes et factures simulées. GC dès 2025: composantes sans facture industrielle. B2/B3/M1 2023–2024: cellules sources conservées, saisons/puissance non exécutées."
        elif r.category=="gas":detail="Trois catégories et deux produits; versions et dates explicites; barème 2027 avec référence précédente octobre–septembre fournie."
        elif r.category=="feed_in":detail="Énergie et GO séparées, bornes kVA, livraison GO et TVA; GO seule 2023 extraite mais non cumulée avec reprise énergie."
        else:detail="Prestations conditionnelles inventoriées avec lignes décimales repérées; exclues du total annuel récurrent sans événement qualifié."
        rows.append(dict(document_id=r.document_id,coverage=r.coverage,detail=detail))
    return pd.DataFrame(rows)
