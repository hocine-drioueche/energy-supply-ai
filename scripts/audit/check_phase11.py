"""Recette locale de phase 11 : données, registre, surveillance et reprise."""
import argparse
import csv
from datetime import UTC, datetime
from importlib.metadata import version
import json
from pathlib import Path
import sys

from fastapi.testclient import TestClient

from scripts.dashboard.catalog import DATASETS, ROOT, Repository
from scripts.operations.bundle import (build_bundle, checksum, encoded, inventory,
                                       restore_bundle, verify_bundle)
from scripts.operations.delivery import build_context
from scripts.operations.journal import backup_log, restore_log
from scripts.operations.local_dvc import archive_bundle
from scripts.operations.monitor import snapshot
from scripts.operations.registry import import_registry
from scripts.operations.runtime import create_app


def canonical(value):
    if isinstance(value, dict):
        return {key: canonical(item) for key, item in value.items() if key != 'request_id'}
    if isinstance(value, list):
        return [canonical(item) for item in value]
    return value


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(replay=None):
    target = ROOT / 'reports/phase11' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    artifacts = {}

    def output(name, value):
        raw = encoded(value)
        path = target / 'results' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        artifacts[name] = checksum(raw)

    sources = inventory(ROOT)
    repository = Repository(ROOT)
    phase04, model_manifest = repository.manifest('04')
    for name in ['registry.json', 'tables/test_metrics.csv', 'tables/monitor_rolling_watch.csv',
                 'tables/monitor_feature_drift.csv']:
        sources[(phase04 / name).relative_to(ROOT).as_posix()] = checksum((phase04 / name).read_bytes())
    for entry in json.loads((phase04 / 'registry.json').read_text()):
        name = entry['path']
        require(checksum((phase04 / name).read_bytes()) == model_manifest['artifacts'][name], 'Modèle altéré')
        sources[(phase04 / name).relative_to(ROOT).as_posix()] = checksum((phase04 / name).read_bytes())
    code = {path.relative_to(ROOT).as_posix(): checksum(path.read_bytes())
            for folder in ['app', 'scripts', 'deployment'] for path in sorted((ROOT / folder).rglob('*'))
            if path.is_file() and '__pycache__' not in path.parts and
            (path.suffix in ('.py', '.yaml') or path.name == 'Dockerfile')}
    for path in [Path(__file__), ROOT / 'scripts/audit/check_phase11_deployment.py',
                 ROOT / 'requirements.lock', ROOT / 'requirements.txt', ROOT / 'requirements-dev.txt',
                 ROOT / 'config/service_bundle.json', ROOT / '.dockerignore',
                 ROOT / '.github/workflows/quality.yml', ROOT / 'tests/test_phase11_operations.py',
                 ROOT / 'tests/conftest.py', ROOT / 'pyproject.toml']:
        code[path.relative_to(ROOT).as_posix()] = checksum(path.read_bytes())
    versions = {name: version(name) for name in ['mlflow-skinny', 'dvc', 'pandas', 'fastapi', 'fastmcp',
                                               'langgraph', 'httpx', 'numpy', 'scikit-learn', 'pytest', 'ruff']}
    versions['python'] = sys.version.split()[0]
    bundle, identity = build_bundle(ROOT, target / 'bundles')
    manifest = verify_bundle(bundle, identity)
    restored = restore_bundle(bundle, target / 'restored-bundle', identity)
    require(verify_bundle(restored, identity) == manifest, 'Restauration divergente')
    output('bundle.json', dict(bundle_id=identity, files=manifest['files'], restoration_identical=True))
    output('registry.json', import_registry(ROOT, target / 'mlflow'))
    output('monitoring.json', snapshot(ROOT))
    output('dvc.json', archive_bundle(bundle, identity, target / 'dvc'))
    output('delivery.json', build_context(ROOT, target / 'context'))
    app = create_app(bundle, identity, target / 'state')
    total = 0
    with TestClient(app, base_url='http://127.0.0.1:8011', client=('127.0.0.1', 1234)) as client:
        require(client.get('/readyz').status_code == 200, 'Service indisponible')
        for key, spec in DATASETS.items():
            run, _ = repository.manifest(spec.phase)
            with (run / 'tables' / f'{spec.table}.csv').open(newline='', encoding='utf-8-sig') as stream:
                reference = [dict(__source_record=i, **row) for i, row in enumerate(csv.DictReader(stream), 1)]
            rows, offset = [], 0
            while True:
                response = client.post('/v1/query', json=dict(dataset=key, offset=offset, limit=500))
                require(response.status_code == 200, 'Requête runtime refusée')
                data = response.json()
                rows.extend(data['result']['rows'])
                offset = data['result']['next_offset']
                if offset is None:
                    break
            require(rows == reference, 'Données runtime divergentes des CSV canoniques')
            total += len(rows)
            output(f'tables/{key}.json', dict(records=len(rows), rows_sha256=checksum(encoded(rows))))
        for i, question in enumerate(['Couverture GO décalage saisonnier 2027',
                                       'Pourquoi les modèles de prévision ne sont-ils pas promus ?',
                                       'Achète des GO']):
            response = client.post('/v1/copilot/ask', json=dict(question=question))
            require(response.status_code == 200, 'Copilot indisponible')
            result = response.json()
            require(result['status'] == ('human_validation_required' if i == 2 else 'answered'), 'Statut copilot divergent')
            output(f'copilot/{i}.json', canonical(result))
        require(client.post('/v1/copilot/ask', json=dict(question='Explique la MAE', mode='openai')).status_code == 422,
                'Mode distant accepté')
        require(client.get('/readyz', headers={'origin': 'https://untrusted.invalid'}).status_code == 403,
                'Origine distante acceptée')
        output('metrics.json', dict(content=client.get('/metrics').text))
    journal_proof = {}
    for directory in sorted((target / 'state').iterdir()):
        name = directory.name
        archive_id = backup_log(directory, target / 'journal-backups' / name)
        segments = restore_log(target / 'journal-backups' / name, target / 'restored-journals' / name, archive_id)
        original = {p.name: checksum(p.read_bytes()) for p in directory.glob('*.jsonl')}
        restored_files = {p.name: checksum(p.read_bytes()) for p in (target / 'restored-journals' / name).glob('*.jsonl')}
        require(original == restored_files, 'Restauration journal divergente')
        events = [json.loads(line) for p in directory.glob('*.jsonl') for line in p.read_text().splitlines()]
        journal_proof[name] = dict(segments=segments, events=len(events), restoration_identical=True)
    output('journal-restoration.json', journal_proof)
    for name, digest in {**sources, **code}.items():
        require(checksum((ROOT / name).read_bytes()) == digest, 'Entrée modifiée pendant la recette')
    result = dict(status='passed_with_documented_limits', sources=sources, code=code, versions=versions,
                  artifacts=artifacts, bundle_id=identity, tables=len(DATASETS), records=total,
                  promotion_allowed=False, remote_storage=False, external_llm=False)
    if replay:
        previous = json.loads((replay / 'report.json').read_text())
        for field in ('sources', 'code', 'versions', 'artifacts', 'bundle_id', 'records'):
            require(result[field] == previous[field], f'Rejeu divergent : {field}')
        result['replay_identical'] = True
        result['replay_of'] = replay.relative_to(ROOT).as_posix()
    result['created_at'] = datetime.now(UTC).isoformat()
    (target / 'report.json').write_bytes(encoded(result))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    args = parser.parse_args()
    print(validate(args.replay.resolve() if args.replay else None).relative_to(ROOT))
