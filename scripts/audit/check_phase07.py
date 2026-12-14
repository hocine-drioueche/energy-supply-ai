"""Recette indépendante : agrégats source, allocations, facteurs et cellules Excel."""
import argparse
import calendar
import json
import math
import re
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

import duckdb
import pandas as pd
from openpyxl import load_workbook

from scripts.analysis.phase03 import DATABASE, input_snapshot
from scripts.green.reporting import SHEETS
from scripts.ingestion.weather_storage import ROOT, digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(run, name):
    return pd.read_csv(run/'tables'/f'{name}.csv', dtype=str, keep_default_na=False)


def close(actual, expected):
    require(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=1e-7), 'Agrégat numérique divergent')


def manifest_check(run):
    manifest = json.loads((run/'manifest.json').read_text())
    for relative, checksum in manifest['artifacts'].items():
        require(digest(run/relative) == checksum, f'Artefact modifié : {relative}')
    for group in (manifest['inputs']['files'], manifest['inputs']['raw_files'], manifest['code']):
        for relative, checksum in group.items():
            require(digest(ROOT/relative) == checksum, f'Entrée/code modifié : {relative}')
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        for key, value in input_snapshot(db).items():
            require(value == manifest['inputs'][key], 'Catalogue ou dépendance modifié')
    html = (run/'index.html').read_text()
    require(not re.search(r'(?:src|<link[^>]+href)=[\"\']https?://', html), 'Ressource distante')
    for link in re.findall(r'(?:href|src)="([^"]+)"', html):
        if not link.startswith(('https://', '#')):
            require((run/link).is_file(), f'Lien local absent : {link}')
    require(len(list((run/'figures').glob('*.svg'))) == len(list((run/'figures').glob('*.png'))) == 7, 'Figure manquante')
    return manifest


