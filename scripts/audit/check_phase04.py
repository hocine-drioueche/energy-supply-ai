"""Recette indépendante des scores, frontières temporelles, versions et refus."""
import argparse
import json
import math
import re
from datetime import UTC,datetime
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from scripts.analysis.phase03 import DATABASE,START
from scripts.forecasting.estimators import predict_power
from scripts.forecasting.features import feature_frame
from scripts.forecasting.pipeline import model_digest
from scripts.forecasting.predict import forecast
from scripts.forecasting.protocol import CANDIDATES,HORIZONS,LEVELS,PROTOCOL,TARGETS,boundaries
from scripts.ingestion.weather_storage import ROOT,digest


def require(condition,message):
    if not condition:raise ValueError(message)


def close(actual,expected,message):
    require(np.allclose(actual,expected,rtol=1e-9,atol=2e-6,equal_nan=True),message)


def read(run,name):
    return pd.read_csv(run/"tables"/f"{name}.csv")


def verify_manifest(run):
    manifest=json.loads((run/"manifest.json").read_text())
    require(manifest["protocol"]==PROTOCOL,"Protocole différent")
    for path,checksum in manifest["artifacts"].items():
        require(digest(run/path)==checksum,f"Artefact altéré : {path}")
    for path,checksum in manifest["inputs"]["files"].items():
        require(digest(ROOT/path)==checksum,"Dépendance du catalogue modifiée")
    for path,checksum in manifest["code"].items():
        require(digest(ROOT/path)==checksum,"Code de modèle différent du lot")
    require(len(list((run/"figures").glob("*.svg")))==8,"Figures SVG manquantes")
    require(len(list((run/"figures").glob("*.png")))==8,"Figures PNG manquantes")
    require("http://" not in (run/"index.html").read_text() and "https://" not in (run/"index.html").read_text(),
            "Dépendance distante du rapport local")
    return manifest


def temporal_records(frame):
    issue=pd.to_datetime(frame.issue_at,utc=True)
    fit=pd.to_datetime(frame.fit_at,utc=True)
    train_end=pd.to_datetime(frame.training_latest_label_end,utc=True)
    source_end=pd.to_datetime(frame.latest_source_end,utc=True)
    delivery=pd.to_datetime(frame.delivery_start,utc=True)
    require((train_end<=fit).all() and (fit<=issue).all(),"Apprentissage postérieur à la décision")
    require((source_end<=issue).all() and (issue<delivery).all(),"Source non terminée avant décision")
    close((delivery-issue).dt.total_seconds()/3600,frame.elapsed_lead_hours,"Horizon UTC incorrect")
    if "interval_ready_at" in frame:
        ready=pd.to_datetime(frame.interval_ready_at,utc=True)
        calibration_end=pd.to_datetime(frame.calibration_latest_label_end,utc=True)
        require((calibration_end<=ready).all() and (ready<=issue).all(),"Fuite du calibrage vers le test")
    require(not frame.duplicated(["target","horizon","recipe","delivery_date"]).any(),"Doublon de prévision")


