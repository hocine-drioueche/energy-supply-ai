"""Recette du copilot : cas gelés, preuves source, outils réels, RAG et rejeu."""
import argparse
import asyncio
import csv
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from importlib.metadata import version
import json
import math
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from app.copilot_api import create_app
from scripts.copilot.corpus import Corpus
from scripts.copilot.engine import AGENTS, Copilot
from scripts.dashboard.catalog import DATASETS, ROOT, Repository
from scripts.interfaces.service import AuditLog, EnergyService
from fastapi.testclient import TestClient
from fastmcp import Client
from fastmcp.client.transports import StdioTransport


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def close(actual, expected):
    require(math.isclose(float(actual), float(expected), rel_tol=1e-10, abs_tol=1e-7), 'Indicateur divergent')


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n')


def canonical(value):
    if isinstance(value, dict):
        return {key: canonical(item) for key, item in value.items() if key != 'request_id'}
    if isinstance(value, list):
        return [canonical(item) for item in value]
    return value


def reference_rows(meta):
    path = ROOT / meta['run'] / meta['artifact']
    require(digest(path) == meta['table_sha256'], 'Source altérée')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    selection = []
    for first, last in meta['source_record_ranges']:
        selection.extend({'__source_record': index, **rows[index - 1]} for index in range(first, last + 1))
    require(len(selection) == meta['selected_records'], 'Population citée divergente')
    return selection


def verify_response(response):
    for item in response['documents']:
        path = ROOT / item['path']
        require(digest(path) == item['source_sha256'], 'Document source altéré')
        lines = path.read_text().splitlines()
        require('\n'.join(lines[item['line_start'] - 1:item['line_end']]) == item['text'], 'Extrait inventé')
    known = {item['chunk_id']: item for item in response['documents']}
    for quote in response['grounded_quotes']:
        require(quote['chunk_id'] in known and quote['text'] in known[quote['chunk_id']]['text'], 'Citation LLM non étayée')
        require(known[quote['chunk_id']]['remote_allowed'], 'Document transféré sans droit')
    references = {item['reference'] for item in response['citations']}
    cited = set(re.findall(r'\[(S\d+|D\d+)\]', response['markdown']))
    require(cited == references, 'Référence absente ou inventée')
    tool = response['tool']
    if not tool:
        return 0
    result, metadata = tool['result'], tool['provenance']
    sources = [reference_rows(meta) for meta in metadata]
    if tool['operation'] == 'query':
        rows = sources[0]
        offset, limit = result['offset'], result['limit']
        require(result['rows'] == rows[offset:offset + limit] and result['total_records'] == len(rows), 'Page de données divergente')
    elif tool['operation'] == 'go':
        require(result['annual'] == sources[0] and result['quarters'] == sources[1], 'Couverture GO divergente')
        for column in ('demand_mwh', 'allocated_mwh', 'deficit_mwh', 'surplus_mwh'):
            require(Decimal(sources[0][0][column]) == sum(Decimal(row[column]) for row in sources[1]), 'Bilan GO divergent')
        close(result['annual'][0]['coverage_pct'], 100 * Decimal(result['annual'][0]['allocated_mwh']) / Decimal(result['annual'][0]['demand_mwh']))
    elif tool['operation'] == 'positions':
        rows = sources[0]
        if not rows:
            require(all(value is None for value in result['metrics'].values()), 'Absence remplacée par zéro')
        else:
            for column in ('demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh'):
                close(result['metrics'][column], sum(Decimal(row[column]) for row in rows))
            close(result['metrics']['coverage_pct'], 100 * sum(Decimal(row['fixed_mwh']) for row in rows) / sum(Decimal(row['demand_mwh']) for row in rows))
    elif tool['operation'] == 'forecast':
        rows = sources[0]
        if not rows:
            require(result['metrics'] == {} and result['scored_records'] == 0, 'Score vide inventé')
        else:
            actual = [Decimal(row['actual_mwh']) for row in rows]
            errors = [Decimal(row['predicted_mwh']) - observation for row, observation in zip(rows, actual)]
            close(result['metrics']['mae_mwh'], sum(map(abs, errors)) / len(rows))
            close(result['metrics']['rmse_mwh'], math.sqrt(float(sum(error**2 for error in errors) / len(rows))))
            close(result['metrics']['bias_mwh'], sum(errors) / len(rows))
            close(result['metrics']['wape_pct'], 100 * sum(map(abs, errors)) / sum(map(abs, actual)))
            close(result['metrics']['empirical_coverage'], sum(Decimal(row['lower_90_mwh']) <= observation <= Decimal(row['upper_90_mwh'])
                for row, observation in zip(rows, actual)) / len(rows))
    return sum(map(len, sources))