def validate(run, replay):
    original, repeated = manifest_check(run), manifest_check(replay)
    require(repeated['replay_identical'] and original['artifacts'] == repeated['artifacts'], 'Rejeu différent')
    require(original['inputs'] == repeated['inputs'] and original['code'] == repeated['code'], 'Provenance différente')
    monthly, annual = read(run, 'production_monthly'), read(run, 'production_annual')
    movements, totals = read(run, 'go_movements'), read(run, 'go_totals')
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        production = db.execute('SELECT target_date,energy_source_raw,production_gwh FROM ofen_electricity_production_published').df()
        production['year'] = production.target_date.dt.year
        production['month'] = production.target_date.dt.month
        grouped = production.groupby(['year', 'month', 'energy_source_raw'])
        require(len(monthly) == len(grouped), 'Mois omis')
        for row in monthly.itertuples():
            group = grouped.get_group((int(row.year), int(row.month), row.technology))
            expected = calendar.monthrange(int(row.year), int(row.month))[1]
            complete = len(group) == expected and group.production_gwh.notna().all()
            require((row.complete == 'True') == complete, 'Couverture mensuelle erronée')
            require(int(row.days) == len(group) and int(row.numeric_days) == group.production_gwh.count(), 'Compte de jours erroné')
            if complete:
                close(row.published_gwh, group.production_gwh.sum())
            else:
                require(row.published_gwh == '', 'Mois incomplet annualisé')
        for row in annual.itertuples():
            group = production.loc[production.year.eq(int(row.year)) & production.energy_source_raw.eq(row.technology)]
            expected = 366 if calendar.isleap(int(row.year)) else 365
            complete = len(group) == expected and group.production_gwh.notna().all()
            require((row.complete == 'True') == complete, 'Couverture annuelle erronée')
            if complete:
                close(row.published_gwh, group.production_gwh.sum())
            else:
                require(row.published_gwh == '', 'Année incomplète annualisée')
        for row in read(run, 'production_shares').itertuples():
            group = annual.loc[annual.year.eq(row.year)].set_index('technology')
            if group.complete.eq('True').all() and len(group) == 6:
                amounts = group.published_gwh.map(float)
                total = amounts.sum()
                close(row.total_published_gwh, total)
                close(row.pv_share_pct, 100*amounts['Photovoltaik']/total)
                close(row.hydro_share_pct, 100*(amounts['Flusskraft']+amounts['Speicherkraft'])/total)
            else:
                require(row.total_published_gwh == row.pv_share_pct == row.hydro_share_pct == '', 'Parts d’année incomplète inventées')
        go_count = db.execute('SELECT count(*) FROM pronovo_go_transactions').fetchone()[0]
        # Six requêtes sur les colonnes natives, sans l’unpivot du moteur de production.
        keys = ['production_quarter', 'energy_source_raw', 'country_raw']
        for total in totals.itertuples():
            operation = total.operation
            require(operation in {'emission_kwh', 'cancellation_ch_kwh', 'export_kwh', 'import_kwh', 'expiration_kwh', 'ex_domain_cancellation_unit_unqualified'}, 'Opération inconnue')
            source = db.execute(f'''SELECT production_quarter,energy_source_raw,country_raw,
                count(*) AS records, count({operation}) AS numeric_records,
                count(*) FILTER(WHERE {operation}<0) AS negative_records,
                sum(greatest({operation},0)) AS positive,
                sum(least({operation},0)) AS negative, sum({operation}) AS net
                FROM pronovo_go_transactions GROUP BY ALL''').fetchall()
            exported = movements.loc[movements.operation.eq(operation)]
            require(len(source) == len(exported), 'Groupes GO omis')
            lookup = {tuple(str(v) for v in values[:3]): values[3:] for values in source}
            for row in exported.to_dict('records'):
                records, numeric, negatives, positive, negative, net = lookup[tuple(row[k] for k in keys)]
                require((int(row['source_records']), int(row['numeric_records']), int(row['negative_records'])) == (records, numeric, negatives), 'Comptes GO altérés')
                require(tuple(Decimal(row[k]) for k in ('positive_raw', 'negative_raw', 'net_raw')) == (positive, negative, net), 'Mouvements signés altérés')
            require(int(total.source_records) == go_count, 'Compte source GO divergent')
            for key, position in [('positive_raw', 6), ('negative_raw', 7), ('net_raw', 8)]:
                require(Decimal(getattr(total, key)) == sum((values[position] for values in source), Decimal(0)), 'Total GO divergent')
        source = db.execute('SELECT * FROM pronovo_supplier_indicators ORDER BY reporting_year,supplier_id,source_column').df()
        viteos = read(run, 'viteos_declared')
        native_viteos = source.loc[source.supplier_id.eq(77258)].set_index(['reporting_year', 'source_column'])
        require(len(viteos) == len(native_viteos), 'Indicateur Viteos omis')
        for row in viteos.itertuples():
            actual = native_viteos.loc[(int(row.reporting_year), int(row.source_column))]
            native_value = '' if pd.isna(actual.value_raw) else str(actual.value_raw)
            require(row.value_raw == native_value and row.raw_path == actual.raw_path and row.sha256 == actual.sha256, 'Mix Viteos altéré')
        benchmarks = read(run, 'supplier_benchmarks')
        for row in benchmarks.itertuples():
            group = source.loc[source.reporting_year.eq(int(row.reporting_year)) & source.source_column.eq(int(row.source_column))]
            if row.population == 'excluding_viteos':
                group = group.loc[group.supplier_id.ne(77258)]
            positive = group.loc[group.delivered_kwh.gt(0)]
            valid = positive.loc[positive.value.notna()]
            close(row.positive_volume_kwh, positive.delivered_kwh.sum())
            close(row.used_volume_kwh, valid.delivered_kwh.sum())
            require(int(row.suppliers_used) == len(valid) and int(row.suppliers_total) == len(group), 'Population pondérée divergente')
            if valid.delivered_kwh.sum():
                close(row.weighted_value, (valid.value*valid.delivered_kwh).sum()/valid.delivered_kwh.sum())
                close(row.volume_coverage_pct, 100*valid.delivered_kwh.sum()/positive.delivered_kwh.sum())
            else:
                require(row.weighted_value == '', 'Moyenne absente inventée')
        for row in read(run, 'renewable_mix').itertuples():
            group = source.loc[source.supplier_id.eq(int(row.supplier_id)) & source.reporting_year.eq(int(row.reporting_year))].set_index('source_column').value
            values = group.reindex(range(14, 20))
            if values.isna().any():
                require(row.renewable_ex_rpc_pct == row.renewable_with_rpc_pct == '', 'Absence renouvelable imputée')
            else:
                close(row.renewable_ex_rpc_pct, values.sum())
                close(row.renewable_with_rpc_pct, values.sum()+group[20])
            domestic = group.reindex(range(27, 33))
            if domestic.isna().any():
                require(row.renewable_ch_ex_rpc_pct == '', 'Absence origine suisse imputée')
            else:
                close(row.renewable_ch_ex_rpc_pct, domestic.sum())
        for row in read(run, 'regulatory_rules').itertuples():
            checksum, text = db.execute('SELECT sha256,text FROM source_document_pages WHERE raw_path=? AND page_number=?', [row.raw_path, int(row.page)]).fetchone()
            require(checksum == row.sha256, 'Preuve réglementaire altérée')
            tokens = {'quarter_matching': '2027', 'annual_communication': 'une fois par an',
                      'publication': 'juin', 'expiration': 'douze mois', 'rpc_annual': 'chiffre annuel'}
            require(tokens[row.rule_id] in text, 'Règle absente de la page citée')
    # Lecture des cellules XLSX natives, sans environmental_factors/direct_indicators.
    evidence = read(run, 'factor_evidence')
    native = load_workbook(ROOT/evidence.raw_path.iloc[0], read_only=True, data_only=True)
    try:
        sheet = native[evidence.sheet.iloc[0]]
        cells = list(sheet.values)
        for row in evidence.itertuples():
            actual = cells[int(row.source_row)-1]
            require(Decimal(str(actual[2])) == Decimal(row.co2_g_kwh), 'Facteur CO2 divergent')
            require(str(actual[4]) == row.category_raw, 'Catégorie source altérée')
            require((actual[3] is None and row.waste_mg_kwh == '') or str(actual[3]) == row.waste_mg_kwh, 'Déchets source altérés')
    finally:
        native.close()
    factors = read(run, 'category_factors').set_index('source_column')
    for column, factor in factors.iterrows():
        if column == '20':
            require(factor.status == 'explicit_zero_assumption_rpc' and Decimal(factor.co2_g_kwh) == Decimal(factor.waste_mg_kwh) == 0, 'Hypothèse RPC non explicite')
        else:
            entries = evidence.loc[evidence.category.eq(factor.category)]
            require(len(entries) > 0 and set(entries.co2_g_kwh.map(Decimal)) == {Decimal(factor.co2_g_kwh)}, 'Facteur catégoriel différent de la source')
            if column == '21':
                require(set(entries.waste_mg_kwh.map(Decimal)) == {Decimal(factor.waste_mg_kwh)}, 'Déchets nucléaires différents de la source')
            else:
                require(entries.waste_mg_kwh.eq('').all() and Decimal(factor.waste_mg_kwh) == 0, 'Hypothèse déchets non nucléaires contredite')
    environmental = read(run, 'environmental_validation')
    require(len(environmental) == source.loc[source.reporting_year.eq(2025)].supplier_id.nunique(), 'Fournisseur environnemental omis')
    for row in environmental.itertuples():
        group = source.loc[source.supplier_id.eq(int(row.supplier_id)) & source.reporting_year.eq(2025)].set_index('source_column')
        for field in ('co2_g_kwh', 'waste_mg_kwh'):
            expected = sum((Decimal(group.loc[int(column), 'value_raw'])*Decimal(factor[field])/100 for column, factor in factors.iterrows()), Decimal(0))
            require(expected == Decimal(getattr(row, 'calculated_'+field)), 'Reconstruction environnementale divergente')
            require(expected-Decimal(getattr(row, 'declared_'+field)) == Decimal(getattr(row, 'gap_'+field)), 'Écart environnemental divergent')
    inventory, allocations = read(run, 'simulated_inventory'), read(run, 'simulated_allocations')
    quarters = read(run, 'simulated_quarters')
    require(not inventory.duplicated(['scenario', 'lot_id']).any(), 'Réemploi GO')
    for row in quarters.itertuples():
        lots = inventory.loc[inventory.scenario.eq(row.scenario) & inventory.production_start.str[5:7].eq(f'{int(row.quarter)*3-2:02}')]
        eligible = Decimal(0)
        for item in lots.itertuples():
            require(item.production_start.startswith('2027-') and item.production_end.startswith('2027-') and item.is_simulated == 'True', 'Période ou simulation non qualifiée')
            end, cancel, receive = map(date.fromisoformat, (item.production_end, item.cancellation_on, item.received_on))
            expiry = date(2028, 5, 31) if int(row.quarter) == 1 else date(2028, end.month, end.day)
            accepted = receive <= cancel <= expiry and item.already_cancelled == 'False' and item.renewable == 'True' and (item.domestic_only == 'False' or item.country == 'CH')
            used = allocations.loc[allocations.scenario.eq(item.scenario) & allocations.lot_id.eq(item.lot_id)]
            require(len(used) == 1 and used.expiry_on.iloc[0] == expiry.isoformat(), 'Lot/échéance non rapproché')
            amount, allocated, unused = map(Decimal, (item.mwh, used.allocated_mwh.iloc[0], used.unused_mwh.iloc[0]))
            require(0 <= allocated <= amount and amount == allocated+unused, 'Volume GO non conservé')
            require((used.eligibility.iloc[0] == 'eligible') == accepted, 'Éligibilité GO divergente')
            if accepted:
                eligible += amount
            else:
                require(allocated == 0, 'GO exclue affectée')
        demand = Decimal(row.demand_mwh)
        require(Decimal(row.eligible_mwh) == eligible and Decimal(row.allocated_mwh) == min(eligible, demand), 'Allocation trimestrielle divergente')
        require(Decimal(row.deficit_mwh) == max(demand-eligible, 0) and Decimal(row.surplus_mwh) == max(eligible-demand, 0), 'Déficit/excédent divergent')
    expected_coverage = {'seasonal_mismatch': 7600, 'quarter_aligned': 10000, 'efficiency_10pct': 7200, 'late_cancellation': 4800, 'domestic_target': 7000}
    for row in read(run, 'simulated_coverage').itertuples():
        group = quarters.loc[quarters.scenario.eq(row.scenario)]
        require(Decimal(row.allocated_mwh) == expected_coverage[row.scenario], 'Scénario témoin divergent')
        for field in ('demand_mwh', 'allocated_mwh', 'deficit_mwh', 'surplus_mwh'):
            require(Decimal(getattr(row, field)) == sum(map(Decimal, group[field]), Decimal(0)), 'Total annuel fictif divergent')
        require(Decimal(row.coverage_pct) == Decimal(row.allocated_mwh)/Decimal(row.demand_mwh)*100, 'Taux de couverture divergent')
    for scenario, group in read(run, 'transition_scenarios').groupby('scenario'):
        require(sum(map(Decimal, group.share_pct)) == 100, 'Mix fictif incomplet')
        require(sum(map(Decimal, group.attributed_mwh)) == Decimal(group.demand_mwh.iloc[0]), 'Énergie de transition non conservée')
        for row in group.itertuples():
            factor = factors.loc[factors.category.eq(row.category)].iloc[0]
            require(Decimal(row.direct_co2_tonnes) == Decimal(row.attributed_mwh)*Decimal(factor.co2_g_kwh)/1000, 'Émissions directes divergentes')
    workbook = run/'green_energy_simulations.xlsx'
    with ZipFile(workbook) as archive:
        require(all(info.date_time == (2000, 1, 1, 0, 0, 0) for info in archive.infolist()), 'Métadonnées Excel variables')
    book = load_workbook(workbook, read_only=True, data_only=True)
    count = 0
    try:
        require(set(book.sheetnames) == {'Hypotheses', *SHEETS.values()}, 'Feuille Excel absente')
        for name, sheet in SHEETS.items():
            expected = read(run, name)
            rows = book[sheet].values
            require(list(next(rows)) == list(expected.columns), 'En-tête Excel divergent')
            actual_rows = list(rows)
            require(len(actual_rows) == len(expected), 'Lignes Excel absentes')
            for actual, reference in zip(actual_rows, expected.itertuples(index=False, name=None)):
                for value, text in zip(actual, reference):
                    require(('' if value is None else str(value)) == text, 'Cellule Excel divergente')
                    count += 1
    finally:
        book.close()
    requirements = (ROOT/'docs/02_business_requirements.md').read_text()
    ids = re.findall(r'\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|', requirements)
    require(len(ids) == len(set(ids)) == 69 and len(re.findall(r'^### M\d{2} -', requirements, re.MULTILINE)) == 8, 'Périmètre métier modifié')
    require(set(read(run, 'requirements').requirement) == {f'GRE-{n:02}' for n in range(1, 9)}, 'Exigence omise')
    manifest_check(run)
    return dict(status='passed_with_documented_limits', phase=7, deterministic_replay=True,
                inputs_unchanged=True, go_source_records=go_count, go_groups_checked=len(movements),
                production_months_checked=len(monthly), production_years_checked=len(annual),
                supplier_benchmarks_checked=len(benchmarks), environmental_suppliers_checked=len(environmental),
                factor_rows_checked=len(evidence), simulated_lots_checked=len(inventory),
                simulated_quarters_checked=len(quarters), xlsx_cells_checked=count, xlsx_sheets=len(book.sheetnames),
                artifact_count=len(original['artifacts']), input_files=len(original['inputs']['files']),
                tables=len(original['tables']), figures=7, modules=8, requirements=69,
                run=str(run.relative_to(ROOT)), replay=str(replay.relative_to(ROOT)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--replay', type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.run.resolve(), args.replay.resolve())
    target = ROOT/'reports/phase07/validation'/datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    result.update(created_at=datetime.now(UTC).isoformat(), checker_sha256=digest(Path(__file__)))
    (target/'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(dict(validation=str((target/'report.json').relative_to(ROOT)), status=result['status'])))


if __name__ == '__main__':
    main()
