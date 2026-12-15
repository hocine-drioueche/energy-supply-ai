"""Service isolé : paquet épinglé, aucun LLM distant, sondes et métriques bornées."""
import argparse
from collections import Counter
import os
from pathlib import Path
from threading import Lock

from fastapi.responses import JSONResponse, Response

from app.copilot_api import create_app as copilot_app
from scripts.copilot.corpus import Corpus
from scripts.copilot.engine import Copilot
from scripts.dashboard.catalog import Repository
from scripts.interfaces.service import EnergyService
from scripts.operations.bundle import verify_bundle
from scripts.operations.journal import SegmentedAuditLog


class RuntimeChecks:
    def __init__(self, bundle, identity, state):
        self.bundle, self.identity, self.state = Path(bundle), identity, Path(state)
        self.audit = SegmentedAuditLog(self.state / 'checks')

    def ready(self):
        try:
            verify_bundle(self.bundle, self.identity)
            self.audit.append({'operation': 'readiness', 'status': 'ok'})
            return True
        except (OSError, ValueError, KeyError, TypeError):
            return False


class RuntimeGuard:
    def __init__(self, app, checks, counters, lock):
        self.app, self.checks, self.counters, self.lock = app, checks, counters, lock

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        if scope['path'] != '/livez' and not self.checks.ready():
            with self.lock:
                self.counters['503'] += 1
            return await JSONResponse({'status': 'unavailable'}, status_code=503)(scope, receive, send)

        async def counted(message):
            if message['type'] == 'http.response.start':
                with self.lock:
                    self.counters[str(message['status'])] += 1
            await send(message)

        await self.app(scope, receive, counted)


def create_app(bundle, identity, state, *, client_cidrs=(), internal_hosts=()):
    checks = RuntimeChecks(bundle, identity, state)
    if not checks.ready():
        raise ValueError('Paquet ou état indisponible au démarrage.')
    service = EnergyService(Repository(bundle), SegmentedAuditLog(Path(state) / 'business'))
    engine = Copilot(Corpus(bundle), service, SegmentedAuditLog(Path(state) / 'copilot'))
    app = copilot_app(engine, guard_options=dict(client_cidrs=client_cidrs, internal_hosts=internal_hosts))
    counts, lock = Counter(), Lock()
    app.add_middleware(RuntimeGuard, checks=checks, counters=counts, lock=lock)
    app.state.runtime_checks = checks

    @app.get('/livez')
    def live():
        return {'status': 'alive'}

    @app.get('/readyz')
    def ready():
        return {'status': 'ready', 'promotion_allowed': False}

    @app.get('/metrics', response_class=Response)
    def metrics():
        with lock:
            values = dict(counts)
        text = '# TYPE energy_http_responses_total counter\n'
        text += ''.join(f'energy_http_responses_total{{status="{key}"}} {value}\n'
                        for key, value in sorted(values.items()))
        text += '# TYPE energy_model_promoted gauge\nenergy_model_promoted 0\n'
        return Response(text, media_type='text/plain; version=0.0.4')

    return app


def main():
    import uvicorn
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, default=Path('/bundle'))
    parser.add_argument('--state', type=Path, default=Path('/state'))
    parser.add_argument('--bundle-id', default=os.environ.get('ENERGY_BUNDLE_ID'))
    parser.add_argument('--host', choices=['127.0.0.1', '0.0.0.0'], default='127.0.0.1')
    parser.add_argument('--port', type=int, default=8011)
    args = parser.parse_args()
    if not args.bundle_id:
        parser.error('Identifiant externe du paquet requis.')
    cidrs = tuple(filter(None, os.environ.get('ENERGY_CLIENT_CIDRS', '').split(',')))
    hosts = tuple(filter(None, os.environ.get('ENERGY_INTERNAL_HOSTS', '').split(',')))
    uvicorn.run(create_app(args.bundle, args.bundle_id, args.state, client_cidrs=cidrs, internal_hosts=hosts),
                host=args.host, port=args.port, proxy_headers=False, access_log=False)


if __name__ == '__main__':
    main()