def independent_scores(predictions,scores,intervals):
    dimensions=["phase","target","horizon","recipe"]
    for keys,group in predictions.groupby(dimensions,sort=True):
        mask=np.ones(len(scores),dtype=bool)
        for column,value in zip(dimensions,keys):mask&=scores[column].eq(value).to_numpy()
        require(mask.sum()==1,"Score absent ou dupliqué")
        row=scores.loc[mask].iloc[0]
        actual,point=group.actual_mwh.to_numpy(),group.predicted_mwh.to_numpy()
        error=point-actual
        require(row.samples==len(group),"Effectif de score incorrect")
        close([row.mae_mwh,row.rmse_mwh,row.bias_mwh,row.wape_pct],
              [np.abs(error).mean(),np.sqrt(np.mean(error**2)),error.mean(),100*np.abs(error).sum()/np.abs(actual).sum()],
              "Score énergétique incorrect")
        if intervals:
            previous_lower,previous_upper=None,None
            for level in LEVELS:
                suffix=int(round(100*level))
                lower,upper=group[f"lower_{suffix}_mwh"].to_numpy(),group[f"upper_{suffix}_mwh"].to_numpy()
                require(np.isfinite(lower).all() and np.isfinite(upper).all() and (lower>=0).all(),"Borne non qualifiée")
                require((lower<=point).all() and (point<=upper).all(),"Point hors de son intervalle")
                if previous_lower is not None:
                    require((lower<=previous_lower+1e-6).all() and (upper>=previous_upper-1e-6).all(),"Intervalles non imbriqués")
                previous_lower,previous_upper=lower,upper
                coverage=np.mean((actual>=lower)&(actual<=upper))
                width=upper-lower
                score=width+2/(1-level)*(np.maximum(lower-actual,0)+np.maximum(actual-upper,0))
                close([row[f"empirical_coverage_{suffix}"],row[f"mean_width_mwh_{suffix}"],row[f"mean_interval_score_mwh_{suffix}"]],
                      [coverage,width.mean(),score.mean()],"Score d'intervalle incorrect")


