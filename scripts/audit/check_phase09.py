"""Recette REST/MCP locale, rapprochement source, transport réel et rejeu."""
import argparse
import asyncio
import csv
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO, StringIO
import json
import math
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from fastapi.testclient import TestClient
from openpyxl import load_workbook

# Importer le serveur avant le client pour désactiver télémétrie et chargement .env.
from app.api import create_app
from app.mcp_server import TOOLS, create_server
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from scripts.dashboard.catalog import DATASETS, ROOT, Repository
from scripts.interfaces.service import AuditLog, EnergyService


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def close(actual, expected):
    require(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=1e-7), 'Agrégat divergent')


def canonical(envelope):
    return {key: value for key, value in envelope.items() if key != 'request_id'}


def source_rows(repo, key):
    spec = DATASETS[key]
    run, _ = repo.manifest(spec.phase)
    path = run / 'tables' / f'{spec.table}.csv'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    return [{'__source_record': index, **row} for index, row in enumerate(rows, 1)]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n')


def check_exports(client, key, expected, target):
    for extension in ('csv', 'xlsx'):
        response = client.post(f'/v1/exports/{extension}', json={'dataset': key})
        require(response.status_code == 200 and int(response.headers['x-exported-records']) == len(expected), 'Export incomplet')
        output = target / 'exports' / f'{key}.{extension}'
        output.parent.mkdir(exist_ok=True)
        output.write_bytes(response.content)
        if extension == 'csv':
            actual = list(csv.DictReader(StringIO(response.content.decode('utf-8-sig'))))
            require(len(actual) == len(expected), 'Lignes CSV manquantes')
            for record, reference in zip(actual, expected):
                for name, value in reference.items():
                    require(record[name] in (str(value), "'" + str(value)), 'Cellule CSV divergente')
                require(record['__source_sha256'] == response.headers['x-source-sha256'], 'Provenance CSV divergente')
        else:
            book = load_workbook(BytesIO(response.content), read_only=True, data_only=False)
            try:
                rows = book['Selection'].iter_rows()
                require([cell.value for cell in next(rows)] == list(expected[0]), 'En-tête Excel divergent')
                actual = list(rows)
                require(len(actual) == len(expected), 'Lignes Excel manquantes')
                for row, reference in zip(actual, expected):
                    for cell, value in zip(row, reference.values()):
                        require(('' if cell.value is None else str(cell.value)) == str(value), 'Cellule Excel divergente')
                        require(cell.data_type != 'f', 'Formule Excel active')
                context = dict(list(book['Contexte'].values)[1:])
                require(context['table_sha256'] == response.headers['x-source-sha256'] and
                        int(context['exported_records']) == len(expected), 'Contexte Excel divergent')
            finally:
                book.close()


def check_position_metrics(result, rows):
    for column in ('demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh'):
        close(result['metrics'][column], sum(Decimal(row[column]) for row in rows))
    close(result['metrics']['coverage_pct'], 100 * sum(Decimal(row['fixed_mwh']) for row in rows) /
          sum(Decimal(row['demand_mwh']) for row in rows))
    require(result['records'] == len(rows) and result['missing_numeric_records'] == 0, 'Population positions divergente')


def check_forecast_metrics(result, rows):
    actual = [Decimal(row['actual_mwh']) for row in rows]
    errors = [Decimal(row['predicted_mwh']) - observed for row, observed in zip(rows, actual)]
    close(result['metrics']['mae_mwh'], sum(map(abs, errors)) / len(rows))
    close(result['metrics']['bias_mwh'], sum(errors) / len(rows))
    close(result['metrics']['rmse_mwh'], math.sqrt(float(sum(error**2 for error in errors) / len(rows))))
    close(result['metrics']['wape_pct'], 100 * sum(map(abs, errors)) / sum(map(abs, actual)))
    covered = sum(Decimal(row['lower_90_mwh']) <= observed <= Decimal(row['upper_90_mwh'])
                  for row, observed in zip(rows, actual))
    close(result['metrics']['empirical_coverage'], covered / len(rows))
    require(result['scored_records'] == len(rows) and result['model_status'] == 'not_promoted', 'Statut prévision divergent')


