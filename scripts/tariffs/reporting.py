"""Rapport français, figures exportables et classeur déterministe."""
import io
import json
import re
from datetime import datetime
from html import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import pandas as pd

from scripts.analysis.figures import plt


def save(out,name,fig):
    fig.tight_layout()
    fig.savefig(out.path/"figures"/f"{name}.svg",metadata={"Date":None,"Creator":"EnergySupply AI phase 06"})
    fig.savefig(out.path/"figures"/f"{name}.png",dpi=140,metadata={"Software":"EnergySupply AI phase 06"})
    plt.close(fig)

SHEETS={"source_registry":"Sources", "source_coverage":"Couverture",
        "tariff_components":"Composantes", "unit_reconciliation":"Rapprochements",
        "electric_annual_comparison":"Electricite", "gas_annual_comparison":"Gaz",
        "invoice_lines":"Lignes_factures", "invoice_components":"Decomposition_factures",
        "tariff_choice":"Simple_double", "electric_monthly_load":"Consommation_fictive",
        "calendar_daily":"Calendrier", "gas_monthly_load":"Volumes_gaz_fictifs",
        "feed_in_scenarios":"Reprise_simulee", "feed_in_lines":"Lignes_reprise",
        "gas_edition_comparison":"Versions_gaz_2026", "external_source_observations":"Ecart_PDF_site", "requirements":"Exigences"}


def export_workbook(out, protocol):
    stream=io.BytesIO()
    with pd.ExcelWriter(stream,engine="openpyxl") as writer:
        pd.DataFrame([dict(parameter=k,value=json.dumps(v,ensure_ascii=False)) for k,v in protocol.items()]).to_excel(writer,sheet_name="Hypotheses",index=False)
        for table,sheet in SHEETS.items():
            data=pd.read_csv(out.path/"tables"/f"{table}.csv")
            data.to_excel(writer,sheet_name=sheet,index=False)
        writer.book.properties.creator="EnergySupply AI"
        writer.book.properties.title="Tarifs publics et factures simulees"
        writer.book.properties.created=datetime(2000,1,1)
        writer.book.properties.modified=datetime(2000,1,1)
        for sheet in writer.book:
            sheet.freeze_panes="A2"; sheet.auto_filter.ref=sheet.dimensions
            for col in sheet.columns:
                heading=str(col[0].value)
                sheet.column_dimensions[col[0].column_letter].width=min(max(len(heading)+2,15),45)
                for cell in col[1:]:
                    if isinstance(cell.value,(float,int)) and not isinstance(cell.value,bool):
                        # Prices in ct/kWh and kWh quantities keep useful precision; CHF totals show cents.
                        cell.number_format="#,##0.00" if heading.endswith("_chf") else "0.000000"
    target=out.path/"public_tariffs_simulated_bills.xlsx"
    with ZipFile(io.BytesIO(stream.getvalue())) as source,ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for name in sorted(source.namelist()):
            content=source.read(name)
            if name=="docProps/core.xml":
                content=re.sub(rb'(<dcterms:(?:created|modified)\b[^>]*>)[^<]*(</dcterms:(?:created|modified)>)',rb'\g<1>2000-01-01T00:00:00Z\g<2>',content)
            info=ZipInfo(name,date_time=(2000,1,1,0,0,0));info.compress_type=ZIP_DEFLATED
            info.create_system=3;info.external_attr=0o600<<16
            archive.writestr(info,content,compress_type=ZIP_DEFLATED,compresslevel=9)
    return target


