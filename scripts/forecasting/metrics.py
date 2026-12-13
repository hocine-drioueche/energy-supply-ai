"""Scores énergétiques, quantiles de calibrage et diagnostics de couverture."""
import math

import numpy as np


def point_metrics(actual, predicted):
    actual, predicted = np.asarray(actual, dtype=float), np.asarray(predicted, dtype=float)
    if actual.ndim != 1 or predicted.shape != actual.shape or not len(actual):
        raise ValueError("Vecteurs de scores vides ou non alignés")
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Score non fini")
    error = predicted - actual
    denominator = np.abs(actual).sum()
    return dict(samples=len(actual), mae_mwh=float(np.abs(error).mean()),
                rmse_mwh=float(np.sqrt((error**2).mean())), bias_mwh=float(error.mean()),
                wape_pct=None if denominator == 0 else float(100*np.abs(error).sum()/denominator))


def conformal_radius(errors_mw, level):
    errors = np.asarray(errors_mw, dtype=float)
    if not 0 < level < 1 or errors.ndim != 1 or not len(errors) or not np.isfinite(errors).all():
        raise ValueError("Calibrage non qualifié")
    rank = math.ceil((len(errors)+1)*level)
    if rank > len(errors):
        raise ValueError("Échantillon insuffisant pour ce niveau d'intervalle")
    return float(np.sort(np.abs(errors))[rank-1])


def bounds(point_mwh, hours, radius_mw):
    point, duration = np.asarray(point_mwh, dtype=float), np.asarray(hours, dtype=float)
    if point.shape != duration.shape or (point < 0).any() or (duration <= 0).any() or radius_mw < 0:
        raise ValueError("Bornes ou durées invalides")
    if not np.isfinite(point).all() or not np.isfinite(duration).all() or not np.isfinite(radius_mw):
        raise ValueError("Borne non finie")
    width = duration * radius_mw
    return np.maximum(0, point-width), point+width


def interval_metrics(actual, lower, upper, level):
    actual, lower, upper = [np.asarray(v, dtype=float) for v in (actual, lower, upper)]
    if not len(actual) or actual.shape != lower.shape or actual.shape != upper.shape or (lower > upper).any():
        raise ValueError("Intervalle non ordonné ou vide")
    if not all(np.isfinite(v).all() for v in (actual, lower, upper)) or not 0 < level < 1:
        raise ValueError("Intervalle non fini ou niveau invalide")
    width = upper-lower
    score = width + 2/(1-level)*(np.maximum(lower-actual, 0) + np.maximum(actual-upper, 0))
    return dict(samples=len(actual), empirical_coverage=float(((actual >= lower) & (actual <= upper)).mean()),
                mean_width_mwh=float(width.mean()), mean_interval_score_mwh=float(score.mean()))
