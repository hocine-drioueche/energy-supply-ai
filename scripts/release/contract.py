"""Contrat final : exigences complètes, réserves explicites et références vérifiées."""
import ast
from collections import Counter
import json
from pathlib import Path
import re

from scripts.operations.bundle import checksum, safe_path

STATUSES = {
    'implemented_with_limits': 'Réalisé sous limites',
    'retrospective_only': 'Rétrospectif uniquement',
    'simulated': 'Simulation uniquement',
    'conditional': 'Condition non qualifiée',
    'partial': 'Partiel',
    'documentary_only': 'Documentaire uniquement',
    'execution_guard_only': 'Refus d’exécution uniquement',
}
MODULES = {'EDM': 'M01', 'FOR': 'M02', 'MKT': 'M03', 'OPS': 'M04',
           'RSK': 'M05', 'TAR': 'M06', 'GRE': 'M07', 'AI': 'M08'}


def requirement_titles(raw):
    pairs = re.findall(r'^\| ((?:EDM|FOR|MKT|OPS|RSK|TAR|GRE|AI)-\d{2}) \| ([^|]+) \|', raw, re.M)
    if len(pairs) != 69 or len(dict(pairs)) != 69:
        raise ValueError('Le cahier des charges doit conserver 69 exigences uniques.')
    return {key: title.strip() for key, title in pairs}


def validate_matrix(root, matrix=None):
    root = Path(root)
    matrix = matrix or json.loads(safe_path(root, 'config/requirements_traceability.json').read_bytes())
    titles = requirement_titles(safe_path(root, 'docs/02_business_requirements.md').read_text())
    if matrix['schema_version'] != 1 or matrix['modules'] != 8:
        raise ValueError('Contrat de matrice incorrect.')
    entries = matrix['requirements']
    identities = [entry['id'] for entry in entries]
    if len(identities) != 69 or set(identities) != set(titles):
        raise ValueError('Exigence absente, dupliquée ou supplémentaire.')
    evidence = json.loads(safe_path(root, 'config/release_evidence.json').read_bytes())
    known = {entry['id'] for entry in evidence['evidence']}
    for entry in entries:
        identity = entry['id']
        if (entry['title'] != titles[identity] or entry['module'] != MODULES[identity.split('-')[0]] or
                entry['status'] not in STATUSES or not entry['limits'].strip() or entry['evidence'] not in known):
            raise ValueError('Qualification ou provenance incohérente.')
        if not entry['implementation'] or not entry['tests']:
            raise ValueError('Référence de code ou de test absente.')
        for name in entry['implementation']:
            if not name.startswith(('scripts/', 'app/')) or not name.endswith('.py'):
                raise ValueError('Implémentation hors contrat.')
            safe_path(root, name).read_bytes()
        for name in entry['tests']:
            if not name.startswith('tests/test_') or not name.endswith('.py'):
                raise ValueError('Test hors contrat.')
            tree = ast.parse(safe_path(root, name).read_text())
            if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and
                       node.name.startswith('test_') for node in ast.walk(tree)):
                raise ValueError('Fichier de tests sans test.')
    # Ces limites métier ne peuvent devenir « livrées » par simple validation technique.
    by_id = {entry['id']: entry for entry in entries}
    for identity, status in {'FOR-02': 'conditional', 'MKT-02': 'conditional',
                             'OPS-01': 'retrospective_only', 'OPS-06': 'partial',
                             'OPS-07': 'partial', 'OPS-08': 'partial',
                             'GRE-07': 'documentary_only', 'AI-10': 'execution_guard_only'}.items():
        if by_id[identity]['status'] != status:
            raise ValueError('Qualification opérationnelle non étayée.')
    return dict(modules=8, requirements=69, statuses=dict(sorted(Counter(e['status'] for e in entries).items())),
                by_module=dict(sorted(Counter(e['module'] for e in entries).items())),
                full_operational_qualification=False)


def render_matrix(matrix):
    lines = ['# Traçabilité des 69 exigences', '',
             'Les huit modules et les 69 exigences sont conservés. Les références relient chaque exigence au code, '
             'aux tests de son domaine et à une recette antérieure vérifiée. Elles ne constituent pas une mesure '
             'de couverture ligne par ligne ni une qualification opérationnelle de toutes les exigences.', '',
             'Les statuts et limites sont définis dans `config/requirements_traceability.json`. '
             'Les prévisions gaz et futures TTF restent conditionnelles ; le court terme opérationnel et '
             'le workflow transactionnel ne sont pas déclarés intégralement livrés.', '',
             '| Module | Exigence | Statut | Code et tests de domaine | Limite |',
             '|---|---|---|---|---|']
    for entry in matrix['requirements']:
        links = ' · '.join(f'[{Path(name).name}](../{name})' for name in entry['implementation'] + entry['tests'])
        lines.append(f'| {entry["module"]} | {entry["id"]} — {entry["title"]} | {STATUSES[entry["status"]]} | {links} | {entry["limits"]} |')
    return '\n'.join(lines) + '\n'


def verify_evidence(root):
    config = json.loads(safe_path(root, 'config/release_evidence.json').read_bytes())
    if config['schema_version'] != 1:
        raise ValueError('Inventaire de preuves invalide.')
    result = {}
    for entry in config['evidence']:
        if entry['id'] in result or not entry['local_only']:
            raise ValueError('Preuve dupliquée ou destinée au transfert.')
        raw = safe_path(root, entry['path']).read_bytes()
        if checksum(raw) != entry['sha256']:
            raise ValueError('Preuve antérieure altérée.')
        report = json.loads(raw)
        status = report.get('status')
        if status != entry['status'] or not status.startswith('passed'):
            raise ValueError('Preuve antérieure non concluante.')
        result[entry['id']] = dict(path=entry['path'], sha256=entry['sha256'], status=status)
    if set(result) != {f'phase{i:02d}' for i in range(2, 12)} | {'docker', 'kubernetes'}:
        raise ValueError('Phases antérieures incomplètes.')
    return result
