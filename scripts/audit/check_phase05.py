"""Recette indépendante du portefeuille fictif, de la masse de queue et du classeur."""
import argparse
import json
import math
import re
from datetime import UTC,datetime
from decimal import Decimal,ROUND_CEILING,ROUND_FLOOR
from itertools import permutations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from openpyxl import load_workbook

from scripts.portfolio.export import SHEETS
from scripts.portfolio.protocol import PROTOCOL,STRATEGIES
from scripts.portfolio.scenarios import generate_paths
from scripts.ingestion.weather_storage import ROOT,digest


def require(condition,message):
    if not condition:raise ValueError(message)


def close(actual,expected,message):
    require(np.allclose(actual,expected,rtol=1e-9,atol=2e-5,equal_nan=True),message)


def read(run,name):
    return pd.read_csv(run/"tables"/f"{name}.csv")


def verify_manifest(run):
    manifest=json.loads((run/"manifest.json").read_text())
    require(manifest["protocol"]==PROTOCOL,"Hypothèses modifiées")
    for path,checksum in manifest["artifacts"].items():require(digest(run/path)==checksum,f"Sortie altérée : {path}")
    for path,checksum in manifest["inputs"]["files"].items():require(digest(ROOT/path)==checksum,"Dépendance du catalogue modifiée")
    for path,checksum in manifest["code"].items():require(digest(ROOT/path)==checksum,"Code de simulation différent")
    require(len(list((run/"figures").glob("*.svg")))==8 and len(list((run/"figures").glob("*.png")))==8,"Figures manquantes")
    require(not re.search(r'(?:src|<link[^>]+href)=[\"\']https?://',(run/"index.html").read_text()),"Ressource distante dans le rapport local")
    return manifest


def independent_tail(losses,level,components=None):
    losses=np.asarray(losses,dtype=float)
    order=np.argsort(losses,kind="stable")
    sorted_losses=losses[order]
    n=len(losses)
    alpha=Decimal(str(level))
    rank=int((alpha*n).to_integral_value(rounding=ROUND_CEILING))
    mass=(Decimal(1)-alpha)*n
    full=int(mass.to_integral_value(rounding=ROUND_FLOOR))
    fraction=float(mass-full)
    numerator=sorted_losses[n-full:].sum() if full else 0.
    if fraction:numerator+=fraction*sorted_losses[n-full-1]
    es=numerator/float(mass)
    contributions=None
    if components is not None:
        unique,starts,counts=np.unique(sorted_losses,return_index=True,return_counts=True)
        cdf_end=np.cumsum(counts)/n
        cdf_start=cdf_end-counts/n
        probabilities=np.maximum(0,cdf_end-np.maximum(cdf_start,level))/(1-level)
        means=np.add.reduceat(np.asarray(components)[order],starts,axis=0)/counts[:,None]
        contributions=probabilities@means
    return sorted_losses[rank-1],es,contributions


def gross_cash(book,demand,price,fx):
    residual=demand-book.fixed_mwh.to_numpy()
    purchases=np.maximum(residual,0)*price
    sale_proceeds=np.maximum(-residual,0)*price
    foreign_payment=book.fixed_eur.to_numpy()+purchases-sale_proceeds
    fx_receipt=book.fx_hedge_eur.to_numpy()*(fx-book.fx_lock_rate.to_numpy())
    return book.fixed_chf.to_numpy()+foreign_payment*fx-fx_receipt


