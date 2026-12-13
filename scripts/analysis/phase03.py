"""EDA locale reproductible : aucune activation de vue et aucun modèle entraîné."""
import argparse
import calendar
import hashlib
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import numpy as np
import pandas as pd

from scripts.analysis.core import (
    ZONE, aggregate_daily, calendar_change, forecast_metrics, lag_correlations,
    pair_correlations, seasonal_flags, weather_association,
)
from scripts.ingestion.weather_storage import ROOT, digest

DATABASE = ROOT / "data/processed/energy_supply.duckdb"
PHASE02_REPORT = ROOT / "reports/phase02/completion/20261213T150429739154Z/report.json"
START = datetime(2015, 1, 1, tzinfo=ZONE)
END = datetime(2025, 1, 1, tzinfo=ZONE)
GRID_COLUMNS = {"C1": "ch_final_mwh", "C2": "ch_production_mwh", "C3": "ch_total_mwh",
                "C19": "ch_import_mwh", "C20": "ch_export_mwh",
                "C35": "ne_production_mwh", "C36": "ne_consumption_mwh"}
MONTHS = pd.date_range("2015-01-01", "2024-12-01", freq="MS")
CONFIG = dict(exploration_start="2015-01-01", exploration_end_exclusive="2025-01-01",
              civil_timezone="Europe/Zurich", training_end="2022-12-31",
              validation_start="2023-01-01", validation_end="2024-12-31",
              proposed_test_year=2025, test_is_strictly_blind=False,
              source_availability="Retrospective unless proven by capture; no operational backtest",
              investing_analysis=False, outlier_threshold_mad=6, imputation=False)


def json_default(value):
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def clean_json(value):
    if isinstance(value, dict):
        return {key: clean_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean_json(item) for item in value]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None
    return value


def write_json(path, value):
    path.write_text(json.dumps(clean_json(value), ensure_ascii=False, indent=2,
                               default=json_default, allow_nan=False) + "\n")


class Outputs:
    def __init__(self, path):
        self.path = path
        self.tables = {}
        (path / "tables").mkdir()
        (path / "figures").mkdir()

    def table(self, name, frame, *, index=False):
        if name in self.tables:
            raise ValueError(f"Sortie déjà écrite : {name}")
        target = self.path / "tables" / f"{name}.csv"
        frame.to_csv(target, index=index, float_format="%.12g", lineterminator="\n")
        self.tables[name] = dict(rows=len(frame), columns=list(frame.columns))


def input_snapshot(db):
    """Empreintes des dépendances du catalogue, sans relire les bruts déjà audités."""
    views = dict(db.execute("SELECT view_name,sql FROM duckdb_views() WHERE NOT internal ORDER BY view_name").fetchall())
    files = {DATABASE, PHASE02_REPORT}
    for sql in views.values():
        for token in re.findall(r"'((?:[^']|'')*)'", sql):
            token = token.replace("''", "'")
            candidate = Path(token)
            if candidate.is_file():
                files.add(candidate.resolve())
    return dict(view_definitions_sha256=hashlib.sha256(json.dumps(views, sort_keys=True).encode()).hexdigest(),
                files={str(p.relative_to(ROOT)): digest(p) for p in sorted(files)},
                phase02_status=json.loads(PHASE02_REPORT.read_text())["status"])


def monthly_power(daily, column):
    rows = []
    for month, group in daily.groupby(pd.Grouper(freq="MS")):
        expected = calendar.monthrange(month.year, month.month)[1]
        complete = len(group) == expected and group[column].notna().all()
        rows.append(dict(period_start=month, days=len(group), expected_days=expected,
                         complete=complete, energy_mwh=group[column].sum() if complete else np.nan,
                         mean_mw=group[column].sum() / group.hours.sum() if complete else np.nan))
    return pd.DataFrame(rows).set_index("period_start")