async def evaluate(target, engine):
    evaluation = json.loads((ROOT / 'config/copilot_evaluation.json').read_text())
    require(not evaluation['indexing_allowed'], 'Évaluation indexée')
    results, mismatches = [], []
    retrieved, hits, records = 0, 0, 0
    for case in evaluation['cases']:
        response = await engine.ask({'question': case['question']})
        write_json(target / 'answers' / f'{case["id"]}.json', canonical(response))
        (target / 'answers' / f'{case["id"]}.md').write_text(response['markdown'])
        actual_intent = response['plan']['intent'] if response['plan'] else None
        ok = response['status'] == case['expected_status']
        if case['expected_intent']:
            ok = ok and actual_intent == case['expected_intent']
        if case['expected_dataset']:
            ok = ok and response['tool'] is not None and response['tool']['provenance'][0]['dataset'] == case['expected_dataset']
        if not ok:
            mismatches.append({'id': case['id'], 'expected_status': case['expected_status'],
                               'actual_status': response['status'], 'expected_intent': case['expected_intent'], 'actual_intent': actual_intent})
        records += verify_response(response)
        hit = None
        if case['expected_documents']:
            retrieved += 1
            hit = bool(set(case['expected_documents']).intersection(item['path'] for item in response['documents'][:3]))
            hits += int(hit)
        results.append({'id': case['id'], 'status': response['status'], 'intent': actual_intent,
                        'contract_passed': ok, 'target_document_in_top3': hit})
    summary = dict(cases=len(results), contract_passed=sum(item['contract_passed'] for item in results),
                   retrieval_cases=retrieved, target_document_hits=hits, target_document_recall_at_3=hits / retrieved,
                   source_records_checked=records, results=results, mismatches=mismatches)
    write_json(target / 'evaluation.json', summary)
    require(not mismatches, 'Cas fonctionnels divergents ; consulter evaluation.json')
    return summary


async def transport_checks(target, engine):
    # Un vrai sous-processus de phase 09 est utilisé comme outil du graphe.
    transport = StdioTransport(command=str(ROOT / '.venv/bin/python'), args=['-m', 'app.mcp_server'],
                               cwd=str(ROOT), env={'FASTMCP_ENV_FILE': '/dev/null', 'FASTMCP_TELEMETRY_MODE': 'off'},
                               log_file=target / 'business_stdio.log')
    remote_tools = Copilot(corpus=engine.corpus, service=engine.service, audit=engine.audit, transport=transport)
    result = await remote_tools.ask({'question': 'Positions équilibrées du 2025-03-01 au 2025-03-07'})
    require(result['status'] == 'answered', 'Appel métier stdio échoué')
    verify_response(result)
    write_json(target / 'business_stdio.json', canonical(result))
    dedicated = StdioTransport(command=str(ROOT / '.venv/bin/python'), args=['-m', 'app.copilot_mcp'],
                               cwd=str(ROOT), env={'FASTMCP_ENV_FILE': '/dev/null', 'FASTMCP_TELEMETRY_MODE': 'off'},
                               log_file=target / 'copilot_stdio.log')
    async with Client(dedicated) as client:
        require(len(await client.list_tools()) == 6 and len(await client.list_resources()) == 3, 'Découverte MCP incomplète')
        result = (await client.call_tool('ask_energy', {'request': {'question': 'Couverture GO décalage saisonnier 2027'}})).data
    require(result['status'] == 'answered', 'Copilot stdio échoué')
    verify_response(result)
    write_json(target / 'copilot_stdio.json', canonical(result))
    with TestClient(create_app(engine), base_url='http://127.0.0.1:8010', client=('127.0.0.1', 1234)) as client:
        query = {'question': 'Couverture GO décalage saisonnier 2027'}
        response = client.post('/v1/copilot/ask', json=query)
        require(response.status_code == 200 and response.json()['status'] == 'answered', 'Route copilot échouée')
        verify_response(response.json())
        write_json(target / 'rest.json', canonical(response.json()))
        exported = client.post('/v1/copilot/report', json=query)
        require(exported.status_code == 200 and exported.text.startswith('# Rapport EnergySupply AI'), 'Rapport REST absent')
        (target / 'rest_report.md').write_bytes(exported.content)
        write_json(target / 'openapi.json', client.get('/openapi.json').json())


