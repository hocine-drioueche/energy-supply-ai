"""Inférence locale versionnée : le mode opérationnel exige une disponibilité prouvée."""
import argparse
import json
from pathlib import Path

import pandas as pd

from scripts.forecasting.estimators import predict_power
from scripts.forecasting.features import feature_frame
from scripts.forecasting.metrics import bounds
from scripts.forecasting.protocol import HORIZONS,LEVELS,TARGETS
from scripts.ingestion.weather_storage import digest


def forecast(run,target,horizon,delivery_date,*,mode="operational",family="frozen"):
    if target not in TARGETS or horizon not in HORIZONS or mode not in ("operational","retrospective"):
        raise ValueError("Paramètres d'inférence non qualifiés")
    day=pd.Timestamp(delivery_date)
    if day.tzinfo is not None or day!=day.normalize() or day.strftime("%Y-%m-%d")!=delivery_date:
        raise ValueError("Date civile ISO YYYY-MM-DD requise")
    manifest=json.loads((run/"manifest.json").read_text())
    registry=json.loads((run/"registry.json").read_text())
    matches=[row for row in registry if row["target"]==target and row["horizon"]==horizon and
             row["family"]==family and row["is_selected"]]
    if len(matches)!=1:
        raise ValueError("Version de modèle absente ou ambiguë")
    entry=matches[0]
    for path in ("daily_data.parquet","registry.json",entry["path"]):
        if digest(run/path)!=manifest["artifacts"][path]:
            raise ValueError("Version locale altérée")
    payload=json.loads((run/entry["path"]).read_text())
    model,calibration=payload["model"],payload["calibration"]
    daily=pd.read_parquet(run/"daily_data.parquet")
    frame=feature_frame(daily,target,horizon,through=day)
    context=dict(target=target,horizon=horizon,delivery_date=delivery_date,mode=mode,
                 family=family,recipe=model["recipe"],model_sha256=entry["model_sha256"],
                 historical_availability_proven=False,promotion_allowed=False)
    if day not in frame.index or not frame.loc[day,"history_ready"]:
        return dict(context,status="blocked_insufficient_recent_history")
    row=frame.loc[[day]]
    if row.issue_at.iloc[0]<pd.Timestamp(model["fit_at"]) or row.issue_at.iloc[0]<pd.Timestamp(calibration["ready_at"]):
        return dict(context,status="blocked_model_or_calibration_after_decision")
    if mode=="operational" and (not payload["availability_proven"] or not payload["promotion_allowed"]):
        return dict(context,status="blocked_unproven_availability_or_unpromoted_model")
    power,missing,clipped=predict_power(model,row)
    energy=power*row.target_hours.to_numpy()
    intervals={}
    for level in LEVELS:
        lower,upper=bounds(energy,row.target_hours.to_numpy(),calibration["radii_mw"][str(level)])
        intervals[str(level)]=dict(lower_mwh=float(lower[0]),upper_mwh=float(upper[0]))
    return dict(context,status="retrospective_research_prediction",predicted_mwh=float(energy[0]),
                target_hours=float(row.target_hours.iloc[0]),issue_at=row.issue_at.iloc[0].isoformat(),
                elapsed_lead_hours=float(row.elapsed_lead_hours.iloc[0]),intervals=intervals,
                weather_imputed_features=int(missing[0]),point_clipped=bool(clipped[0]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path,required=True)
    parser.add_argument("--target",choices=list(TARGETS),required=True)
    parser.add_argument("--horizon",type=int,choices=list(HORIZONS),required=True)
    parser.add_argument("--delivery-date",required=True)
    parser.add_argument("--mode",choices=["operational","retrospective"],default="operational")
    parser.add_argument("--family",choices=["frozen","retraining_candidate"],default="frozen")
    args=parser.parse_args()
    print(json.dumps(forecast(args.run,args.target,args.horizon,args.delivery_date,mode=args.mode,family=args.family),
                     ensure_ascii=False,allow_nan=False))


if __name__=="__main__":
    main()
