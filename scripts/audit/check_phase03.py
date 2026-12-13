"""Recette indépendante des agrégats EDA, de la fenêtre temporelle et du rejeu."""
import argparse
import json
import re
from datetime import UTC, datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from scripts.analysis.phase03 import CONFIG, DATABASE, END, START, input_snapshot
from scripts.ingestion.weather_storage import ROOT, digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, message):
    require(np.allclose(actual, expected, rtol=1e-10, atol=1e-8, equal_nan=True), message)


def table(run, name):
    return pd.read_csv(run / "tables" / f"{name}.csv")


def verify_artifacts(run):
    manifest = json.loads((run / "manifest.json").read_text())
    require(manifest["config"] == CONFIG, "Conventions différentes")
    for path, checksum in manifest["artifacts"].items():
        require(digest(run / path) == checksum, f"Sortie altérée : {path}")
    for path, checksum in manifest["code"].items():
        require(digest(ROOT / path) == checksum, f"Code différent : {path}")
    require(not any("investing" in name for name in manifest["artifacts"]), "Export Investing inattendu")
    for extension in ("png", "svg"):
        require(len(list((run / "figures").glob(f"*.{extension}"))) == 10, "Figures manquantes")
    require("http://" not in (run / "index.html").read_text() and
            "https://" not in (run / "index.html").read_text(), "Ressource distante dans le rapport local")
    return manifest


