"""Calculs exploratoires déterministes, explicites sur les calendriers et unités."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ZONE = ZoneInfo("Europe/Zurich")


def civil_bounds(day):
    start = datetime.combine(day, time(), tzinfo=ZONE)
    end = datetime.combine(day + timedelta(days=1), time(), tzinfo=ZONE)
    return pd.Timestamp(start).tz_convert("UTC"), pd.Timestamp(end).tz_convert("UTC")


def aggregate_daily(frame, columns, *, step_minutes, energy_kwh=False):
    """Somme d'énergies ou moyenne de relevés, jamais une somme de puissances.

    Le calendrier attendu est calculé par jour civil. Une cellule absente rend
    absent l'agrégat de sa variable. Les lignes absentes affectent toute la journée.
    """
    if frame.empty:
        raise ValueError("Série vide")
    data = frame.copy().sort_values("period_start")
    stamps = pd.to_datetime(data["period_start"], utc=True)
    if stamps.duplicated().any():
        raise ValueError("Horodatage dupliqué")
    step = pd.Timedelta(minutes=step_minutes)
    if any((stamp - stamp.normalize()) % step != pd.Timedelta(0) for stamp in stamps):
        raise ValueError("Horodatage hors grille")
    if "period_end" in data:
        ends = pd.to_datetime(data["period_end"], utc=True)
        if not (ends - stamps).eq(step).all():
            raise ValueError("Durée différente du pas attendu")
    data["date"] = stamps.dt.tz_convert(ZONE).dt.date
    data["stamp"] = stamps
    for column in columns:
        data[column] = pd.to_numeric(data[column], errors="raise")
        if np.isinf(data[column]).any():
            raise ValueError("Valeur infinie")
    rows = []
    days = pd.date_range(min(data.date), max(data.date), freq="D")
    groups = {day: group for day, group in data.groupby("date", sort=True)}
    for stamp in days:
        day = stamp.date()
        start, end = civil_bounds(day)
        expected = int((end - start) / step)
        group = groups.get(day)
        count = 0 if group is None else len(group)
        complete = (count == expected and group.stamp.iloc[0] == start
                    and group.stamp.iloc[-1] + step == end)
        row = dict(date=stamp, hours=(end - start).total_seconds() / 3600,
                   expected_samples=expected, samples=count, calendar_complete=complete)
        for column in columns:
            valid = 0 if group is None else int(group[column].notna().sum())
            row[column + "_samples"] = valid
            row[column] = (float(group[column].sum()) / 1000 if energy_kwh
                           else float(group[column].mean())) if complete and valid == expected else np.nan
        rows.append(row)
    return pd.DataFrame(rows).set_index("date")


def calendar_change(series, frequency):
    """Une lacune reste une lacune : aucun retour calculé à travers un trou."""
    values = series.sort_index().asfreq(frequency)
    previous = values.shift(1)
    delta = values - previous
    positive_pair = values.gt(0) & previous.gt(0)
    log_change = pd.Series(np.nan, index=values.index, dtype=float)
    log_change.loc[positive_pair] = np.log(values[positive_pair] / previous[positive_pair])
    return pd.DataFrame(dict(value=values, previous=previous, delta=delta, log_change=log_change))


def lag_correlations(series, lags, *, frequency="D"):
    values = series.sort_index().asfreq(frequency)
    rows = []
    for lag in lags:
        pair = pd.concat([values.rename("current"), values.shift(lag).rename("lagged")], axis=1).dropna()
        rows.append(dict(lag=lag, frequency=frequency, pairs=len(pair),
                         correlation=pair.current.corr(pair.lagged) if len(pair) >= 3 else np.nan))
    return pd.DataFrame(rows)


def pair_correlations(frame):
    rows = []
    for i, left in enumerate(frame.columns):
        for right in frame.columns[i + 1:]:
            pair = frame[[left, right]].dropna()
            nonconstant = len(pair) >= 3 and pair[left].nunique() > 1 and pair[right].nunique() > 1
            rows.append(dict(left=left, right=right, pairs=len(pair),
                             first=None if pair.empty else pair.index.min(),
                             last=None if pair.empty else pair.index.max(),
                             pearson=pair[left].corr(pair[right]) if nonconstant else np.nan,
                             spearman=pair[left].rank().corr(pair[right].rank()) if nonconstant else np.nan))
    return pd.DataFrame(rows)


def weather_association(target, weather):
    """Corrélations descriptives : niveaux, différences et centrage calendaire."""
    pair = pd.concat([target.rename("load_mw"), weather.rename("temperature_c")], axis=1).dropna()
    rows = []
    for method in ("levels", "daily_changes", "within_year_month_weekday"):
        sample = pair.copy()
        if method == "daily_changes":
            sample = sample.asfreq("D").diff().dropna()
        elif method == "within_year_month_weekday":
            keys = [sample.index.year, sample.index.month, sample.index.day_of_week]
            sizes = sample.groupby(keys).transform("size")
            sample = (sample - sample.groupby(keys).transform("mean")).loc[sizes >= 3]
        valid = len(sample) >= 3 and all(sample[c].nunique() > 1 for c in sample)
        rows.append(dict(method=method, pairs=len(sample),
                         pearson=sample.load_mw.corr(sample.temperature_c) if valid else np.nan,
                         spearman=sample.load_mw.rank().corr(sample.temperature_c.rank()) if valid else np.nan))
    return pd.DataFrame(rows)


def forecast_metrics(actual, forecast, duration_hours):
    actual, forecast, duration = map(lambda x: np.asarray(x, dtype=float), (actual, forecast, duration_hours))
    if len(actual) == 0 or not (len(actual) == len(forecast) == len(duration)):
        raise ValueError("Paires de prévisions vides ou de tailles différentes")
    if not all(np.isfinite(v).all() for v in (actual, forecast, duration)) or (duration <= 0).any():
        raise ValueError("Valeur non finie ou durée invalide")
    error = forecast - actual
    denominator = np.sum(np.abs(actual) * duration)
    return dict(pairs=len(actual), hours=float(duration.sum()),
                bias_mw=float(np.average(error, weights=duration)),
                mae_mw=float(np.average(np.abs(error), weights=duration)),
                rmse_mw=float(np.sqrt(np.average(error ** 2, weights=duration))),
                wape_pct=None if denominator == 0 else float(100 * np.sum(np.abs(error) * duration) / denominator),
                signed_energy_error_mwh=float(np.sum(error * duration)))


def seasonal_flags(series, *, training_end="2022-12-31", threshold=6, min_samples=20):
    """Score MAD par mois/jour de semaine, appris uniquement avant training_end."""
    data = series.rename("value").to_frame()
    data["month"], data["weekday"] = data.index.month, data.index.day_of_week
    reference = data.loc[:training_end].dropna(subset=["value"])
    stats = reference.groupby(["month", "weekday"]).value.agg(["median", "size"])
    deviations = reference.join(stats[["median"]], on=["month", "weekday"])
    deviations["deviation"] = (deviations.value - deviations["median"]).abs()
    stats["mad"] = deviations.groupby(["month", "weekday"]).deviation.median()
    result = data.join(stats, on=["month", "weekday"])
    qualified = result["size"].ge(min_samples) & result.mad.gt(0)
    result["robust_score"] = ((result.value - result["median"]) / (1.4826 * result.mad)).where(qualified)
    result["flag"] = result.robust_score.abs().gt(threshold)
    result["reference_qualified"] = qualified
    return result