def validate(run,replay):
    manifest,replayed=verify_manifest(run),verify_manifest(replay)
    require(replayed["replay_identical"] and manifest["artifacts"]==replayed["artifacts"],"Rejeu non identique")
    daily=pd.read_parquet(run/"daily_data.parquet")
    with duckdb.connect(str(DATABASE),read_only=True) as db:
        db.execute("SET threads=1")
        source=db.execute("""
            SELECT (period_start AT TIME ZONE 'Europe/Zurich')::DATE AS day,
                   sum(C36)/1000 AS ne_mwh,sum(C1)/1000 AS ch_mwh
            FROM swissgrid_quarter_hour WHERE period_start>=? GROUP BY day ORDER BY day
        """,[START]).df()
    require(daily.index.equals(pd.DatetimeIndex(pd.to_datetime(source.day),name="delivery_date")),"Calendrier cible différent du SQL")
    close(daily.ne_mwh,source.ne_mwh,"Énergies NE différentes du SQL indépendant")
    close(daily.ch_mwh,source.ch_mwh,"Énergies CH différentes du SQL indépendant")
    selection=read(run,"selection_predictions")
    calibration=read(run,"calibration_predictions")
    test,monitor=read(run,"test_predictions"),read(run,"monitor_predictions")
    for records in (selection,calibration,test,monitor):temporal_records(records)
    independent_scores(selection,read(run,"selection_metrics"),False)
    independent_scores(test,read(run,"test_metrics"),True)
    independent_scores(monitor,read(run,"monitor_metrics"),True)
    choices=json.loads((run/"selection_lock.json").read_text())
    require(len(choices)==6 and {(r["target"],r["horizon"]) for r in choices}=={(t,h) for t in TARGETS for h in HORIZONS},
            "Cibles/horizons omis")
    scores=read(run,"selection_metrics")
    for choice in choices:
        target,horizon,recipe=choice["target"],choice["horizon"],choice["selected_recipe"]
        window=boundaries(horizon)
        group=scores.loc[scores.target.eq(target)&scores.horizon.eq(horizon)]
        require(set(group.recipe)==set(CANDIDATES),"Recette candidate omise")
        chosen=group.loc[group.recipe.eq(recipe)].iloc[0]
        require(chosen.mae_mwh<=group.mae_mwh.min()+2e-6,"Sélection différente du minimum de validation")
        close(chosen.mae_mwh,choice["selection_mae_mwh"],"Verrou de sélection incohérent")
        records=selection.loc[selection.target.eq(target)&selection.horizon.eq(horizon)]
        require(pd.to_datetime(records.delivery_date).max()<window["selection_end"],"Sélection trop tardive")
        require(pd.to_datetime(records.delivery_end,utc=True).le(pd.Timestamp(choice["selection_locked_at"])).all(),
                "Étiquette de sélection connue après son verrou")
        cases=[set(g.delivery_date) for _,g in records.groupby("recipe")]
        require(all(c==cases[0] for c in cases),"Recettes comparées sur des dates différentes")
    for records,first,end in [(test,"2025-01-01","2026-01-01"),(monitor,"2026-01-01","2026-11-01")]:
        dates=pd.to_datetime(records.delivery_date)
        require((dates>=first).all() and (dates<end).all(),"Période d'évaluation incorrecte")
        for (target,horizon,recipe),group in records.groupby(["target","horizon","recipe"]):
            expected_days=365 if records is test else 304
            require(len(group)==expected_days,"Évaluation incomplète non signalée")
            if recipe in ("persistence","seasonal_week"):
                lag=horizon+1 if recipe=="persistence" else 7*(horizon//7+1)
                source_dates=pd.DatetimeIndex(pd.to_datetime(group.delivery_date))-pd.Timedelta(days=lag)
                reference=daily.loc[source_dates,target+"_mwh"].to_numpy()/daily.loc[source_dates,"hours"].to_numpy()
                close(group.predicted_mwh,reference*group.target_hours,"Référence utilise un jour non éligible ou une mauvaise unité")
    registry=json.loads((run/"registry.json").read_text())
    candidates=[r for r in registry if r["family"]=="retraining_candidate"]
    require(len(candidates)==6 and not any(r["promotion_allowed"] for r in registry),"Promotion ou candidat manquant")
    frozen=[r for r in registry if r["family"]=="frozen"]
    frames={(t,h):feature_frame(daily,t,h) for t in TARGETS for h in HORIZONS}
    for entry in registry:
        payload=json.loads((run/entry["path"]).read_text())
        model,cal=payload["model"],payload["calibration"]
        require(model_digest(model)==entry["model_sha256"],"Identité de modèle différente")
        require(not payload["promotion_allowed"] and not payload["availability_proven"],"Modèle présenté comme opérationnel")
        require(pd.Timestamp(model["training_latest_label_end"])<=pd.Timestamp(model["fit_at"]),"Modèle entraîné dans le futur")
        require(pd.Timestamp(cal["latest_label_end"])<=pd.Timestamp(cal["ready_at"]),"Résidu de calibrage futur")
        if entry["family"]!="frozen":continue
        target,horizon,recipe=entry["target"],entry["horizon"],entry["recipe"]
        sample=calibration.loc[calibration.target.eq(target)&calibration.horizon.eq(horizon)&calibration.recipe.eq(recipe)]
        expected_samples=184-horizon
        require(len(sample)==expected_samples==cal["samples"],"Calibrage non purgé par horizon")
        errors=np.abs((sample.actual_mwh-sample.predicted_mwh)/sample.target_hours).to_numpy()
        for level in LEVELS:
            rank=math.ceil((len(errors)+1)*level)
            radius=np.partition(errors,rank-1)[rank-1]
            close(cal["radii_mw"][str(level)],radius,"Quantile fini de calibrage incorrect")
        frame=frames[target,horizon]
        check_dates=pd.to_datetime(test.loc[test.target.eq(target)&test.horizon.eq(horizon)&test.recipe.eq(recipe),"delivery_date"])
        point=predict_power(model,frame.loc[check_dates])[0]*frame.loc[check_dates,"target_hours"].to_numpy()
        stored=test.loc[test.target.eq(target)&test.horizon.eq(horizon)&test.recipe.eq(recipe)]
        close(point,stored.predicted_mwh,"Modèle rechargé : prédictions différentes")
        training=frame.loc[(frame.index<=pd.Timestamp(model["training_last"]))&frame.history_ready&frame.actual_mw.notna()]
        require(len(training)==model["training_samples"],"Taille d'entraînement incohérente")
        for column,fill in zip(model["features"],model["fill_values"]):
            require(column.startswith(("calendar_","load_","weather_")),"Étiquette présente parmi les prédicteurs")
            values=training[column].dropna()
            close(fill,float(values.median()) if len(values) else 0.,"Imputation non apprise sur entraînement")
        for records in (test,monitor):
            subset=records.loc[records.target.eq(target)&records.horizon.eq(horizon)&records.recipe.eq(recipe)]
            require(subset.model_sha256.nunique()==1 and subset.model_sha256.iloc[0]==entry["model_sha256"],"Réajustement pendant le test/suivi")
    watch=read(run,"monitor_rolling_watch")
    require(watch.error_watch.eq(watch.qualified&watch.mae_mwh.gt(1.1*watch.reference_mae_mwh)).all(),"Signal MAE incohérent")
    require(watch.coverage_watch.eq(watch.qualified&watch.coverage90.lt(.8)).all(),"Signal couverture incohérent")
    require(watch.bias_watch.eq(watch.qualified&watch.relative_abs_bias.gt(.05)).all(),"Signal biais incohérent")
    require(forecast(run,"ne",1,"2025-03-30")["status"]=="blocked_unproven_availability_or_unpromoted_model", "Inférence opérationnelle indûment autorisée")
    retrospective=forecast(run,"ne",1,"2025-03-30",mode="retrospective")
    require(retrospective["target_hours"]==23 and retrospective["status"]=="retrospective_research_prediction","Inférence DST incorrecte")
    require(forecast(run,"ne",1,"2026-12-15",mode="retrospective")["status"]=="blocked_insufficient_recent_history","Historique périmé utilisé")
    candidate=forecast(run,"ne",1,"2026-11-02",mode="retrospective",family="retraining_candidate")
    require(candidate["status"]=="retrospective_research_prediction","Candidat non rechargeable")
    requirements=(ROOT/"docs/02_business_requirements.md").read_text()
    ids=re.findall(r"\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|",requirements)
    require(len(ids)==len(set(ids))==69 and len(re.findall(r"^### M\d{2} -",requirements,flags=re.MULTILINE))==8,
            "Périmètre fonctionnel modifié")
    verify_manifest(run)
    return dict(status="passed_with_documented_reservations",deterministic_replay=True,inputs_unchanged=True,
                selected_models=6,retraining_candidates=6,promotion_performed=False,test_is_strictly_blind=False,
                input_files=len(manifest["inputs"]["files"]),artifact_count=len(manifest["artifacts"]),
                tables=len(manifest["tables"]),figures=8,modules=8,requirements=69,
                run=str(run.relative_to(ROOT)),replay=str(replay.relative_to(ROOT)),
                checks=["daily_energy_independent_sql","chronology_and_horizon_purges","scores_independent_numpy",
                        "baselines_civil_calendar","calibration_finite_rank","interval_nesting_and_scores",
                        "loaded_model_predictions","train_only_imputation","models_frozen_during_test_monitor",
                        "monitor_signals","operational_refusal","freshness_refusal","candidate_inference","scope_and_hashes"],
                reservations=["Historical availability unknown; retrospective research only",
                              "Nominal intervals undercover on test; no tuning on held-out outcomes",
                              "Final gas consumption target unqualified; FOR-02 conditional",
                              "No post-calibration observations for retraining candidates; no promotion"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path,required=True)
    parser.add_argument("--replay",type=Path,required=True)
    args=parser.parse_args()
    result=validate(args.run.resolve(),args.replay.resolve())
    target=ROOT/"reports/phase04/validation"/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(exist_ok=False,parents=True)
    result["created_at"]=datetime.now(UTC).isoformat()
    result["checker_sha256"]=digest(Path(__file__))
    (target/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(dict(validation=str((target/"report.json").relative_to(ROOT)),status=result["status"])))


if __name__=="__main__":main()
