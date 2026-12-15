"""API REST locale de phase 09 ; lancer avec .venv/bin/python -m app.api."""
import re
from ipaddress import ip_address, ip_network

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException

from scripts.interfaces.models import (Envelope, ForecastRequest, GoRequest, PositionRequest,
                                       Query, Selection)
from scripts.interfaces.service import EnergyService, ServiceError

STATUS = {'invalid_request': 422, 'evidence_unavailable': 503, 'audit_unavailable': 503,
          'empty_selection': 422,
          'internal_error': 503, 'export_too_large': 413, 'body_too_large': 413,
          'local_access_only': 403, 'route_unavailable': 404}


def failure(error):
    return JSONResponse(error.payload(), status_code=STATUS[error.code],
                        headers={'X-Request-ID': error.request_id, 'Cache-Control': 'no-store'})


def rejection(service, code):
    try:
        error = service.reject(code, 'http')
    except ServiceError as unavailable:
        error = unavailable
    return failure(error)


class LocalGuard:
    """Hôtes locaux, refus des origines distantes et corps borné avant validation."""
    def __init__(self, app, service, client_cidrs=(), internal_hosts=()):
        self.app, self.service = app, service
        self.client_networks = tuple(ip_network(value, strict=True) for value in client_cidrs)
        self.internal_hosts = frozenset(internal_hosts)

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return
        headers = scope.get('headers', [])
        hosts = [v.decode('latin1') for k, v in headers if k.lower() == b'host']
        origins = [v.decode('latin1') for k, v in headers if k.lower() == b'origin']
        peer = (scope.get('client') or ('', 0))[0]
        allowed = (peer in ('127.0.0.1', '::1') and len(hosts) == 1 and
                   re.fullmatch(r'(?:127\.0\.0\.1|localhost)(?::[0-9]{1,5})?', hosts[0]) and
                   (not origins or origins == [f'http://{hosts[0]}']))
        # Activation explicite uniquement dans le runtime isolé de phase 11.
        try:
            internal_peer = any(ip_address(peer) in network for network in self.client_networks)
        except ValueError:
            internal_peer = False
        allowed = allowed or (internal_peer and len(hosts) == 1 and not origins
                              and hosts[0] in self.internal_hosts)
        if not allowed:
            await rejection(self.service, 'local_access_only')(scope, receive, send)
            return
        chunks, size = [], 0
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            chunk = message.get('body', b'')
            size += len(chunk)
            if size > 16384:
                await rejection(self.service, 'body_too_large')(scope, receive, send)
                return
            chunks.append(chunk)
            if not message.get('more_body', False):
                break

        delivered = False

        async def replay():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {'type': 'http.request', 'body': b''.join(chunks), 'more_body': False}
            return await receive()

        async def protected_send(message):
            if message['type'] == 'http.response.start':
                message['headers'].extend([(b'cache-control', b'no-store'),
                                           (b'x-content-type-options', b'nosniff'),
                                           (b'x-frame-options', b'DENY')])
            await send(message)

        await self.app(scope, replay, protected_send)


def create_app(service=None, *, guard_options=None):
    service = service or EnergyService()
    app = FastAPI(title='EnergySupply AI — API locale', version='1.0.0',
                  description='Prototype indépendant, lecture seule. Portefeuille 2025 et GO 2027 fictifs.',
                  docs_url=None, redoc_url=None)
    app.state.energy_service = service
    app.add_middleware(LocalGuard, service=service, **(guard_options or {}))

    @app.exception_handler(ServiceError)
    async def service_error(request: Request, error: ServiceError):
        return failure(error)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        return rejection(service, 'invalid_request')

    @app.exception_handler(HTTPException)
    async def route_error(request: Request, error: HTTPException):
        return rejection(service, 'route_unavailable')

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, error: Exception):
        return rejection(service, 'internal_error')

    def call(operation, request=None):
        return service.invoke(operation, request, transport='http')

    @app.get('/health', response_model=Envelope)
    def health():
        return call('health')

    @app.get('/v1/catalog', response_model=Envelope)
    def catalog():
        return call('catalog')

    @app.get('/v1/policy', response_model=Envelope)
    def policy():
        return call('policy')

    @app.post('/v1/query', response_model=Envelope)
    def query(request: Query):
        return call('query', request)

    @app.post('/v1/metrics/positions', response_model=Envelope)
    def positions(request: PositionRequest):
        return call('positions', request)

    @app.post('/v1/metrics/forecast', response_model=Envelope)
    def forecast(request: ForecastRequest):
        return call('forecast', request)

    @app.post('/v1/metrics/go', response_model=Envelope)
    def go(request: GoRequest):
        return call('go', request)

    @app.post('/v1/exports/{format}')
    def export(format: str, request: Selection):
        content, meta, request_id = service.export(request, format)
        media = 'text/csv' if format == 'csv' else 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        return Response(content, media_type=media, headers={
            'Content-Disposition': f'attachment; filename="{request.dataset}_local.{format}"',
            'X-Request-ID': request_id, 'X-Source-SHA256': meta['table_sha256'],
            'X-Exported-Records': str(meta['selected_records'])})

    return app


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(create_app(), host='127.0.0.1', port=8009, proxy_headers=False, access_log=False)
