"""Exécute le protocole de recherche de phase 04 et conserve chaque livraison."""
import argparse
import json
import os
import sys
from datetime import UTC,datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import lightgbm as lgb
import pandas as pd

from scripts.analysis.phase03 import Outputs,input_snapshot,write_json
from scripts.forecasting.features import feature_frame,load_daily_data
from scripts.forecasting.monitoring import run_monitoring
from scripts.forecasting.pipeline import evaluate_frozen,retraining_candidates,run_selection
from scripts.forecasting.protocol import HORIZONS,PROTOCOL,TARGETS
from scripts.ingestion.weather_storage import ROOT,digest


def feature_importances(out,choices,models):
    rows=[]
    for choice in choices:
        target,horizon,recipe=choice["target"],choice["horizon"],choice["selected_recipe"]
        model,_=models[target,horizon,recipe]
        if model["kind"]=="baseline":
            names=["load_last_known_mw" if recipe=="persistence" else "load_week_1_mw"]
            values=[1.]
            unit="known formula coefficient"
        else:
            names=model["features"]+[model["features"][i]+"_missing" for i in model["weather_indexes"]]
            if model["kind"]=="ridge":
                values=model["coefficients"]
                unit="MW per training standard deviation; conditional association"
            else:
                values=lgb.Booster(model_str=model["booster_text"]).feature_importance(importance_type="gain").tolist()
                unit="training split gain; not causal or comparable across models"
        rows.extend(dict(target=target,horizon=horizon,recipe=recipe,feature=name,value=float(value),unit=unit)
                    for name,value in zip(names,values))
    out.table("selected_model_descriptors",pd.DataFrame(rows))


def build(path,*,replay_from=None):
    out=Outputs(path)
    code_before={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"scripts/forecasting").glob("*.py"))}
    daily,inputs=load_daily_data()
    if replay_from:
        old=json.loads((replay_from/"manifest.json").read_text())
        if old["inputs"]!=inputs or old["protocol"]!=PROTOCOL or old["code"]!=code_before:
            raise ValueError("Code, entrées ou protocole différents du lot à rejouer")
    daily.to_parquet(path/"daily_data.parquet",compression="zstd",index=True)
    coverage=pd.DataFrame([dict(target=target,first=daily.index.min(),last=daily.index.max(),
                                days=len(daily),qualified_targets=int(daily[target+"_mwh"].notna().sum()),
                                availability="unknown; retrospective research only") for target in TARGETS])
    out.table("target_coverage",coverage)
    write_json(path/"protocol.json",PROTOCOL)
    frames={(target,horizon):feature_frame(daily,target,horizon) for target in TARGETS for horizon in HORIZONS}
    feature_rows=[]
    for (target,horizon),frame in frames.items():
        for column in frame:
            role=("predictor" if column.startswith(("calendar_","load_","weather_")) else
                  "label" if column.startswith("actual_") else "provenance_or_gate")
            feature_rows.append(dict(target=target,horizon=horizon,feature=column,role=role,
                                     missing=int(frame[column].isna().sum())))
    out.table("feature_contract",pd.DataFrame(feature_rows))
    choices,ledger=run_selection(out,frames)
    registry,models,test,monitor=evaluate_frozen(out,frames,choices,ledger)
    feature_importances(out,choices,models)
    monitoring=run_monitoring(out,frames,choices,models,monitor)
    candidates,candidate_ledger=retraining_candidates(out,frames,choices)
    registry.extend(candidates)
    ledger.extend(candidate_ledger)
    out.table("fit_ledger",pd.DataFrame(ledger))
    write_json(path/"registry.json",registry)
    summary=dict(protocol=PROTOCOL,selected=choices,monitoring=monitoring,
                  test_metrics=pd.read_csv(path/"tables/test_metrics.csv").to_dict("records"),
                  monitor_metrics=pd.read_csv(path/"tables/monitor_metrics.csv").to_dict("records"),
                  selected_models=len(choices),candidate_versions=len(candidates),promotion_performed=False,
                  historical_availability_proven=False,gas_target="Unqualified final consumption; deferred FOR-02",
                  last_observed_target=daily.index.max().date().isoformat())
    write_json(path/"summary.json",summary)
    environment={name:version(name) for name in ("duckdb","pandas","numpy","pyarrow","scipy","scikit-learn",
                                                "lightgbm","threadpoolctl","matplotlib")}
    write_json(path/"environment.json",dict(python=sys.version,packages=environment))
    from scripts.forecasting.reporting import generate_report
    generate_report(out,summary)
    # Nouvelle lecture des seules dépendances utilisées, sans refaire les audits des bruts.
    for relative,checksum in inputs["files"].items():
        if digest(ROOT/relative)!=checksum:
            raise ValueError("Une dépendance du catalogue a changé")
    code_after={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"scripts/forecasting").glob("*.py"))}
    if code_before!=code_after:
        raise ValueError("Code modifié pendant le lot")
    artifacts={str(p.relative_to(path)):digest(p) for p in sorted(path.rglob("*")) if p.is_file()}
    if replay_from:
        expected=json.loads((replay_from/"manifest.json").read_text())["artifacts"]
        if artifacts!=expected:
            changed=[p for p in sorted(set(artifacts)|set(expected)) if artifacts.get(p)!=expected.get(p)]
            raise ValueError(f"Rejeu non identique : {changed}")
    write_json(path/"manifest.json",dict(created_at=datetime.now(UTC).isoformat(),inputs=inputs,protocol=PROTOCOL,
               code=code_before,artifacts=artifacts,tables=out.tables,replay_identical=bool(replay_from)))
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-from",type=Path)
    args=parser.parse_args()
    root=ROOT/"reports/phase04"
    root.mkdir(exist_ok=True,parents=True)
    target=root/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    with TemporaryDirectory(prefix=".building-",dir=root) as temporary:
        result=build(Path(temporary),replay_from=args.replay_from)
        os.rename(temporary,target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)),status="completed",
                          selected_models=result["selected_models"],replay_identical=bool(args.replay_from))),flush=True)


if __name__=="__main__":
    main()
