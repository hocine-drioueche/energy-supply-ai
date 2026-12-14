"""Rapport français, figures autonomes et Excel aux métadonnées fixes."""
import io
import json
import re
from datetime import datetime
from html import escape
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import pandas as pd

from scripts.analysis.figures import plt

SHEETS = {
    'production_monthly': 'Production_mensuelle', 'production_annual': 'Production_annuelle',
    'production_shares': 'Parts_production_CH', 'go_movements': 'GO_mouvements',
    'go_totals': 'GO_totaux', 'viteos_declared': 'Viteos_declare',
    'supplier_benchmarks': 'References_fournisseurs', 'renewable_mix': 'Parts_renouvelables',
    'factor_evidence': 'Preuves_facteurs', 'category_factors': 'Facteurs_categories',
    'environmental_validation': 'Rapprochement_environnement', 'simulated_inventory': 'Lots_fictifs',
    'simulated_allocations': 'Allocations_fictives', 'simulated_quarters': 'Couverture_trimestres',
    'simulated_coverage': 'Couverture_annuelle', 'transition_scenarios': 'Transition_fictive',
    'regulatory_rules': 'Regles_documentees', 'web_observations': 'Controles_web',
    'source_registry': 'Sources', 'requirements': 'Exigences',
}


def workbook(out, protocol):
    stream = io.BytesIO()
    with pd.ExcelWriter(stream, engine='openpyxl') as writer:
        pd.DataFrame([dict(parameter=k, value=json.dumps(v, ensure_ascii=False)) for k, v in protocol.items()]).to_excel(writer, sheet_name='Hypotheses', index=False)
        for name, sheet in SHEETS.items():
            # Keep exact GO decimal strings and factor evidence as text in every export.
            pd.read_csv(out.path/'tables'/f'{name}.csv', dtype=str, keep_default_na=False).to_excel(writer, sheet_name=sheet, index=False)
        writer.book.properties.creator = 'EnergySupply AI'
        writer.book.properties.created = writer.book.properties.modified = datetime(2000, 1, 1)
        for sheet in writer.book:
            sheet.freeze_panes = 'A2'
            sheet.auto_filter.ref = sheet.dimensions
            for col in sheet.columns:
                sheet.column_dimensions[col[0].column_letter].width = min(45, max(16, len(str(col[0].value))+2))
    with ZipFile(io.BytesIO(stream.getvalue())) as original, ZipFile(out.path/'green_energy_simulations.xlsx', 'w') as archive:
        for name in sorted(original.namelist()):
            content = original.read(name)
            if name == 'docProps/core.xml':
                content = re.sub(rb'(<dcterms:(?:created|modified)\b[^>]*>)[^<]*(</dcterms:(?:created|modified)>)', rb'\g<1>2000-01-01T00:00:00Z\g<2>', content)
            info = ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o600 << 16
            archive.writestr(info, content, compress_type=ZIP_DEFLATED, compresslevel=9)


