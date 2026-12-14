"""Lot tarifaire local immuable : python -m scripts.tariffs.run_phase06."""
import argparse
import json
import os
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.analysis.phase03 import Outputs, write_json
from scripts.ingestion.weather_storage import ROOT, digest
from scripts.tariffs.analysis import (PROTOCOL, WEB_OBSERVATION, comparison_tables, coverage_table, electric_scenarios,
                                      feed_in_scenarios, gas_scenarios)
from scripts.tariffs.engine import reconcile_unit_totals
from scripts.tariffs.reporting import export_workbook, figures, report
from scripts.tariffs.sources import Sources


def code_snapshot():
    paths=list((ROOT/"scripts/tariffs").glob("*.py"))+[
        ROOT/"scripts/analysis/phase03.py",ROOT/"scripts/analysis/figures.py",ROOT/"scripts/ingestion/weather_storage.py"]
    return {str(p.relative_to(ROOT)):digest(p) for p in sorted(paths)}


def build(path, *, replay_from=None):
    code=code_snapshot()
    sources=Sources(); components=sources.extract()
    if replay_from:
        previous=json.loads((replay_from/"manifest.json").read_text())
        if previous["code"]!=code or previous["inputs"]!=sources.inputs or previous["protocol"]!=PROTOCOL:
            raise ValueError("Code, entrées ou hypothèses différents du lot à rejouer")
    out=Outputs(path)
    out.table("source_registry",sources.registry)
    out.table("source_coverage",coverage_table(sources.registry))
    out.table("numeric_source_evidence",sources.numeric_evidence())
    out.table("tariff_components",components)
    reconciliation=reconcile_unit_totals(components)
    out.table("unit_reconciliation",reconciliation)
    electric,e_lines,e_month,days=electric_scenarios(components)
    gas,g_lines,g_month=gas_scenarios(components)
    feed,f_lines=feed_in_scenarios(components)
    lines=pd.concat([e_lines,g_lines],ignore_index=True)
    electric,gas,breakdown,choice=comparison_tables(electric,gas,lines)
    for name,frame in [("electric_annual_comparison",electric),("gas_annual_comparison",gas),
                       ("invoice_lines",lines),("invoice_components",breakdown),("tariff_choice",choice),
                       ("electric_monthly_load",e_month),("calendar_daily",days),("gas_monthly_load",g_month),
                       ("feed_in_scenarios",feed),("feed_in_lines",f_lines)]:out.table(name,frame)
    left=components.loc[components.document_id.eq("Tarifs-gaz_2026"),["profile","component","rate_ht","vat_rate"]]
    right=components.loc[components.document_id.eq("Tarifs-gaz_2026_vNovembre"),["profile","component","rate_ht","vat_rate"]]
    editions=left.merge(right,on=["profile","component"],suffixes=("_original","_november"),validate="one_to_one")
    editions["same_rate"]=editions.rate_ht_original.eq(editions.rate_ht_november)&editions.vat_rate_original.eq(editions.vat_rate_november)
    editions["effective_from"]="2026-01-01";editions["conditions_identical"]=False
    out.table("gas_edition_comparison",editions)
    observation=dict(WEB_OBSERVATION)
    pdf_rate=components.loc[components.document_id.eq(observation["pdf_document"])&components.profile.eq("TGN1")&components.component.eq("co2_tax"),"rate_ht"].iloc[0]
    observation["pdf_ct_kwh"]=pdf_rate
    out.table("external_source_observations",pd.DataFrame([observation]))
    requirements=pd.DataFrame([
        dict(requirement="TAR-01",status="delivered_with_scope_limits",proof="source_registry; source_coverage; numeric_source_evidence; tariff_components",limit="Condition-specific services and industrial 2023-2024 tables are catalogued, not fully executable."),
        dict(requirement="TAR-02",status="delivered_with_assumptions",proof="electric_annual_comparison; gas_annual_comparison",limit="Constant fictitious annual volume, changing calendar; electricity product mix not held constant."),
        dict(requirement="TAR-03",status="delivered_with_source_anomaly",proof="tariff_components; unit_reconciliation; invoice_components",limit="GC-MT 2026 two printed TTC totals unreconciled; no source correction."),
        dict(requirement="TAR-04",status="delivered_simulation",proof="invoice_lines; electric_annual_comparison; gas_annual_comparison",limit="Annual small-consumer electricity and gas only; no certified bill or industrial full billing."),
        dict(requirement="TAR-05",status="delivered_simulation",proof="tariff_choice; electric_monthly_load; gas_monthly_load; calendar_daily",limit="Four synthetic electrical profiles; gas tier explicitly supplied, not inferred."),
        dict(requirement="TAR-06",status="delivered_with_eligibility_limits",proof="feed_in_scenarios; feed_in_lines; tariff_components",limit="kVA eligibility, GO and VAT conditional, service area only; no universal statutory minimum or netting.")])
    out.table("requirements",requirements)
    summary=dict(phase=6,status="completed_with_documented_limits",is_simulated=True,
        documents=len(sources.registry),pages=len(sources.pages),components=len(components),
        electric_invoices=len(electric),gas_invoices=len(gas),feed_in_scenarios=len(feed),
        unreconciled_printed_totals=reconciliation.loc[reconciliation.status.ne("within_rounding")].to_dict("records"),
        gas_2026_prices_identical=bool(editions.same_rate.all()),gas_2026_conditions_identical=False,
        gas_2027_pdf_web_tax_difference=observation,
        unqualified_document_dates=sources.registry.loc[sources.registry.date_status.eq("not_qualified"),"document_id"].tolist(),
        annual_calendar_date_conventions=sources.registry.loc[sources.registry.date_status.eq("annual_cover_calendar_convention"),"document_id"].tolist(),
        real_bills=0,procurement_cost_known=False,automatic_tariff_changes=0,investing_used=False,
        historical_availability_proven=False)
    write_json(path/"protocol.json",PROTOCOL)
    write_json(path/"summary.json",summary)
    write_json(path/"environment.json",dict(python=sys.version,packages={name:version(name) for name in ("pandas","numpy","duckdb","matplotlib","openpyxl")}))
    write_json(path/"method_sources.json",[
        dict(url="https://www.viteos.ch/tarifs-electriques/",use="Provider document inventory; archived PDF editions remain calculation authority"),
        dict(url="https://www.viteos.ch/tarifs-gaz-naturel-biogaz/",use="Provider gas editions and compensation context; rates from archived PDF"),
        dict(url="https://www.viteos.ch/wp-content/tarifs/tarifs_electriques.json",use="Machine-readable current electric schedule consulted, not substituted for historical PDFs")])
    figures(out,electric,gas,breakdown,feed,components,reconciliation)
    report(out,summary,electric,gas,choice,reconciliation)
    export_workbook(out,PROTOCOL)
    for group in (sources.inputs["files"],sources.inputs["tariff_pdfs"]):
        for relative,checksum in group.items():
            if digest(ROOT/relative)!=checksum:raise ValueError("Entrée modifiée pendant le lot")
    if code_snapshot()!=code:raise ValueError("Code modifié pendant le lot")
    artifacts={str(p.relative_to(path)):digest(p) for p in sorted(path.rglob("*")) if p.is_file()}
    if replay_from:
        expected=json.loads((replay_from/"manifest.json").read_text())["artifacts"]
        if artifacts!=expected:
            raise ValueError(f"Rejeu non identique : {[p for p in sorted(set(artifacts)|set(expected)) if artifacts.get(p)!=expected.get(p)]}")
    write_json(path/"manifest.json",dict(created_at=datetime.now(UTC).isoformat(),code=code,inputs=sources.inputs,
        protocol=PROTOCOL,artifacts=artifacts,tables=out.tables,replay_identical=bool(replay_from)))
    return summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay-from",type=Path)
    args=parser.parse_args()
    root=ROOT/"reports/phase06";root.mkdir(exist_ok=True,parents=True)
    target=root/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    with TemporaryDirectory(prefix=".building-",dir=root) as temporary:
        build(Path(temporary),replay_from=args.replay_from)
        os.rename(temporary,target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)),status="completed",replay_identical=bool(args.replay_from))),flush=True)


if __name__=="__main__":main()