def check_go_metrics(result, annual, quarters):
    require(result['annual'] == annual and result['quarters'] == quarters, 'Allocation GO transformée')
    for column in ('demand_mwh', 'allocated_mwh', 'deficit_mwh', 'surplus_mwh'):
        require(Decimal(annual[0][column]) == sum(Decimal(row[column]) for row in quarters), 'Somme GO divergente')
    close(annual[0]['coverage_pct'], 100 * Decimal(annual[0]['allocated_mwh']) / Decimal(annual[0]['demand_mwh']))


async def interface_checks(target):
    repo = Repository()
    service = EnergyService(repo, AuditLog(ROOT, str((target / 'calls.jsonl').relative_to(ROOT))))
    pages, cells, position_count, forecast_count = 0, 0, 0, 0
    expected = {key: source_rows(repo, key) for key in DATASETS}
    ids = set()
    async with Client(create_server(service)) as mcp:
        with TestClient(create_app(service), base_url='http://127.0.0.1:8009', client=('127.0.0.1', 12345)) as api:
            schema = api.get('/openapi.json').json()
            write_json(target / 'openapi.json', schema)
            require(set(schema['paths']) == {'/health', '/v1/catalog', '/v1/policy', '/v1/query',
                    '/v1/metrics/positions', '/v1/metrics/forecast', '/v1/metrics/go', '/v1/exports/{format}'}, 'Route métier inattendue')
            tools = await mcp.list_tools()
            require({item.name for item in tools} == TOOLS, 'Outil manquant ou action supplémentaire')
            require(all(item.annotations.read_only_hint and not item.annotations.destructive_hint for item in tools), 'Annotation MCP invalide')
            write_json(target / 'mcp_tools.json', [item.model_dump(mode='json', by_alias=True) for item in tools])
            resources = await mcp.list_resources()
            write_json(target / 'mcp_resources.json', [item.model_dump(mode='json', by_alias=True) for item in resources])
            rest_catalog = api.get('/v1/catalog').json()
            mcp_catalog = (await mcp.call_tool('list_datasets')).data
            require(canonical(rest_catalog) == canonical(mcp_catalog), 'Catalogues divergents')
            require(len(rest_catalog['result']['datasets']) == 20, 'Catalogue incomplet')
            write_json(target / 'catalog.json', canonical(rest_catalog))
            for key, references in expected.items():
                offset, collected = 0, []
                while True:
                    request = {'dataset': key, 'limit': 137, 'offset': offset}
                    response = api.post('/v1/query', json=request)
                    require(response.status_code == 200, 'Requête REST refusée')
                    rest = response.json()
                    protocol = (await mcp.call_tool('query_data', {'request': request})).data
                    require(canonical(rest) == canonical(protocol), 'REST/MCP divergents')
                    ids.update((rest['request_id'], protocol['request_id']))
                    require(rest['result']['total_records'] == len(references), 'Total paginé divergent')
                    collected.extend(rest['result']['rows'])
                    pages += 1
                    offset = rest['result']['next_offset']
                    if offset is None:
                        break
                require(collected == references, 'Valeur, identité ou ordre source modifié')
                write_json(target / 'queries' / f'{key}.json', collected)
                cells += sum(len(row) for row in references)
                check_exports(api, key, references, target)
            summaries = []
            for strategy in sorted({row['strategy'] for row in expected['positions']}):
                for period in ({}, {'start': '2025-03-01', 'end': '2025-03-07'}):
                    request = {'strategy': strategy, **period}
                    rest = api.post('/v1/metrics/positions', json=request).json()
                    protocol = (await mcp.call_tool('position_summary', {'request': request})).data
                    require(canonical(rest) == canonical(protocol), 'Positions REST/MCP divergentes')
                    rows = [row for row in expected['positions'] if row['strategy'] == strategy and
                            (not period or period['start'] <= row['date'] <= period['end'])]
                    check_position_metrics(rest['result'], rows)
                    summaries.append(canonical(rest))
                    position_count += 1
            groups = sorted({(row['target'], row['horizon'], row['recipe']) for row in expected['forecast']})
            for target_name, horizon, recipe in groups:
                request = {'target': target_name, 'horizon': int(horizon), 'recipe': recipe}
                rest = api.post('/v1/metrics/forecast', json=request).json()
                protocol = (await mcp.call_tool('forecast_summary', {'request': request})).data
                require(canonical(rest) == canonical(protocol), 'Scores REST/MCP divergents')
                rows = [row for row in expected['forecast'] if (row['target'], row['horizon'], row['recipe']) == (target_name, horizon, recipe)]
                check_forecast_metrics(rest['result'], rows)
                summaries.append(canonical(rest))
                forecast_count += 1
            for scenario in sorted({row['scenario'] for row in expected['go']}):
                request = {'scenario': scenario}
                rest = api.post('/v1/metrics/go', json=request).json()
                protocol = (await mcp.call_tool('go_summary', {'request': request})).data
                require(canonical(rest) == canonical(protocol), 'GO REST/MCP divergentes')
                check_go_metrics(rest['result'], [row for row in expected['go'] if row['scenario'] == scenario],
                                 [row for row in expected['go_quarters'] if row['scenario'] == scenario])
                summaries.append(canonical(rest))
            write_json(target / 'summaries.json', summaries)
    events = [json.loads(line) for line in (target / 'calls.jsonl').read_text().splitlines()]
    require(ids.issubset({event['request_id'] for event in events}), 'Trace paginée absente')
    require(len({event['request_id'] for event in events}) == len(events), 'Identifiant réutilisé')
    require(all(event['status'] == 'ok' for event in events), 'Appel nominal refusé')
    return dict(pages_per_interface=pages, source_records=sum(map(len, expected.values())),
                cells_per_interface_and_export=cells, position_windows=position_count,
                forecast_groups=forecast_count, go_scenarios=5, nominal_calls=len(events))


