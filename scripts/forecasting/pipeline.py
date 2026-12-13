"""Sélection chronologique, modèle gelé, calibrage purgé et test séparé."""
import hashlib
import json

import numpy as np
import pandas as pd

from scripts.analysis.phase03 import Outputs, write_json
from scripts.forecasting.estimators import fit_model, predict_power, utc_midnight
from scripts.forecasting.features import feature_frame
from scripts.forecasting.metrics import bounds, conformal_radius, interval_metrics, point_metrics
from scripts.forecasting.protocol import CANDIDATES, HORIZONS, LEVELS, TARGETS, boundaries


def model_digest(bundle):
    return hashlib.sha256(json.dumps(bundle, sort_keys=True, allow_nan=False).encode()).hexdigest()


def select_period(frame, start, end):
    return frame.loc[(frame.index >= pd.Timestamp(start)) & (frame.index < pd.Timestamp(end)) &
                     frame.history_ready & frame.actual_mwh.notna()]


def predictions(bundle, frame, phase):
    power, imputed, clipped = predict_power(bundle, frame)
    columns = ["issue_at", "delivery_start", "delivery_end", "latest_source_day", "latest_source_end",
               "target_hours", "elapsed_lead_hours", "actual_mwh"]
    result = frame[columns].copy()
    result["predicted_mwh"] = power * frame.target_hours
    result["target"] = bundle["target"]
    result["horizon"] = bundle["horizon"]
    result["recipe"] = bundle["recipe"]
    result["phase"] = phase
    result["fit_at"] = bundle["fit_at"]
    result["training_latest_label_end"] = bundle["training_latest_label_end"]
    result["training_samples"] = bundle["training_samples"]
    result["weather_imputed_features"] = imputed
    result["point_clipped"] = clipped
    result["model_sha256"] = model_digest(bundle)
    return result.reset_index()


def fit_ledger(bundle):
    return {k:bundle[k] for k in ("recipe", "kind", "target", "horizon", "fit_at", "training_first",
                                 "training_last", "training_samples", "training_latest_label_end")} | {
                                     "model_sha256": model_digest(bundle), "features": len(bundle["features"])}


def calibrate(bundle, frame, start, end):
    sample = select_period(frame, start, end)
    result = predictions(bundle, sample, "calibration")
    errors = (result.actual_mwh - result.predicted_mwh) / result.target_hours
    ready = utc_midnight(end)
    latest = sample.delivery_end.max()
    if latest > ready:
        raise ValueError("Résidu de calibrage non disponible au gel de l'intervalle")
    calibration = dict(start=pd.Timestamp(start).date().isoformat(), end_exclusive=pd.Timestamp(end).date().isoformat(),
                       samples=len(sample), latest_label_end=latest.isoformat(), ready_at=ready.isoformat(),
                       radii_mw={str(level):conformal_radius(errors, level) for level in LEVELS},
                       interpretation="Empirical temporal coverage; no exchangeability guarantee")
    return calibration, result


def with_intervals(frame, calibration):
    result = frame.copy()
    if not pd.to_datetime(result.issue_at, utc=True).ge(pd.Timestamp(calibration["ready_at"])).all():
        raise ValueError("Intervalle calibré avec des résultats postérieurs à la décision")
    for level in LEVELS:
        suffix = int(round(100*level))
        lower, upper = bounds(result.predicted_mwh, result.target_hours, calibration["radii_mw"][str(level)])
        result[f"lower_{suffix}_mwh"], result[f"upper_{suffix}_mwh"] = lower, upper
    result["interval_ready_at"] = calibration["ready_at"]
    result["calibration_latest_label_end"] = calibration["latest_label_end"]
    return result


def score_groups(frame, include_intervals=False, dimensions=("phase", "target", "horizon", "recipe")):
    rows = []
    for keys, group in frame.groupby(list(dimensions), sort=True):
        row = dict(zip(dimensions, keys))
        row.update(point_metrics(group.actual_mwh, group.predicted_mwh))
        if include_intervals:
            for level in LEVELS:
                suffix = int(round(100*level))
                stats = interval_metrics(group.actual_mwh, group[f"lower_{suffix}_mwh"], group[f"upper_{suffix}_mwh"], level)
                row.update({f"{name}_{suffix}":value for name,value in stats.items() if name != "samples"})
        rows.append(row)
    return pd.DataFrame(rows)


def save_bundle(out, bundle, calibration, family):
    name = f"{bundle['target']}_h{bundle['horizon']}_{bundle['recipe']}"
    directory = out.path / "models" / family
    directory.mkdir(exist_ok=True, parents=True)
    path = directory / f"{name}.json"
    payload = dict(model=bundle, calibration=calibration, family=family,
                   promotion_allowed=False, availability_proven=False)
    write_json(path, payload)
    return str(path.relative_to(out.path))


