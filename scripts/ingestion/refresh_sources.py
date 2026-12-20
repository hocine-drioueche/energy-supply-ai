"""Actualisation locale bornée, journalisée et sans promotion des modèles."""
import argparse
from datetime import UTC, datetime, timedelta
import fcntl
import json

from scripts.dashboard.build_current import build
from scripts.ingestion import capture_entsoe_load, capture_fx, capture_market, open_meteo
from scripts.ingestion.weather_storage import ROOT

JOBS = ('open_meteo', 'snb', 'ecb', 'entsoe', 'market_spot', 'market_gas', 'market_fx')


def refresh(jobs, *, rebuild=True):
    if not jobs or any(job not in JOBS for job in jobs) or len(set(jobs)) != len(jobs):
        raise ValueError('Sélection de sources invalide')
    folder = ROOT / 'reports/maintenance/refresh'
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC)
    report = dict(started_at=now.isoformat(), jobs=[], dashboard_activated=False,
                  scope='API publiques sélectionnées ; historiques canoniques inchangés')
    with (folder / '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for job in jobs:
            try:
                if job == 'open_meteo':
                    paths = [open_meteo.capture(model='gfs_global', days=10)]
                elif job.startswith('market_'):
                    paths = [capture_market.capture(job.removeprefix('market_'))]
                elif job in ('snb', 'ecb'):
                    paths = [capture_fx.capture(job, now.date())]
                else:
                    paths = [capture_entsoe_load.capture('actual', now.date()-timedelta(days=7), now.date())]
                report['jobs'].append(dict(source=job, status='captured', paths=[str(p.relative_to(ROOT)) for p in paths]))
            except Exception as error:
                # Aucun message d'exception : une URL de client peut contenir un secret.
                report['jobs'].append(dict(source=job, status='failed', error_type=type(error).__name__))
        if rebuild and all(row['status'] == 'captured' for row in report['jobs']):
            try:
                report['dashboard'] = build(activate=True)
                report['dashboard_activated'] = True
            except Exception as error:
                report['build_error_type'] = type(error).__name__
        report['status'] = 'success' if all(row['status'] == 'captured' for row in report['jobs']) and (not rebuild or report['dashboard_activated']) else 'failed'
        report['finished_at'] = datetime.now(UTC).isoformat()
        path = folder / (now.strftime('%Y%m%dT%H%M%S%fZ') + '.json')
        with path.open('x') as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
    return report, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', nargs='+', choices=JOBS, default=['open_meteo'])
    parser.add_argument('--capture-only', action='store_true')
    args = parser.parse_args()
    report, path = refresh(args.sources, rebuild=not args.capture_only)
    print(json.dumps(dict(status=report['status'], report=str(path.relative_to(ROOT)))))
    raise SystemExit(0 if report['status'] == 'success' else 1)


if __name__ == '__main__':
    main()