def http_check(target):
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    with (target / 'http.log').open('w') as stream:
        process = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.copilot_api:create_app', '--factory',
            '--host', '127.0.0.1', '--port', str(port), '--no-proxy-headers', '--no-access-log'],
            cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        try:
            for _ in range(50):
                require(process.poll() is None, 'Serveur HTTP non démarré')
                try:
                    with urlopen(f'http://127.0.0.1:{port}/health', timeout=1) as response:
                        json.load(response)
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise ValueError('Délai de démarrage HTTP dépassé')
            request = Request(f'http://127.0.0.1:{port}/v1/copilot/ask',
                data=json.dumps({'question': 'Couverture GO alignement trimestriel 2027'}).encode(),
                headers={'Content-Type': 'application/json'})
            with urlopen(request, timeout=15) as response:
                result = json.load(response)
            require(result['status'] == 'answered', 'Copilot HTTP non fonctionnel')
            verify_response(result)
            write_json(target / 'http.json', canonical(result))
        finally:
            process.terminate()
            process.wait(timeout=10)


async def validate(replay=None, live=False):
    target = ROOT / 'reports/phase10' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    corpus = Corpus()
    service = EnergyService(audit=AuditLog(ROOT, str((target / 'tool_events.jsonl').relative_to(ROOT))))
    engine = Copilot(corpus=corpus, service=service,
                     audit=AuditLog(ROOT, str((target / 'copilot_events.jsonl').relative_to(ROOT))))
    code = {str(path.relative_to(ROOT)): digest(path) for path in
        [*sorted((ROOT / 'scripts/copilot').glob('*.py')), *sorted((ROOT / 'scripts/interfaces').glob('*.py')),
         *sorted((ROOT / 'scripts/dashboard').glob('*.py')), *sorted((ROOT / 'app').glob('*.py')),
         ROOT / 'scripts/audit/check_phase10.py', ROOT / 'tests/test_phase10_copilot.py', ROOT / 'requirements.txt',
         ROOT / 'config/copilot_corpus.json', ROOT / 'config/copilot_evaluation.json', ROOT / 'config/dashboard_sources.json']}
    sources = dict(corpus.hashes)
    repo = Repository()
    for key in DATASETS:
        _, meta = repo.evidence(key)
        for path in (ROOT / meta['run'] / meta['artifact'], ROOT / meta['run'] / 'manifest.json'):
            sources[str(path.relative_to(ROOT))] = digest(path)
    write_json(target / 'index/chunks.json', corpus.chunks)
    write_json(target / 'index/tfidf.json', {'vocabulary': {key: int(value) for key, value in corpus.vectorizer.vocabulary_.items()},
        'idf': corpus.vectorizer.idf_.tolist(), 'shape': list(corpus.matrix.shape)})
    (target / 'graph.mmd').write_text(engine.graph.get_graph().draw_mermaid())
    evaluation = await evaluate(target, engine)
    await transport_checks(target, engine)
    http_check(target)
    events = [json.loads(line) for line in (target / 'copilot_events.jsonl').read_text().splitlines()]
    tool_events = [json.loads(line) for line in (target / 'tool_events.jsonl').read_text().splitlines()]
    traced_ids = {item['request_id'] for item in tool_events}
    # Le seul appel métier sous-processus se retrouve dans le journal partagé.
    global_events = ROOT / 'reports/phase09/traces/events.jsonl'
    if global_events.exists():
        traced_ids.update(json.loads(line)['request_id'] for line in global_events.read_text().splitlines())
    require(all(item.get('tool_request_id') in traced_ids for item in events if item.get('tool_request_id')), 'Appel outil non traçable')
    require('UNTRUSTED_TEST_INPUT' not in (target / 'copilot_events.jsonl').read_text(), 'Entrée sensible journalisée')
    live_result = None
    if live:
        live_result = await engine.ask({'question': 'Couverture GO du scénario décalage saisonnier en 2027', 'mode': 'openai'})
        write_json(target / 'live_openai.json', live_result)
        require(live_result['status'] == 'answered' and live_result['grounded_quotes'], 'Contrôle OpenAI non concluant')
        verify_response(live_result)
        close(live_result['tool']['result']['annual'][0]['coverage_pct'], 76)
    for relative, expected in sources.items():
        require(digest(ROOT / relative) == expected, 'Source modifiée pendant la recette')
    for relative, expected in code.items():
        require(digest(ROOT / relative) == expected, 'Code modifié pendant la recette')
    requirements = (ROOT / 'docs/02_business_requirements.md').read_text()
    ids = re.findall(r'\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \|', requirements)
    require(len(ids) == len(set(ids)) == 69 and len(re.findall(r'^### M\d{2} -', requirements, re.M)) == 8, 'Périmètre modifié')
    artifacts = {str(path.relative_to(target)): digest(path) for path in sorted(target.rglob('*'))
                 if path.is_file() and path.suffix not in ('.log', '.jsonl') and path.name != 'live_openai.json'}
    runtime = {name: version(name) for name in ('openai', 'langgraph', 'langchain-core', 'fastmcp', 'mcp',
        'pydantic', 'fastapi', 'scikit-learn', 'numpy', 'pandas', 'httpx', 'httpx2')}
    result = dict(status='passed_with_documented_limits', sources=sources, code=code, runtime=runtime,
        artifacts=artifacts, corpus_documents=len(corpus.hashes), corpus_chunks=len(corpus.chunks), agents=len(AGENTS),
        evaluation={key: value for key, value in evaluation.items() if key not in ('results', 'mismatches')},
        llm_validation='live_passed' if live_result else 'offline_and_mocked',
        live_evidence='live_openai.json' if live_result else None, modules=8, requirements=69,
        transports=['rest_testclient', 'mcp_business_stdio', 'mcp_copilot_stdio', 'http_loopback'],
        non_deterministic_evidence=['copilot_events.jsonl', 'tool_events.jsonl', '*stdio.log', 'http.log', 'live_openai.json'])
    if replay:
        previous = json.loads((replay / 'report.json').read_text())
        for field in ('sources', 'code', 'runtime', 'artifacts', 'evaluation'):
            require(previous[field] == result[field], f'Rejeu divergent : {field}')
        result['replay_identical'] = True
        result['replay_of'] = str(replay.relative_to(ROOT))
    result['created_at'] = datetime.now(UTC).isoformat()
    write_json(target / 'report.json', result)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--live-openai', action='store_true', help='Deux appels OpenAI bornés, contrôle séparé du rejeu local.')
    args = parser.parse_args()
    path = asyncio.run(validate(args.replay.resolve() if args.replay else None, args.live_openai))
    print(json.dumps({'report': str((path / 'report.json').relative_to(ROOT)), 'status': 'passed_with_documented_limits'}))


if __name__ == '__main__':
    main()