async def stdio_checks(target):
    transport = StdioTransport(command=str(ROOT / '.venv/bin/python'), args=['-m', 'app.mcp_server'],
                               cwd=str(ROOT), env={'FASTMCP_ENV_FILE': '/dev/null', 'FASTMCP_TELEMETRY_MODE': 'off'},
                               log_file=target / 'stdio.log')
    results = []
    async with Client(transport) as client:
        require({item.name for item in await client.list_tools()} == TOOLS, 'Découverte stdio divergente')
        requests = [('list_datasets', {}), ('query_data', {'request': {'dataset': 'spot', 'limit': 5}}),
                    ('position_summary', {'request': {'strategy': 'balanced'}}),
                    ('forecast_summary', {'request': {'target': 'ch', 'horizon': 1, 'recipe': 'persistence'}}),
                    ('go_summary', {'request': {'scenario': 'seasonal_mismatch'}})]
        for name, request in requests:
            result = (await client.call_tool(name, request)).data
            results.append(result)
        for uri in ('energy://catalog', 'energy://policy'):
            result = await client.read_resource(uri)
            results.append(json.loads(result[0].text))
    write_json(target / 'stdio_results.json', [canonical(item) for item in results])
    return {item['request_id'] for item in results}


def http_checks(target):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    with (target / 'http.log').open('w') as stream:
        process = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.api:create_app', '--factory',
            '--host', '127.0.0.1', '--port', str(port), '--no-proxy-headers', '--no-access-log'],
            cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            for _ in range(50):
                require(process.poll() is None, 'Serveur HTTP non démarré')
                try:
                    with urlopen(f'http://127.0.0.1:{port}/health', timeout=1) as response:
                        health = json.load(response)
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise ValueError('Délai de démarrage HTTP dépassé')
            body = json.dumps({'scenario': 'seasonal_mismatch'}).encode()
            request = Request(f'http://127.0.0.1:{port}/v1/metrics/go', data=body, headers={'Content-Type': 'application/json'})
            with urlopen(request, timeout=5) as response:
                result = json.load(response)
            close(result['result']['annual'][0]['coverage_pct'], 76)
            write_json(target / 'http_results.json', [canonical(health), canonical(result)])
            return {health['request_id'], result['request_id']}
        finally:
            process.terminate()
            process.wait(timeout=10)


