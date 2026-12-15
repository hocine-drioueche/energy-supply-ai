"""Recette synthétique : refus, sondes, intégrité, registre et restauration."""
from concurrent.futures import ProcessPoolExecutor
import json
from multiprocessing import get_context

from fastapi.testclient import TestClient
import pytest

from scripts.dashboard.catalog import DATASETS
from scripts.operations.bundle import (build_bundle, checksum, encoded, restore_bundle,
                                       safe_path, verify_bundle)
from scripts.operations.journal import SegmentedAuditLog, backup_log, restore_log
from scripts.operations.local_dvc import archive_bundle
from scripts.operations.monitor import snapshot
from scripts.operations.registry import import_registry
from scripts.operations.runtime import create_app


def synthetic_root(root):
    (root / 'config').mkdir(parents=True)
    (root / 'docs').mkdir()
    document = b'# Methodes\n\nLes donnees sont fictives. Les modeles de prevision restent experimentaux.\n'
    (root / 'docs/example.md').write_bytes(document)
    config = dict(schema_version=1, distribution='local_only', documents=[dict(
        path='docs/example.md', sha256=checksum(document), index_allowed=True, remote_allowed=False,
        domains=['forecast'], scope='Synthetic test')])
    (root / 'config/copilot_corpus.json').write_bytes(encoded(config))
    sources = {}
    for phase in ('03', '04', '05', '06', '07'):
        relative = f'reports/phase{phase}/synthetic'
        run = root / relative
        (run / 'tables').mkdir(parents=True)
        artifacts, tables = {}, {}
        for spec in DATASETS.values():
            if spec.phase != phase:
                continue
            name = f'tables/{spec.table}.csv'
            raw = b'date,value\n2025-01-01,10\n2025-01-02,12\n'
            (run / name).write_bytes(raw)
            artifacts[name] = checksum(raw)
            tables[spec.table] = dict(rows=2, columns=['date', 'value'])
        if phase == '04':
            model_path = 'models/frozen/ne_h1_persistence.json'
            descriptor = encoded(dict(model={'kind': 'baseline'}, promotion_allowed=False))
            (run / 'models/frozen').mkdir(parents=True)
            (run / model_path).write_bytes(descriptor)
            extras = {
                model_path: descriptor,
                'registry.json': encoded([dict(target='ne', horizon=1, recipe='persistence', family='frozen',
                    path=model_path, model_sha256=checksum(json.dumps({'kind': 'baseline'}, sort_keys=True).encode()),
                    is_selected=True, promotion_allowed=False)]),
                'tables/test_metrics.csv': b'target,horizon,recipe,samples,mae_mwh\nne,1,persistence,2,1.5\n',
                'tables/monitor_rolling_watch.csv': b'delivery_date,qualified,error_watch,coverage_watch,bias_watch\n2026-01-01,False,False,False,False\n2026-01-02,True,True,True,False\n',
                'tables/monitor_feature_drift.csv': b'drift_watch,psi\nFalse,\nTrue,0.3\n',
            }
            for name, data in extras.items():
                (run / name).write_bytes(data)
                artifacts[name] = checksum(data)
            tables['test_metrics'] = dict(rows=1, columns=['target', 'horizon', 'recipe', 'samples', 'mae_mwh'])
        raw = encoded(dict(artifacts=artifacts, tables=tables))
        (run / 'manifest.json').write_bytes(raw)
        sources[phase] = dict(run=relative, manifest_sha256=checksum(raw))
    (root / 'config/dashboard_sources.json').write_bytes(encoded(dict(schema_version=1, sources=sources)))
    return root


@pytest.fixture
def source(tmp_path):
    return synthetic_root(tmp_path / 'source')


@pytest.fixture
def bundle(source, tmp_path):
    return build_bundle(source, tmp_path / 'bundles')


def test_bundle_replay_and_restoration_are_identical(source, bundle, tmp_path):
    path, identity = bundle
    other, other_id = build_bundle(source, tmp_path / 'replay')
    assert identity == other_id
    assert verify_bundle(path, identity) == verify_bundle(other, other_id)
    restore_bundle(path, tmp_path / 'restored', identity)
    with pytest.raises(FileExistsError):
        restore_bundle(path, tmp_path / 'restored', identity)


@pytest.mark.parametrize('mutation', ['extra', 'tamper', 'symlink', 'wrong_id'])
def test_bundle_rejects_untrusted_contents(bundle, tmp_path, mutation):
    path, identity = bundle
    if mutation == 'extra':
        (path / 'unexpected.txt').write_text('unexpected')
    elif mutation == 'tamper':
        (path / 'docs/example.md').write_text('altered')
    elif mutation == 'symlink':
        (path / 'extra').symlink_to(tmp_path)
    else:
        identity = '0' * 64
    with pytest.raises(ValueError):
        verify_bundle(path, identity)


def test_paths_refuse_traversal_and_internal_links(tmp_path):
    (tmp_path / 'link').symlink_to(tmp_path, target_is_directory=True)
    for name in ['../outside', '/absolute', 'link/test']:
        with pytest.raises(ValueError):
            safe_path(tmp_path, name)


def write_events(arguments):
    directory, worker = arguments
    log = SegmentedAuditLog(directory, max_bytes=256)
    for sequence in range(20):
        log.append(dict(worker=worker, sequence=sequence))


