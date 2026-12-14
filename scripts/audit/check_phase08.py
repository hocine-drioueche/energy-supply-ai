"""Recette locale : tables canoniques, cellules exportées, agrégats et rejeu."""
import argparse
import csv
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
import json
import math
from pathlib import Path
import re

from openpyxl import load_workbook

from scripts.dashboard.catalog import DATASETS, ROOT, Repository, forecast_scores, position_totals
from scripts.dashboard.export import export_csv, export_workbook


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected):
    require(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=1e-7),
            'Agrégat divergent')


def validate(replay=None):
    target = ROOT / 'reports/phase08' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    repo = Repository()
    code = {str(path.relative_to(ROOT)): digest(path) for path in
            [*sorted((ROOT / 'scripts/dashboard').glob('*.py')), ROOT / 'app/dashboard.py',
             ROOT / 'scripts/audit/check_phase08.py', ROOT / 'tests/test_phase08_dashboard.py',
             ROOT / '.streamlit/config.toml', ROOT / 'requirements.txt']}
    artifacts, sources, tables = {}, {}, {}
    cells = 0
    for key, spec in DATASETS.items():
        frame, metadata = repo.evidence(key)
        source = ROOT / metadata['run'] / metadata['artifact']
        sources[str(source.relative_to(ROOT))] = digest(source)
        manifest = ROOT / metadata['run'] / 'manifest.json'
        sources[str(manifest.relative_to(ROOT))] = digest(manifest)
        # Independent parser; identity and every source string checked.
        with source.open(newline='', encoding='utf-8-sig') as stream:
            reader = csv.reader(stream)
            headers, rows = next(reader), list(reader)
        require(list(frame.columns) == ['__source_record', *headers], 'Colonnes source divergentes')
        require(frame['__source_record'].tolist() == list(range(1, len(rows) + 1)), 'Identités divergentes')
        require(frame[headers].values.tolist() == rows, 'Valeur source transformée')
        filters = {'acceptance': 'all_canonical_records', 'dataset': key}
        outputs = {'csv': export_csv(frame, metadata, filters),
                   'xlsx': export_workbook(frame, metadata, filters)}
        for extension, content in outputs.items():
            relative = f'exports/{key}.{extension}'
            path = target / relative
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
            artifacts[relative] = digest(path)
        exported = list(csv.DictReader(StringIO(outputs['csv'].decode('utf-8-sig'))))
        require(len(exported) == len(rows), 'Lignes CSV omises')
        book = load_workbook(BytesIO(outputs['xlsx']), read_only=True, data_only=False)
        try:
            require(book.sheetnames == ['Selection', 'Contexte'], 'Feuilles Excel divergentes')
            excel = book['Selection'].iter_rows()
            require([cell.value for cell in next(excel)] == list(frame.columns), 'En-tête Excel divergent')
            excel_rows = list(excel)
            require(len(excel_rows) == len(rows), 'Lignes Excel omises')
            for record, (raw, excel_row, csv_row) in enumerate(zip(rows, excel_rows, exported), 1):
                reference = [str(record), *raw]
                for column, expected, cell in zip(frame.columns, reference, excel_row):
                    require(('' if cell.value is None else str(cell.value)) == expected, 'Cellule Excel divergente')
                    require(cell.data_type != 'f', 'Formule Excel active')
                    actual = csv_row[column]
                    require(actual == expected or actual == "'" + expected, 'Cellule CSV divergente')
                    require(not actual.lstrip().startswith(('=', '@')), 'Formule CSV active')
                    cells += 1
                require(csv_row['__source_sha256'] == metadata['table_sha256'], 'Provenance CSV absente')
            context = dict(list(book['Contexte'].values)[1:])
            require(context['table_sha256'] == metadata['table_sha256'] and
                    context['limitation'] == spec.limitation and
                    int(context['exported_records']) == len(rows), 'Contexte Excel divergent')
        finally:
            book.close()
        tables[key] = {'rows': len(rows), 'columns': len(headers), 'source_sha256': metadata['table_sha256']}

    positions = repo.table('positions')
    require(positions.date.str.startswith('2025-').all(), 'Calendrier du portefeuille divergent')
    require('2025' in DATASETS['positions'].scope and '2025' in DATASETS['budget'].scope,
            'Périmètre du portefeuille incorrect')
    for strategy, group in positions.groupby('strategy'):
        totals = position_totals(group)
        for column in ('demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh'):
            close(totals[column], sum(map(Decimal, group[column]), Decimal(0)))
        close(totals['coverage_pct'], 100 * sum(map(Decimal, group.fixed_mwh)) / sum(map(Decimal, group.demand_mwh)))
    predictions = repo.table('forecast')
    for _, group in predictions.groupby(['target', 'horizon', 'recipe']):
        scores = forecast_scores(group)
        observed = list(map(Decimal, group.actual_mwh))
        predicted = list(map(Decimal, group.predicted_mwh))
        errors = [p - a for p, a in zip(predicted, observed)]
        close(scores['mae_mwh'], sum(map(abs, errors)) / len(errors))
        close(scores['bias_mwh'], sum(errors) / len(errors))
        covered = sum(Decimal(low) <= actual <= Decimal(high) for low, actual, high in
                      zip(group.lower_90_mwh, observed, group.upper_90_mwh))
        close(scores['empirical_coverage'], covered / len(group))
    coverage = repo.table('go').set_index('scenario')
    close(coverage.loc['seasonal_mismatch', 'coverage_pct'], 76)
    close(coverage.loc['quarter_aligned', 'coverage_pct'], 100)
    production = repo.table('production')
    require(production.loc[production.year == '2026', 'published_gwh'].eq('').all(), '2026 annualisée')
    requirements = (ROOT / 'docs/02_business_requirements.md').read_text()
    ids = re.findall(r'\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|', requirements)
    require(len(ids) == len(set(ids)) == 69 and len(re.findall(r'^### M\d{2} -', requirements, re.M)) == 8,
            'Périmètre métier modifié')
    require(all(digest(ROOT / path) == checksum for path, checksum in sources.items()), 'Source modifiée pendant la recette')
    require(all(digest(ROOT / path) == checksum for path, checksum in code.items()), 'Code modifié pendant la recette')
    result = dict(status='passed_with_documented_limits', tables=tables, artifacts=artifacts,
                  sources=sources, code=code, config_sha256=repo.config_sha256,
                  export_cells_checked=cells, source_records=sum(item['rows'] for item in tables.values()),
                  portfolio_strategies=4, forecast_groups=18, modules=8, requirements=69,
                  browser_validation='not_run_no_browser_installed', created_at=datetime.now(UTC).isoformat())
    if replay:
        previous = json.loads((replay / 'report.json').read_text())
        for field in ('artifacts', 'sources', 'code', 'config_sha256', 'tables'):
            require(previous[field] == result[field], f'Rejeu divergent : {field}')
        result['replay_identical'] = True
        result['replay_of'] = str(replay.relative_to(ROOT))
    (target / 'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    target = validate(args.replay.resolve() if args.replay else None)
    print(json.dumps({'report': str((target / 'report.json').relative_to(ROOT)), 'status': 'passed_with_documented_limits'}))


if __name__ == '__main__':
    main()
