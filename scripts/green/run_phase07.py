"""Lot local immuable : python -m scripts.green.run_phase07."""
import argparse
import json
import os
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pandas as pd

from scripts.analysis.phase03 import DATABASE, Outputs, input_snapshot, write_json
from scripts.green.analysis import (PROTOCOL, environmental_factors, environmental_validation,
                                    go_tables, mix_tables, production_tables, regulatory_tables,
                                    simulation_tables)
from scripts.green.reporting import figures, report, workbook
from scripts.ingestion.weather_storage import ROOT, digest, read_audited_raw


def code_snapshot():
    paths = list((ROOT/'scripts/green').glob('*.py')) + [
        ROOT/'scripts/analysis/phase03.py', ROOT/'scripts/analysis/figures.py',
        ROOT/'scripts/ingestion/weather_storage.py']
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}


def source_registry(db):
    refs = db.execute("""
        SELECT DISTINCT raw_path,sha256 FROM ofen_electricity_production_published
        UNION SELECT DISTINCT raw_path,sha256 FROM pronovo_go_transactions
        UNION SELECT DISTINCT raw_path,sha256 FROM pronovo_supplier_annual_mix
        UNION SELECT DISTINCT raw_path,sha256 FROM source_document_pages WHERE source_id='SRC-10'
    """).fetchall()
    factor = next((ROOT/'data/raw/pronovo/environmental').glob('*.xlsx')).relative_to(ROOT)
    refs.append((str(factor), digest(ROOT/factor)))
    registry = []
    for path, checksum in sorted(refs):
        raw, actual = read_audited_raw(Path(path))
        if actual != checksum:
            raise ValueError('Brut différent du catalogue')
        registry.append(dict(raw_path=path, sha256=checksum, bytes=len(raw),
                             source_id='SRC-06' if '/ofen/' in path else 'SRC-10',
                             historical_availability_proven=False,
                             redistribution_status='local_only_rights_to_confirm'))
    return pd.DataFrame(registry)


