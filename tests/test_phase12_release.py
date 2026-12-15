"""Livraison : matrice exhaustive, refus des promotions et archives sans données."""
from copy import deepcopy
from io import BytesIO
import json
import subprocess
from unittest.mock import patch
from zipfile import ZipFile

import pytest

from scripts.dashboard.catalog import ROOT
from scripts.operations.bundle import checksum, encoded
from scripts.release.archive import allowed_name, build_archive, source_inventory, verify_archive
from scripts.release.contract import render_matrix, requirement_titles, validate_matrix, verify_evidence
from scripts.release.github_ci import snapshot
from scripts.release.doctor import diagnose


def matrix():
    return json.loads((ROOT / 'config/requirements_traceability.json').read_bytes())


def test_matrix_preserves_all_requirements_and_explicit_gaps():
    result = validate_matrix(ROOT)
    assert result['requirements'] == 69 and result['modules'] == 8
    assert result['statuses']['conditional'] == 2
    assert result['statuses']['partial'] == 3
    assert not result['full_operational_qualification']
    assert render_matrix(matrix()) == (ROOT / 'docs/16_requirements_coverage.md').read_text()


@pytest.mark.parametrize('mutation', ['missing', 'duplicate', 'title', 'module', 'promotion', 'path'])
def test_matrix_rejects_lost_requirements_and_unjustified_qualifications(mutation):
    value = deepcopy(matrix())
    if mutation == 'missing':
        value['requirements'].pop()
    elif mutation == 'duplicate':
        value['requirements'][-1] = deepcopy(value['requirements'][0])
    elif mutation == 'title':
        value['requirements'][0]['title'] = 'Unrelated capability'
    elif mutation == 'module':
        value['requirements'][0]['module'] = 'M08'
    elif mutation == 'promotion':
        next(e for e in value['requirements'] if e['id'] == 'FOR-02')['status'] = 'implemented_with_limits'
    else:
        value['requirements'][0]['implementation'] = ['scripts/../../outside.py']
    with pytest.raises(ValueError):
        validate_matrix(ROOT, value)


def synthetic_evidence(root):
    (root / 'config').mkdir()
    (root / 'reports').mkdir()
    entries = []
    for name in [*[f'phase{i:02d}' for i in range(2, 12)], 'docker', 'kubernetes']:
        raw = encoded({'status': 'passed'})
        (root / 'reports' / f'{name}.json').write_bytes(raw)
        entries.append(dict(id=name, path=f'reports/{name}.json', sha256=checksum(raw), status='passed', local_only=True))
    (root / 'config/release_evidence.json').write_bytes(encoded(dict(schema_version=1, evidence=entries)))


def test_historical_evidence_requires_unchanged_bytes(tmp_path):
    synthetic_evidence(tmp_path)
    assert len(verify_evidence(tmp_path)) == 12
    (tmp_path / 'reports/phase04.json').write_bytes(encoded({'status': 'failed'}))
    with pytest.raises(ValueError):
        verify_evidence(tmp_path)


def test_source_archive_excludes_private_data_and_is_reproducible(tmp_path):
    subprocess.run(['git', 'init', '-q', str(tmp_path)], check=True)
    for name in ['README.md', 'app/demo.py', 'data/raw.csv', 'reports/proof.json', '.env',
                 'docs/investing_quotes.md', 'models/model.json', 'docs/guide.md']:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('synthetic fixture\n')
    first = build_archive(tmp_path, tmp_path / 'release.zip')
    second = build_archive(tmp_path, tmp_path / 'replay.zip')
    assert first['sha256'] == second['sha256']
    assert set(first['manifest']['files']) == {'README.md', 'app/demo.py', 'docs/guide.md'}
    assert verify_archive(tmp_path / 'release.zip') == first['manifest']
    with pytest.raises(FileExistsError):
        build_archive(tmp_path, tmp_path / 'release.zip')


@pytest.mark.parametrize('name', ['../outside.py', '/etc/passwd', '.env.example', 'docs/Investing.md',
                                 'reports/report.json', 'scripts/__pycache__/x.py'])
def test_archive_rejects_forbidden_paths(name):
    assert not allowed_name(name)


def test_archive_rejects_tampering_and_source_symlink(tmp_path):
    subprocess.run(['git', 'init', '-q', str(tmp_path)], check=True)
    (tmp_path / 'README.md').write_text('fixture')
    result = build_archive(tmp_path, tmp_path / 'good.zip')
    stream = BytesIO()
    with ZipFile(stream, 'w') as archive:
        archive.writestr('release-manifest.json', encoded(result['manifest']))
        archive.writestr('README.md', b'altered')
    (tmp_path / 'bad.zip').write_bytes(stream.getvalue())
    with pytest.raises(ValueError):
        verify_archive(tmp_path / 'bad.zip')
    (tmp_path / 'README.md').unlink()
    (tmp_path / 'README.md').symlink_to(tmp_path / 'outside')
    with pytest.raises(ValueError):
        source_inventory(tmp_path)


def test_requirement_parser_rejects_empty_or_changed_scope():
    with pytest.raises(ValueError):
        requirement_titles('| FOR-01 | Partial list |')


def test_clean_archive_diagnosis_does_not_invent_missing_data(tmp_path):
    original = build_archive(ROOT, tmp_path / 'source.zip')
    with ZipFile(tmp_path / 'source.zip') as archive:
        archive.extractall(tmp_path / 'clone')
    result = diagnose(tmp_path / 'clone')
    assert result['status'] == 'source_only'
    assert result['missing_local_phases'] == ['03', '04', '05', '06', '07']
    repacked = build_archive(tmp_path / 'clone', tmp_path / 'repacked.zip')
    assert repacked['sha256'] == original['sha256']


def test_ci_credentials_are_never_returned_on_failure():
    class Response:
        status_code = 403
    class Session:
        def __init__(self):
            self.headers = {}
        def get(self, *args, **kwargs):
            return Response()
        def close(self):
            pass
    with patch('scripts.release.github_ci.subprocess.run') as command, patch(
            'scripts.release.github_ci.requests.Session', Session):
        command.return_value.returncode = 0
        command.return_value.stdout = 'username=fixture\npassword=SYNTHETIC_GITHUB_CREDENTIAL\n'
        result = snapshot('a' * 40)
    assert result == {'status': 'api_unavailable', 'http_status': 403, 'commit': 'a' * 40}
    assert 'SYNTHETIC' not in json.dumps(result)
