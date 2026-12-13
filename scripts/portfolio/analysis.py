"""Coûts, sensibilités, VaR/ES et attribution des risques sur budgets fictifs."""
import numpy as np
import pandas as pd

from scripts.portfolio.ledger import analytic_sensitivities,settlement
from scripts.portfolio.protocol import PROTOCOL
from scripts.portfolio.risk import risk_measures,shapley_cost_attribution,tail_weights
from scripts.portfolio.scenarios import generate_paths,volume_factor
from scripts.portfolio.market import normal_score_from_calibration


def budget_tables(out,calendar,contracts,schedules):
    out.table("synthetic_calendar",calendar,index=True)
    out.table("synthetic_contracts",contracts)
    ledgers,budgets,sensitivities=[],[],[]
    for strategy,schedule in schedules.items():
        demand,price,fx=[calendar[c].to_numpy() for c in ("demand_mwh","budget_price_eur_mwh","budget_chf_per_eur")]
        cost=settlement(schedule,demand,price,fx)
        ledger=schedule.copy()
        ledger["budget_cost_chf"]=cost
        ledger["position"]=np.where(ledger.open_mwh>1e-10,"short",np.where(ledger.open_mwh < -1e-10,"long","flat"))
        ledgers.append(ledger.reset_index())
        for horizon in PROTOCOL["horizons"]:
            group=schedule.iloc[:horizon]
            demand_total=group.demand_mwh.sum()
            fixed=group.fixed_mwh.sum()
            budgets.append(dict(strategy=strategy,horizon_days=horizon,demand_mwh=demand_total,
                                 fixed_mwh=fixed,coverage_ratio=fixed/demand_total,
                                 net_open_mwh=group.open_mwh.sum(),gross_short_mwh=group.short_mwh.sum(),
                                 gross_long_mwh=group.long_mwh.sum(),fixed_budget_cost_chf=group.fixed_cost_budget_chf.sum(),
                                 fixed_weighted_cost_chf_mwh=group.fixed_cost_budget_chf.sum()/fixed if fixed else np.nan,
                                 budget_cost_chf=cost[:horizon].sum(),all_in_budget_cost_chf_mwh=cost[:horizon].sum()/demand_total,
                                 fixed_eur_notional=group.fixed_eur.sum(),fx_hedged_eur=group.fx_hedge_eur.sum(),is_simulated=True))
            partial_calendar=calendar.iloc[:horizon]
            theoretical=analytic_sensitivities(group,partial_calendar)
            base=cost[:horizon].sum()
            d,p,f=[partial_calendar[c].to_numpy() for c in ("demand_mwh","budget_price_eur_mwh","budget_chf_per_eur")]
            finite=dict(parallel_price_chf_per_eur_mwh=float(settlement(group,d,p+1,f).sum()-base),
                        volume_multiplier_chf=float((settlement(group,d*1.001,p,f).sum()-base)/.001),
                        parallel_fx_chf_per_chf_eur=float((settlement(group,d,p,f+.001).sum()-base)/.001))
            for factor,value in theoretical.items():
                sensitivities.append(dict(strategy=strategy,horizon_days=horizon,factor=factor,analytic=value,
                                          finite_difference=finite[factor],is_simulated=True))
    ledger=pd.concat(ledgers,ignore_index=True)
    out.table("portfolio_daily_positions",ledger)
    monthly=ledger.copy()
    monthly["month"]=pd.to_datetime(monthly.date).dt.to_period("M").astype(str)
    monthly=monthly.groupby(["strategy","month"],sort=True).agg(demand_mwh=("demand_mwh","sum"),fixed_mwh=("fixed_mwh","sum"),
                open_mwh=("open_mwh","sum"),short_mwh=("short_mwh","sum"),long_mwh=("long_mwh","sum"),budget_chf=("budget_cost_chf","sum")).reset_index()
    monthly["coverage_ratio"]=monthly.fixed_mwh/monthly.demand_mwh
    monthly["is_simulated"]=True
    out.table("portfolio_monthly_positions",monthly)
    out.table("budget_summary",pd.DataFrame(budgets))
    out.table("analytic_sensitivities",pd.DataFrame(sensitivities))
    return pd.DataFrame(budgets)