def build(path, *, replay_from=None):
    code = code_snapshot()
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        db.execute("SET threads=1")
        db.execute("SET TimeZone='UTC'")
        inputs = input_snapshot(db)
        registry = source_registry(db)
        inputs['raw_files'] = dict(zip(registry.raw_path, registry.sha256))
        if replay_from:
            previous = json.loads((replay_from/'manifest.json').read_text())
            if previous['code'] != code or previous['inputs'] != inputs or previous['protocol'] != PROTOCOL:
                raise ValueError('Code, entrées ou hypothèses différents du lot rejoué')
        monthly, annual, shares = production_tables(db)
        movements, totals = go_tables(db)
        source, viteos, benchmarks, renewable = mix_tables(db)
        rules, web = regulatory_tables(db)
        after = input_snapshot(db)
        if any(after[k] != inputs[k] for k in after):
            raise ValueError('Catalogue ou dépendance modifié pendant le lot')
    factors, evidence, categories = environmental_factors()
    validation = environmental_validation(source, factors)
    inventory, allocations, quarters, coverage, transition = simulation_tables(factors)
    requirements = pd.DataFrame([
        dict(requirement='GRE-01', status='delivered_with_status_limit', proof='production_monthly; production_annual; production_shares', limitation='CH published, not qualified as realized; no Viteos own production'),
        dict(requirement='GRE-02', status='delivered_with_status_limit', proof='production_monthly; production_annual', limitation='Storage hydro not qualified as net renewable or net of pumping'),
        dict(requirement='GRE-03', status='delivered_with_missing_limits', proof='viteos_declared; supplier_benchmarks; renewable_mix', limitation='Declared mix, partial historical volume coverage; no missing-to-zero conversion'),
        dict(requirement='GRE-04', status='delivered_snapshot', proof='go_movements; go_totals', limitation='2025 production cohorts evaluated 2026-07-08, no unique transaction or stock identity'),
        dict(requirement='GRE-05', status='delivered_simulation', proof='simulated_inventory; simulated_allocations; simulated_quarters; simulated_coverage', limitation='Fictional 100% renewable target, no RPC allocation or real cancellation'),
        dict(requirement='GRE-06', status='delivered_with_assumptions', proof='factor_evidence; category_factors; environmental_validation', limitation='Direct marking only from 2025; RPC/direct nonnuclear waste zero assumptions'),
        dict(requirement='GRE-07', status='delivered_bounded_monitoring', proof='regulatory_rules; web_observations', limitation='Archived guide and official web scope check; no exhaustive legal certification'),
        dict(requirement='GRE-08', status='delivered_simulation', proof='transition_scenarios; simulated_coverage', limitation='Hypothetical allocation and mix changes, no physical avoided emissions or profitability inferred')])
    tables = dict(production_monthly=monthly, production_annual=annual, production_shares=shares,
                  go_movements=movements, go_totals=totals, viteos_declared=viteos,
                  supplier_benchmarks=benchmarks, renewable_mix=renewable, factor_evidence=evidence,
                  category_factors=categories, environmental_validation=validation,
                  simulated_inventory=inventory, simulated_allocations=allocations,
                  simulated_quarters=quarters, simulated_coverage=coverage,
                  transition_scenarios=transition, regulatory_rules=rules, web_observations=web,
                  source_registry=registry, requirements=requirements)
    out = Outputs(path)
    for name, table in tables.items():
        out.table(name, table)
    summary = dict(phase=7, status='completed_with_documented_limits',
                   production_status='published_unqualified', production_geography='CH',
                   go_records=int(totals.source_records.iloc[0]), go_evaluated_on='2026-07-08',
                   environmental_suppliers=len(validation), factors_source_rows=len(evidence),
                   co2_max_abs_gap=max(abs(DecimalValue) for DecimalValue in map(float, validation.gap_co2_g_kwh)),
                   waste_max_abs_gap=max(abs(value) for value in map(float, validation.gap_waste_mg_kwh)),
                   simulated_go_scenarios=len(coverage), simulated_transition_scenarios=transition.scenario.nunique(),
                   coverage=coverage.assign(cancellation_on=coverage.cancellation_on.map(str)).to_dict('records'), real_positions_known=False,
                   real_go_prices_known=False, certified_compliance=False, investing_used=False)
    write_json(path/'summary.json', summary)
    write_json(path/'protocol.json', PROTOCOL)
    write_json(path/'environment.json', dict(python=sys.version, packages={name: version(name) for name in ('pandas', 'numpy', 'duckdb', 'matplotlib', 'openpyxl')}))
    figures(out, tables)
    report(out, tables, summary)
    workbook(out, PROTOCOL)
    for group in (inputs['files'], inputs['raw_files']):
        for relative, checksum in group.items():
            if digest(ROOT/relative) != checksum:
                raise ValueError('Entrée modifiée pendant le lot')
    if code_snapshot() != code:
        raise ValueError('Code modifié pendant le lot')
    artifacts = {str(p.relative_to(path)): digest(p) for p in sorted(path.rglob('*')) if p.is_file()}
    if replay_from:
        expected = json.loads((replay_from/'manifest.json').read_text())['artifacts']
        if artifacts != expected:
            raise ValueError(f"Rejeu différent : {[p for p in sorted(set(artifacts)|set(expected)) if artifacts.get(p) != expected.get(p)]}")
    write_json(path/'manifest.json', dict(created_at=datetime.now(UTC).isoformat(), inputs=inputs,
                                         code=code, protocol=PROTOCOL, tables=out.tables,
                                         artifacts=artifacts, replay_identical=bool(replay_from)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay-from', type=Path)
    args = parser.parse_args()
    root = ROOT/'reports/phase07'
    root.mkdir(exist_ok=True, parents=True)
    target = root/datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    with TemporaryDirectory(prefix='.building-', dir=root) as temporary:
        build(Path(temporary), replay_from=args.replay_from)
        os.rename(temporary, target)
    print(json.dumps(dict(output=str(target.relative_to(ROOT)), replay_identical=bool(args.replay_from))), flush=True)


if __name__ == '__main__':
    main()