def figures(out, electric, gas, breakdown, feed, components, reconciliation):
    feed=feed.copy()
    feed["ht_chf"]=pd.to_numeric(feed.ht_chf)
    def finish(name,fig,ax,title,ylabel):
        ax.set_title(title);ax.set_ylabel(ylabel);ax.grid(axis="y",alpha=.2);save(out,name,fig)
    fig,ax=plt.subplots(figsize=(9,4.7))
    household=electric.loc[electric.load_profile.eq("household")]
    for mode,label in [("simple","Simple"),("double","Double")]:
        data=household.loc[household.tariff_mode.eq(mode)]
        ax.plot(data.year,data.ttc_chf,marker="o",label=label)
    ax.set_xticks(range(2023,2028));ax.legend()
    finish("household_annual",fig,ax,"Facture fictive — ménage, 4 500 kWh/an", "CHF TTC/an")

    fig,ax=plt.subplots(figsize=(10,5))
    identifiers=household.loc[household.tariff_mode.eq("simple"),["invoice_id","year"]]
    data=breakdown.merge(identifiers,on="invoice_id").pivot(index="year",columns="component",values="ht_chf").fillna(0)
    # Tax-exempt local levies and actual VAT remain distinct.
    data["TVA"]=household.loc[household.tariff_mode.eq("simple")].set_index("year").vat_chf.astype(float)
    labels={"energy":"Énergie","network":"Réseau","system_services":"Services système","solidarity":"Solidarité", "winter_reserve":"Réserve", "federal_renewable":"Redevance fédérale","cantonal_energy":"Redevance cantonale","communal_energy":"Redevance communale","public_domain":"Domaine public","fixed_energy":"Base énergie","fixed_network":"Base réseau","metering":"Mesure"}
    data.rename(columns=labels).plot.bar(stacked=True,ax=ax,colormap="tab20",width=.7)
    ax.set_xlabel("Année")
    ax.set_xlabel("Année")
    ax.legend(loc="center left",bbox_to_anchor=(1,0.5),fontsize=8)
    finish("household_components",fig,ax,"Composantes de la facture fictive simple — 4 500 kWh/an", "CHF/an")

    fig,ax=plt.subplots(figsize=(9,4.7))
    data=electric.loc[electric.year.eq(2027)].pivot(index="load_profile",columns="tariff_mode",values="effective_ct_kwh_ttc")
    data=data.reindex(["small_flat","household","heat_pump","small_business"])
    data.index=["1 500 kWh","4 500 kWh","12 000 kWh","35 000 kWh"]
    data.rename(columns={"simple":"Simple","double":"Double"}).plot.bar(ax=ax,rot=0)
    ax.set_xlabel("Consommation annuelle fictive")
    finish("profile_effective_cost",fig,ax,"Barème 2027 — frais fixes inclus", "ct./kWh TTC effectifs")

    fig,ax=plt.subplots(figsize=(9,4.7))
    for bio,label in [(False,"Gaz naturel"),(True,"Option biogaz 10 %")]:
        data=gas.loc[gas.tier.eq("TGN1") & gas.bio10.eq(bio)]
        ax.plot(data.year,data.ttc_chf,marker="o",label=label)
    ax.set_xticks(range(2023,2028));ax.legend()
    finish("gas_annual",fig,ax,"Gaz — 25 000 kWh/an fictifs, catégorie TGN1 fournie", "CHF TTC/an")

    fig,ax=plt.subplots(figsize=(9,4.7))
    for capacity,label in [(10,"10 kVA"),(101,"101 kVA"),(151,"151 kVA")]:
        data=feed.loc[feed.capacity_kva.eq(capacity)&feed.technology.eq("solar")&feed.go_delivered&~feed.vat_registered]
        ax.plot(data.year,data.ht_chf.astype(float)/50,marker="o",label=label)
    ax.set_xticks(range(2022,2028));ax.legend()
    finish("solar_feed_in_history",fig,ax,"Reprise solaire — énergie et GO livrées, zone Viteos", "ct./kWh HT injecté")

    fig,ax=plt.subplots(figsize=(9,4.7))
    data=feed.loc[feed.year.eq(2027)&feed.technology.eq("solar")&~feed.vat_registered&feed.capacity_kva.isin([1,10,100,101,150,151,1000])]
    data.pivot(index="capacity_kva",columns="go_delivered",values="ht_chf").rename(columns={False:"Énergie seule",True:"Avec GO livrées et éligibles"}).plot.bar(ax=ax,rot=0)
    ax.legend(title=None,loc="upper left",bbox_to_anchor=(1,1),fontsize=8)
    ax.set_xlabel("Puissance installée en kVA")
    finish("feed_in_eligibility",fig,ax,"Barème 2027 — injection fictive de 5 000 kWh", "Crédit CHF HT")

    fig,ax=plt.subplots(figsize=(9,4.7))
    data=components.loc[components.profile.isin(["PC_simple","PCS"])&components.unit.eq("CHF/month")].copy()
    data["annual_ht"]=data.rate_ht.astype(float)*12
    data.pivot(index="year",columns="component",values="annual_ht").fillna(0).rename(columns={"fixed_energy":"Base énergie","fixed_network":"Base réseau","metering":"Mesure"}).plot.bar(stacked=True,ax=ax,rot=0)
    ax.set_xlabel("Année")
    ax.set_xlabel("Année")
    ax.legend(title=None)
    finish("fixed_cost_structure",fig,ax,"Passage à la mesure séparée — petit consommateur simple", "CHF HT/an")

    fig,ax=plt.subplots(figsize=(9,4.7))
    data=reconciliation.loc[reconciliation.status.ne("within_rounding")]
    ax.bar(data.period,data.gap_ttc.astype(float),color="#bf463c")
    ax.axhline(0,color="black",linewidth=.8)
    finish("source_total_gaps",fig,ax,"GC-MT 2026 — somme recalculée moins total TTC imprimé", "Écart ct./kWh (document conservé)")


