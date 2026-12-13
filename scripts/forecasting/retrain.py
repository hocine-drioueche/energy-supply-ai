"""Crée des candidats séparés avec une recette gelée ; aucune promotion automatique."""
import argparse
import json
import os
import shutil
from datetime import UTC,datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.analysis.phase03 import Outputs,write_json
from scripts.forecasting.features import feature_frame
from scripts.forecasting.pipeline import retraining_candidates
from scripts.forecasting.protocol import HORIZONS,TARGETS
from scripts.ingestion.weather_storage import ROOT,digest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-run",type=Path,required=True)
    parser.add_argument("--calibration-start",required=True)
    parser.add_argument("--calibration-end-exclusive",required=True)
    args=parser.parse_args()
    source=args.source_run
    manifest=json.loads((source/"manifest.json").read_text())
    for name in ("daily_data.parquet","selection_lock.json"):
        if digest(source/name)!=manifest["artifacts"][name]:
            raise ValueError("Instantané ou verrou de sélection altéré")
    choices=json.loads((source/"selection_lock.json").read_text())
    daily=pd.read_parquet(source/"daily_data.parquet")
    frames={(target,horizon):feature_frame(daily,target,horizon) for target in TARGETS for horizon in HORIZONS}
    root=ROOT/"reports/phase04/retraining"
    root.mkdir(exist_ok=True,parents=True)
    target=root/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    with TemporaryDirectory(prefix=".building-",dir=root) as temporary:
        path=Path(temporary)
        out=Outputs(path)
        shutil.copyfile(source/"daily_data.parquet",path/"daily_data.parquet")
        registry,ledger=retraining_candidates(out,frames,choices,start=args.calibration_start,end=args.calibration_end_exclusive)
        write_json(path/"registry.json",registry)
        out.table("fit_ledger",pd.DataFrame(ledger))
        artifacts={str(p.relative_to(path)):digest(p) for p in sorted(path.rglob("*")) if p.is_file()}
        write_json(path/"manifest.json",dict(source_manifest_sha256=digest(source/"manifest.json"),
                   calibration_start=args.calibration_start,calibration_end_exclusive=args.calibration_end_exclusive,
                   candidate_versions=len(registry),promotion_performed=False,artifacts=artifacts))
        os.rename(temporary,target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)),candidate_versions=len(registry),promotion_performed=False)))


if __name__=="__main__":
    main()