def test_journal_concurrency_rotation_backup_and_restore(tmp_path):
    directory = tmp_path / 'journal'
    with ProcessPoolExecutor(max_workers=3, mp_context=get_context('spawn')) as executor:
        list(executor.map(write_events, [(directory, worker) for worker in range(3)]))
    segments = list(directory.glob('*.jsonl'))
    assert len(segments) > 1
    assert all(path.stat().st_size <= 256 for path in segments)
    events = [json.loads(line) for path in segments for line in path.read_text().splitlines()]
    assert len(events) == 60
    assert len({(event['worker'], event['sequence']) for event in events}) == 60
    identity = backup_log(directory, tmp_path / 'archive')
    assert restore_log(tmp_path / 'archive', tmp_path / 'restored', identity) == len(segments)
    for path in segments:
        assert path.read_bytes() == (tmp_path / 'restored' / path.name).read_bytes()
    (tmp_path / 'archive' / segments[0].name).write_text('altered')
    with pytest.raises(ValueError):
        restore_log(tmp_path / 'archive', tmp_path / 'refused', identity)


def test_journal_refuses_oversized_event_and_symlink(tmp_path):
    log = SegmentedAuditLog(tmp_path / 'journal', 256)
    with pytest.raises(ValueError):
        log.append({'value': 'x' * 300})
    log.directory.mkdir()
    (log.directory / 'events.jsonl').symlink_to(tmp_path / 'outside')
    with pytest.raises(ValueError):
        log.append({'status': 'ok'})
    assert not (tmp_path / 'outside').exists()


def test_runtime_serves_synthetic_query_and_refuses_remote_llm(bundle, tmp_path):
    path, identity = bundle
    app = create_app(path, identity, tmp_path / 'state')
    with TestClient(app, base_url='http://127.0.0.1:8011', client=('127.0.0.1', 1234)) as client:
        assert client.get('/livez').status_code == 200
        assert client.get('/readyz').status_code == 200
        result = client.post('/v1/query', json={'dataset': 'demand'}).json()
        assert result['result']['total_records'] == 2
        assert client.post('/v1/copilot/ask', json={'question': 'Explique les previsions', 'mode': 'openai'}).status_code == 422
        assert 'energy_model_promoted 0' in client.get('/metrics').text
        (path / 'docs/example.md').write_text('altered')
        assert client.get('/readyz').status_code == 503
        assert client.post('/v1/query', json={'dataset': 'demand'}).status_code == 503
        assert client.get('/livez').status_code == 200


def test_runtime_refuses_initial_corruption_and_failed_audit(bundle, tmp_path):
    path, identity = bundle
    state = tmp_path / 'state'
    app = create_app(path, identity, state)
    (state / 'checks/events.jsonl').unlink()
    (state / 'checks/events.jsonl').symlink_to(tmp_path / 'outside')
    with TestClient(app, base_url='http://127.0.0.1', client=('127.0.0.1', 1234)) as client:
        assert client.get('/readyz').status_code == 503
        assert client.get('/livez').status_code == 200
    with pytest.raises(ValueError):
        create_app(path, '0' * 64, tmp_path / 'other')


def test_internal_access_requires_explicit_cidr_host_and_no_origin(bundle, tmp_path):
    path, identity = bundle
    app = create_app(path, identity, tmp_path / 'state', client_cidrs=['10.244.0.0/16'],
                     internal_hosts=['energy-api:8011'])
    with TestClient(app, base_url='http://energy-api:8011', client=('10.244.0.8', 1234)) as client:
        assert client.get('/readyz').status_code == 200
        assert client.get('/readyz', headers={'origin': 'http://energy-api:8011'}).status_code == 403
        assert client.get('/readyz', headers={'host': 'untrusted'}).status_code == 403
    with TestClient(app, base_url='http://energy-api:8011', client=('10.245.0.8', 1234)) as client:
        assert client.get('/readyz').status_code == 403


def test_monitoring_counts_false_flags_and_missing_values(source):
    result = snapshot(source)
    assert result['qualified'] == result['error_watch'] == result['coverage_watch'] == 1
    assert result['bias_watch'] == 0
    assert result['missing_psi'] == result['drift_watches'] == 1
    assert not result['promotion_allowed']


def test_mlflow_round_trip_with_synthetic_descriptor(source, tmp_path):
    result = import_registry(source, tmp_path / 'registry')
    assert result['runs'] == result['registered_models'] == 1
    assert result['aliases'] == {}
    assert result['models'][0]['metrics'] == {'samples': 2.0, 'mae_mwh': 1.5}


def test_registry_rejects_bad_inner_model_digest_before_writing(source, tmp_path):
    run = source / 'reports/phase04/synthetic'
    entries = json.loads((run / 'registry.json').read_text())
    entries[0]['model_sha256'] = '0' * 64
    raw = encoded(entries)
    (run / 'registry.json').write_bytes(raw)
    manifest = json.loads((run / 'manifest.json').read_text())
    manifest['artifacts']['registry.json'] = checksum(raw)
    manifest_raw = encoded(manifest)
    (run / 'manifest.json').write_bytes(manifest_raw)
    config = json.loads((source / 'config/dashboard_sources.json').read_text())
    config['sources']['04']['manifest_sha256'] = checksum(manifest_raw)
    (source / 'config/dashboard_sources.json').write_bytes(encoded(config))
    with pytest.raises(ValueError):
        import_registry(source, tmp_path / 'registry')
    assert not (tmp_path / 'registry').exists()


def test_dvc_cache_restores_synthetic_bundle(bundle, tmp_path):
    path, identity = bundle
    result = archive_bundle(path, identity, tmp_path / 'dvc')
    assert result['restored']
    assert not result['remote_configured']
