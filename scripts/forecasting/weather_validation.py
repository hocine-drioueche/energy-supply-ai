"""Sélection météo à la décision et ablation chronologique sans promotion."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from scripts.analysis.core import civil_bounds
from scripts.forecasting.features import feature_frame
from scripts.forecasting.metrics import conformal_radius, interval_metrics, point_metrics

HORIZONS = (1, 2, 7)
MINIMUM_DAYS = 180


def decision_features(forecasts):
    """Une capture complète unique par jour, station et modèle ; pas de mélange de versions."""
    columns = ['delivery_date', 'issue_at', 'horizon', 'station', 'model_name', 'capture_id',
               'available_at', 'temperature_forecast_c', 'expected_hours']
    if forecasts.empty:
        return pd.DataFrame(columns=columns)
    frame = forecasts.copy()
    for column in ('valid_at', 'available_at'):
        frame[column] = pd.to_datetime(frame[column], utc=True, errors='raise')
    if frame[['valid_at', 'available_at']].isna().any().any():
        raise ValueError('Horodatage météo absent')
    frame['temperature_2m'] = pd.to_numeric(frame.temperature_2m, errors='raise')
    if np.isinf(frame.temperature_2m).any():
        raise ValueError('Température non finie')
    frame['delivery_date'] = frame.valid_at.dt.tz_convert('Europe/Zurich').dt.date
    rows = []
    for (station, model, capture, day), group in frame.groupby(['station', 'model_name', 'capture_id', 'delivery_date']):
        if group.valid_at.duplicated().any():
            raise ValueError('Doublon météo dans une capture')
        start, end = civil_bounds(day)
        expected = pd.date_range(start, end, freq='h', inclusive='left')
        if (len(group) != len(expected) or not group.valid_at.isin(expected).all()
                or not np.isfinite(group.temperature_2m).all()):
            continue
        available = group.available_at.max()
        for horizon in HORIZONS:
            issue, _ = civil_bounds(day - pd.Timedelta(days=horizon))
            if available <= issue:
                rows.append(dict(delivery_date=str(day), issue_at=issue.isoformat(), horizon=horizon,
                                 station=station, model_name=model, capture_id=capture,
                                 available_at=available.isoformat(),
                                 temperature_forecast_c=float(group.temperature_2m.mean()), expected_hours=len(expected)))
    if not rows:
        return pd.DataFrame(columns=columns)
    result = pd.DataFrame(rows).sort_values(['available_at', 'capture_id'])
    return result.drop_duplicates(['delivery_date', 'horizon', 'station', 'model_name'], keep='last').reset_index(drop=True)


def evaluate_weather(forecasts, observations, features):
    """Scores horaires uniquement pour les captures retenues avant la décision."""
    rows = []
    observed = observations.rename(columns={'timestamp': 'valid_at', 'temperature_C': 'observed_c'}).copy()
    observed['valid_at'] = pd.to_datetime(observed.valid_at, utc=True)
    if observed.duplicated(['station', 'valid_at']).any():
        raise ValueError('Observations météo dupliquées')
    forecast = forecasts.copy()
    forecast['valid_at'] = pd.to_datetime(forecast.valid_at, utc=True)
    models = sorted(forecast.model_name.unique())
    for model in models:
        for station in ('BRL', 'CDF', 'NEU'):
            for horizon in HORIZONS:
                choices = features.loc[features.station.eq(station) & features.horizon.eq(horizon) & features.model_name.eq(model)]
                pairs = []
                complete_days = 0
                for choice in choices.itertuples():
                    start, end = civil_bounds(pd.Timestamp(choice.delivery_date).date())
                    selected = forecast.loc[forecast.station.eq(station) & forecast.capture_id.eq(choice.capture_id)
                                            & forecast.model_name.eq(model) & forecast.valid_at.ge(start) & forecast.valid_at.lt(end)]
                    matched = selected.merge(observed[['station', 'valid_at', 'observed_c']], on=['station', 'valid_at'], validate='one_to_one')
                    matched = matched.dropna(subset=['temperature_2m', 'observed_c'])
                    if len(matched) == choice.expected_hours:
                        complete_days += 1
                    pairs.append(matched)
                matched = pd.concat(pairs, ignore_index=True) if pairs else pd.DataFrame()
                error = matched.temperature_2m - matched.observed_c if len(matched) else pd.Series(dtype=float)
                rows.append(dict(station=station, model_name=model, horizon=horizon,
                                 forecast_days=len(choices), paired_hours=len(error), complete_paired_days=complete_days,
                                 mae_c=error.abs().mean(), rmse_c=np.sqrt((error**2).mean()), bias_c=error.mean(),
                                 status='measured_grid_station_comparison' if len(error) else 'blocked_no_observation_overlap'))
    return pd.DataFrame(rows)


def evaluate_model_contribution(daily, features):
    """Protocole fixe : 60/20/20 chronologique, purge par horizon et calibrage 90 %."""
    rows = []
    models = sorted(features.model_name.unique()) or ['unavailable']
    for model in models:
        for target in ('ch', 'ne'):
            for horizon in HORIZONS:
                base = feature_frame(daily, target, horizon)
                selected = features.loc[features.station.eq('NEU') & features.horizon.eq(horizon) & features.model_name.eq(model)]
                weather = selected.set_index(pd.to_datetime(selected.delivery_date)).temperature_forecast_c
                base['weather_forecast_c'] = weather.reindex(base.index)
                load_columns = [c for c in base if c.startswith(('load_', 'calendar_'))]
                paired = base.loc[base.history_ready].dropna(subset=['actual_mwh', 'weather_forecast_c', *load_columns])
                row = dict(target=target, horizon=horizon, model_name=model, paired_days=len(paired),
                           minimum_days=MINIMUM_DAYS, protocol='chronological_60_20_20_purged_ridge_alpha10_v1',
                           status='blocked_insufficient_paired_history', promotion_allowed=False,
                           load_mae_mwh=None, weather_mae_mwh=None, gain_mae_pct=None,
                           load_bias_mwh=None, weather_bias_mwh=None, weather_coverage90=None,
                           weather_width90_mwh=None, test_days=0)
                if len(paired) >= MINIMUM_DAYS:
                    first, second = int(len(paired)*.6), int(len(paired)*.8)
                    calibration_start, test_start = paired.index[first], paired.index[second]
                    train = paired.loc[paired.index < calibration_start - pd.Timedelta(days=horizon)]
                    calibration = paired.loc[(paired.index >= calibration_start) & (paired.index < test_start - pd.Timedelta(days=horizon))]
                    test = paired.loc[paired.index >= test_start]
                    if len(calibration) < 20 or len(test) < 30:
                        row['status'] = 'blocked_insufficient_temporal_split'
                    else:
                        scores = {}
                        for name, columns in [('load', load_columns), ('weather', [*load_columns, 'weather_forecast_c'])]:
                            candidate = make_pipeline(StandardScaler(), Ridge(alpha=10.))
                            candidate.fit(train[columns], train.actual_mw)
                            predicted = np.maximum(0, candidate.predict(test[columns])) * test.target_hours
                            calibration_error = (np.maximum(0, candidate.predict(calibration[columns])) - calibration.actual_mw).abs()
                            radius = conformal_radius(calibration_error, .9)
                            scores[name] = point_metrics(test.actual_mwh, predicted)
                            row[name + '_mae_mwh'] = scores[name]['mae_mwh']
                            row[name + '_bias_mwh'] = scores[name]['bias_mwh']
                            if name == 'weather':
                                intervals = interval_metrics(test.actual_mwh, np.maximum(0, predicted-radius*test.target_hours),
                                                             predicted+radius*test.target_hours, .9)
                                row.update(weather_coverage90=intervals['empirical_coverage'], weather_width90_mwh=intervals['mean_width_mwh'])
                        ref = scores['load']['mae_mwh']
                        row.update(status='measured_research_only', test_days=len(test),
                                   gain_mae_pct=100*(ref-scores['weather']['mae_mwh'])/ref if ref > 0 else None)
                rows.append(row)
    return pd.DataFrame(rows)