def electricity(db, out):
    columns = ",".join(GRID_COLUMNS)
    frame = db.execute(f"SELECT period_start,period_end,{columns} FROM swissgrid_quarter_hour "
                       "WHERE period_start>=? AND period_start<? ORDER BY period_start", [START, END]).df()
    for row in db.execute("SELECT DISTINCT \"column\",unit FROM swissgrid_dictionary").fetchall():
        if row[0] in GRID_COLUMNS and row[1] != "kWh":
            raise ValueError("Unité Swissgrid inattendue")
    daily = aggregate_daily(frame, list(GRID_COLUMNS), step_minutes=15, energy_kwh=True).rename(columns=GRID_COLUMNS)
    out.table("electricity_daily", daily, index=True)
    annual, profiles, autocorrelations, anomalies, diagnostics = [], [], [], [], []
    monthly = {}
    for column in GRID_COLUMNS.values():
        for year, group in daily.groupby(daily.index.year):
            complete = len(group) == (366 if calendar.isleap(year) else 365) and group[column].notna().all()
            annual.append(dict(series=column, year=year, days=len(group), complete=complete,
                               energy_mwh=group[column].sum() if complete else np.nan,
                               mean_mw=group[column].sum() / group.hours.sum() if complete else np.nan))
        monthly[column] = monthly_power(daily, column)
        for dimension, keys in [("month", daily.index.month), ("weekday", daily.index.day_of_week)]:
            for key, group in daily.loc[daily[column].notna()].groupby(keys[daily[column].notna()]):
                profiles.append(dict(series=column, dimension=dimension, bucket=int(key),
                                     mean_mw=group[column].sum() / group.hours.sum(), days=len(group)))
        if column in ("ch_final_mwh", "ne_consumption_mwh"):
            power = daily[column] / daily.hours
            for transform, values in [("levels", power), ("daily_changes", calendar_change(power, "D").delta)]:
                acf = lag_correlations(values, [1, 2, 7, 14, 28, 364])
                acf["series"], acf["transform"] = column, transform
                autocorrelations.append(acf)
            flags = seasonal_flags(power)
            flags["series"] = column
            anomalies.append(flags.reset_index())
            valid = daily.loc[daily[column].notna()]
            winter = valid.loc[valid.index.month.isin([12, 1, 2])]
            summer = valid.loc[valid.index.month.isin([6, 7, 8])]
            weekdays = valid.loc[valid.index.day_of_week < 5]
            weekends = valid.loc[valid.index.day_of_week >= 5]
            mean = lambda group: group[column].sum() / group.hours.sum()
            diagnostics.append(dict(series=column, winter_mean_mw=mean(winter), summer_mean_mw=mean(summer),
                                    winter_vs_summer_pct=100 * (mean(winter) / mean(summer) - 1),
                                    weekday_mean_mw=mean(weekdays), weekend_mean_mw=mean(weekends),
                                    weekend_vs_weekday_pct=100 * (mean(weekends) / mean(weekdays) - 1),
                                    complete_days=len(valid)))
    annual = pd.DataFrame(annual)
    out.table("electricity_annual", annual)
    out.table("electricity_profiles", pd.DataFrame(profiles))
    out.table("electricity_calendar_diagnostics", pd.DataFrame(diagnostics))
    out.table("electricity_autocorrelations", pd.concat(autocorrelations, ignore_index=True))
    out.table("electricity_robust_scores", pd.concat(anomalies, ignore_index=True))
    raw_local = pd.to_datetime(frame.period_start, utc=True).dt.tz_convert(ZONE)
    frame["weekday"], frame["hour"] = raw_local.dt.day_of_week, raw_local.dt.hour
    hourly = []
    for native, column in [("C1", "ch_final_mwh"), ("C36", "ne_consumption_mwh")]:
        profile = frame.groupby(["weekday", "hour"])[native].agg(["sum", "count"])
        profile["mean_mw"] = profile["sum"] / 1000 / (profile["count"] * .25)
        profile["series"] = column
        hourly.append(profile.reset_index().drop(columns="sum"))
    out.table("electricity_hourly_profile", pd.concat(hourly, ignore_index=True))
    summary = dict(days=len(daily), dst_23_hour_days=int(daily.hours.eq(23).sum()),
                   dst_25_hour_days=int(daily.hours.eq(25).sum()),
                   incomplete_days=int((~daily.calendar_complete).sum()),
                   series=annual.to_dict("records"),
                   calendar_diagnostics=diagnostics,
                   robust_flags={c: int(f.flag.sum()) for c, f in pd.concat(anomalies).groupby("series")})
    return daily, monthly, summary


