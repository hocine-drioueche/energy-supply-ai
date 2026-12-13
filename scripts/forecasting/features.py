"""Agrégations et caractéristiques directes, sans données postérieures à la décision."""
from datetime import datetime

import duckdb
import numpy as np
import pandas as pd

from scripts.analysis.core import ZONE, aggregate_daily, civil_bounds
from scripts.analysis.phase03 import DATABASE, START, input_snapshot
from scripts.forecasting.protocol import HORIZONS, TARGETS


def load_daily_data():
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("SET threads=1")
        before = input_snapshot(db)
        grid = db.execute("SELECT period_start,period_end,C36,C1 FROM swissgrid_quarter_hour "
                          "WHERE period_start>=? ORDER BY period_start", [START]).df()
        daily = aggregate_daily(grid, list(TARGETS.values()), step_minutes=15, energy_kwh=True)
        data = daily[["hours", "C36", "C1"]].rename(columns={"C36": "ne_mwh", "C1": "ch_mwh"})
        for column in ("ne_mwh", "ch_mwh"):
            if data[column].dropna().lt(0).any():
                raise ValueError("Cible de consommation signée : qualification nécessaire")
        weather = db.execute("SELECT station,timestamp AS period_start,temperature_C FROM meteosuisse_hourly "
                             "WHERE timestamp>=? ORDER BY station,timestamp", [START]).df()
        for station, group in weather.groupby("station", sort=True):
            temperature = aggregate_daily(group, ["temperature_C"], step_minutes=60).temperature_C
            data[f"temperature_{station.lower()}"] = temperature.reindex(data.index)
        if input_snapshot(db) != before:
            raise ValueError("Entrées modifiées pendant l'agrégation")
    data.index.name = "delivery_date"
    return data, before


def local_midnights(index):
    return pd.DatetimeIndex(index).tz_localize(ZONE).tz_convert("UTC")


def feature_frame(daily, target, horizon, *, through=None):
    if target not in TARGETS or horizon not in HORIZONS:
        raise ValueError("Cible ou horizon non qualifié")
    if daily.index.duplicated().any() or not daily.index.is_monotonic_increasing:
        raise ValueError("Calendrier dupliqué ou désordonné")
    last = max(daily.index.max(), pd.Timestamp(through)) if through is not None else daily.index.max()
    index = pd.date_range(daily.index.min(), last, freq="D", name="delivery_date")
    data = daily.reindex(index)
    frame = pd.DataFrame(index=index)
    hours = pd.Series([(civil_bounds(day.date())[1] - civil_bounds(day.date())[0]).total_seconds()/3600
                       for day in index], index=index)
    frame["target_hours"] = hours
    frame["actual_mwh"] = data[target + "_mwh"]
    frame["actual_mw"] = frame.actual_mwh / hours
    frame["issue_at"] = local_midnights(index - pd.Timedelta(days=horizon))
    frame["delivery_start"] = local_midnights(index)
    frame["delivery_end"] = local_midnights(index + pd.Timedelta(days=1))
    frame["latest_source_day"] = index - pd.Timedelta(days=horizon + 1)
    frame["latest_source_end"] = frame.issue_at
    frame["calendar_hours"] = hours
    frame["calendar_month"] = index.month
    frame["calendar_day_of_month"] = index.day
    frame["calendar_trend_years"] = (index - pd.Timestamp("2015-01-01")).days / 365.2425
    for day in range(7):
        frame[f"calendar_weekday_{day}"] = (index.day_of_week == day).astype(float)
    for harmonic in (1, 2, 3):
        angle = 2*np.pi*harmonic*(index.day_of_year-1)/365.2425
        frame[f"calendar_sin_{harmonic}"] = np.sin(angle)
        frame[f"calendar_cos_{harmonic}"] = np.cos(angle)
    power = data[target + "_mwh"] / hours
    last_known = power.shift(horizon + 1)
    frame["load_last_known_mw"] = last_known
    weekly_lag = 7 * (horizon // 7 + 1)
    for offset in range(4):
        lag = weekly_lag + 7*offset
        frame[f"load_week_{offset+1}_mw"] = power.shift(lag)
    frame["load_mean7_mw"] = last_known.rolling(7, min_periods=7).mean()
    frame["load_mean28_mw"] = last_known.rolling(28, min_periods=28).mean()
    frame["load_last_change_mw"] = last_known - power.shift(horizon + 2)
    for column in sorted(c for c in data if c.startswith("temperature_")):
        past = data[column].shift(horizon + 1)
        name = column.removeprefix("temperature_")
        frame[f"weather_{name}_last_c"] = past
        frame[f"weather_{name}_mean7_c"] = past.rolling(7, min_periods=7).mean()
    required = [c for c in frame if c.startswith("load_")]
    frame["history_ready"] = frame[required].notna().all(axis=1)
    frame["elapsed_lead_hours"] = (frame.delivery_start - frame.issue_at).dt.total_seconds()/3600
    if np.isinf(frame.select_dtypes(include="number")).any().any():
        raise ValueError("Caractéristique infinie")
    return frame


def feature_columns(frame, weather):
    return [c for c in frame if c.startswith(("calendar_", "load_")) or (weather and c.startswith("weather_"))]