async def validate(replay=None):
    target = ROOT / 'reports/phase09' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    repo = Repository()
    code = {str(path.relative_to(ROOT)): digest(path) for path in
            [*sorted((ROOT / 'scripts/interfaces').glob('*.py')), *sorted((ROOT / 'scripts/dashboard').glob('*.py')),
             ROOT / 'app/api.py', ROOT / 'app/mcp_server.py', ROOT / 'scripts/audit/check_phase09.py',
             ROOT / 'tests/test_phase09_interfaces.py', ROOT / 'requirements.txt', ROOT / 'config/dashboard_sources.json']}
    sources = {}
    for key in DATASETS:
        _, meta = repo.evidence(key)
        for path in (ROOT / meta['run'] / meta['artifact'], ROOT / meta['run'] / 'manifest.json'):
            sources[str(path.relative_to(ROOT))] = digest(path)
    counts = await interface_checks(target)
    runtime_ids = await stdio_checks(target)
    runtime_ids.update(http_checks(target))
    events_path = ROOT / 'reports/phase09/traces/events.jsonl'
    selected_events = [json.loads(line) for line in events_path.read_text().splitlines()
                       if json.loads(line)['request_id'] in runtime_ids]
    require({item['request_id'] for item in selected_events} == runtime_ids, 'Trace transport réel absente')
    (target / 'runtime_events.jsonl').write_text(''.join(json.dumps(item, ensure_ascii=False) + '\n' for item in selected_events))
    runtime = {name: version(name) for name in ('fastapi', 'fastmcp', 'fastmcp-slim', 'mcp', 'mcp-types',
               'httpx', 'httpx2', 'pydantic', 'starlette', 'uvicorn', 'pandas', 'numpy', 'openpyxl', 'anyio')}
    require(all(digest(ROOT / path) == checksum for path, checksum in sources.items()), 'Preuve source modifiée')
    require(all(digest(ROOT / path) == checksum for path, checksum in code.items()), 'Code modifié pendant la recette')
    requirements = (ROOT / 'docs/02_business_requirements.md').read_text()
    ids = re.findall(r'\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|', requirements)
    require(len(set(ids)) == len(ids) == 69 and len(re.findall(r'^### M\d{2} -', requirements, re.M)) == 8, 'Périmètre modifié')
    artifacts = {str(path.relative_to(target)): digest(path) for path in sorted(target.rglob('*'))
                 if path.is_file() and path.suffix not in ('.log', '.jsonl')}
    result = dict(status='passed_with_documented_limits', sources=sources, code=code, runtime=runtime,
                  artifacts=artifacts, counts=counts, tools=5, resources=2, tables=20,
                  transports=['asgi_testclient', 'mcp_in_memory', 'mcp_stdio', 'http_loopback'],
                  modules=8, requirements=69, runtime_trace_calls=len(runtime_ids),
                  non_deterministic_evidence=['calls.jsonl', 'runtime_events.jsonl', 'stdio.log', 'http.log'])
    if replay:
        previous = json.loads((replay / 'report.json').read_text())
        for field in ('sources', 'code', 'runtime', 'artifacts', 'counts'):
            require(previous[field] == result[field], f'Rejeu divergent : {field}')
        result['replay_identical'] = True
        result['replay_of'] = str(replay.relative_to(ROOT))
    result['created_at'] = datetime.now(UTC).isoformat()
    write_json(target / 'report.json', result)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    path = asyncio.run(validate(args.replay.resolve() if args.replay else None))
    print(json.dumps({'report': str((path / 'report.json').relative_to(ROOT)), 'status': 'passed_with_documented_limits'}))


if __name__ == '__main__':
    main()
