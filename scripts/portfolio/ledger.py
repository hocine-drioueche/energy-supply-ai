"""Calendriers, positions et règlements de portefeuille entièrement fictifs."""
import numpy as np
import pandas as pd

from scripts.analysis.core import civil_bounds
from scripts.portfolio.protocol import CONTRACTS,PROTOCOL,STRATEGIES


def build_portfolio():
    index=pd.date_range(PROTOCOL["delivery_start"],pd.Timestamp(PROTOCOL["delivery_end_exclusive"])-pd.Timedelta(days=1),name="date")
    hours=np.array([(civil_bounds(d.date())[1]-civil_bounds(d.date())[0]).total_seconds()/3600 for d in index])
    angle=2*np.pi*(index.day_of_year.to_numpy()-15)/365.2425
    weekend=np.where(index.day_of_week>=5,PROTOCOL["weekend_factor"],1.)
    load=PROTOCOL["base_load_mw"]*(1+PROTOCOL["load_seasonality"]*np.cos(angle))*weekend*hours
    price=PROTOCOL["budget_price_eur_mwh"]+PROTOCOL["price_seasonality"]*np.cos(angle)
    calendar=pd.DataFrame(dict(hours=hours,demand_mwh=load,budget_price_eur_mwh=price,
                               budget_chf_per_eur=PROTOCOL["budget_chf_per_eur"],is_simulated=True),index=index)
    contracts=[]
    for contract in CONTRACTS:
        profile=contract["profile"]
        if profile=="base":volume=contract["quantity"]*hours
        elif profile=="winter":volume=contract["quantity"]*hours*np.isin(index.month,[1,2,3,11,12])
        elif profile=="weekday_peak":volume=contract["quantity"]*12*(index.day_of_week<5)
        elif profile=="summer_daily_mwh":volume=contract["quantity"]*np.isin(index.month,[7,8,9])
        else:raise ValueError("Profil de contrat non qualifié")
        contracts.append(pd.DataFrame(dict(date=index,contract_id=contract["contract_id"],profile=profile,
                                          quantity_mwh=volume,currency=contract["currency"],fixed_price=contract["price"],
                                          native_cost=volume*contract["price"],is_simulated=True)))
    contracts=pd.concat(contracts,ignore_index=True)
    schedules={}
    for name,spec in STRATEGIES.items():
        frame=pd.DataFrame(index=index)
        frame["demand_mwh"]=load
        frame["fixed_mwh"]=0.
        frame["fixed_eur"]=0.
        frame["fixed_chf"]=0.
        if spec["contracts"]:
            grouped=contracts.groupby("date")
            frame["fixed_mwh"]=grouped.quantity_mwh.sum()
            for currency,column in [("EUR","fixed_eur"),("CHF","fixed_chf")]:
                frame[column]=contracts.loc[contracts.currency.eq(currency)].groupby("date").native_cost.sum()
        extra=spec["extra_base_mw"]*hours
        frame["fixed_mwh"]+=extra
        frame["fixed_eur"]+=extra*PROTOCOL["high_cover_price_eur_mwh"]
        frame["fx_hedge_eur"]=frame.fixed_eur*spec["fx_hedge_fraction"]
        frame["fx_lock_rate"]=PROTOCOL["budget_chf_per_eur"]
        frame["open_mwh"]=frame.demand_mwh-frame.fixed_mwh
        frame["short_mwh"]=frame.open_mwh.clip(lower=0)
        frame["long_mwh"]=(-frame.open_mwh).clip(lower=0)
        frame["coverage_ratio"]=frame.fixed_mwh/frame.demand_mwh
        frame["fixed_cost_budget_chf"]=frame.fixed_chf+frame.fixed_eur*PROTOCOL["budget_chf_per_eur"]
        frame["fixed_weighted_cost_chf_mwh"]=frame.fixed_cost_budget_chf/frame.fixed_mwh.where(frame.fixed_mwh.gt(0))
        frame["strategy"],frame["is_simulated"]=name,True
        schedules[name]=frame
    return calendar,contracts,schedules


def settlement(schedule,demand,price_eur_mwh,chf_per_eur,*,delivered_fraction=1.):
    """Coût par scénario et jour ; une revente à prix négatif est une charge."""
    demand,price,fx=[np.asarray(v,dtype=float) for v in (demand,price_eur_mwh,chf_per_eur)]
    if not all(np.isfinite(v).all() for v in (demand,price,fx)) or (demand<0).any() or (fx<=0).any():
        raise ValueError("Facteur de règlement non qualifié")
    if not 0<=delivered_fraction<=1:
        raise ValueError("Fraction livrée hors bornes")
    fixed=np.asarray(schedule.fixed_mwh,dtype=float)
    if demand.shape[-1]!=len(fixed) or price.shape[-1]!=len(fixed) or fx.shape[-1]!=len(fixed):
        raise ValueError("Calendriers de règlement non alignés")
    residual=demand-fixed*delivered_fraction
    known_eur=np.asarray(schedule.fixed_eur,dtype=float)
    known_chf=np.asarray(schedule.fixed_chf,dtype=float)
    notional=np.asarray(schedule.fx_hedge_eur,dtype=float)
    lock=np.asarray(schedule.fx_lock_rate,dtype=float)
    hedge_payoff=notional*(fx-lock)
    cost=known_chf+(known_eur+residual*price)*fx-hedge_payoff
    return cost


def analytic_sensitivities(schedule,calendar):
    residual=calendar.demand_mwh.to_numpy()-schedule.fixed_mwh.to_numpy()
    price=calendar.budget_price_eur_mwh.to_numpy()
    fx=calendar.budget_chf_per_eur.to_numpy()
    return dict(parallel_price_chf_per_eur_mwh=float(np.sum(residual*fx)),
                volume_multiplier_chf=float(np.sum(calendar.demand_mwh.to_numpy()*price*fx)),
                parallel_fx_chf_per_chf_eur=float(np.sum(schedule.fixed_eur.to_numpy()+residual*price-schedule.fx_hedge_eur.to_numpy())))
