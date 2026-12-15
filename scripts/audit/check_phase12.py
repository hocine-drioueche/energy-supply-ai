"""Recette finale consolidée : contrats, preuves, navigateur et archive de sources."""
import argparse
from datetime import UTC, datetime
from importlib.metadata import version
import json
from pathlib import Path
import re

from scripts.dashboard.catalog import ROOT
from scripts.operations.bundle import checksum, encoded, safe_path
from scripts.release.archive import build_archive, source_inventory
from scripts.release.contract import render_matrix, validate_matrix, verify_evidence
from scripts.release.doctor import diagnose


def require(condition, message):
    if not condition:
        raise ValueError(message)


def browser_evidence(root, relative):
    path = safe_path(root, relative)
    require(path.is_relative_to(root / 'reports/phase12/browser'), 'Parcours navigateur hors phase 12.')
    report_path = path / 'report.json'
    raw = report_path.read_bytes()
    report = json.loads(raw)
    require(report['status'] == 'passed' and report['servers_stopped'] and not report['page_errors'],
            'Recette navigateur non concluante.')
    require(len([entry for entry in report['checks'] if 'view' in entry]) == 8, 'Huit vues non contrôlées.')
    for name, digest in report['artifacts'].items():
        require(checksum(safe_path(path, name).read_bytes()) == digest, 'Artefact navigateur altéré.')
    return dict(path=report_path.relative_to(root).as_posix(), sha256=checksum(raw),
                browser=report['browser'], checks=report['checks'], artifacts=report['artifacts'],
                servers_stopped=True, external_llm=False)


def validate(browser_run, replay=None, output_id=None):
    root = ROOT
    identity = output_id or datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    require(bool(re.fullmatch(r'\d{8}T\d{12}Z', identity)), 'Identifiant UTC de recette invalide.')
    target = root / 'reports/phase12' / identity
    target.mkdir(parents=True, exist_ok=False)
    matrix = json.loads((root / 'config/requirements_traceability.json').read_bytes())
    coverage = validate_matrix(root, matrix)
    require(render_matrix(matrix) == (root / 'docs/16_requirements_coverage.md').read_text(), 'Matrice documentaire désynchronisée.')
    evidence = verify_evidence(root)
    browser = browser_evidence(root, browser_run)
    doctor = diagnose(root)
    require(doctor['status'] == 'ready_local', 'Paquet de service indisponible.')
    previous = json.loads(safe_path(root, evidence['phase11']['path']).read_bytes())
    for name, digest in previous['sources'].items():
        require(checksum(safe_path(root, name).read_bytes()) == digest, 'Source de phase 11 altérée.')
    changed_code = sorted(name for name, digest in previous['code'].items()
                          if checksum(safe_path(root, name).read_bytes()) != digest)
    require(changed_code == ['.github/workflows/quality.yml', 'pyproject.toml', 'scripts/dashboard/ui.py'],
            'Modification non prévue du code antérieur.')
    files = source_inventory(root)
    archive = build_archive(root, target / 'energy_supply_ai_source.zip')
    require(archive['manifest']['files'] == files, 'Archive et inventaire divergents.')
    versions = {name: version(name) for name in ['pytest', 'ruff', 'playwright', 'streamlit', 'pandas', 'fastapi']}
    results = dict(coverage=coverage, prior_evidence=evidence, browser=browser, doctor=doctor,
                   source_files=files, archive=dict(sha256=archive['sha256'], files=archive['files']),
                   previous_sources=dict(count=len(previous['sources']), unchanged=True),
                   intentional_code_changes=changed_code, versions=versions)
    artifacts = {}
    for name, value in results.items():
        path = target / 'results' / f'{name}.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = encoded(value)
        path.write_bytes(raw)
        artifacts[path.name] = checksum(raw)
    artifacts['energy_supply_ai_source.zip'] = archive['sha256']
    require(source_inventory(root) == files, 'Source modifiée pendant la recette finale.')
    summary = dict(status='passed_with_documented_limits', modules=8, requirements=69, artifacts=artifacts,
                   source_inventory_sha256=checksum(encoded(files)), browser_evidence_sha256=browser['sha256'],
                   full_operational_qualification=False, promotion_allowed=False, external_llm=False,
                   business_data_distributed=False)
    if replay:
        old = json.loads(safe_path(root, replay / 'report.json').read_bytes())
        for field in ['artifacts', 'source_inventory_sha256', 'browser_evidence_sha256']:
            require(summary[field] == old[field], f'Rejeu final divergent : {field}')
        summary['replay_identical'] = True
        summary['replay_of'] = replay.as_posix()
    summary['created_at'] = datetime.now(UTC).isoformat()
    (target / 'report.json').write_bytes(encoded(summary))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser-run', type=Path, required=True)
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--output-id')
    args = parser.parse_args()
    print(validate(args.browser_run, args.replay, args.output_id).relative_to(ROOT))
