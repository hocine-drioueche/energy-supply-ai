"""Hypothèses fictives fixées avant les résultats ; aucune cotation de contrats réels."""
CONTRACTS=[
    dict(contract_id="SIM_EUR_BASE",profile="base",quantity=0.6,currency="EUR",price=75.),
    dict(contract_id="SIM_CHF_BASE",profile="base",quantity=0.3,currency="CHF",price=90.),
    dict(contract_id="SIM_EUR_WINTER",profile="winter",quantity=0.4,currency="EUR",price=105.),
    dict(contract_id="SIM_EUR_PEAK",profile="weekday_peak",quantity=0.25,currency="EUR",price=90.),
    dict(contract_id="SIM_CHF_SUMMER",profile="summer_daily_mwh",quantity=8.,currency="CHF",price=80.),
]
STRATEGIES={
    "unhedged":dict(contracts=False,extra_base_mw=0.,fx_hedge_fraction=0.),
    "balanced":dict(contracts=True,extra_base_mw=0.,fx_hedge_fraction=0.),
    "high_cover":dict(contracts=True,extra_base_mw=.4,fx_hedge_fraction=0.),
    "balanced_fx_hedged":dict(contracts=True,extra_base_mw=0.,fx_hedge_fraction=.8),
}
PROTOCOL=dict(version=1,portfolio_id="SIM_ELECTRIC_CH_2025",is_simulated=True,
              delivery_start="2025-01-01",delivery_end_exclusive="2026-01-01",
              calibration_start="2017-01-01",calibration_end_exclusive="2025-01-01",
              seed=20261213,scenarios=10000,block_days=14,horizons=[1,31,365],levels=[.95,.975,.99],
              base_load_mw=1.4,load_seasonality=.2,weekend_factor=.88,
              budget_price_eur_mwh=80.,price_seasonality=15.,budget_chf_per_eur=.95,
              volume_cv=.1,volume_persistence=.6,price_volume_rank_dependence=.35,
              high_cover_price_eur_mwh=95.,contracts=CONTRACTS,strategies=STRATEGIES,
              historical_availability_proven=False,phase04_intervals_used=False,
              synthetic_scope="Demand, contracts, fixed quotes and hedges fictional; historical reference market indices remain public source data",
              price_convention="Hypothetical settlement at published reference-date index; native delivery date not inferred",
              risk_loss="Scenario nominal procurement cost minus own strategy budget; not mark-to-market regulatory VaR",
              excluded_costs=["financing","margin_calls","tax","network","transaction_costs","hourly_basis","default_probabilities"],
              stress_policy="Descriptive deterministic shocks, no assigned probabilities or automatic recommendation")
