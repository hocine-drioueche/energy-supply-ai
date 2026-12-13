"""Simulation locale reproductible de portefeuille et risques de budget fictifs."""
import argparse
import json
import os
import sys
from datetime import UTC,datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from scripts.analysis.phase03 import Outputs,write_json
from scripts.portfolio.analysis import budget_tables,historical_replay,monte_carlo_risk,robustness,stress_tests
from scripts.portfolio.export import export_workbook
from scripts.portfolio.ledger import build_portfolio
from scripts.portfolio.market import load_market
from scripts.portfolio.protocol import PROTOCOL
from scripts.portfolio.scenarios import generate_paths
from scripts.ingestion.weather_storage import ROOT,digest


def build(path,*,replay_from=None):
    code={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"scripts/portfolio").glob("*.py"))}
    out=Outputs(path)
    market,calibration,calibrator,inputs=load_market()
    if replay_from:
        previous=json.loads((replay_from/"manifest.json").read_text())
        if previous["code"]!=code or previous["inputs"]!=inputs or previous["protocol"]!=PROTOCOL:
            raise ValueError("Code, entrées ou hypothèses différentes du lot à rejouer")
    calendar,contracts,schedules=build_portfolio()
    calendar["fx_publication_day"]=market.reindex(calendar.index).expected_publication.to_numpy()
    write_json(path/"protocol.json",PROTOCOL)
    write_json(path/"market_calibrator.json",calibrator)
    out.table("market_index_alignment",market,index=True)
    out.table("market_driver_calibration",calibration,index=True)
    budgets=budget_tables(out,calendar,contracts,schedules)
    paths=generate_paths(calibration,calendar)
    np.save(path/"sampled_block_starts.npy",paths["draw_starts"],allow_pickle=False)
    print(json.dumps({"stage":"scenarios","scenarios":PROTOCOL["scenarios"],"days":len(calendar)}),flush=True)
    metrics=monte_carlo_risk(out,calendar,schedules,paths,budgets)
    stress_tests(out,calendar,schedules)
    robustness(out,calibration,calendar,schedules)
    historical_replay(out,market,calibration,calibrator,calendar,schedules)
    summary=dict(protocol=PROTOCOL,calibrator=calibrator,budgets=budgets.to_dict("records"),
                 annual_risk=metrics.loc[metrics.horizon_days.eq(365)].to_dict("records"),
                 simulated_negative_price_observations=int(np.count_nonzero(paths["price"]<0)),
                 scenario_fx_positive=bool(np.all(paths["fx"]>0)),
                 is_simulated=True,historical_availability_proven=False,phase04_intervals_used=False,
                 executed_trades=0,automatic_strategy_selection=False)
    write_json(path/"summary.json",summary)
    write_json(path/"environment.json",dict(python=sys.version,packages={name:version(name) for name in
               ("duckdb","pandas","numpy","scipy","matplotlib","openpyxl")}))
    write_json(path/"method_sources.json",[
        dict(title="Acerbi and Tasche: Expected Shortfall",url="https://arxiv.org/abs/cond-mat/0105191",use="Tail-mass definition; no regulatory compliance claim"),
        dict(title="OFEN electricity prices",url="https://energiedashboard.admin.ch/preise/strom",use="Distinguish day-ahead spot and futures; index-date convention remains hypothetical"),
    ])
    from scripts.portfolio.reporting import generate_report
    generate_report(out,summary)
    export_workbook(out,PROTOCOL)
    for relative,checksum in inputs["files"].items():
        if digest(ROOT/relative)!=checksum:raise ValueError("Dépendance du catalogue modifiée")
    final_code={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/"scripts/portfolio").glob("*.py"))}
    if code!=final_code:raise ValueError("Code modifié pendant la simulation")
    artifacts={str(p.relative_to(path)):digest(p) for p in sorted(path.rglob("*")) if p.is_file()}
    if replay_from:
        expected=json.loads((replay_from/"manifest.json").read_text())["artifacts"]
        if artifacts!=expected:
            changed=[p for p in sorted(set(artifacts)|set(expected)) if artifacts.get(p)!=expected.get(p)]
            raise ValueError(f"Rejeu non identique : {changed}")
    write_json(path/"manifest.json",dict(created_at=datetime.now(UTC).isoformat(),code=code,inputs=inputs,
               protocol=PROTOCOL,artifacts=artifacts,tables=out.tables,replay_identical=bool(replay_from)))
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-from",type=Path)
    args=parser.parse_args()
    root=ROOT/"reports/phase05"
    root.mkdir(exist_ok=True,parents=True)
    target=root/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    with TemporaryDirectory(prefix=".building-",dir=root) as temporary:
        build(Path(temporary),replay_from=args.replay_from)
        os.rename(temporary,target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)),status="completed",replay_identical=bool(args.replay_from))),flush=True)


if __name__=="__main__":main()
