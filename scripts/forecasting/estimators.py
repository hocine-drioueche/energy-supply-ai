"""Recettes déterministes et sérialisation transparente, sans chargement pickle."""
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from scripts.analysis.core import ZONE
from scripts.forecasting.features import feature_columns
from scripts.forecasting.protocol import CANDIDATES, SEED


def utc_midnight(day):
    return pd.Timestamp(day).tz_localize(ZONE).tz_convert("UTC")


def prepare_matrix(bundle, frame):
    values = frame[bundle["features"]].to_numpy(dtype=float)
    missing = np.isnan(values)
    filled = np.where(missing, np.array(bundle["fill_values"]), values)
    indicators = missing[:, bundle["weather_indexes"]].astype(float)
    return np.concatenate([filled, indicators], axis=1), indicators.sum(axis=1).astype(int)


def fit_model(name, frame, cutoff, target, horizon):
    if name not in CANDIDATES:
        raise ValueError("Recette inconnue")
    recipe = CANDIDATES[name]
    fit_at = utc_midnight(cutoff)
    training = frame.loc[(frame.index < pd.Timestamp(cutoff)) & frame.history_ready & frame.actual_mw.notna()]
    if len(training) < 365:
        raise ValueError("Apprentissage inférieur à un an de journées qualifiées")
    latest_label_end = training.delivery_end.max()
    if latest_label_end > fit_at:
        raise ValueError("Étiquette d'apprentissage postérieure à la décision")
    bundle = dict(version=1, recipe=name, kind=recipe["kind"], target=target, horizon=horizon,
                  fit_at=fit_at.isoformat(), training_first=training.index.min().date().isoformat(),
                  training_last=training.index.max().date().isoformat(), training_samples=len(training),
                  training_latest_label_end=latest_label_end.isoformat(),
                  status="research_only", source_availability_proven=False,
                  features=[], fill_values=[], weather_indexes=[])
    if recipe["kind"] == "baseline":
        return bundle
    columns = feature_columns(frame, recipe["weather"])
    raw = training[columns].to_numpy(dtype=float)
    fills = [float(np.median(raw[np.isfinite(raw[:,i]),i])) if np.isfinite(raw[:,i]).any() else 0.
             for i in range(len(columns))]
    bundle.update(features=columns, fill_values=fills,
                  weather_indexes=[i for i,c in enumerate(columns) if c.startswith("weather_")])
    matrix, _ = prepare_matrix(bundle, training)
    target_values = training.actual_mw.to_numpy(dtype=float)
    with threadpool_limits(limits=1):
        if recipe["kind"] == "ridge":
            scaler = StandardScaler().fit(matrix)
            model = Ridge(alpha=recipe["alpha"], solver="svd").fit(scaler.transform(matrix), target_values)
            bundle.update(scaler_mean=scaler.mean_.tolist(), scaler_scale=scaler.scale_.tolist(),
                          coefficients=model.coef_.tolist(), intercept=float(model.intercept_))
        else:
            params = {k:v for k,v in recipe.items() if k not in ("kind", "weather")}
            model = lgb.LGBMRegressor(n_estimators=220, learning_rate=.04, random_state=SEED,
                                     n_jobs=1, deterministic=True, force_col_wise=True,
                                     verbosity=-1, **params).fit(matrix, target_values)
            bundle["booster_text"] = model.booster_.model_to_string()
    return bundle


def predict_power(bundle, frame):
    if frame.empty or not frame.history_ready.all():
        raise ValueError("Historique récent insuffisant")
    if not frame.issue_at.ge(pd.Timestamp(bundle["fit_at"])).all():
        raise ValueError("Modèle ajusté après la décision demandée")
    if bundle["kind"] == "baseline":
        column = "load_last_known_mw" if bundle["recipe"] == "persistence" else "load_week_1_mw"
        raw = frame[column].to_numpy(dtype=float)
        missing = np.zeros(len(frame), dtype=int)
    else:
        matrix, missing = prepare_matrix(bundle, frame)
        with threadpool_limits(limits=1):
            if bundle["kind"] == "ridge":
                standardized = (matrix-np.array(bundle["scaler_mean"]))/np.array(bundle["scaler_scale"])
                raw = standardized @ np.array(bundle["coefficients"]) + bundle["intercept"]
            else:
                model = lgb.Booster(model_str=bundle["booster_text"])
                raw = model.predict(matrix, num_threads=1)
    if not np.isfinite(raw).all():
        raise ValueError("Prédiction non finie")
    return np.maximum(raw, 0), missing, raw < 0
