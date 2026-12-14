"""Agrégats locaux bornés ; observations, déclarations et scénarios séparés."""
import calendar
import io
import unicodedata
from datetime import date
from decimal import Decimal
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from scripts.green.engine import allocate, direct_indicators
from scripts.ingestion.weather_storage import ROOT, read_audited_raw

PROTOCOL = dict(version=1, phase=7, production_years=list(range(2015, 2026)),
                production_status='published_unqualified', geography='CH',
                supplier_years=list(range(2012, 2026)), go_production_year=2025,
                go_evaluated_on='2026-07-08', simulation_year=2027,
                cancellation_on='2028-05-31', demand_mwh=[3000, 2200, 1800, 3000],
                target='100% renewable GO, voluntary fictional target; no RPC allocation modeled',
                direct_factors='Archived XLSX marking factors valid from delivery year 2025',
                rpc_direct_co2_assumed_zero=True, nonnuclear_waste_assumed_zero=True,
                missing_policy='No imputation; structural missing components remain absent',
                historical_availability_proven=False, real_go_prices_known=False,
                real_positions_known=False, investing_used=False, certified_compliance=False,
                scenario_policy='Deterministic hypothetical scenarios, no probability or recommendation')

CATEGORIES = {
    14: 'Energie hydraulique', 15: 'Energie solaire', 16: 'Energie éolienne',
    17: 'Biomasse', 18: 'Déchets urbains renouvelables', 19: 'Géothermie',
    20: 'RPC', 21: 'Energie nucléaire', 22: 'Pétrole', 23: 'Gaz naturel',
    24: 'Charbon', 25: 'Déchets urbains non renouvelable',
}


def normalize(text):
    return ' '.join(unicodedata.normalize('NFKC', str(text)).split())


def production_tables(db):
    frame = db.execute('SELECT * FROM ofen_electricity_production_published ORDER BY target_date,energy_source_raw').df()
    if set(frame.unit) != {'GWh'} or set(frame.geography) != {'CH'}:
        raise ValueError('Unité ou périmètre de production modifié')
    if frame.duplicated(['target_date', 'energy_source_raw']).any():
        raise ValueError('Clé de production dupliquée')
    frame['year'] = frame.target_date.dt.year
    frame['month'] = frame.target_date.dt.month
    records = []
    for (year, month, technology), group in frame.groupby(['year', 'month', 'energy_source_raw'], sort=True):
        expected = calendar.monthrange(year, month)[1]
        complete = len(group) == expected and group.production_gwh.notna().all()
        records.append(dict(year=year, month=month, technology=technology, days=len(group),
                            expected_days=expected, numeric_days=group.production_gwh.count(), complete=complete,
                            published_gwh=group.production_gwh.sum() if complete else None,
                            observed_partial_sum_gwh=group.production_gwh.sum(min_count=1),
                            after_audit_reference_days=int(group.after_audit_reference.sum()),
                            raw_path=group.raw_path.iloc[0], sha256=group.sha256.iloc[0],
                            geography='CH', status='published_unqualified', is_simulated=False))
    monthly = pd.DataFrame(records)
    annual = []
    for (year, technology), group in monthly.groupby(['year', 'technology'], sort=True):
        complete = len(group) == 12 and bool(group.complete.all())
        annual.append(dict(year=year, technology=technology, months=len(group),
                           complete_months=int(group.complete.sum()), complete=complete,
                           published_gwh=group.published_gwh.sum() if complete else None,
                           geography='CH', status='published_unqualified', is_simulated=False))
    annual = pd.DataFrame(annual)
    shares = []
    for year, group in annual.groupby('year'):
        complete = len(group) == 6 and bool(group.complete.all())
        values = group.set_index('technology').published_gwh
        total = values.sum() if complete else None
        shares.append(dict(year=year, complete_six_sources=complete, total_published_gwh=total,
                           pv_gwh=values['Photovoltaik'],
                           hydro_gwh=values[['Flusskraft', 'Speicherkraft']].sum(min_count=2),
                           pv_share_pct=100*values['Photovoltaik']/total if total else None,
                           hydro_share_pct=100*values[['Flusskraft', 'Speicherkraft']].sum()/total if total else None,
                           geography='CH', status='published_unqualified',
                           hydro_is_net_renewable_proven=False))
    return monthly, annual, pd.DataFrame(shares)


