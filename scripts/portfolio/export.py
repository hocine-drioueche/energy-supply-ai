"""Classeur exploitable et reproductible : dates ZIP et propriétés normalisées."""
import io
import json
import re
from datetime import datetime
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

import pandas as pd


SHEETS={
    "budget_summary":"Budgets", "synthetic_contracts":"Contrats_fictifs", "portfolio_monthly_positions":"Positions_mensuelles",
    "portfolio_daily_positions":"Positions_journalieres", "budget_risk_metrics":"VaR_ES_budget",
    "es_factor_attribution":"Contributions_ES", "deterministic_stresses":"Stress_tests",
    "analytic_sensitivities":"Sensibilites", "risk_assumption_sensitivity":"Hypotheses_risque",
    "monte_carlo_convergence":"Convergence", "historical_index_replay":"Rejeu_portefeuille_fictif",
}


def export_workbook(out,protocol):
    stream=io.BytesIO()
    with pd.ExcelWriter(stream,engine="openpyxl") as writer:
        assumptions=pd.DataFrame([dict(parameter=k,value=json.dumps(v,ensure_ascii=False),is_simulated=True) for k,v in protocol.items()])
        assumptions.to_excel(writer,sheet_name="Hypotheses",index=False)
        for table,sheet in SHEETS.items():
            data=pd.read_csv(out.path/"tables"/f"{table}.csv")
            data.to_excel(writer,sheet_name=sheet,index=False)
        book=writer.book
        book.properties.creator="EnergySupply AI - simulation"
        book.properties.title="Portefeuille et risques entierement fictifs"
        book.properties.description="Research simulation; no real portfolio, orders or regulatory VaR"
        book.properties.created=datetime(2000,1,1)
        book.properties.modified=datetime(2000,1,1)
        for sheet in book:
            sheet.freeze_panes="A2"
            sheet.auto_filter.ref=sheet.dimensions
            for column in sheet.columns:
                heading=str(column[0].value)
                sheet.column_dimensions[column[0].column_letter].width=min(max(len(heading)+2,15),42)
                for cell in column[1:]:
                    if isinstance(cell.value,(int,float)) and not isinstance(cell.value,bool):
                        cell.number_format="0.0%" if heading in ("coverage_ratio","level") else "#,##0.00"
    source=ZipFile(io.BytesIO(stream.getvalue()))
    target=out.path/"simulated_portfolio_risk.xlsx"
    with source,ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for name in sorted(source.namelist()):
            content=source.read(name)
            if name=="docProps/core.xml":
                content=re.sub(rb'(<dcterms:(?:created|modified)\b[^>]*>)[^<]*(</dcterms:(?:created|modified)>)',
                               rb'\g<1>2000-01-01T00:00:00Z\g<2>',content)
            info=ZipInfo(name,date_time=(2000,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            info.create_system=3
            info.external_attr=0o600<<16
            archive.writestr(info,content,compress_type=ZIP_DEFLATED,compresslevel=9)
    return target
