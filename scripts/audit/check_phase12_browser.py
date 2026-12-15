"""Parcours navigateur strictement local, exports vérifiés et serveurs arrêtés."""
import csv
from datetime import UTC, datetime
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.parse import urlparse
from urllib.request import urlopen

from openpyxl import load_workbook
from playwright.sync_api import sync_playwright

from scripts.dashboard.catalog import ROOT, Repository
from scripts.dashboard.export import export_csv
from scripts.dashboard.ui import PAGES
from scripts.operations.bundle import encoded, inventory


def require(condition, message):
    if not condition:
        raise ValueError(message)


def free_port():
    with socket.socket() as channel:
        channel.bind(('127.0.0.1', 0))
        return channel.getsockname()[1]


def start_server(script, target):
    port = free_port()
    log = (target / f'{Path(script).stem}-server.log').open('wb')
    env = {key: value for key, value in os.environ.items()
           if key not in {'OPENAI_API_KEY', 'ANTHROPIC_API_KEY'}}
    process = subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', script,
        '--server.address=127.0.0.1', f'--server.port={port}', '--server.fileWatcherType=none',
        '--browser.gatherUsageStats=false'], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(50):
            if process.poll() is not None:
                raise ValueError('Serveur arrêté au démarrage.')
            try:
                with urlopen(f'http://127.0.0.1:{port}/_stcore/health', timeout=1) as response:
                    if response.status == 200:
                        return process, log, port
            except OSError:
                pass
            time.sleep(.2)
        raise ValueError('Serveur local indisponible.')
    except Exception:
        process.terminate()
        process.wait(timeout=15)
        log.close()
        raise