def go_tables(db):
    scope = db.execute('SELECT DISTINCT production_year,evaluated_on FROM pronovo_go_transactions').fetchall()
    if scope != [(PROTOCOL['go_production_year'], date.fromisoformat(PROTOCOL['go_evaluated_on']))]:
        raise ValueError('Cohorte ou instantané GO différent du protocole')
    operations = ['emission_kwh', 'cancellation_ch_kwh', 'export_kwh', 'import_kwh',
                  'expiration_kwh', 'ex_domain_cancellation_unit_unqualified']
    values = ','.join(f"('{op}',{op})" for op in operations)
    result = db.execute(f"""
        SELECT production_year, production_quarter, evaluated_on, energy_source_raw, country_raw,
               operation, count(*) AS source_records,
               count(amount) AS numeric_records,
               count(*) FILTER(WHERE amount<0) AS negative_records,
               sum(CASE WHEN amount>0 THEN amount ELSE 0 END)::VARCHAR AS positive_raw,
               sum(CASE WHEN amount<0 THEN amount ELSE 0 END)::VARCHAR AS negative_raw,
               sum(amount)::VARCHAR AS net_raw,
               min(raw_path) AS raw_path, min(sha256) AS sha256
        FROM pronovo_go_transactions CROSS JOIN LATERAL (VALUES {values}) v(operation,amount)
        GROUP BY production_year,production_quarter,evaluated_on,energy_source_raw,country_raw,operation
        ORDER BY production_quarter,energy_source_raw,country_raw,operation
    """).df()
    result['unit'] = result.operation.map(lambda x: 'unqualified' if x.startswith('ex_domain') else 'kWh')
    result['is_simulated'] = False
    # Decimal strings survive CSV/Excel without binary rounding of signed movements.
    totals = []
    for operation, group in result.groupby('operation', sort=True):
        totals.append(dict(operation=operation, unit=group.unit.iloc[0],
                           source_records=int(group.source_records.sum()),
                           negative_records=int(group.negative_records.sum()),
                           positive_raw=str(sum(map(Decimal, group.positive_raw), Decimal(0))),
                           negative_raw=str(sum(map(Decimal, group.negative_raw), Decimal(0))),
                           net_raw=str(sum(map(Decimal, group.net_raw), Decimal(0))),
                           production_year=2025, evaluated_on='2026-07-08',
                           is_final_calendar_balance=False, is_simulated=False))
    return result, pd.DataFrame(totals)


def mix_tables(db):
    source = db.execute('SELECT * FROM pronovo_supplier_indicators ORDER BY reporting_year,supplier_id,source_column').df()
    if source.duplicated(['supplier_id', 'reporting_year', 'source_column']).any():
        raise ValueError('Clé fournisseur/année/indicateur dupliquée')
    viteos = source.loc[source.supplier_id.eq(77258)].copy()
    benchmark = []
    for (year, column), group in source.groupby(['reporting_year', 'source_column'], sort=True):
        for scope in ('all_suppliers', 'excluding_viteos'):
            population = group if scope == 'all_suppliers' else group.loc[group.supplier_id.ne(77258)]
            positive = population.delivered_kwh.gt(0)
            valid = positive & population.value.notna()
            denom = population.loc[positive, 'delivered_kwh'].sum()
            used = population.loc[valid, 'delivered_kwh'].sum()
            benchmark.append(dict(reporting_year=year, source_column=column,
                                  indicator_raw=group.indicator_raw.iloc[0], unit=group.unit.iloc[0],
                                  population=scope, suppliers_total=len(population), suppliers_used=int(valid.sum()),
                                  positive_volume_kwh=denom, used_volume_kwh=used,
                                  volume_coverage_pct=100*used/denom if denom else None,
                                  weighted_value=(population.loc[valid, 'value']*population.loc[valid, 'delivered_kwh']).sum()/used if used else None))
    pivot = source.pivot(index=['supplier_id', 'reporting_year'], columns='source_column', values='value')
    renewable = pivot[list(range(14, 20))].sum(axis=1, min_count=6).rename('renewable_ex_rpc_pct').to_frame()
    renewable['renewable_with_rpc_pct'] = renewable.renewable_ex_rpc_pct + pivot[20]
    renewable['renewable_ch_ex_rpc_pct'] = pivot[list(range(27, 33))].sum(axis=1, min_count=6)
    renewable['observed_renewable_components'] = pivot[list(range(14, 20))].notna().sum(axis=1)
    metadata = source.drop_duplicates(['supplier_id', 'reporting_year'])[
        ['supplier_id', 'reporting_year', 'supplier_name', 'delivered_kwh', 'raw_path', 'sha256', 'source_row']]
    renewable = renewable.reset_index().merge(metadata, validate='one_to_one')
    renewable['is_simulated'] = False
    return source, viteos, pd.DataFrame(benchmark), renewable