def report(out,summary,electric,gas,choice,reconciliation):
    figures_info=[("household_annual","Factures électriques fictives"),("household_components","Décomposition annuelle"),
        ("profile_effective_cost","Effet des frais fixes"),("gas_annual","Gaz et option biogaz"),
        ("solar_feed_in_history","Historique de reprise solaire"),("feed_in_eligibility","Puissance et garanties d’origine"),
        ("fixed_cost_structure","Structure des frais fixes"),("source_total_gaps","Écarts des totaux sources")]
    body='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phase 06 — Tarifs publics et simulations</title><style>
body{font:16px/1.6 system-ui,sans-serif;max-width:1180px;margin:32px auto;padding:0 24px;color:#163040;background:#f7f9fb}
h1,h2{line-height:1.2}section{background:white;padding:22px;margin:22px 0;border-radius:12px;border:1px solid #d5e0e8}
.notice{border-left:6px solid #c08321;background:#fff7e6;padding:18px}table{border-collapse:collapse;font-size:13px;width:100%}td,th{padding:7px;border-bottom:1px solid #ddd;text-align:right}img{width:100%;height:auto}.scroll{overflow:auto}a{color:#056388}
</style><h1>Tarifs publics et factures simulées</h1><p>Phase 06 · 29 documents archivés · 2022–2027</p>
<div class="notice"><strong>Tous les volumes et toutes les factures sont fictifs.</strong> Tarifs publics de vente et de reprise, sans coût réel d’approvisionnement ni marge reconstituée. Les barèmes 2027 sont annoncés ; aucune consommation 2027 réalisée n’est affirmée. Aucun changement de contrat automatique.</div>
<p>Les comparaisons électriques gardent le volume annuel et la forme fictive du profil ; le calendrier civil change selon l’année. Produit de base hors plus-value avant 2026, Suisse dès 2026 : le mix n’est pas constant. Territoire : ville de Neuchâtel, hors Valangin et Corcelles-Cormondrèche. Fusibles 35 A et comptage double supposés qualifiés.</p>
<p>Montants arrondis par ligne annuelle HT puis TVA au centime ; le TTC indicatif arrondi par kWh du PDF n’est pas multiplié par le volume. Une facture réelle mensuelle peut différer. Les rabais CEL, majorations écologiques, déménagements et raccordements exigent des conditions absentes des scénarios.</p>
<p><a href="public_tariffs_simulated_bills.xlsx">Classeur Excel</a> · <a href="protocol.json">Hypothèses</a> · <a href="summary.json">Synthèse</a> · <a href="tables/source_registry.csv">Sources</a> · <a href="tables/tariff_components.csv">Composantes et preuves</a></p>'''
    anomalies=reconciliation.loc[reconciliation.status.ne("within_rounding"),["document_id","profile","period","printed_ttc","calculated_ttc","gap_ttc"]]
    body+='<section><h2>Réserves sur les sources</h2><p>Les deux totaux TTC GC-MT 2026 ne se rapprochent pas de leurs composantes. Aucun PDF ni montant imprimé n’est modifié. Les factures industrielles complètes restent hors du moteur ; leurs règles de puissance, saisons et réactif demandent une qualification dédiée.</p><div class="scroll">'+anomalies.to_html(index=False,escape=True)+'</div><p>Le PDF gaz 2027 indique une taxe CO₂ de 2,160 ct./kWh ; la <a href="https://www.viteos.ch/tarifs-gaz-naturel-biogaz/">FAQ du fournisseur</a> consultée le 13 décembre 2026 indique 2,158 ct./kWh. Le calcul conserve le PDF archivé. Ce désaccord est non résolu et interdit de présenter ces simulations comme des factures réelles qualifiées.</p></section>'
    for name,title in figures_info:
        body+=f'<section><h2>{escape(title)}</h2><a href="figures/{name}.svg"><img src="figures/{name}.svg" alt="{escape(title)}"></a><a href="figures/{name}.png">PNG</a></section>'
    household=electric.loc[electric.load_profile.eq("household"),["year","tariff_mode","annual_kwh","ttc_chf","change_pct"]]
    gas_small=gas.loc[gas.tier.eq("TGN1"),["year","bio10","annual_kwh","ttc_chf","biogas_assiette_assumed"]]
    for title,frame in [("Ménage fictif — 4 500 kWh",household),("Gaz fictif — TGN1, 25 000 kWh",gas_small)]:
        body+='<section><h2>'+escape(title)+'</h2><div class="scroll">'+frame.to_html(index=False,float_format=lambda x:f"{x:,.2f}",escape=True)+'</div></section>'
    body+='''<section><h2>Conditions de lecture</h2><p>Gaz : la catégorie et le volume de référence sont fournis explicitement, avec fenêtre octobre–septembre pour 2027. Les consommations mensuelles sont synthétiques ; elles ne reproduisent pas la pondération locative officielle. Avant 2026, appliquer le supplément biogaz à tout le volume est une hypothèse signalée ; dès 2026, cette assiette est écrite dans la source. La taxe CO₂ porte sur les 90 % de gaz naturel pour l’option biogaz 10 %.</p>
<p>Les deux éditions gaz 2026 ont les mêmes prix et la même date d’effet ; les conditions ajoutées en novembre sont conservées. Elles ne créent pas un deuxième changement de prix. Pour l’électricité 2026–2027, la borne du 1er janvier découle du millésime annuel de couverture ; ce n’est pas une date d’effet intégralement écrite sur la fiche.</p>
<p>Reprise : solaire (renouvelable non précisé en 2022, utilisé ici pour un cas solaire) et non renouvelable, puissance en kVA, injection nette et garanties d’origine séparées. Pas de conversion kVA→kW ni de minimum légal appliqué automatiquement. Les GO non livrées et les installations de moins de 2 kVA ne donnent pas droit au supplément. La borne GO exactement 2 kVA en 2022 est refusée car ambiguë. La TVA du producteur est un paramètre explicite. Le crédit de reprise n’est pas déduit d’une facture de soutirage dans les scénarios.</p>
<p>Les documents de raccordement, mobilité et frais administratifs sont inventoriés avec leurs cellules, sans les ajouter à une facture récurrente sans événement. Les dates de disponibilité historique ne sont pas prouvées. Les 69 exigences et huit modules du projet gardent leur portée ; les coûts d’achat réels ne sont pas connus.</p></section><section><h2>Fichiers détaillés</h2><ul>'''
    for name in out.tables:body+=f'<li><a href="tables/{name}.csv">{escape(name)}</a></li>'
    body+='</ul></section></html>'
    (out.path/"index.html").write_text(body)