def validate(run,replay):
    manifest,replayed=verify_manifest(run),verify_manifest(replay)
    require(replayed["replay_identical"] and manifest["artifacts"]==replayed["artifacts"],"Rejeu non identique")
    calendar=read(run,"synthetic_calendar")
    calendar["date"]=pd.to_datetime(calendar.date)
    calendar=calendar.set_index("date")
    dates=calendar.index
    expected_hours=[]
    from zoneinfo import ZoneInfo
    zone=ZoneInfo("Europe/Zurich")
    for day in dates:
        start=datetime(day.year,day.month,day.day,tzinfo=zone).astimezone(UTC)
        following=(day+pd.Timedelta(days=1)).date()
        end=datetime(following.year,following.month,following.day,tzinfo=zone).astimezone(UTC)
        expected_hours.append((end-start).total_seconds()/3600)
    close(calendar.hours,expected_hours,"Énergie de base : durée civile incorrecte")
    require(calendar.hours.sum()==8760 and calendar.hours.eq(23).sum()==1 and calendar.hours.eq(25).sum()==1,"Calendrier 2025 incorrect")
    expected_demand=[PROTOCOL["base_load_mw"]*(1+PROTOCOL["load_seasonality"]*math.cos(2*math.pi*(d.day_of_year-15)/365.2425))*
                     (PROTOCOL["weekend_factor"] if d.day_of_week>=5 else 1.)*h for d,h in zip(dates,expected_hours)]
    close(calendar.demand_mwh,expected_demand,"Profil de demande fictive incohérent")
    contracts=read(run,"synthetic_contracts")
    require(contracts.is_simulated.all() and contracts.contract_id.str.startswith("SIM_").all(),"Contrat non marqué fictif")
    require(contracts.contract_id.nunique()==5,"Contrat fictif omis")
    ledger=read(run,"portfolio_daily_positions")
    ledger["date"]=pd.to_datetime(ledger.date)
    require(set(ledger.strategy)==set(STRATEGIES) and ledger.is_simulated.all(),"Stratégie omise ou non fictive")
    close(ledger.fixed_mwh+ledger.short_mwh-ledger.long_mwh,ledger.demand_mwh,"Bilan énergétique non réconcilié")
    close(ledger.coverage_ratio,ledger.fixed_mwh/ledger.demand_mwh,"Taux de couverture incorrect")
    require(ledger.coverage_ratio.gt(1).any() and ledger.open_mwh.lt(0).any(),"Surcouverture supprimée")
    budgets=read(run,"budget_summary")
    books={name:group.sort_values("date").set_index("date") for name,group in ledger.groupby("strategy")}
    for name,book in books.items():
        cost=gross_cash(book,calendar.demand_mwh.to_numpy(),calendar.budget_price_eur_mwh.to_numpy(),calendar.budget_chf_per_eur.to_numpy())
        close(cost,book.budget_cost_chf,"Budget différent de la comptabilité achat/revente")
        for horizon in PROTOCOL["horizons"]:
            row=budgets.loc[budgets.strategy.eq(name)&budgets.horizon_days.eq(horizon)].iloc[0]
            partial=book.iloc[:horizon]
            close([row.demand_mwh,row.fixed_mwh,row.coverage_ratio,row.budget_cost_chf],
                  [partial.demand_mwh.sum(),partial.fixed_mwh.sum(),partial.fixed_mwh.sum()/partial.demand_mwh.sum(),cost[:horizon].sum()],"Budget agrégé incorrect")
            fixed=partial.fixed_mwh.sum()
            expected=partial.fixed_cost_budget_chf.sum()/fixed if fixed else np.nan
            close(row.fixed_weighted_cost_chf_mwh,expected,"Coût moyen fixe mal pondéré")
    sensitivities=read(run,"analytic_sensitivities")
    close(sensitivities.analytic,sensitivities.finite_difference,"Sensibilités non réconciliées")
    alignment=read(run,"market_index_alignment")
    days=pd.to_datetime(alignment.date)
    quote_dates=pd.to_datetime(alignment.fx_quote_date)
    require(quote_dates.le(days).all() and (days-quote_dates).dt.days.le(7).all(),"Change rempli depuis une date future ou périmée")
    require(alignment.chf_per_eur.gt(0).all(),"Change non positif")
    calibration=read(run,"market_driver_calibration")
    calibration["date"]=pd.to_datetime(calibration.date)
    calibration=calibration.set_index("date")
    require(calibration.index.min()==pd.Timestamp("2017-01-01") and calibration.index.max()==pd.Timestamp("2024-12-31"),"Calibrage déborde sur le rejeu 2025")
    mean=calibration.groupby(calibration.index.month).price_eur_mwh.transform("mean")
    close(calibration.price_residual,calibration.price_eur_mwh-mean,"Saisonnalité prix calculée hors calibrage")
    require(calibration.loc[~calibration.expected_publication,"fx_log_change"].eq(0).all(),"Changement d'indice sans publication")
    close(calibration.loc[~calibration.expected_publication,"fx_log_innovation"],0.,"Centrage FX altère les jours sans fixing")
    paths=generate_paths(calibration,calendar)
    starts=np.load(run/"sampled_block_starts.npy",allow_pickle=False)
    require(np.array_equal(paths["draw_starts"],starts),"Blocs différents de la graine enregistrée")
    for block,offset in enumerate(range(0,len(calendar),PROTOCOL["block_days"])):
        length=min(PROTOCOL["block_days"],len(calendar)-offset)
        source=calibration.index[starts[:,block]]
        require((starts[:,block]+length<=len(calibration)).all(),"Bloc débordant sur une date future")
        require((source.month==calendar.index[offset].month).all() and (source.day_of_week==calendar.index[offset].day_of_week).all(),"Conditionnement calendaire incorrect")
    require(np.all(paths["fx"]>0) and np.all(paths["demand"]>0),"Trajectoire non qualifiée")
    log_change=np.diff(np.log(paths["fx"]),axis=1)
    close(log_change[:,~calendar.fx_publication_day.to_numpy(dtype=bool)[1:]],0.,"Variation de fixing sur jour non publié")
    samples=read(run,"scenario_costs")
    require(samples.is_simulated.all() and len(samples)==len(STRATEGIES)*len(PROTOCOL["horizons"])*PROTOCOL["scenarios"],"Scénarios omis ou non fictifs")
    require(not samples.duplicated(["strategy","horizon_days","scenario_id"]).any(),"Scénario compté deux fois")
    close(samples.cost_chf-samples.budget_chf,samples.loss_chf,"Perte différente du dépassement de budget")
    components=["price_contribution_chf","volume_contribution_chf","fx_contribution_chf"]
    close(samples[components].sum(axis=1),samples.loss_chf,"Interactions non réconciliées")
    metrics=read(run,"budget_risk_metrics")
    attribution=read(run,"es_factor_attribution")
    for (name,horizon),group in samples.groupby(["strategy","horizon_days"]):
        require(group.scenario_id.nunique()==10000,"Scénarios non communs aux stratégies")
        for level in PROTOCOL["levels"]:
            var,es,parts=independent_tail(group.loss_chf.to_numpy(),level,group[components].to_numpy())
            row=metrics.loc[metrics.strategy.eq(name)&metrics.horizon_days.eq(horizon)&metrics.level.eq(level)].iloc[0]
            close([row.var_chf,row.es_chf,row.expected_cost_chf,row.es_total_cost_chf],
                  [var,es,group.cost_chf.mean(),es+group.budget_chf.iloc[0]],"VaR/ES incorrecte")
            require(row.es_chf+1e-6>=row.var_chf,"ES inférieure à la VaR")
            conditional=attribution.loc[attribution.strategy.eq(name)&attribution.horizon_days.eq(horizon)&attribution.level.eq(level)].set_index("factor")
            close(conditional.loc[["price","volume","fx"],"es_contribution_chf"],parts,"Contribution de queue incohérente")
            close(conditional.es_contribution_chf.sum(),es,"ES non réconciliée aux contributions")
    scenario_ids=np.array([0,1,7,42,99,999,9999])
    independent_cases=0
    for name,book in books.items():
        for horizon in PROTOCOL["horizons"]:
            corner={}
            for mask in range(8):
                demand=paths["demand"][scenario_ids] if mask&2 else np.broadcast_to(calendar.demand_mwh.to_numpy(),(len(scenario_ids),len(calendar)))
                price=paths["price"][scenario_ids] if mask&1 else np.broadcast_to(calendar.budget_price_eur_mwh.to_numpy(),demand.shape)
                fx=paths["fx"][scenario_ids] if mask&4 else np.broadcast_to(calendar.budget_chf_per_eur.to_numpy(),demand.shape)
                corner[mask]=gross_cash(book,demand,price,fx)[:,:horizon].sum(axis=1)
            selected=samples.loc[samples.strategy.eq(name)&samples.horizon_days.eq(horizon)].set_index("scenario_id").loc[scenario_ids]
            close(selected.cost_chf,corner[7],"Règlements de scénario différents de la comptabilité brute")
            phi=np.zeros((len(scenario_ids),3))
            for order in permutations(range(3)):
                mask=0
                for factor in order:
                    next_mask=mask|(1<<factor)
                    phi[:,factor]+=(corner[next_mask]-corner[mask])/6
                    mask=next_mask
            close(selected[components].to_numpy(),phi,"Attribution différente des six permutations indépendantes")
            independent_cases+=len(scenario_ids)
    stress=read(run,"deterministic_stresses")
    require(stress.stress.nunique()==9 and not stress.probability_assigned.any(),"Probabilités de stress inventées")
    close(stress.loc[stress.stress.eq("reference"),"budget_deviation_chf"],0.,"Stress de référence différent du budget")
    workbook=run/"simulated_portfolio_risk.xlsx"
    with ZipFile(workbook) as archive:require(all(info.date_time==(2000,1,1,0,0,0) for info in archive.infolist()),"Métadonnées ZIP non reproductibles")
    book=load_workbook(workbook,read_only=True,data_only=True)
    try:
        require(set(book.sheetnames)=={"Hypotheses",*SHEETS.values()},"Feuille Excel omise")
        for name,sheet in SHEETS.items():
            expected=read(run,name)
            values=list(book[sheet].values)
            require(list(values[0])==list(expected.columns) and len(values)==len(expected)+1,"Schéma Excel incorrect")
            for actual,reference in zip(values[1:],expected.itertuples(index=False,name=None)):
                for value,source in zip(actual,reference):
                    if pd.isna(source):require(value in (None,""),"Absence Excel remplacée par zéro")
                    elif isinstance(source,(bool,np.bool_)):require(value==source,"Indicateur fictif Excel altéré")
                    elif isinstance(source,(int,float,np.number)):close(value,source,"Valeur financière Excel altérée")
                    else:require(str(value)==str(source),"Texte Excel altéré")
    finally:book.close()
    requirements=(ROOT/"docs/02_business_requirements.md").read_text()
    ids=re.findall(r"\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|",requirements)
    require(len(ids)==len(set(ids))==69 and len(re.findall(r"^### M\d{2} -",requirements,flags=re.MULTILINE))==8,"Périmètre modifié")
    require(PROTOCOL["phase04_intervals_used"] is False and PROTOCOL["historical_availability_proven"] is False,"Hypothèse de disponibilité ou d'intervalle inventée")
    verify_manifest(run)
    return dict(status="passed_with_documented_assumptions",is_simulated=True,executed_trades=0,
                deterministic_replay=True,inputs_unchanged=True,independent_financial_scenarios=independent_cases,
                risk_metrics_checked=len(metrics),xlsx_sheets_checked=len(SHEETS),portfolio_strategies=4,contracts=5,
                modules=8,requirements=69,input_files=len(manifest["inputs"]["files"]),artifact_count=len(manifest["artifacts"]),
                tables=len(manifest["tables"]),figures=8,run=str(run.relative_to(ROOT)),replay=str(replay.relative_to(ROOT)),
                phase04_intervals_used=False,regulatory_var_claim=False,historical_availability_proven=False,
                checks=["civil_days_and_contracts","physical_balances","gross_cash_settlement","analytic_sensitivities",
                        "fx_backward_only_and_publication_calendar","calibration_cutoff","scenario_block_trace",
                        "var_es_sorted_fractional_tail","shapley_six_permutations","tail_contribution_integrals",
                        "negative_positions_and_uncapped_coverage","excel_values_and_canonical_zip","scope_and_hashes"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path,required=True)
    parser.add_argument("--replay",type=Path,required=True)
    args=parser.parse_args()
    result=validate(args.run.resolve(),args.replay.resolve())
    target=ROOT/"reports/phase05/validation"/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(exist_ok=False,parents=True)
    result["created_at"]=datetime.now(UTC).isoformat();result["checker_sha256"]=digest(Path(__file__))
    (target/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(dict(validation=str((target/"report.json").relative_to(ROOT)),status=result["status"])))


if __name__=="__main__":main()
