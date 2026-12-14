"""Recette indépendante : preuves PDF, décimales, quantités, calendrier et Excel."""
import argparse
import json
import math
import re
from datetime import UTC, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import duckdb
import numpy as np
import pandas as pd
from openpyxl import load_workbook

from scripts.analysis.phase03 import DATABASE, input_snapshot
from scripts.ingestion.weather_storage import ROOT, digest
from scripts.tariffs.reporting import SHEETS


def require(condition,message):
    if not condition:raise ValueError(message)


def read(run,name,*,strings=False):
    return pd.read_csv(run/"tables"/f"{name}.csv",dtype=str if strings else None,keep_default_na=not strings)


def cents(value):
    return value.quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)


def manifest_check(run):
    manifest=json.loads((run/"manifest.json").read_text())
    for relative,checksum in manifest["artifacts"].items():
        require(digest(run/relative)==checksum,f"Artefact modifié : {relative}")
    for group in (manifest["inputs"]["files"],manifest["inputs"]["tariff_pdfs"],manifest["code"]):
        for relative,checksum in group.items():require(digest(ROOT/relative)==checksum,f"Entrée/code modifié : {relative}")
    require(len(list((run/"figures").glob("*.svg")))==len(list((run/"figures").glob("*.png")))==8,"Figures manquantes")
    require(not re.search(r'(?:src|<link[^>]+href)=[\"\']https?://',(run/"index.html").read_text()),"Ressource distante dans le rapport local")
    with duckdb.connect(str(DATABASE),read_only=True) as db:
        current=input_snapshot(db)
    for key in current:require(current[key]==manifest["inputs"][key],"Catalogue ou liste de dépendances modifié")
    return manifest