def validate(run, replay):
    manifest, replay_manifest = verify_artifacts(run), verify_artifacts(replay)
    require(manifest["artifacts"] == replay_manifest["artifacts"], "Sorties du rejeu différentes")
    require(replay_manifest["replay_identical"] is True, "Le second lot n'est pas un rejeu contrôlé")
    summary = json.loads((run / "summary.json").read_text())
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("SET threads=1")
        require(input_snapshot(db) == manifest["inputs"], "Dépendances du catalogue modifiées")
        independent_daily = db.execute("""
            SELECT (period_start AT TIME ZONE 'Europe/Zurich')::DATE AS date,
                   count(*) AS slots,sum(C1)/1000 AS ch_final_mwh,sum(C36)/1000 AS ne_consumption_mwh
            FROM swissgrid_quarter_hour WHERE period_start>=? AND period_start<?
            GROUP BY date ORDER BY date
        """, [START, END]).df()
        daily = table(run, "electricity_daily")
        daily.date = pd.to_datetime(daily.date)
        independent_daily.date = pd.to_datetime(independent_daily.date)
        require(daily.date.equals(independent_daily.date), "Calendrier quotidien différent")
        require(daily.date.min() == pd.Timestamp("2015-01-01") and daily.date.max() == pd.Timestamp("2024-12-31"),
                "Débordement sur les données réservées")
        require(daily.calendar_complete.all(), "Jours Swissgrid incomplets non signalés")
        require(daily.expected_samples.eq(independent_daily.slots).all(), "Nombre de créneaux différent")
        for column in ("ch_final_mwh", "ne_consumption_mwh"):
            close(daily[column], independent_daily[column], "Somme d'énergie quotidienne différente")
        require(daily.hours.eq(23).sum() == 10 and daily.hours.eq(25).sum() == 10,
                "Changements d'heure incorrects")
        hourly = db.execute("""
            SELECT isodow(period_start AT TIME ZONE 'Europe/Zurich')-1 AS weekday,
                   hour(period_start AT TIME ZONE 'Europe/Zurich') AS hour,
                   avg(C36)/250 AS mean_mw,count(C36) AS count
            FROM swissgrid_quarter_hour WHERE period_start>=? AND period_start<?
            GROUP BY weekday,hour ORDER BY weekday,hour
        """, [START, END]).df()
        profile = table(run, "electricity_hourly_profile").query("series=='ne_consumption_mwh'").sort_values(["weekday", "hour"])
        close(profile.mean_mw, hourly.mean_mw, "Profil horaire : conversion kWh/MW incorrecte")
        require(profile["count"].to_list() == hourly["count"].to_list(), "Profil horaire : effectifs différents")
        hourly_pairs = db.execute("""
            WITH pairs AS (
                SELECT a.load_mw AS actual,f.load_mw AS forecast,
                       epoch(a.period_end-a.period_start)/3600 AS hours,
                       f.available_at<=a.period_start AS eligible
                FROM entsoe_actual_load a JOIN entsoe_day_ahead_load f
                ON a.period_start=f.period_start AND a.period_end=f.period_end
                WHERE a.period_start>=? AND a.period_start<?
            )
            SELECT count(*),sum(hours),sum((forecast-actual)*hours)/sum(hours),
                   sum(abs(forecast-actual)*hours)/sum(hours),
                   sqrt(sum(pow(forecast-actual,2)*hours)/sum(hours)),
                   100*sum(abs(forecast-actual)*hours)/sum(abs(actual)*hours),
                   sum((forecast-actual)*hours),count(*) FILTER(WHERE eligible)
            FROM pairs
        """, [START, END]).fetchone()
        stats = summary["entsoe_forecast"]
        close([stats[k] for k in ("pairs", "hours", "bias_mw", "mae_mw", "rmse_mw", "wape_pct",
                                  "signed_energy_error_mwh", "known_before_delivery_pairs")], hourly_pairs,
              "Métriques ENTSO-E différentes du SQL indépendant")
        independent_weather = db.execute("""
            WITH w0 AS (
                SELECT (timestamp AT TIME ZONE 'Europe/Zurich')::DATE AS day,
                       count(*) AS samples,count(temperature_C) AS temperature_samples,avg(temperature_C) AS t
                FROM meteosuisse_hourly WHERE station='NEU' AND timestamp>=? AND timestamp<? GROUP BY day
            ), w AS (
                SELECT * FROM w0 WHERE samples=date_diff('hour',timezone('Europe/Zurich',day::TIMESTAMP),
                          timezone('Europe/Zurich',(day+1)::TIMESTAMP)) AND temperature_samples=samples
            ), e AS (
                SELECT (period_start AT TIME ZONE 'Europe/Zurich')::DATE AS day,avg(C36)/250 AS load
                FROM swissgrid_quarter_hour WHERE period_start>=? AND period_start<? GROUP BY day
            ), pairs AS (SELECT * FROM w JOIN e USING(day)), residuals AS (
                SELECT *,t-avg(t) OVER g AS rt,load-avg(load) OVER g AS rl,count(*) OVER g AS n
                FROM pairs WINDOW g AS (PARTITION BY year(day),month(day),isodow(day))
            )
            SELECT count(*),corr(t,load),corr(rt,rl) FILTER(WHERE n>=3) FROM residuals
        """, [START, END, START, END]).fetchone()
        weather = pd.DataFrame(summary["weather"])
        weather = weather.loc[weather.station.eq("NEU") & weather.target.eq("ne_consumption_mwh")].set_index("method")
        close([weather.loc["levels", "pairs"], weather.loc["levels", "pearson"],
               weather.loc["within_year_month_weekday", "pearson"]], independent_weather,
              "Corrélation météo différente du SQL indépendant")
        spot_expected = db.execute("""
            SELECT date_trunc('month',period_start) AS month,avg(price_eur_mwh) AS mean,count(*) AS samples
            FROM ofen_baseload_daily WHERE period_start<'2025-01-01' GROUP BY month ORDER BY month
        """).df()
        spot = table(run, "spot_monthly")
        close(spot["mean"], spot_expected["mean"], "Moyenne mensuelle spot différente")
        gas = table(run, "gas_europe_monthly_changes")
        date_col = gas.columns[0]
        require(pd.to_datetime(gas.loc[gas.value.notna(), date_col]).min() == pd.Timestamp("2015-04-01"),
                "Références antérieures au régime gaz TTF mélangées")
        panel = table(run, "market_monthly_changes_panel")
        panel.index = pd.to_datetime(panel.pop(panel.columns[0]))
        periods = {"all": panel, "2017_2020": panel.loc["2017":"2020"],
                   "2021_2022": panel.loc["2021":"2022"], "2023_2024": panel.loc["2023":"2024"]}
        for row in table(run, "market_descriptive_correlations").itertuples():
            values = periods[row.period][[row.left, row.right]].dropna()
            require(len(values) == row.pairs, "Effectif de corrélation incorrect")
            expected = np.corrcoef(values.to_numpy().T)[0, 1] if len(values) >= 3 else np.nan
            close(row.pearson, expected, "Corrélation de marché incorrecte")
        viteos_ids = db.execute("SELECT count(DISTINCT supplier_id) FROM pronovo_supplier_annual_mix "
                                "WHERE reporting_year BETWEEN 2015 AND 2024 AND supplier_name ILIKE '%viteos%'").fetchone()[0]
        require(viteos_ids == 1, "Identification de plusieurs fournisseurs Viteos : benchmark ambigu")
        reference_expected = db.execute("""
            SELECT year(period_start) AS year,technology,count(*) AS months,sum(volume_mwh) AS volume,
                   sum(volume_mwh*price_chf_mwh)/nullif(sum(volume_mwh),0) AS weighted
            FROM ofen_reference_prices WHERE frequency='monthly' AND period_start<'2025-01-01'
            GROUP BY year,technology ORDER BY year,technology
        """).df()
        reference = table(run, "ofen_reference_weighted_observed_periods")
        close(reference.observed_volume_mwh, reference_expected.volume, "Volume OFEN compté deux fois")
        close(reference.observed_weighted_price_chf_mwh, reference_expected.weighted, "Pondération OFEN incorrecte")
        require(reference.complete_year.eq(reference.months.eq(12)).all(), "Période OFEN partielle présentée complète")
        require(input_snapshot(db) == manifest["inputs"], "Sources altérées pendant la recette")
    scores = table(run, "electricity_robust_scores")
    require(scores.loc[~scores.reference_qualified, "robust_score"].isna().all(), "MAD nul ou référence insuffisante utilisé")
    require(scores.flag.eq(scores.robust_score.abs().gt(CONFIG["outlier_threshold_mad"])).all(), "Signalement MAD incohérent")
    require(not any(re.search(r"test.*(?:score|metric)", key, re.I) for key in summary), "Score de test inattendu")
    scope = table(run, "source_eligibility")
    require(set(scope.source_id) == {f"SRC-{n:02d}" for n in range(1, 16)}, "Famille de source omise")
    modules = set(",".join(scope.modules).split(","))
    require(modules == {f"M{n:02d}" for n in range(1, 9)}, "Module omis")
    requirements = (ROOT / "docs/02_business_requirements.md").read_text()
    ids = re.findall(r"\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|", requirements)
    require(len(ids) == len(set(ids)) == 69, "Périmètre des exigences modifié")
    return dict(status="passed_with_documented_reservations", inputs_unchanged=True, sources=15, modules=8,
                requirements=69, analysis_window="2015-2024", deterministic_replay=True,
                artifact_count=len(manifest["artifacts"]), tables=len(manifest["tables"]), figures=10,
                independent_checks=["daily_energy_sql", "dst_calendar", "hourly_power_sql", "forecast_metrics_sql",
                                    "weather_calendar_residual_sql", "spot_monthly_sql", "gas_reference_regime",
                                    "pairwise_market_correlations_numpy", "reference_volume_weighting_sql",
                                    "supplier_identity", "mad_flags", "phase_scope", "input_and_output_hashes"],
                report=str(run.relative_to(ROOT)), replay=str(replay.relative_to(ROOT)),
                input_files=len(manifest["inputs"]["files"]), code_unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--replay", type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.run.resolve(), args.replay.resolve())
    target = ROOT / "reports/phase03/validation" / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(parents=True, exist_ok=False)
    result["created_at"] = datetime.now(UTC).isoformat()
    result["checker_sha256"] = digest(Path(__file__))
    (target / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(dict(validation=str((target / "report.json").relative_to(ROOT)), status=result["status"])))


if __name__ == "__main__":
    main()