def weather(db, out, daily):
    frame = db.execute("SELECT station,timestamp AS period_start,temperature_C,rayonnement_Wm2 "
                       "FROM meteosuisse_hourly WHERE timestamp>=? AND timestamp<? ORDER BY station,timestamp",
                       [START, END]).df()
    daily_frames, associations = [], []
    for station, group in frame.groupby("station", sort=True):
        aggregate = aggregate_daily(group, ["temperature_C", "rayonnement_Wm2"], step_minutes=60)
        aggregate["station"] = station
        daily_frames.append(aggregate.reset_index())
        for column in ["ch_final_mwh", "ne_consumption_mwh"]:
            result = weather_association(daily[column] / daily.hours, aggregate.temperature_C)
            result["station"], result["target"] = station, column
            result["scope"] = "CH_target_with_regional_proxy" if column.startswith("ch_") else "NE_target_with_station_proxy"
            associations.append(result)
    joined = pd.concat(daily_frames, ignore_index=True)
    result = pd.concat(associations, ignore_index=True)
    out.table("weather_daily_samples", joined)
    out.table("weather_load_associations", result)
    summary = joined.groupby("station").agg(days=("date", "size"),
                                               complete_temperature_days=("temperature_C", "count"))
    out.table("weather_sample_coverage", summary, index=True)
    return joined, result.to_dict("records")


def forecasts(db, out):
    frame = db.execute("""
        SELECT a.period_start,a.period_end,a.load_mw AS actual_mw,
               f.load_mw AS forecast_mw,f.available_at AS forecast_available_at
        FROM entsoe_actual_load a JOIN entsoe_day_ahead_load f
          ON a.period_start=f.period_start AND a.period_end=f.period_end
        WHERE a.period_start>=? AND a.period_start<? ORDER BY a.period_start
    """, [START, END]).df()
    if frame.period_start.duplicated().any():
        raise ValueError("Appariement ENTSO-E plusieurs à plusieurs")
    frame["duration_hours"] = (frame.period_end - frame.period_start).dt.total_seconds() / 3600
    frame["error_mw"] = frame.forecast_mw - frame.actual_mw
    local = pd.to_datetime(frame.period_start, utc=True).dt.tz_convert(ZONE)
    frame["year"], frame["month"], frame["hour"] = local.dt.year, local.dt.month, local.dt.hour
    rows = []
    for dimension in ("year", "month", "hour"):
        for key, group in frame.groupby(dimension, sort=True):
            rows.append(dict(dimension=dimension, bucket=int(key),
                             **forecast_metrics(group.actual_mw, group.forecast_mw, group.duration_hours)))
    out.table("entsoe_retrospective_errors", pd.DataFrame(rows))
    # Histogramme des écarts, sans export de tout l'historique déjà au catalogue.
    counts, edges = np.histogram(frame.error_mw, bins=50)
    out.table("entsoe_error_histogram", pd.DataFrame(dict(left_mw=edges[:-1], right_mw=edges[1:], samples=counts)))
    summary = forecast_metrics(frame.actual_mw, frame.forecast_mw, frame.duration_hours)
    summary.update(known_before_delivery_pairs=int(frame.forecast_available_at.le(frame.period_start).sum()),
                   interpretation="Forecast minus actual; retrospective archive comparison, not operational validation")
    return summary


def complete_monthly_mean(frame, date_column, value_column):
    frame = frame.copy()
    frame[date_column] = pd.to_datetime(frame[date_column])
    series = frame.set_index(date_column)[value_column].sort_index().astype(float)
    if series.index.duplicated().any():
        raise ValueError("Date quotidienne dupliquée")
    rows = []
    for month, group in series.groupby(pd.Grouper(freq="MS")):
        expected = calendar.monthrange(month.year, month.month)[1]
        complete = len(group) == expected and group.notna().all()
        rows.append(dict(period_start=month, mean=group.mean() if complete else np.nan,
                         last=group.iloc[-1] if complete else np.nan, samples=len(group), complete=complete))
    return pd.DataFrame(rows).set_index("period_start")