def validate(run,replay):
    original=manifest_check(run); repeated=manifest_check(replay)
    require(repeated["replay_identical"] and original["artifacts"]==repeated["artifacts"],"Rejeu différent")
    require(original["inputs"]==repeated["inputs"] and original["code"]==repeated["code"],"Provenance du rejeu différente")
    registry=read(run,"source_registry")
    components=read(run,"tariff_components",strings=True)
    require(len(registry)==29 and registry.pages.sum()==110 and len(components)==402,"Périmètre tarifaire modifié")
    require(not registry.historical_availability_proven.any(),"Disponibilité historique inventée")
    require(registry.date_status.value_counts().to_dict()=={"source_explicit":26,"annual_cover_calendar_convention":2,"not_qualified":1},"Dates d’effet non qualifiées")
    registry_by_id=registry.set_index("document_id")
    require(registry_by_id.loc["Fiche-tarifaire-GAZ-2023","effective_to"]=="2023-09-30","Fin du premier barème gaz 2023 erronée")
    require(registry_by_id.loc["Tarifs-gaz_2026","effective_from"]==registry_by_id.loc["Tarifs-gaz_2026_vNovembre","effective_from"]=="2026-01-01","Faux changement de date en novembre")
    with duckdb.connect(str(DATABASE),read_only=True) as db:
        pages={(Path(path).stem,int(number)):(text,checksum) for path,number,text,checksum in db.execute(
            "SELECT raw_path,page_number,text,sha256 FROM viteos_tariff_pages").fetchall()}
    for row in components.to_dict("records"):
        text,checksum=pages[row["document_id"],int(row["page"])]
        lines=text.splitlines()[int(row["line_start"])-1:int(row["line_end"])]
        evidence="\n".join(lines)
        require(evidence==row["evidence"] and checksum==row["sha256"],"Preuve de cellule altérée")
        require(row["rate_ht"] in evidence and row["printed_ttc"] in evidence,"Prix absent de la preuve")
        expected=Decimal(row["rate_ht"])*(1+Decimal(row["vat_rate"]))
        require(expected==Decimal(row["calculated_unit_ttc"]),"TVA unitaire erronée")
    # Independent readings from specific source cells, covering changed editions and price units.
    fixtures=[("Tarifs-electriques-2023",3,"B1_simple","energy","ALL","18.01"),
        ("Tarifs-electricite-2024",3,"B1_simple","winter_reserve","ALL","1.20"),
        ("Tarifs-electriques_2025",4,"PC_simple","fixed_energy","ALL","5.00"),
        ("Tarifs-electriques_2026",6,"PCS","energy","ALL","12.53"),
        ("Tarifs-electriques_2026",9,"GC-MT","printed_total","HP","20.63"),
        ("Tarfis-electriques-2027",6,"PCS","network","ALL","11.30"),
        ("Tarfis-electriques-2027",6,"PCS","metering","ALL","6.20"),
        ("Fiche-tarifaire-GAZ-2023-octobre",2,"TGN1","energy_network_power","ALL","14.87"),
        ("Tarifs-gaz_2026_vNovembre",2,"TGN1","co2_tax","ALL","2.158"),
        ("Tarifs-gaz_2027",2,"TGN1","co2_tax","ALL","2.160"),
        ("Tarifs-de-reprise-renouvelable-2022",1,"solar_1","energy_export","ALL","0.04919"),
        ("E_ProductionERPI_2027",2,"solar_2","energy_export","ALL","7.50"),
        ("E_ProductionERPI_2027",3,"solar_3","energy_export","ALL","6.50")]
    for document,page,profile,component,period,rate in fixtures:
        selected=components.loc[components.document_id.eq(document)&components.page.eq(str(page))&components.profile.eq(profile)&components.component.eq(component)&components.period.eq(period)]
        require(len(selected)==1 and selected.rate_ht.iloc[0]==rate,"Cellule témoin divergente")
    # Rebuild all monetary lines directly with Decimal; do not call the production billing engine.
    invoice_lines=read(run,"invoice_lines",strings=True);feed_lines=read(run,"feed_in_lines",strings=True)
    electric=read(run,"electric_annual_comparison",strings=True);gas=read(run,"gas_annual_comparison",strings=True)
    feed=read(run,"feed_in_scenarios",strings=True)
    expected_profiles={}
    statements={}
    for row in electric.to_dict("records"):
        year=int(row["year"]);mode=row["tariff_mode"]
        expected_profiles[row["invoice_id"]]=f"B1_{mode}" if year<2025 else f"PC_{mode}" if year==2025 else "PCS" if mode=="simple" else "PCD"
        statements[row["invoice_id"]]=row
        require(Decimal(row["hp_kwh"])+Decimal(row["hc_kwh"])==Decimal(row["annual_kwh"]),"Bilan HP/HC erroné")
    for row in gas.to_dict("records"):
        expected_profiles[row["invoice_id"]]=row["tier"];statements[row["invoice_id"]]=row
        if row["year"]=="2027":require(row["reference_basis"]=="previous_October_September","Référence gaz 2027 non qualifiée")
    for row in feed.to_dict("records"):
        statements[row["invoice_id"]]=row
        capacity=Decimal(row["capacity_kva"])
        candidates=components.loc[components.year.eq(row["year"])&components.technology.eq(row["technology"])&components.component.eq("energy_export")]
        eligible=[r for r in candidates.to_dict("records") if Decimal(r["capacity_lower_kva"])<capacity and
            (not r["capacity_upper_kva"] or Decimal(r["capacity_upper_kva"])>=capacity)]
        require(len(eligible)==1,"Éligibilité de puissance ambiguë")
        expected_profiles[row["invoice_id"]]=eligible[0]["profile"]
    combined=pd.concat([invoice_lines,feed_lines],ignore_index=True)
    for row in combined.to_dict("records"):
        selected=components.loc[components.document_id.eq(row["document_id"])&components.page.eq(row["page"])&
            components.profile.eq(expected_profiles[row["invoice_id"]])&components.component.eq(row["component"])&components.period.eq(row["period"])]
        require(len(selected)==1,"Composante source non unique pour facture")
        source=selected.iloc[0]
        unit_price=Decimal(source.rate_ht)/(100 if source.unit.startswith("ct/") else 1)
        require(unit_price==Decimal(row["unit_price_chf"]),"Prix facture différent du barème")
        vat=Decimal(source.vat_rate)
        statement=statements[row["invoice_id"]]
        if "vat_registered" in statement and statement["vat_registered"]=="False":vat=Decimal(0)
        require(vat==Decimal(row["vat_rate"]),"Assujettissement TVA incorrect")
        quantity=Decimal(row["quantity"])
        exact=quantity*unit_price;net=cents(exact);tax=cents(net*vat)
        require(exact==Decimal(row["exact_ht_chf"]) and net==Decimal(row["ht_chf"]) and
                tax==Decimal(row["vat_chf"]) and net+tax==Decimal(row["ttc_chf"]),"Réconciliation monétaire indépendante échouée")
        require(row["is_simulated"]=="True","Ligne non marquée fictive")
    for identifier,group in combined.groupby("invoice_id"):
        for field in ("ht_chf","vat_chf","ttc_chf"):
            require(sum(map(Decimal,group[field]),Decimal(0))==Decimal(statements[identifier][field]),"Total facture différent des lignes")
    gas_month=read(run,"gas_monthly_load",strings=True)
    for row in invoice_lines.to_dict("records"):
        statement=statements[row["invoice_id"]]
        if statement.get("energy")=="electricity":
            expected=Decimal(12) if row["quantity_unit"]=="month" else Decimal(statement["annual_kwh"] if row["period"]=="ALL" else statement[row["period"].lower()+"_kwh"])
        else:
            months=list(map(int,row["months"].split(",")))
            period=gas_month.loc[gas_month.year.eq(statement["year"])&gas_month.tier.eq(statement["tier"])&gas_month.month.isin(list(map(str,months)))]
            expected=Decimal(len(months)) if row["quantity_unit"]=="month" else sum(map(Decimal,period.kwh),Decimal(0))
            if row["component"]=="co2_tax" and statement["bio10"]=="True":expected*=Decimal("0.9")
        require(expected==Decimal(row["quantity"]),"Assiette, période ou abonnement facturé incorrect")
    for row in feed_lines.to_dict("records"):
        statement=statements[row["invoice_id"]]
        require(Decimal(row["quantity"])==Decimal(statement["injection_kwh"]),"Volume de reprise erroné")
        if row["component"]=="guarantee_origin":
            require(statement["go_delivered"]=="True" and Decimal(statement["capacity_kva"])>=2,"GO non livrée ou inéligible facturée")
    # Daily clock lengths are reconstructed using civil datetime boundaries independently of pandas sampling.
    days=read(run,"calendar_daily");zone=ZoneInfo("Europe/Zurich")
    for row in days.itertuples():
        day=datetime.fromisoformat(row.local_day).replace(tzinfo=zone)
        duration=((day+timedelta(days=1)).astimezone(UTC)-day.astimezone(UTC)).total_seconds()/3600
        require(row.hours==duration and row.quarters==duration*4,"Durée civile incorrecte")
    for year,group in days.groupby("year"):
        require(group.hours.eq(23).sum()==group.hours.eq(25).sum()==1,"DST non conservé")
        require(len(group)==(366 if year==2024 else 365),"Jour absent")
    monthly=read(run,"electric_monthly_load")
    for statement in electric.loc[electric.tariff_mode.eq("double")].to_dict("records"):
        group=monthly.loc[monthly.year.eq(int(statement["year"]))&monthly.load_profile.eq(statement["load_profile"])]
        require(abs(group.kwh.sum()-float(statement["annual_kwh"]))<1e-6,"Énergie annuelle non conservée")
        require(abs(group.loc[group.high_period,"kwh"].sum()-float(statement["hp_kwh"]))<1e-6,"Énergie HP non conservée")
    reconciliation=read(run,"unit_reconciliation",strings=True)
    anomaly=[]
    for row in reconciliation.to_dict("records"):
        parts=components.loc[components.document_id.eq(row["document_id"])&components.page.eq(row["page"])&components.profile.eq(row["profile"])&components.unit.eq(row["unit"])&components.period.isin(["ALL",row["period"]])&components.component.ne("printed_total")]
        ht=sum(map(Decimal,parts.rate_ht),Decimal(0))
        gross=sum((Decimal(r.rate_ht)*(1+Decimal(r.vat_rate)) for r in parts.itertuples()),Decimal(0))
        require(ht==Decimal(row["calculated_ht"]) and gross==Decimal(row["calculated_ttc"]),"Total de source non rapproché indépendamment")
        if abs(ht-Decimal(row["printed_ht"]))>Decimal("0.01") or abs(gross-Decimal(row["printed_ttc"]))>Decimal("0.01"):anomaly.append(row)
    require(len(anomaly)==2 and all(r["profile"]=="GC-MT" and r["document_id"]=="Tarifs-electriques_2026" for r in anomaly),"Anomalies sources non attendues")
    editions=read(run,"gas_edition_comparison")
    require(len(editions)==12 and editions.same_rate.all() and not editions.conditions_identical.any(),"Éditions gaz 2026 mal distinguées")
    observation=read(run,"external_source_observations",strings=True)
    require(len(observation)==1 and observation.web_ct_kwh.iloc[0]=="2.158" and observation.pdf_ct_kwh.iloc[0]=="2.160"
        and observation.status.iloc[0]=="unresolved_pdf_web_difference" and observation.real_billing_qualified.iloc[0]=="False", "Désaccord PDF/site non conservé")
    workbook=run/"public_tariffs_simulated_bills.xlsx"
    with ZipFile(workbook) as archive:require(all(info.date_time==(2000,1,1,0,0,0) for info in archive.infolist()),"Métadonnées Excel variables")
    book=load_workbook(workbook,read_only=True,data_only=True)
    cell_count=0
    try:
        require(set(book.sheetnames)=={"Hypotheses",*SHEETS.values()},"Feuille Excel absente")
        for name,sheet in SHEETS.items():
            expected=read(run,name)
            values=list(book[sheet].values)
            require(list(values[0])==list(expected.columns) and len(values)==len(expected)+1,"Schéma Excel incorrect")
            for actual,reference in zip(values[1:],expected.itertuples(index=False,name=None)):
                for value,source in zip(actual,reference):
                    cell_count+=1
                    if pd.isna(source):require(value in (None,""),"Absence remplacée par zéro dans Excel")
                    elif isinstance(source,(bool,np.bool_)):require(value==source,"Indicateur Excel altéré")
                    elif isinstance(source,(int,float,np.number)):require(isinstance(value,(int,float)) and math.isclose(value,source,rel_tol=1e-11,abs_tol=1e-8),"Valeur Excel altérée")
                    else:require(str(value)==str(source),"Texte Excel altéré")
    finally:book.close()
    requirements=(ROOT/"docs/02_business_requirements.md").read_text()
    ids=re.findall(r"\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|",requirements)
    require(len(ids)==len(set(ids))==69 and len(re.findall(r"^### M\d{2} -",requirements,flags=re.MULTILINE))==8,"Périmètre métier modifié")
    require(set(read(run,"requirements").requirement)=={f"TAR-{i:02}" for i in range(1,7)},"Exigence tarifaire omise")
    manifest_check(run)
    return dict(status="passed_with_documented_limits",phase=6,is_simulated=True,deterministic_replay=True,
        inputs_unchanged=True,documents=29,pages=110,components_checked=len(components),
        independent_fixture_cells=len(fixtures),financial_lines_checked=len(combined),invoices_checked=len(statements),
        calendar_days_checked=len(days),source_totals_checked=len(reconciliation),source_total_anomalies=len(anomaly),
        xlsx_data_sheets_checked=len(SHEETS),xlsx_cells_checked=cell_count,tables=len(original["tables"]),figures=8,
        artifact_count=len(original["artifacts"]),input_files=len(original["inputs"]["files"]),modules=8,requirements=69,
        run=str(run.relative_to(ROOT)),replay=str(replay.relative_to(ROOT)),
        checks=["source_hashes_and_pdf_cell_evidence","manual_source_fixture_cells","independent_decimal_accounting",
                "independent_period_and_quantity_bases","independent_capacity_and_vat_eligibility","civil_day_durations",
                "source_totals_and_anomalies_preserved","gas_same_effective_date_versions","gas_2027_pdf_web_conflict_preserved",
                "excel_cells_and_metadata","69_requirements_8_modules"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path,required=True);parser.add_argument("--replay",type=Path,required=True)
    args=parser.parse_args()
    result=validate(args.run.resolve(),args.replay.resolve())
    target=ROOT/"reports/phase06/validation"/datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(exist_ok=False,parents=True)
    result["created_at"]=datetime.now(UTC).isoformat();result["checker_sha256"]=digest(Path(__file__))
    (target/"report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(dict(validation=str((target/"report.json").relative_to(ROOT)),status=result["status"])))


if __name__=="__main__":main()
