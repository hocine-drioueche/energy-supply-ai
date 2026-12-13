"""Protocole fixé avant les scores de sélection, de calibrage et de test."""
import pandas as pd

TARGETS = {"ne": "C36", "ch": "C1"}
HORIZONS = (1, 2, 7)
LEVELS = (.8, .9, .95)
SEED = 42
CANDIDATES = {
    "persistence": dict(kind="baseline", weather=False),
    "seasonal_week": dict(kind="baseline", weather=False),
    "ridge_load": dict(kind="ridge", weather=False, alpha=10.),
    "ridge_weather": dict(kind="ridge", weather=True, alpha=10.),
    "lgb_load": dict(kind="lightgbm", weather=False, num_leaves=15, min_child_samples=40, reg_lambda=1.),
    "lgb_weather": dict(kind="lightgbm", weather=True, num_leaves=15, min_child_samples=40, reg_lambda=1.),
    "lgb_weather_regularized": dict(kind="lightgbm", weather=True, num_leaves=7, min_child_samples=80, reg_lambda=3.),
}
PROTOCOL = dict(
    version=1, targets=TARGETS, horizons=list(HORIZONS), interval_levels=list(LEVELS), seed=SEED,
    decision="Midnight Europe/Zurich, H civil days before delivery; completed days only",
    retrospective=True, historical_availability_proven=False,
    selection_start="2023-01-01", calibration_start="2024-07-01", test_start="2025-01-01",
    test_end_exclusive="2026-01-01", model_freeze="Before first calibration decision",
    candidates=CANDIDATES, selection_metric="MAE_MWh", selection_tie_break="candidate insertion order",
    positive_point_clip=True, weather_imputation="Train median plus missing flags; load/target never imputed",
    conformal="Finite sample absolute power errors, fixed predictor; temporal coverage is empirical only",
    monitoring=dict(rolling_days=28, min_days=28, relative_mae_watch=1.1,
                    coverage90_watch=.8, relative_abs_bias_watch=.05, psi_watch=.25),
    retraining="Same selected recipe; candidate version only; no promotion without future evidence and owner review",
    gas="Final consumption target unqualified; net imports not relabelled as consumption",
)


def boundaries(horizon):
    if horizon not in HORIZONS:
        raise ValueError("Horizon non qualifié")
    calibration_start = pd.Timestamp(PROTOCOL["calibration_start"])
    test_start = pd.Timestamp(PROTOCOL["test_start"])
    return dict(selection_start=pd.Timestamp(PROTOCOL["selection_start"]),
                selection_end=calibration_start - pd.Timedelta(days=horizon),
                fit_at=calibration_start - pd.Timedelta(days=horizon),
                calibration_start=calibration_start,
                calibration_end=test_start - pd.Timedelta(days=horizon),
                test_start=test_start, test_end=pd.Timestamp(PROTOCOL["test_end_exclusive"]),
                interval_ready_at=test_start - pd.Timedelta(days=horizon))