def cost_corners(schedule,calendar,paths):
    count=len(paths["price"])
    corners={horizon:{} for horizon in PROTOCOL["horizons"]}
    for mask in range(8):
        price=paths["price"] if mask&1 else calendar.budget_price_eur_mwh.to_numpy()[None,:]
        demand=paths["demand"] if mask&2 else calendar.demand_mwh.to_numpy()[None,:]
        fx=paths["fx"] if mask&4 else calendar.budget_chf_per_eur.to_numpy()[None,:]
        cash=settlement(schedule,demand,price,fx)
        for horizon in corners:
            total=cash[:,:horizon].sum(axis=1)
            corners[horizon][mask]=np.broadcast_to(total,(count,)).copy()
    return corners


def monte_carlo_risk(out,calendar,schedules,paths,budgets):
    samples,metrics,attribution,convergence=[],[],[],[]
    for strategy,schedule in schedules.items():
        corners=cost_corners(schedule,calendar,paths)
        for horizon,values in corners.items():
            costs=values[7]
            budget=float(values[0][0])
            common=float(budgets.loc[budgets.strategy.eq("unhedged")&budgets.horizon_days.eq(horizon),"budget_cost_chf"].iloc[0])
            loss=costs-budget
            phi=shapley_cost_attribution(values)
            if not np.allclose(sum(phi.values()),loss,rtol=1e-11,atol=1e-6):raise ValueError("Attribution non additive")
            samples.append(pd.DataFrame(dict(scenario_id=np.arange(len(costs)),strategy=strategy,horizon_days=horizon,
                           cost_chf=costs,budget_chf=budget,loss_chf=loss,price_contribution_chf=phi[0],
                           volume_contribution_chf=phi[1],fx_contribution_chf=phi[2],is_simulated=True)))
            for level in PROTOCOL["levels"]:
                stats=risk_measures(loss,level)
                _,weights=tail_weights(loss,level)
                metrics.append(dict(strategy=strategy,horizon_days=horizon,**stats,budget_chf=budget,
                                    expected_cost_chf=float(costs.mean()),q_total_cost_chf=budget+stats["var_chf"],
                                    es_total_cost_chf=budget+stats["es_chf"],
                                    expected_excess_vs_common_budget_chf=float(costs.mean()-common),is_simulated=True))
                for factor in range(3):
                    attribution.append(dict(strategy=strategy,horizon_days=horizon,level=level,
                                            factor=["price","volume","fx"][factor],
                                            mean_cost_contribution_chf=float(phi[factor].mean()),
                                            es_contribution_chf=float(np.dot(weights,phi[factor])/weights.sum()),
                                            portfolio_es_chf=stats["es_chf"],is_simulated=True))
                for count in (1000,2500,5000,10000):
                    if count<=len(loss):
                        convergence.append(dict(strategy=strategy,horizon_days=horizon,**risk_measures(loss[:count],level),is_simulated=True))
    out.table("scenario_costs",pd.concat(samples,ignore_index=True))
    metrics=pd.DataFrame(metrics)
    out.table("budget_risk_metrics",metrics)
    out.table("es_factor_attribution",pd.DataFrame(attribution))
    out.table("monte_carlo_convergence",pd.DataFrame(convergence))
    return metrics


STRESSES={
    "reference":dict(price_add=0.,volume_factor=1.,fx_factor=1.,delivered_fraction=1.),
    "price_up_100":dict(price_add=100.,volume_factor=1.,fx_factor=1.,delivered_fraction=1.),
    "negative_price_minus120":dict(price_add=-120.,volume_factor=1.,fx_factor=1.,delivered_fraction=1.),
    "volume_up20":dict(price_add=0.,volume_factor=1.2,fx_factor=1.,delivered_fraction=1.),
    "volume_down20":dict(price_add=0.,volume_factor=.8,fx_factor=1.,delivered_fraction=1.),
    "chf_weaker15":dict(price_add=0.,volume_factor=1.,fx_factor=1.15,delivered_fraction=1.),
    "chf_stronger15":dict(price_add=0.,volume_factor=1.,fx_factor=.85,delivered_fraction=1.),
    "combined_adverse":dict(price_add=150.,volume_factor=1.25,fx_factor=1.2,delivered_fraction=1.),
    "supply_shortfall20_take_or_pay":dict(price_add=0.,volume_factor=1.,fx_factor=1.,delivered_fraction=.8),
}