def markets(db, out, monthly_load):
    spot = db.execute("SELECT period_start,price_eur_mwh::DOUBLE AS price FROM ofen_baseload_daily "
                      "WHERE period_start>='2015-01-01' AND period_start<'2025-01-01' ORDER BY period_start").df()
    spot.period_start = pd.to_datetime(spot.period_start)
    changes = calendar_change(spot.set_index("period_start").price, "D")
    out.table("spot_daily_changes", changes, index=True)
    spot_monthly = complete_monthly_mean(spot, "period_start", "price")
    out.table("spot_monthly", spot_monthly, index=True)
    annual = []
    for year, group in spot.groupby(spot.period_start.dt.year):
        values = group.price
        increments = changes.loc[str(year), "delta"].dropna()
        annual.append(dict(year=year, days=len(values), mean_eur_mwh=values.mean(), median_eur_mwh=values.median(),
                           q05_eur_mwh=values.quantile(.05), q95_eur_mwh=values.quantile(.95),
                           min_eur_mwh=values.min(), max_eur_mwh=values.max(),
                           nonpositive_days=int(values.le(0).sum()), daily_change_std_eur_mwh=increments.std(ddof=1)))
    out.table("spot_annual_distribution", pd.DataFrame(annual))
    wb = db.execute("""
        SELECT period_start,series_name,value,unit_raw FROM world_bank_monthly
        WHERE period_start>='2015-01-01' AND period_start<'2025-01-01'
          AND series_name IN ('Natural gas, Europe','Natural gas, US','Crude oil, Brent','Energy')
        ORDER BY period_start,series_name
    """).df()
    wb.period_start = pd.to_datetime(wb.period_start)
    wb_panel = wb.pivot(index="period_start", columns="series_name", values="value").reindex(MONTHS)
    # La référence gaz antérieure à avril 2015 n'est pas le même régime TTF.
    wb_panel.loc[wb_panel.index < "2015-04-01", "Natural gas, Europe"] = np.nan
    out.table("world_bank_context_monthly", wb_panel, index=True)
    gas_changes = calendar_change(wb_panel["Natural gas, Europe"], "MS")
    out.table("gas_europe_monthly_changes", gas_changes, index=True)
    gas_imports = db.execute("SELECT period_start,published_net_gwh::DOUBLE AS net_import_gwh FROM ofen_gas_net_import_monthly "
                             "WHERE period_start>='2015-01-01' AND period_start<'2025-01-01' ORDER BY period_start").df()
    gas_imports.period_start = pd.to_datetime(gas_imports.period_start)
    out.table("gas_net_import_monthly", gas_imports)
    season = gas_imports.groupby(gas_imports.period_start.dt.month).net_import_gwh.agg(["mean", "median", "size"])
    out.table("gas_import_month_profile", season, index=True)
    storage = db.execute("SELECT observation_date,fill_percent::DOUBLE AS fill_percent FROM ofen_gas_storage_daily "
                         "WHERE geography='EU' AND observation_date>='2015-01-01' AND observation_date<'2025-01-01' "
                         "ORDER BY observation_date").df()
    storage_monthly = complete_monthly_mean(storage, "observation_date", "fill_percent")
    out.table("gas_storage_eu_monthly", storage_monthly, index=True)
    # Les observations mensuelles BNS n'impliquent aucune disponibilité au début du mois.
    snb = db.execute("SELECT *,reference_date AS period_start FROM snb_fx "
                     "WHERE reference_date>='2015-01-01' AND reference_date<'2025-01-01'").df()
    fx_monthly = snb.loc[snb.series_key.eq("M0_EUR1")].copy() if "series_key" in snb else pd.DataFrame()
    panel = pd.DataFrame(index=MONTHS)
    panel["spot_monthly_delta_eur_mwh"] = calendar_change(spot_monthly["mean"], "MS").delta
    panel["gas_europe_monthly_log_change_usd"] = gas_changes.log_change
    panel["ch_mean_load_delta_mw"] = calendar_change(monthly_load["ch_final_mwh"].mean_mw, "MS").delta
    panel["eu_storage_end_month_change_pp"] = calendar_change(storage_monthly["last"], "MS").delta
    panel["ch_gas_net_import_change_gwh"] = calendar_change(gas_imports.set_index("period_start").net_import_gwh, "MS").delta
    if not fx_monthly.empty:
        fx_monthly["period_start"] = pd.to_datetime(fx_monthly.period_start)
        fx_monthly = fx_monthly.set_index("period_start").sort_index()
        out.table("snb_monthly_eur_context", fx_monthly[["rate", "unit", "method_period"]], index=True)
        changes_fx = calendar_change(fx_monthly.rate.astype(float), "MS").log_change
        same_method = fx_monthly.method_period.eq(fx_monthly.method_period.shift(1))
        panel["chf_per_eur_monthly_log_change"] = changes_fx.where(same_method)
    out.table("market_monthly_changes_panel", panel, index=True)
    correlations = []
    for period, group in [("all", panel), ("2017_2020", panel.loc["2017":"2020"]),
                          ("2021_2022", panel.loc["2021":"2022"]), ("2023_2024", panel.loc["2023":"2024"])]:
        result = pair_correlations(group)
        result["period"] = period
        correlations.append(result)
    out.table("market_descriptive_correlations", pd.concat(correlations, ignore_index=True))
    flows = db.execute("""
        SELECT observation_date, published_net_gwh::DOUBLE AS published_net_gwh,
               calculated_net_gwh::DOUBLE AS calculated_net_gwh
        FROM ofen_electricity_balance_daily
        WHERE observation_date>='2015-01-01' AND observation_date<'2025-01-01'
        ORDER BY observation_date
    """).df()
    flows.observation_date = pd.to_datetime(flows.observation_date)
    flow_month = complete_monthly_mean(flows, "observation_date", "published_net_gwh")
    flow_month["net_import_gwh"] = flow_month["mean"] * flow_month.index.days_in_month
    out.table("electricity_net_import_monthly", flow_month, index=True)
    summary = dict(spot_years=annual, spot_nonpositive_days=int(spot.price.le(0).sum()),
                   gas_europe_start=wb_panel["Natural gas, Europe"].first_valid_index().date().isoformat(),
                   nonpositive_spot_log_returns="Excluded; absolute changes used instead",
                   market_correlations="Pairwise, with sample counts and subperiods; descriptive, not causal",
                   gas_import_target="National net imports, not final gas consumption")
    return panel, summary


