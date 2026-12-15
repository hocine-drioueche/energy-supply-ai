"""Lecture de la CI via le credential GitHub existant, jamais affiché ni archivé."""
import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time

import requests

from scripts.operations.bundle import encoded

REPOSITORY = 'hocine-drioueche/energy-supply-ai'


def snapshot(commit):
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Commit SHA complet requis.')
    # Aucune lecture de .env ou d'un credential réservé à un autre service.
    result = subprocess.run(['git', 'credential', 'fill'],
        input=f'protocol=https\nhost=github.com\npath={REPOSITORY}.git\n\n',
        text=True, capture_output=True, timeout=30,
        env=dict(os.environ, GIT_TERMINAL_PROMPT='0'))
    if result.returncode:
        return dict(status='credential_unavailable', commit=commit)
    credential = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    token = credential.get('password')
    if not token:
        return dict(status='credential_unavailable', commit=commit)
    session = requests.Session()
    session.headers.update({'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
                            'X-GitHub-Api-Version': '2022-11-28'})
    try:
        response = session.get(f'https://api.github.com/repos/{REPOSITORY}/actions/runs',
                               params=dict(head_sha=commit, event='push', per_page=20), timeout=30)
        if response.status_code != 200:
            return dict(status='api_unavailable', http_status=response.status_code, commit=commit)
        runs = []
        for item in response.json()['workflow_runs']:
            if item['head_sha'] != commit:
                continue
            run = {key: item[key] for key in ['id', 'name', 'status', 'conclusion', 'head_sha', 'html_url']}
            jobs = session.get(f'https://api.github.com/repos/{REPOSITORY}/actions/runs/{item["id"]}/jobs', timeout=30)
            if jobs.status_code == 200:
                run['jobs'] = [dict(name=job['name'], conclusion=job['conclusion'],
                    steps=[{key: step.get(key) for key in ['name', 'status', 'conclusion']}
                           for step in job.get('steps', [])]) for job in jobs.json()['jobs']]
            runs.append(run)
        return dict(status='observed' if runs else 'no_runs', commit=commit, runs=runs)
    except requests.RequestException:
        return dict(status='network_unavailable', commit=commit)
    finally:
        session.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--wait-seconds', type=int, default=0, choices=range(301))
    args = parser.parse_args()
    target = Path('reports/phase12/ci') / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    target.mkdir(parents=True, exist_ok=False)
    deadline = time.monotonic() + args.wait_seconds
    while True:
        result = snapshot(args.commit)
        active = result.get('runs') and any(run['status'] != 'completed' for run in result['runs'])
        if not active or time.monotonic() >= deadline:
            break
        time.sleep(10)
    (target / 'report.json').write_bytes(encoded(result))
    print(json.dumps(dict(path=str(target), status=result['status'],
                         conclusions=[run['conclusion'] for run in result.get('runs', [])])))


if __name__ == '__main__':
    main()