def figures(out, tables):
    def save(name, fig, ax, title, ylabel):
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        fig.tight_layout()
        for extension in ('png', 'svg'):
            metadata = {'Software': 'EnergySupply AI phase 07'} if extension == 'png' else {'Date': None, 'Creator': 'EnergySupply AI phase 07'}
            fig.savefig(out.path/'figures'/f'{name}.{extension}', dpi=140, metadata=metadata)
        plt.close(fig)

    data = tables['production_annual']
    fig, ax = plt.subplots(figsize=(10, 5))
    for technology, label in [('Photovoltaik', 'Photovoltaïque'), ('Flusskraft', 'Fil de l’eau'), ('Speicherkraft', 'Stockage')]:
        group = data.loc[data.technology.eq(technology) & data.year.le(2025)]
        ax.plot(group.year, group.published_gwh/1000, marker='o', label=label)
    ax.legend()
    save('production_ch', fig, ax, 'Production publiée CH — statut réalisé non qualifié', 'TWh publiés/an')

    fig, ax = plt.subplots(figsize=(10, 5))
    data = tables['viteos_declared']
    for column, label in [(14, 'Hydraulique'), (15, 'Solaire'), (23, 'Gaz naturel')]:
        group = data.loc[data.source_column.eq(column)]
        ax.plot(group.reporting_year, group.value, marker='o', label=label)
    ax.legend()
    save('declared_mix', fig, ax, 'Mix déclaré Viteos — pas une production propre', 'Part déclarée (%)')

    fig, ax = plt.subplots(figsize=(10, 5))
    data = tables['go_totals'].loc[lambda x: x.unit.eq('kWh')].copy()
    data.index = data.operation.map({'emission_kwh': 'Émission', 'cancellation_ch_kwh': 'Annulation CH', 'export_kwh': 'Export', 'import_kwh': 'Import', 'expiration_kwh': 'Expiration'})
    pd.DataFrame({'Positifs': data.positive_raw.astype(float)/1e9, 'Négatifs conservés': data.negative_raw.astype(float)/1e9}).plot.bar(ax=ax, rot=0)
    save('go_movements', fig, ax, 'Cohortes de production 2025 — instantané au 08.07.2026', 'TWh de GO, pas de flux physique')

    fig, ax = plt.subplots(figsize=(9, 5))
    data = tables['environmental_validation']
    ax.scatter(data.calculated_co2_g_kwh.astype(float), data.declared_co2_g_kwh.astype(float), s=12, alpha=.5)
    upper = max(data.calculated_co2_g_kwh.astype(float).max(), data.declared_co2_g_kwh.astype(float).max())
    ax.plot([0, upper], [0, upper], color='black', linewidth=1)
    ax.set_xlabel('CO₂ direct reconstruit (g/kWh)')
    save('environmental_validation', fig, ax, 'Déclarations fournisseurs 2025 et facteurs directs', 'CO₂ direct déclaré (g/kWh)')

    fig, ax = plt.subplots(figsize=(10, 5))
    data = tables['simulated_quarters'].loc[lambda x: x.scenario.eq('seasonal_mismatch')].copy()
    data = data.set_index('quarter')[['demand_mwh', 'eligible_mwh', 'allocated_mwh']].astype(float)
    data.rename(columns={'demand_mwh': 'Ventes fictives', 'eligible_mwh': 'GO éligibles', 'allocated_mwh': 'GO affectées'}).plot.bar(ax=ax, rot=0)
    ax.set_xlabel('Trimestre de production et livraison 2027')
    save('quarter_mismatch', fig, ax, '10 000 MWh de GO pour 10 000 MWh vendus : décalage saisonnier', 'MWh fictifs')

    fig, ax = plt.subplots(figsize=(11, 5))
    data = tables['simulated_coverage'].set_index('scenario')[['allocated_mwh', 'deficit_mwh']].astype(float)
    data.index = ['Décalage', 'Aligné', 'Efficacité −10 %', 'Annulation tardive', 'Objectif suisse']
    data.rename(columns={'allocated_mwh': 'Couverts', 'deficit_mwh': 'Déficit'}).plot.bar(stacked=True, ax=ax, rot=12)
    ax.set_xlabel('Scénario fictif — cible volontaire 100 % renouvelable')
    save('coverage_scenarios', fig, ax, 'Couverture trimestrielle cumulée, sans compensation des excédents', 'MWh fictifs')

    fig, ax = plt.subplots(figsize=(10, 5))
    data = tables['transition_scenarios'].copy()
    data['direct_co2_tonnes'] = data.direct_co2_tonnes.astype(float)
    totals = data.groupby('scenario', sort=False).direct_co2_tonnes.sum()
    totals.index = ['Référence fossile', 'Substitution solaire', 'Mix renouvelable', 'Efficacité et substitution']
    totals.plot.bar(ax=ax, rot=12, color='#277f73')
    ax.set_xlabel('Scénarios distincts du mix Viteos et des lots GO')
    save('transition_direct_co2', fig, ax, 'Attribution directe sous hypothèses — aucun effet physique démontré', 'Tonnes de CO₂ direct attribué')


