"""Figures autonomes exportables ; aucun service externe ni code JavaScript distant."""
import os

import numpy as np
import pandas as pd

from scripts.ingestion.weather_storage import ROOT

os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "reports/phase03/.matplotlib-cache"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"svg.hashsalt": "energy-supply-phase03", "font.family": "DejaVu Sans",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .2, "figure.dpi": 120,
                     "savefig.facecolor": "white", "axes.titleweight": "bold"})


def save(out, name, fig):
    fig.tight_layout()
    fig.savefig(out.path / "figures" / f"{name}.svg", metadata={"Date": None, "Creator": "EnergySupply AI phase 03"})
    fig.savefig(out.path / "figures" / f"{name}.png", dpi=140, metadata={"Software": "EnergySupply AI phase 03"})
    plt.close(fig)


def read(out, name):
    return pd.read_csv(out.path / "tables" / f"{name}.csv")


def generate(out, daily, monthly, weather, panel):
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
    for ax, column, label in [(axes[0], "ch_final_mwh", "Bloc de réglage suisse — consommation finale"),
                               (axes[1], "ne_consumption_mwh", "Canton de Neuchâtel — consommation")]:
        series = monthly[column].mean_mw
        ax.plot(series.index, series, color="#176b87")
        ax.set(title=label, ylabel="Puissance moyenne (MW)")
    fig.suptitle("Profils mensuels 2015–2024 · Swissgrid · périmètres distincts")
    save(out, "01_monthly_consumption", fig)

    profiles = read(out, "electricity_hourly_profile")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    for ax, column, title in [(axes[0], "ch_final_mwh", "Consommation finale CH"),
                              (axes[1], "ne_consumption_mwh", "Consommation canton NE")]:
        heat = profiles.loc[profiles.series.eq(column)].pivot(index="weekday", columns="hour", values="mean_mw")
        im = ax.imshow(heat, aspect="auto", cmap="viridis")
        ax.set(title=title, xlabel="Heure civile Europe/Zurich", yticks=range(7),
               yticklabels=["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"])
        ax.grid(False)
        fig.colorbar(im, ax=ax, label="MW moyens")
    fig.suptitle("Semaine type · les heures répétées d'automne conservent leur durée")
    save(out, "02_weekly_hourly_profiles", fig)

    profiles = read(out, "electricity_profiles")
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for row, column, label in [(0, "ch_final_mwh", "Finale CH"), (1, "ne_consumption_mwh", "Canton NE")]:
        for col, dimension in [(0, "month"), (1, "weekday")]:
            data = profiles.loc[profiles.series.eq(column) & profiles.dimension.eq(dimension)]
            axes[row, col].plot(data.bucket, data.mean_mw, marker="o", color="#176b87")
            axes[row, col].set(title=f"{label} — {dimension}", ylabel="MW moyens", xlabel="Mois" if col == 0 else "Jour (0=lundi)")
    save(out, "03_calendar_seasonality", fig)

    temperature = weather.loc[weather.station.eq("NEU")].set_index("date").temperature_C
    target = daily.ne_consumption_mwh / daily.hours
    pairs = pd.concat([temperature.rename("temperature"), target.rename("load")], axis=1).dropna()
    fig, ax = plt.subplots(figsize=(9, 5))
    scatter = ax.scatter(pairs.temperature, pairs.load, c=pairs.index.month, cmap="twilight", s=7, alpha=.5)
    fig.colorbar(scatter, ax=ax, label="Mois civil")
    ax.set(title="Température station NEU et demande cantonale NE · association descriptive",
           xlabel="Moyenne des relevés horaires de température (°C)", ylabel="Consommation moyenne NE (MW)")
    save(out, "04_weather_ne_association", fig)

    spot = read(out, "spot_monthly")
    wb = read(out, "world_bank_context_monthly")
    storage = read(out, "gas_storage_eu_monthly")
    gas = read(out, "gas_net_import_monthly")
    fig, axes = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
    for ax, data, time_col, value, title, unit in [
        (axes[0], spot, "period_start", "mean", "Spot Baseload CH — OFEN", "EUR/MWh"),
        (axes[1], wb, wb.columns[0], "Natural gas, Europe", "Gaz européen mensuel — World Bank", "USD/MMBtu"),
        (axes[2], storage, "period_start", "last", "Stockage UE en fin de mois — OFEN", "%"),
        (axes[3], gas, "period_start", "net_import_gwh", "Importations nettes de gaz CH — OFEN", "GWh/mois"),
    ]:
        ax.plot(pd.to_datetime(data[time_col]), data[value], color="#176b87")
        ax.set(title=title, ylabel=unit)
    fig.suptitle("Contexte de marché · unités et périmètres conservés · aucun coût Viteos déduit")
    save(out, "05_market_context", fig)

    correlations = read(out, "market_descriptive_correlations")
    data = correlations.loc[correlations.period.eq("all")]
    names = list(panel.columns)
    labels = ["Δ spot", "Δlog gaz USD", "Δ charge CH", "Δ stockage UE", "Δ gaz import CH", "Δlog CHF/EUR"]
    matrix, counts = np.eye(len(names)), np.zeros((len(names), len(names)), dtype=int)
    for row in data.itertuples():
        i, j = names.index(row.left), names.index(row.right)
        matrix[i, j] = matrix[j, i] = row.pearson
        counts[i, j] = counts[j, i] = row.pairs
    fig, ax = plt.subplots(figsize=(10, 7))
    im = ax.imshow(matrix, vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set(xticks=range(len(names)), yticks=range(len(names)), xticklabels=labels, yticklabels=labels,
           title="Variations mensuelles · Pearson par paires · corrélation ≠ causalité")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    for i in range(len(names)):
        for j in range(len(names)):
            if i != j:
                ax.text(j, i, f"{matrix[i,j]:.2f}\nn={counts[i,j]}", ha="center", va="center", fontsize=9,
                        color="white" if abs(matrix[i, j]) > .6 else "black")
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="r")
    save(out, "06_market_change_correlations", fig)

    errors = read(out, "entsoe_retrospective_errors")
    annual = errors.loc[errors.dimension.eq("year")]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(annual.bucket, annual.mae_mw, label="MAE (MW)", marker="o")
    axes[0].plot(annual.bucket, annual.bias_mw, label="Biais prévu − réalisé (MW)", marker="o")
    axes[0].set(xlabel="Année", ylabel="MW", title="Archives de charge ENTSO-E")
    axes[0].legend()
    hist = read(out, "entsoe_error_histogram")
    axes[1].bar(hist.left_mw, hist.samples, width=hist.right_mw - hist.left_mw, align="edge", color="#176b87")
    axes[1].set(xlabel="Écart prévu − réalisé (MW)", ylabel="Heures appariées", title="Distribution des écarts")
    fig.suptitle("Comparaison rétrospective · pas une validation opérationnelle point-in-time")
    save(out, "07_entsoe_retrospective_errors", fig)

    mix = read(out, "pronovo_declared_mix_trends")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharex=True)
    for ax, column, label in [(axes[0], 14, "Hydraulique totale"), (axes[1], 15, "Solaire total")]:
        group = mix.loc[mix.source_column.eq(column)]
        ax.plot(group.reporting_year, group.weighted_value, label="Référence fournisseurs pondérée", marker="o")
        ax.plot(group.reporting_year, group.viteos_declared_value, label="Viteos : mix déclaré", marker="o")
        ax.set(title=label, ylabel="Part déclarée (%)", xlabel="Année de déclaration")
        ax.legend(fontsize=8)
    fig.suptitle("Pronovo · le mix déclaré ne décrit ni la production propre ni un portefeuille détenu")
    save(out, "08_declared_supplier_mix", fig)

    retail = read(out, "ofs_retail_annual_profiles")
    fig, ax = plt.subplots(figsize=(10, 4))
    for business_id, label in [("electricity_h4", "Électricité H4"), ("gas_type_2", "Gaz type II")]:
        group = retail.loc[retail.business_id.eq(business_id)]
        ax.plot(group.year, group.average_chf_mwh, label=label, marker="o")
    ax.set(title="Prix moyens nationaux OFS · profils distincts des tarifs Viteos",
           xlabel="Année", ylabel="Moyenne des 12 mois (CHF/MWh)")
    ax.legend()
    save(out, "09_ofs_average_prices", fig)

    acf = read(out, "electricity_autocorrelations")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, column, label in [(axes[0], "ch_final_mwh", "Finale CH"), (axes[1], "ne_consumption_mwh", "Canton NE")]:
        for transform in ("levels", "daily_changes"):
            group = acf.loc[acf.series.eq(column) & acf["transform"].eq(transform)]
            ax.plot(group.lag, group.correlation, marker="o", label=transform)
        ax.set(title=label, xlabel="Retard en jours calendaires", ylabel="Corrélation", xscale="log", ylim=(-1, 1))
        ax.legend()
    fig.suptitle("Autocorrélations descriptives · lacunes conservées · stationnarité non établie")
    save(out, "10_load_autocorrelations", fig)
