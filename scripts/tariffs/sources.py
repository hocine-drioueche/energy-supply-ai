"""Lecture des pages auditées, sans écriture au catalogue ni prix saisi à la main."""
import json
import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb
import pandas as pd

from scripts.analysis.phase03 import DATABASE, input_snapshot
from scripts.ingestion.weather_storage import ROOT, digest

NUMBER = r"(?<![\d.])[+-]?\d+\.\d+(?![\d.])"
PAIR = re.compile(r"(" + NUMBER + r")\s*\((" + NUMBER + r")\)(\*{1,2})")
ELECTRIC = {2023:"Tarifs-electriques-2023",2024:"Tarifs-electricite-2024",
            2025:"Tarifs-electriques_2025",2026:"Tarifs-electriques_2026",2027:"Tarfis-electriques-2027"}


class Sources:
    def __init__(self):
        with duckdb.connect(str(DATABASE), read_only=True) as db:
            self.inputs = input_snapshot(db)
            self.pages = db.execute("SELECT * FROM viteos_tariff_pages ORDER BY raw_path,page_number").df()
        self.lookup = {(Path(r.raw_path).stem,int(r.page_number)):r for r in self.pages.itertuples()}
        self.registry = self._registry()
        self.inputs["tariff_pdfs"] = dict(zip(self.registry.raw_path,self.registry.sha256))
        for path, checksum in self.inputs["tariff_pdfs"].items():
            if digest(ROOT/path) != checksum:
                raise ValueError(f"PDF modifié : {path}")
        self.components = []

    def _registry(self):
        rows=[]
        for path, group in self.pages.groupby("raw_path",sort=True):
            text="\n".join(group.text)
            # The month belongs to the effective-date phrase, not the filename or edition footer.
            matches=list(re.finditer(r"(?:valables?|applicables?|tarif)\s+d[èe]s\s+le\s+1\s*(?:er)?\s+(janvier|octobre)\s+(20\d{2})",text,re.I))
            dates=sorted({f"{m[2]}-{'01' if m[1].lower()=='janvier' else '10'}-01" for m in matches})
            relative=Path(path).relative_to("data/raw/viteos/tariffs")
            category=relative.parts[0]
            cover=re.search(r"Prix de l[’']électricité\s+(2026|2027)",group.iloc[0].text)
            annual_cover=bool(not dates and category=="electricity" and cover)
            if annual_cover:dates=[cover[1]+"-01-01"]
            rows.append(dict(document_id=Path(path).stem,raw_path=path,sha256=group.sha256.iloc[0],
                source_id=group.source_id.iloc[0],bytes=(ROOT/path).stat().st_size,
                category=category,pages=len(group),effective_from=dates[0] if len(dates)==1 else None,
                date_status="annual_cover_calendar_convention" if annual_cover else "source_explicit" if len(dates)==1 else "not_qualified",
                date_evidence=cover[0] if annual_cover else " | ".join(dict.fromkeys(m[0] for m in matches)),
                available_at=None,historical_availability_proven=False,
                coverage="components_and_simulation" if category in ("gas","feed_in") else
                         "components_and_small_consumer_simulation" if category=="electricity" else "context_only_conditional_service"))
        frame=pd.DataFrame(rows)
        # A document year gives an analytical annual scope, not a guarantee of future price stability.
        frame["effective_to"]=[f"{value[:4]}-12-31" if isinstance(value,str) else None for value in frame.effective_from]
        frame["end_date_status"]=["calendar_year_analytical_scope" if isinstance(value,str) else "not_qualified" for value in frame.effective_from]
        earlier=frame.document_id.eq("Fiche-tarifaire-GAZ-2023")
        frame.loc[earlier,"effective_to"]=(date(2023,10,1)-timedelta(days=1)).isoformat()
        frame.loc[earlier,"end_date_status"]="next_archived_edition_effective_date"
        if len(frame)!=29 or int(frame.pages.sum())!=110:
            raise ValueError("Inventaire tarifaire différent du lot qualifié")
        return frame

    def page(self, document, page):
        return self.lookup[document,page].text.splitlines()

    def add(self, document, page, profile, component, period, net, gross, unit, start, end, *, vat=None, **extra):
        source=self.lookup[document,page]
        evidence="\n".join(self.page(document,page)[start-1:end])
        if str(net) not in evidence or str(gross) not in evidence:
            raise ValueError("Prix sans preuve dans les lignes sources")
        year=int(re.search(r"20\d{2}",document)[0])
        rate=str(vat if vat is not None else ("0.077" if year<=2023 else "0.081"))
        record=dict(document_id=document,raw_path=source.raw_path,sha256=source.sha256,page=page,
            line_start=start,line_end=end,evidence=evidence,year=year,profile=profile,component=component,
            period=period,unit=unit,rate_ht=str(net),printed_ttc=str(gross),vat_rate=rate,
            calculated_unit_ttc=str(Decimal(str(net))*(1+Decimal(rate))),**extra)
        self.components.append(record)
        return record

    def horizontal(self, document, page):
        rows=[]
        for i,line in enumerate(self.page(document,page),1):
            pairs=PAIR.findall(line)
            if pairs:
                rows.append(dict(start=i,end=i,net=[p[0] for p in pairs],gross=[p[1] for p in pairs],
                                 vat=["0" if p[2]=="**" else None for p in pairs],label=line.strip()))
        return rows

    def vertical(self, document, page):
        rows=[]
        pending=None
        for i,line in enumerate(self.page(document,page),1):
            if re.match(r"\s*1,\s*2,",line):break
            if "TVA" in line:continue
            numbers=re.findall(NUMBER,line)
            if not numbers:continue
            if pending is None:
                pending=(i,numbers)
            else:
                start,net=pending
                if len(net)!=len(numbers):raise ValueError(f"Colonnes ambiguës : {document}/{page}/{start}")
                rows.append(dict(start=start,end=i,net=net,gross=numbers,
                                 vat=["0" if "**" in line else None]*len(net)))
                pending=None
        if pending:raise ValueError(f"Cellule sans contrepartie : {document}/{page}")
        return rows

    def add_row(self, document,page,profile,component,period,row,column=0,unit="ct/kWh",**extra):
        return self.add(document,page,profile,component,period,row["net"][column],row["gross"][column],unit,
                        row["start"],row["end"],vat=row["vat"][column],**extra)

    def electric(self):
        for year,document in ELECTRIC.items():
            if year<=2024:
                page=3; rows=self.horizontal(document,page)
                names=["energy","network","fixed_network"]
                if year==2024:names += ["system_services","winter_reserve"]
                names += ["federal_renewable","cantonal_energy","communal_energy","public_domain"]
                if len(rows)!=len(names):raise ValueError(f"Format B1 modifié : {year}")
                for component,row in zip(names,rows,strict=True):
                    for profile,period,col in [("B1_simple","ALL",0),("B1_double","HP",1),("B1_double","HC",2)]:
                        if component=="fixed_network":col=0 if profile=="B1_simple" else 1
                        elif len(row["net"])==1:col=0
                        if component=="fixed_network" and period=="HC":continue
                        self.add_row(document,page,profile,component,"ALL" if component.startswith("fixed") else period,row,col,
                                     unit="CHF/month" if component.startswith("fixed") else "ct/kWh")
            elif year==2025:
                for page,profiles in [(4,["PC_simple","PC_double"]),(6,["GC-BT"]),(8,["GC-MT"])]:
                    rows=self.horizontal(document,page)
                    names=["energy","network","system_services","winter_reserve","federal_renewable",
                           "cantonal_energy","communal_energy","public_domain","printed_total","fixed_energy","fixed_network"]
                    if page>4:names += ["power","reactive"]
                    if len(rows)!=len(names):raise ValueError("Format 2025 modifié")
                    for component,row in zip(names,rows,strict=True):
                        for profile in profiles:
                            periods=["ALL"] if profile=="PC_simple" or component in ("fixed_energy","fixed_network","power","reactive") else ["HP","HC"]
                            for period in periods:
                                if len(row["net"])==1:col=0
                                elif page==4:
                                    col=0 if profile=="PC_simple" else (1 if len(row["net"])==2 or period=="HP" else 2)
                                else:col=0 if period in ("ALL","HP") else 1
                                if component.startswith("fixed"):col=0 if profile=="PC_simple" or page>4 else 1
                                unit="CHF/month" if component.startswith("fixed") else "CHF/kW/month" if component=="power" else "ct/kVArh" if component=="reactive" else "ct/kWh"
                                self.add_row(document,page,profile,component,period,row,col,unit=unit)
            else:
                for page,profile in [(6,"PCS"),(7,"PCD"),(8,"GC-BT"),(9,"GC-MT")]:
                    rows=self.vertical(document,page)
                    names=["energy","network"]
                    if year==2026:names += ["system_services"]
                    names += ["solidarity","winter_reserve","federal_renewable","cantonal_energy","communal_energy","public_domain","printed_total"]
                    if year==2026:
                        names += ["fixed_energy","fixed_network","metering"]
                        if page>=8:names += ["power","reactive"]
                    else:
                        names += ["metering"]
                        if page>=8:names += ["power"]
                        names += ["fixed_energy","fixed_network"]
                    if len(rows)!=len(names):raise ValueError(f"Format vertical modifié : {year}/{page}/{len(rows)}")
                    for component,row in zip(names,rows,strict=True):
                        periods=["ALL"] if len(row["net"])==1 else ["HP","HC"]
                        for col,period in enumerate(periods):
                            unit="CHF/month" if component.startswith("fixed") or component=="metering" else "CHF/kW/month" if component=="power" else "ct/kVArh" if component=="reactive" else "ct/kWh"
                            self.add_row(document,page,profile,component,period,row,col,unit=unit)

    def gas(self):
        for document in self.registry.loc[self.registry.category.eq("gas"),"document_id"]:
            year=int(re.search(r"20\d{2}",document)[0])
            rows=self.horizontal(document,2) if year<=2025 else self.vertical(document,2)
            if len(rows)!=4:raise ValueError(f"Format gaz modifié : {document}")
            for component,row in zip(["energy_network_power","fixed_energy","co2_tax","biogas_premium"],rows,strict=True):
                for col,profile in enumerate(["TGN1","TGN2","TGN3"]):
                    self.add_row(document,2,profile,component,"ALL",row,col if len(row["net"])>1 else 0,
                                 unit="CHF/month" if component=="fixed_energy" else "ct/kWh")

    def feed_in(self):
        for document in self.registry.loc[self.registry.category.eq("feed_in"),"document_id"]:
            year=int(re.search(r"20\d{2}",document)[0])
            renewable="non-renouvelable" not in document and "ProductionNR" not in document
            kind="solar" if renewable else "nonrenewable"
            if year==2022:specs=[(1,0,30),(2,30,100),(3,100,None)] if renewable else [(1,0,None)]
            elif year==2023:specs=[(2,0,30),(3,30,100),(4,100,None),(5,0,None)] if renewable else [(2,0,None)]
            else:
                cap=150 if year==2027 else 100
                specs=[(2,0,cap),(3,cap,1000)]
            for page,lower,upper in specs:
                pairs=[]
                for i,line in enumerate(self.page(document,page),1):
                    if re.search(r"REGLES|R[èe]gles|Comptage avec courbe",line,re.I):break
                    nums=re.findall(NUMBER,line)
                    if len(nums)==2:pairs.append((i,nums))
                names=["energy_export","guarantee_origin","printed_total"]
                if year==2023 and renewable and page==5:names=["guarantee_origin_only"]
                if len(pairs)!=len(names):raise ValueError(f"Format reprise modifié : {document}/{page}/{len(pairs)}")
                profile=f"{kind}_{page}"
                for component,(line,numbers) in zip(names,pairs,strict=True):
                    self.add(document,page,profile,component,"ALL",*numbers,
                             "CHF/kWh" if year==2022 else "ct/kWh",line,line,
                             capacity_lower_kva=lower,capacity_upper_kva=upper,technology=kind,
                             native_technology_scope="renewable_unspecified" if renewable and year==2022 else kind)

    def numeric_evidence(self):
        rows=[]
        for source in self.pages.itertuples():
            for i,line in enumerate(source.text.splitlines(),1):
                numbers=re.findall(NUMBER,line)
                if numbers:
                    rows.append(dict(document_id=Path(source.raw_path).stem,sha256=source.sha256,page=source.page_number,
                        line=i,evidence=line.strip(),numbers_json=json.dumps(numbers),status="raw_numeric_evidence_not_automatic_billing"))
        return pd.DataFrame(rows)

    def extract(self):
        self.electric(); self.gas(); self.feed_in()
        frame=pd.DataFrame(self.components)
        keys=["document_id","page","profile","component","period"]
        if frame.duplicated(keys).any():raise ValueError("Doublon de composante")
        frame["effective_from"]=frame.document_id.map(self.registry.set_index("document_id").effective_from)
        if frame.effective_from.isna().any():raise ValueError("Composante sans date d’effet prouvée")
        return frame