def run_selection(out, frames):
    all_predictions, ledger, choices = [], [], []
    for target in TARGETS:
        for horizon in HORIZONS:
            frame = frames[target, horizon]
            window = boundaries(horizon)
            candidates = []
            for recipe in CANDIDATES:
                rows = []
                for start in pd.date_range(window["selection_start"], window["selection_end"], freq="QS"):
                    end = min(start + pd.DateOffset(months=3), window["selection_end"])
                    if start >= end:
                        continue
                    cutoff = start - pd.Timedelta(days=horizon)
                    bundle = fit_model(recipe, frame, cutoff, target, horizon)
                    ledger.append(fit_ledger(bundle))
                    rows.append(predictions(bundle, select_period(frame, start, end), "selection"))
                candidate_predictions = pd.concat(rows, ignore_index=True)
                all_predictions.append(candidate_predictions)
                score = point_metrics(candidate_predictions.actual_mwh, candidate_predictions.predicted_mwh)
                candidates.append(dict(target=target, horizon=horizon, recipe=recipe, **score))
            # L'ordre de définition sert uniquement à résoudre une égalité exacte.
            winner = min(candidates, key=lambda row: row["mae_mwh"])
            choices.append(dict(target=target, horizon=horizon, selected_recipe=winner["recipe"],
                                selection_mae_mwh=winner["mae_mwh"], selection_samples=winner["samples"],
                                selection_end_exclusive=window["selection_end"].date().isoformat(),
                                selection_locked_at=utc_midnight(window["selection_end"]).isoformat(),
                                selection_reason="minimum selection MAE; calibration/test/monitor excluded"))
            print(json.dumps({"stage":"selection", "target":target, "horizon":horizon,
                              "winner":winner["recipe"]}), flush=True)
    selection = pd.concat(all_predictions, ignore_index=True)
    out.table("selection_predictions", selection)
    out.table("selection_metrics", score_groups(selection))
    # Ce verrou est écrit avant tout calibrage et tout calcul de score de test.
    write_json(out.path / "selection_lock.json", choices)
    return choices, ledger


def evaluate_frozen(out, frames, choices, ledger):
    registry, calibrations, calibration_rows, test_rows, monitor_rows = [], [], [], [], []
    frozen_models = {}
    for choice in choices:
        target, horizon = choice["target"], choice["horizon"]
        frame, window = frames[target, horizon], boundaries(horizon)
        recipes = list(dict.fromkeys(["persistence", "seasonal_week", choice["selected_recipe"]]))
        for recipe in recipes:
            model = fit_model(recipe, frame, window["fit_at"], target, horizon)
            ledger.append(fit_ledger(model))
            calibration, records = calibrate(model, frame, window["calibration_start"], window["calibration_end"])
            records["is_selected"] = recipe == choice["selected_recipe"]
            calibration_rows.append(records)
            path = save_bundle(out, model, calibration, "frozen")
            registry.append(dict(target=target,horizon=horizon,recipe=recipe,is_selected=recipe == choice["selected_recipe"],
                                 family="frozen",path=path,model_sha256=model_digest(model),promotion_allowed=False))
            frozen_models[target,horizon,recipe] = (model, calibration)
            calibrations.append(dict(target=target,horizon=horizon,recipe=recipe,**calibration))
            for phase, start, end, rows in [("test",window["test_start"],window["test_end"],test_rows),
                                           ("monitor","2026-01-01",frame.index.max()+pd.Timedelta(days=1),monitor_rows)]:
                result = predictions(model,select_period(frame,start,end),phase)
                result = with_intervals(result,calibration)
                result["is_selected"] = recipe == choice["selected_recipe"]
                rows.append(result)
    test, monitor = pd.concat(test_rows,ignore_index=True),pd.concat(monitor_rows,ignore_index=True)
    out.table("calibration_predictions",pd.concat(calibration_rows,ignore_index=True))
    out.table("test_predictions",test)
    out.table("monitor_predictions",monitor)
    out.table("test_metrics",score_groups(test,True))
    out.table("monitor_metrics",score_groups(monitor,True))
    slices=[]
    for name,records in [("test",test),("monitor",monitor)]:
        for dimension in ("month","weekday","dst_day"):
            data=records.copy()
            dates=pd.to_datetime(data.delivery_date)
            data["bucket"]=(dates.dt.month if dimension=="month" else dates.dt.day_of_week
                            if dimension=="weekday" else data.target_hours.ne(24).astype(int))
            score=score_groups(data,True,dimensions=("phase","target","horizon","recipe","bucket"))
            score["dimension"]=dimension
            slices.append(score)
    out.table("evaluation_slices",pd.concat(slices,ignore_index=True))
    write_json(out.path/"calibrations.json",calibrations)
    return registry,frozen_models,test,monitor


def retraining_candidates(out, frames, choices, *, start="2026-05-01", end="2026-11-01"):
    registry, calibration_rows, ledger = [], [], []
    start,end=pd.Timestamp(start),pd.Timestamp(end)
    if start>=end:
        raise ValueError("Fenêtre de calibrage vide ou inversée")
    for choice in choices:
        target,horizon,recipe=choice["target"],choice["horizon"],choice["selected_recipe"]
        frame=frames[target,horizon]
        if utc_midnight(start-pd.Timedelta(days=horizon))<pd.Timestamp(choice["selection_locked_at"]):
            raise ValueError("Recette sélectionnée après la première décision du candidat")
        if frame.index.max()<end-pd.Timedelta(days=1):
            raise ValueError("Calibrage du candidat incomplet ; ne pas inventer les jours absents")
        model=fit_model(recipe,frame,start-pd.Timedelta(days=horizon),target,horizon)
        calibration,records=calibrate(model,frame,start,end)
        path=save_bundle(out,model,calibration,"retraining_candidate")
        ledger.append(fit_ledger(model))
        registry.append(dict(target=target,horizon=horizon,recipe=recipe,is_selected=True,family="retraining_candidate",
                             path=path,model_sha256=model_digest(model),promotion_allowed=False,
                             earliest_hypothetical_delivery=(end+pd.Timedelta(days=horizon)).date().isoformat(),
                             future_evaluation_available=False))
        records["warning"]="calibration_only_not_future_performance"
        calibration_rows.append(records)
    out.table("retraining_calibration_predictions",pd.concat(calibration_rows,ignore_index=True))
    return registry,ledger