def complements(db, out):
    retail = db.execute("""
        SELECT business_id,unit,year(period_start) AS year,count(*) AS months,
               count(value) AS numeric_months,avg(value) AS average_source_value,
               avg(price_chf_mwh) AS average_chf_mwh
        FROM ofs_monthly_energy_prices WHERE period_start<'2025-01-01'
        GROUP BY business_id,unit,year(period_start) ORDER BY business_id,year
    """).df()
    retail.loc[retail.numeric_months.ne(12), ["average_source_value", "average_chf_mwh"]] = np.nan
    out.table("ofs_retail_annual_profiles", retail)
    indices = db.execute("""
        SELECT business_id,index_base,year(period_start) AS year,count(value) AS numeric_months,
               avg(value) AS mean_index FROM ofs_energy_indices WHERE period_start<'2025-01-01'
        GROUP BY business_id,index_base,year(period_start) ORDER BY business_id,year
    """).df()
    indices.loc[indices.numeric_months.ne(12), "mean_index"] = np.nan
    out.table("ofs_index_annual_profiles", indices)
    reference = db.execute("""
        SELECT technology,period_start,volume_mwh,price_chf_mwh::DOUBLE AS price_chf_mwh
        FROM ofen_reference_prices WHERE frequency='monthly' AND period_start<'2025-01-01'
        ORDER BY period_start,technology
    """).df()
    out.table("ofen_reference_monthly", reference)
    reference["year"] = pd.to_datetime(reference.period_start).dt.year
    weighted_reference = []
    for (year, technology), group in reference.groupby(["year", "technology"], sort=True):
        volume = group.volume_mwh.sum()
        weighted_reference.append(dict(year=int(year), technology=technology, months=len(group),
                                       complete_year=len(group) == 12, observed_volume_mwh=int(volume),
                                       observed_weighted_price_chf_mwh=(group.volume_mwh * group.price_chf_mwh).sum() / volume
                                       if volume else np.nan))
    out.table("ofen_reference_weighted_observed_periods", pd.DataFrame(weighted_reference))
    mixes = db.execute("""
        SELECT reporting_year,source_column,indicator_raw,unit,
               count(*) AS suppliers_total,
               count(*) FILTER(WHERE value IS NOT NULL AND isfinite(value) AND delivered_kwh>0) AS suppliers_used,
               sum(delivered_kwh) FILTER(WHERE delivered_kwh>0) AS delivered_denominator_kwh,
               sum(delivered_kwh) FILTER(WHERE value IS NOT NULL AND isfinite(value) AND delivered_kwh>0) AS used_denominator_kwh,
               sum(value*delivered_kwh) FILTER(WHERE value IS NOT NULL AND isfinite(value) AND delivered_kwh>0)
                   / nullif(sum(delivered_kwh) FILTER(WHERE value IS NOT NULL AND isfinite(value) AND delivered_kwh>0),0) AS weighted_value,
               max(value) FILTER(WHERE supplier_name ILIKE '%viteos%') AS viteos_declared_value
        FROM pronovo_supplier_indicators WHERE reporting_year BETWEEN 2015 AND 2024
        GROUP BY reporting_year,source_column,indicator_raw,unit ORDER BY reporting_year,source_column
    """).df()
    mixes["volume_coverage_pct"] = 100 * mixes.used_denominator_kwh / mixes.delivered_denominator_kwh
    out.table("pronovo_declared_mix_trends", mixes)
    documents = db.execute("""
        SELECT source_id,count(DISTINCT raw_path) AS documents,count(*) AS pages,
               count(*) FILTER(WHERE empty_text) AS pages_without_text
        FROM source_document_pages GROUP BY source_id ORDER BY source_id
    """).df()
    out.table("document_corpus_coverage", documents)
    return dict(retail_series=int(retail.business_id.nunique()),
                mix_years=sorted(int(y) for y in mixes.reporting_year.unique()),
                documentary_sources=documents.to_dict("records"),
                supplier_comparison="Published supplier mix; national weighted reference includes Viteos, not independent",
                tariffs="Pages archived; effective dates and billing components unqualified",
                guarantees_of_origin="2025 cohorts outside exploration window; no position inferred")