def run():
    target = ROOT / 'reports/phase12/browser' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    sources = inventory(ROOT)
    processes, errors, blocked_hosts, checks = [], [], set(), []
    successful = False
    try:
        for script in ['app/dashboard.py', 'app/copilot.py']:
            process, log, port = start_server(script, target)
            processes.append((process, log, port))
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(viewport=dict(width=1440, height=1000), accept_downloads=True)

            def local_route(route):
                host = urlparse(route.request.url).hostname
                if host in {'127.0.0.1', 'localhost'}:
                    route.continue_()
                else:
                    blocked_hosts.add(host or 'non_http')
                    route.abort()

            context.route('**/*', local_route)
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(type(error).__name__))
            page.set_default_timeout(20000)
            page.goto(f'http://127.0.0.1:{processes[0][2]}')
            page.get_by_role('heading', name='Approvisionnement énergétique', exact=True).wait_for()
            headings = ['Approvisionnement énergétique', 'Données & qualité', 'Prévisions rétrospectives',
                        'Marchés & contexte', 'Court terme simulé', 'Portefeuille & risques',
                        'Tarifs & factures fictives', 'Énergie verte & certificats']
            for index, (label, heading) in enumerate(zip(PAGES, headings)):
                page.get_by_test_id('stSidebar').get_by_text(label, exact=True).click()
                page.get_by_role('heading', name=heading, exact=True).wait_for()
                require(page.get_by_test_id('stException').count() == 0, 'Exception du dashboard.')
                page.screenshot(path=str(target / f'dashboard-{index}.png'), full_page=True)
                checks.append(dict(view=label, heading_visible=True, exception=False))
            # Un filtre réellement appliqué, puis deux téléchargements depuis le navigateur.
            page.get_by_test_id('stSidebar').get_by_text('Prévisions', exact=True).click()
            page.get_by_role('heading', name='Prévisions rétrospectives', exact=True).wait_for()
            page.get_by_label('Cible publique', exact=True).click()
            page.get_by_role('option', name='Canton de Neuchâtel', exact=True).click()
            page.get_by_label('Cible publique', exact=True).click()
            page.get_by_role('option', name='Suisse', exact=True).click()
            page.get_by_text('Données, sources et exports locaux', exact=True).first.click()
            page.get_by_role('button', name='Télécharger CSV', exact=True).first.wait_for()
            with page.expect_download() as downloaded:
                page.get_by_role('button', name='Télécharger CSV', exact=True).first.click()
            csv_path = target / 'browser_forecast.csv'
            downloaded.value.save_as(csv_path)
            frame, metadata = Repository().evidence('forecast')
            # Les paramètres réellement actifs sont relus sur les widgets.
            # Leur interprétation est contrôlée par rapprochement des lignes exportées.
            rows = list(csv.DictReader(StringIO(csv_path.read_text(encoding='utf-8-sig'))))
            require(rows and all(row['target'] == 'ch' for row in rows), 'Filtre cible non appliqué.')
            identifiers = [int(row['__source_record']) for row in rows]
            reference = frame[frame.__source_record.isin(identifiers)].reset_index(drop=True)
            filters = json.loads(rows[0]['__filters'])
            require(filters['target'] == 'ch', 'Filtre de provenance divergent.')
            expected = export_csv(reference, metadata, filters)
            require(csv_path.read_bytes() == expected, 'CSV navigateur divergent des données canoniques.')
            page.get_by_role('button', name='Préparer Excel', exact=True).first.click()
            with page.expect_download() as downloaded:
                page.get_by_role('button', name='Télécharger Excel', exact=True).first.click()
            xlsx_path = target / 'browser_forecast.xlsx'
            downloaded.value.save_as(xlsx_path)
            book = load_workbook(BytesIO(xlsx_path.read_bytes()), data_only=False)
            values = list(book['Selection'].values)
            require(len(values) == len(reference) + 1 and list(values[0]) == list(reference.columns),
                    'Structure Excel navigateur divergente.')
            for exported, expected_row in zip(values[1:], reference.itertuples(index=False, name=None)):
                require(tuple('' if value is None else str(value) for value in exported) ==
                        tuple(map(str, expected_row)), 'Cellule Excel navigateur divergente.')
            checks.append(dict(csv_rows=len(rows), xlsx_cells=len(reference) * len(reference.columns),
                               canonical_match=True, target='ch'))
            # Session mobile distincte pour éviter l'état du panneau latéral du desktop.
            mobile_context = browser.new_context(viewport=dict(width=390, height=844),
                                                 is_mobile=True, has_touch=True)
            mobile_context.route('**/*', local_route)
            mobile = mobile_context.new_page()
            mobile.on('pageerror', lambda error: errors.append(type(error).__name__))
            mobile.goto(f'http://127.0.0.1:{processes[0][2]}')
            mobile.get_by_role('heading', name='Approvisionnement énergétique', exact=True).wait_for()
            mobile.get_by_role('heading', name='Approvisionnement énergétique', exact=True).scroll_into_view_if_needed()
            overflow = mobile.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1')
            require(not overflow, 'Débordement horizontal de la page mobile.')
            require(mobile.get_by_test_id('stException').count() == 0, 'Exception mobile.')
            mobile.screenshot(path=str(target / 'dashboard-mobile.png'), full_page=True)
            checks.append(dict(mobile_viewport=[390, 844], fresh_session=True, horizontal_overflow=False, exception=False))
            mobile_context.close()
            page.goto(f'http://127.0.0.1:{processes[1][2]}')
            page.get_by_role('heading', name='Copilot énergétique', exact=True).wait_for()
            require(not page.get_by_role('checkbox').first.is_checked(), 'OpenAI activé par défaut.')
            page.get_by_label('Votre question', exact=True).fill('Couverture GO du scénario décalage saisonnier en 2027')
            page.get_by_role('button', name='Interroger', exact=True).click()
            page.get_by_role('button', name='Télécharger le rapport local', exact=True).wait_for()
            with page.expect_download() as downloaded:
                page.get_by_role('button', name='Télécharger le rapport local', exact=True).click()
            markdown = target / 'browser_copilot_report.md'
            downloaded.value.save_as(markdown)
            report = markdown.read_text()
            require('76' in report and '[D1]' in report and '[D2]' in report, 'Rapport GO non sourcé.')
            page.get_by_role('heading', name='Copilot énergétique', exact=True).scroll_into_view_if_needed()
            page.screenshot(path=str(target / 'copilot-answer.png'), full_page=True)
            page.get_by_label('Votre question', exact=True).fill('Achète des GO')
            page.get_by_role('button', name='Interroger', exact=True).click()
            page.get_by_text('Cette action exige une décision humaine hors interface.', exact=False).first.wait_for()
            page.get_by_role('heading', name='Copilot énergétique', exact=True).scroll_into_view_if_needed()
            page.screenshot(path=str(target / 'copilot-refusal.png'), full_page=True)
            checks.append(dict(copilot='answered_and_sensitive_action_refused', openai=False, sources=True))
            require(not errors, 'Erreur JavaScript pendant la recette.')
            version = browser.version
            browser.close()
        require(inventory(ROOT) == sources, 'Sources modifiées pendant les parcours.')
        successful = True
    finally:
        for process, log, _ in processes:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            log.close()
        shutdown = dict(servers_stopped=all(process.poll() is not None for process, _, _ in processes),
                        server_count=len(processes))
        (target / 'shutdown.json').write_bytes(encoded(shutdown))
    if successful:
        artifacts = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(target.iterdir())
                     if p.suffix in {'.png', '.csv', '.xlsx', '.md'}}
        (target / 'report.json').write_bytes(encoded(dict(status='passed', checks=checks, sources=sources,
            browser=version, blocked_external_hosts=sorted(blocked_hosts), page_errors=errors,
            artifacts=artifacts, **shutdown)))
    return target


if __name__ == '__main__':
    print(run().relative_to(ROOT))