def stress_tests(out,calendar,schedules):
    rows=[]
    for strategy,schedule in schedules.items():
        base=settlement(schedule,calendar.demand_mwh,calendar.budget_price_eur_mwh,calendar.budget_chf_per_eur)
        for stress,spec in STRESSES.items():
            cost=settlement(schedule,calendar.demand_mwh.to_numpy()*spec["volume_factor"],
                            calendar.budget_price_eur_mwh.to_numpy()+spec["price_add"],
                            calendar.budget_chf_per_eur.to_numpy()*spec["fx_factor"],delivered_fraction=spec["delivered_fraction"])
            for horizon in PROTOCOL["horizons"]:
                rows.append(dict(strategy=strategy,stress=stress,horizon_days=horizon,cost_chf=float(cost[:horizon].sum()),
                                 budget_deviation_chf=float((cost-base)[:horizon].sum()),probability_assigned=False,is_simulated=True))
    out.table("deterministic_stresses",pd.DataFrame(rows))


def robustness(out,calibration,calendar,schedules):
    settings=[("reference_n3000",14,.1,.35),("block7",7,.1,.35),("block28",28,.1,.35),
              ("dependence0",14,.1,0.),("dependence07",14,.1,.7),("volume_cv20",14,.2,.35)]
    rows=[]
    for name,block,cv,dependence in settings:
        paths=generate_paths(calibration,calendar,count=3000,block_days=block,cv=cv,dependence=dependence)
        for strategy,schedule in schedules.items():
            base=settlement(schedule,calendar.demand_mwh,calendar.budget_price_eur_mwh,calendar.budget_chf_per_eur).sum()
            losses=settlement(schedule,paths["demand"],paths["price"],paths["fx"]).sum(axis=1)-base
            for level in PROTOCOL["levels"]:
                rows.append(dict(setting=name,block_days=block,volume_cv=cv,rank_dependence=dependence,strategy=strategy,
                                 **risk_measures(losses,level),is_simulated=True))
    out.table("risk_assumption_sensitivity",pd.DataFrame(rows))


def historical_replay(out,market,calibration,calibrator,calendar,schedules):
    actual=market.reindex(calendar.index)
    if actual[["price_eur_mwh","chf_per_eur"]].isna().any().any():raise ValueError("Indices de rejeu incomplets")
    residual=actual.price_eur_mwh.to_numpy()-np.array([calibrator["price_month_means"][str(m)] for m in actual.index.month])
    ranks=normal_score_from_calibration(residual,calibration.price_residual)
    noise=np.random.default_rng(PROTOCOL["seed"]+1).standard_normal((1,len(calendar)))
    factor=volume_factor(ranks[None,:],noise,cv=PROTOCOL["volume_cv"],persistence=PROTOCOL["volume_persistence"],
                         dependence=PROTOCOL["price_volume_rank_dependence"])[0]
    demand=calendar.demand_mwh.to_numpy()*factor
    rows=[]
    for strategy,schedule in schedules.items():
        cost=settlement(schedule,demand,actual.price_eur_mwh.to_numpy(),actual.chf_per_eur.to_numpy())
        base=settlement(schedule,calendar.demand_mwh,calendar.budget_price_eur_mwh,calendar.budget_chf_per_eur)
        rows.append(pd.DataFrame(dict(date=calendar.index,strategy=strategy,simulated_actual_demand_mwh=demand,
                                     reference_index_eur_mwh=actual.price_eur_mwh.to_numpy(),reference_chf_per_eur=actual.chf_per_eur.to_numpy(),
                                     cost_chf=cost,budget_deviation_chf=cost-base,is_simulated=True,
                                     interpretation="One index replay with fictitious load, not a VaR validation")))
    out.table("historical_index_replay",pd.concat(rows,ignore_index=True))