def report(out, tables, summary):
    body = '''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Phase 07 — Transition énergétique et certificats</title><style>
body{font:16px/1.6 system-ui;max-width:1180px;margin:32px auto;padding:0 24px;color:#183a40;background:#f5f8f8}
section{padding:22px;background:white;margin:20px 0;border:1px solid #d5e0df;border-radius:12px}img{width:100%;height:auto}.scroll{overflow:auto}table{border-collapse:collapse;font-size:13px;width:100%}td,th{padding:6px;border-bottom:1px solid #ddd}.notice{border-left:6px solid #b67a15;padding:20px;background:#fff3dc}a{color:#08685e}
</style><h1>Transition énergétique et garanties d’origine</h1>
<div class="notice"><strong>Tous les lots de certificats, ventes et scénarios sont fictifs.</strong> Aucun achat ni annulation réelle. Les données publiques CH et les déclarations fournisseurs restent distinctes des portefeuilles simulés.</div>
<p>Production OFEN : valeurs publiées dont le statut réalisé/estimé n’est pas qualifié ; aucune donnée future n’est promue en observation. Les totaux annuels incomplets restent absents. L’hydraulique de stockage ne démontre pas une production renouvelable nette du pompage.</p>
<p>Les GO 2025 sont un instantané au 8 juillet 2026 ; mouvements signés conservés, sans identification d’un stock Viteos. Les échanges de certificats ne sont pas des flux électriques. Les moyennes fournisseurs sont pondérées par les volumes disponibles, avec couverture et référence hors Viteos explicites. Une absence n’est jamais remplacée par zéro.</p>
<p><a href="green_energy_simulations.xlsx">Classeur Excel</a> · <a href="protocol.json">Hypothèses</a> · <a href="summary.json">Synthèse</a></p>'''
    for name in ('production_ch', 'declared_mix', 'go_movements', 'environmental_validation', 'quarter_mismatch', 'coverage_scenarios', 'transition_direct_co2'):
        body += f'<section><a href="figures/{name}.svg"><img src="figures/{name}.svg" alt="{escape(name)}"></a><a href="figures/{name}.png">PNG</a></section>'
    body += '<section><h2>Couverture fictive — objectif volontaire</h2><div class="scroll">'+tables['simulated_coverage'].to_html(index=False, escape=True)+'</div></section>'
    body += '''<section><h2>Méthode et limites</h2>
<p>Le moteur affecte une GO une seule fois, à la livraison du même trimestre et de la même année. Réception, annulation antérieure, renouvelabilité, objectif suisse éventuel et échéance sont contrôlés. Les scénarios annulent après la livraison annuelle. Ils ne reproduisent pas une comptabilité réglementaire exhaustive : notamment, la part annuelle encouragée RPC n’est pas répartie. L’objectif fictif est de 100 % de GO renouvelables ; il ne constitue pas un seuil légal.</p>
<p>Le <a href="https://www.bfe.admin.ch/fr/marquage-courant">périmètre trimestriel 2027 de l’OFEN</a> a été contrôlé le 14 décembre 2026, ainsi que sa <a href="https://www.bfe.admin.ch/fr/questions-et-reponses-garantie-dorigine">FAQ</a>. Le registre des règles renvoie au guide archivé, avec page et empreinte. Les observations web sont manuelles, sans archive HTML. Ce registre est une veille bornée, pas une certification de conformité.</p>
<p>CO₂ : facteurs directs de marquage applicables dès 2025, lus dans la première feuille du XLSX Pronovo. La contribution directe de RPC et les déchets des catégories non nucléaires sont supposés nuls, avec hypothèses explicites. Les facteurs de cycle de vie de l’autre feuille ne sont pas utilisés. Un CO₂ direct nul ne signifie pas zéro émission de cycle de vie ; une variation de mix déclaré ou de GO ne démontre aucune émission physique évitée.</p>
<p>Les parts renouvelables historiques dérivées restent absentes lorsqu’une composante manque. Les déchets renouvelables absents avant 2022 ne sont pas imputés. La RPC est présentée séparément puis ajoutée sous la convention renouvelable documentée. Le volume déclaré Pronovo de Viteos reste distinct du volume distribué publié par l’entreprise.</p>
<p>Aucun prix de transaction de GO, coût interne, rentabilité ou marge n’est connu. Aucun seuil réglementaire universel, éligibilité étrangère réelle ou certification d’installation n’est inféré. Toutes les sorties restent locales ; les droits de redistribution doivent être vérifiés avant transfert.</p></section><section><h2>Tables et preuves</h2><ul>'''
    for name in out.tables:
        body += f'<li><a href="tables/{name}.csv">{escape(name)}</a></li>'
    (out.path/'index.html').write_text(body+'</ul></section></html>')