def environmental_factors():
    path = next((ROOT/'data/raw/pronovo/environmental').glob('*.xlsx')).relative_to(ROOT)
    raw, checksum = read_audited_raw(path)
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    sheet = book["Marquage de l'électricité"]
    evidence = []
    for row_number, row in enumerate(sheet.values, 1):
        if row_number < 4:
            continue
        category = normalize(row[4])
        if row[2] is None:
            raise ValueError('Facteur CO2 direct absent')
        evidence.append(dict(category=category, category_raw=row[4], technology_raw=row[0],
                             co2_g_kwh=str(row[2]), waste_mg_kwh=None if row[3] is None else str(row[3]),
                             sheet=sheet.title, source_row=row_number, co2_cell=f'C{row_number}',
                             waste_cell=f'D{row_number}', raw_path=str(path), sha256=checksum,
                             valid_from_delivery_year=2025))
    book.close()
    evidence = pd.DataFrame(evidence)
    factors, registry = {}, []
    for column, category in CATEGORIES.items():
        if category == 'RPC':
            co2, waste = Decimal(0), Decimal(0)
            status, source_rows = 'explicit_zero_assumption_rpc', ''
        else:
            group = evidence.loc[evidence.category.eq(category)]
            if group.empty or group.co2_g_kwh.map(Decimal).nunique() != 1:
                raise ValueError('Facteur catégoriel absent ou ambigu')
            co2 = Decimal(group.co2_g_kwh.iloc[0])
            wastes = group.waste_mg_kwh.dropna().map(Decimal).unique()
            if category == 'Energie nucléaire':
                if len(wastes) != 1 or group.waste_mg_kwh.isna().any():
                    raise ValueError('Facteur déchets nucléaires absent ou ambigu')
                waste, status = wastes[0], 'source_category_unique'
            else:
                if len(wastes):
                    raise ValueError('Hypothèse déchets non nucléaires contredite')
                waste, status = Decimal(0), 'source_co2_nonnuclear_waste_assumed_zero'
            source_rows = ','.join(map(str, group.source_row))
        factors[category] = dict(co2_g_kwh=co2, waste_mg_kwh=waste)
        registry.append(dict(source_column=column, category=category, co2_g_kwh=str(co2),
                             waste_mg_kwh=str(waste), status=status, evidence_rows=source_rows,
                             raw_path=str(path), sha256=checksum, valid_from_delivery_year=2025))
    return factors, evidence, pd.DataFrame(registry)


def environmental_validation(source, factors):
    year = source.loc[source.reporting_year.eq(2025)]
    results = []
    for supplier, group in year.groupby('supplier_id', sort=True):
        by_column = group.set_index('source_column')
        if pd.notna(by_column.loc[26, 'value']) and by_column.loc[26, 'value'] != 0:
            raise ValueError('Agent non vérifiable non modélisé en 2025')
        shares = {category: by_column.loc[column, 'value_raw'] for column, category in CATEGORIES.items()}
        calculated = direct_indicators(shares, factors)
        row = dict(supplier_id=supplier, supplier_name=group.supplier_name.iloc[0],
                   reporting_year=2025, delivered_kwh=group.delivered_kwh.iloc[0],
                   raw_path=group.raw_path.iloc[0], sha256=group.sha256.iloc[0],
                   source_row=int(group.source_row.iloc[0]), shares_sum_pct=str(sum(map(Decimal, shares.values()))),
                   is_simulated=False)
        for field, column in [('co2_g_kwh', 38), ('waste_mg_kwh', 39)]:
            declared_raw = by_column.loc[column, 'value_raw']
            declared = Decimal(declared_raw) if declared_raw else None
            row['calculated_'+field] = str(calculated[field])
            row['declared_'+field] = str(declared) if declared is not None else None
            row['gap_'+field] = str(calculated[field]-declared) if declared is not None else None
        results.append(row)
    return pd.DataFrame(results)