def build(output, *, replay_from=None):
    out = Outputs(output)
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("SET threads=1")
        db.execute("SET memory_limit='1GB'")
        before = input_snapshot(db)
        if replay_from:
            expected = json.loads((replay_from / "manifest.json").read_text())
            if expected["inputs"] != before or expected["config"] != CONFIG:
                raise ValueError("Entrées ou conventions différentes du lot à rejouer")
        daily, monthly, electricity_summary = electricity(db, out)
        weather_daily, weather_summary = weather(db, out, daily)
        forecast_summary = forecasts(db, out)
        panel, market_summary = markets(db, out, monthly)
        complement_summary = complements(db, out)
        if input_snapshot(db) != before:
            raise ValueError("Une dépendance du catalogue a changé pendant l'analyse")
    summary = dict(config=CONFIG, electricity=electricity_summary, weather=weather_summary,
                   entsoe_forecast=forecast_summary, markets=market_summary, complements=complement_summary)
    write_json(output / "summary.json", summary)
    write_json(output / "analysis_contract.json", CONFIG)
    from scripts.analysis.figures import generate
    generate(out, daily, monthly, weather_daily, panel)
    from scripts.analysis.report import write_report
    write_report(out, summary)
    artifacts = {str(p.relative_to(output)): digest(p) for p in sorted(output.rglob("*")) if p.is_file()}
    if replay_from:
        expected = json.loads((replay_from / "manifest.json").read_text())
        if artifacts != expected["artifacts"]:
            different = sorted(set(artifacts) | set(expected["artifacts"]))
            different = [p for p in different if artifacts.get(p) != expected["artifacts"].get(p)]
            raise ValueError(f"Rejeu différent : {different}")
    write_json(output / "manifest.json", dict(created_at=datetime.now(UTC).isoformat(), inputs=before,
               config=CONFIG, tables=out.tables, artifacts=artifacts, replay_identical=bool(replay_from),
               code={str(p.relative_to(ROOT)): digest(p) for p in sorted((ROOT / "scripts/analysis").glob("*.py"))}))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-from", type=Path)
    args = parser.parse_args()
    root = ROOT / "reports/phase03"
    root.mkdir(exist_ok=True, parents=True)
    target = root / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    # Un lot incomplet n'apparaît jamais sous un nom de livraison finale.
    with TemporaryDirectory(prefix=".building-", dir=root) as temporary:
        summary = build(Path(temporary), replay_from=args.replay_from)
        os.rename(temporary, target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)), status="completed",
                          replay_identical=bool(args.replay_from), electricity_days=summary["electricity"]["days"])))


if __name__ == "__main__":
    main()