def simulation_tables(factors):
    demand = dict(enumerate(PROTOCOL['demand_mwh'], 1))
    scenarios = {
        'seasonal_mismatch': ([1800, 2600, 3800, 1800], demand, date(2028, 5, 31), False),
        'quarter_aligned': ([3000, 2200, 1800, 3000], demand, date(2028, 5, 31), False),
        'efficiency_10pct': ([1800, 2600, 3800, 1800], {q: v*Decimal('0.9') for q, v in demand.items()}, date(2028, 5, 31), False),
        'late_cancellation': ([3000, 2200, 1800, 3000], demand, date(2028, 7, 1), False),
        'domestic_target': ([3000, 2200, 1800, 3000], demand, date(2028, 5, 31), True),
    }
    inventory, allocations, quarters, summaries = [], [], [], []
    for scenario, (amounts, needs, cancellation, domestic) in scenarios.items():
        lots = []
        for q, amount in enumerate(amounts, 1):
            month = q*3
            lots.append(dict(lot_id=f'SIM_{scenario}_Q{q}', production_start=date(2027, month-2, 1),
                             production_end=date(2027, month, calendar.monthrange(2027, month)[1]),
                             received_on=date(2027, month, calendar.monthrange(2027, month)[1]),
                             technology='hydro' if q in (1, 4) else 'solar',
                             country='NO' if q == 1 else 'CH', renewable=True,
                             already_cancelled=False, mwh=amount, is_simulated=True))
        details, totals = allocate(lots, needs, delivery_year=2027, cancellation_on=cancellation,
                                   domestic_only=domestic)
        inventory.extend(dict(scenario=scenario, cancellation_on=cancellation, domestic_only=domestic, **lot) for lot in lots)
        allocations.extend(dict(scenario=scenario, **r) for r in details)
        quarters.extend(dict(scenario=scenario, **r) for r in totals)
        total_need = sum(map(Decimal, (str(v) for v in needs.values())))
        covered = sum(Decimal(r['allocated_mwh']) for r in totals)
        summaries.append(dict(scenario=scenario, demand_mwh=str(total_need), contracted_mwh=sum(amounts),
                              allocated_mwh=str(covered), deficit_mwh=str(total_need-covered),
                              surplus_mwh=str(sum(Decimal(r['surplus_mwh']) for r in totals)),
                              coverage_pct=str(covered/total_need*100), cancellation_on=cancellation,
                              domestic_only=domestic, is_simulated=True))
    transition = []
    # Independent hypothetical mix, never the Viteos declared mix or the GO allocations above.
    for scenario, volume, hydro, solar, gas in [('fossil_reference', 10000, 50, 20, 30),
                                              ('solar_shift', 10000, 50, 40, 10),
                                              ('renewable_mix', 10000, 60, 40, 0),
                                              ('efficiency_and_shift', 9000, 50, 40, 10)]:
        shares = {category: 0 for category in factors}
        shares.update({'Energie hydraulique': hydro, 'Energie solaire': solar, 'Gaz naturel': gas})
        indicators = direct_indicators(shares, factors)
        for category, share in shares.items():
            transition.append(dict(scenario=scenario, category=category, share_pct=share,
                                   demand_mwh=volume, attributed_mwh=str(Decimal(volume)*Decimal(share)/100),
                                   direct_co2_tonnes=str(Decimal(volume)*Decimal(share)/100*factors[category]['co2_g_kwh']/1000),
                                   mix_direct_co2_g_kwh=str(indicators['co2_g_kwh']),
                                   is_simulated=True, is_physical_avoided_emissions=False))
    return tuple(map(pd.DataFrame, (inventory, allocations, quarters, summaries, transition)))


def regulatory_tables(db):
    document = 'data/raw/pronovo/documentation/933-Leitfaden_Stromkennzeichnung_2026_FR.pdf'
    rules = [
        ('quarter_matching', 15, '2027', 'Comptabilité par trimestre de production et livraison.', 'implemented_simplified'),
        ('annual_communication', 17, '2027', 'Communication annuelle ; allocation trimestrielle distincte.', 'documented_only'),
        ('publication', 18, '2026', 'Publication du mix avant fin juin de l’année suivante.', 'documented_only'),
        ('expiration', 21, '2026', 'Validité douze mois après production ; exception début année jusqu’à fin mai suivante.', 'implemented_month_or_quarter'),
        ('rpc_annual', 25, '2027', 'Part encouragée annuelle ; traitement spécifique au-delà du simulateur.', 'not_implemented'),
    ]
    rows = []
    for identifier, page, effective, summary, status in rules:
        checksum, text = db.execute('SELECT sha256,text FROM source_document_pages WHERE raw_path=? AND page_number=?', [document, page]).fetchone()
        if not text.strip():
            raise ValueError('Page réglementaire vide')
        read_audited_raw(Path(document))
        rows.append(dict(rule_id=identifier, edition='OFEN mars 2026', applies_from=effective,
                         source_url=f'https://pubdb.bfe.admin.ch/fr/publication/download/933#page={page}',
                         raw_path=document, sha256=checksum, page=page, summary=summary, status=status,
                         checked_on='2026-12-14', certified_compliance=False))
    web = pd.DataFrame([
        dict(checked_on='2026-12-14', url='https://www.bfe.admin.ch/fr/marquage-courant',
             observation='L’OFEN confirme le marquage trimestriel à partir de la livraison 2027.',
             method='Official webpage read with web tool; manual observation, raw HTML not archived', status='scope_confirmed'),
        dict(checked_on='2026-12-14', url='https://www.bfe.admin.ch/fr/questions-et-reponses-garantie-dorigine',
             observation='La FAQ distingue annulation des GO, comptabilité trimestrielle et communication annuelle.',
             method='Official webpage read with web tool; manual observation, raw HTML not archived', status='scope_confirmed')])
    return pd.DataFrame(rows), web
