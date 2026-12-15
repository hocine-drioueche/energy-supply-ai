"""Extension locale REST de phase 10 ; aucun mode distant activé par défaut."""
import argparse

from fastapi.responses import Response

from app.api import create_app as create_business_app, failure
from scripts.copilot.engine import Copilot
from scripts.copilot.planning import Question


def create_app(engine=None, *, enable_openai=False, guard_options=None):
    engine = engine or Copilot()
    app = create_business_app(engine.service, guard_options=guard_options)
    app.title = 'EnergySupply AI — API et copilot locaux'
    app.version = '1.1.0'

    async def answer(request):
        if request.mode == 'openai' and not enable_openai:
            return failure(engine.service.reject('invalid_request', 'http'))
        return await engine.ask(request)

    @app.post('/v1/copilot/ask')
    async def ask(request: Question):
        return await answer(request)

    @app.post('/v1/copilot/report')
    async def report(request: Question):
        result = await answer(request)
        if isinstance(result, Response):
            return result
        return Response(result['markdown'].encode('utf-8'), media_type='text/markdown',
            headers={'Content-Disposition': 'attachment; filename="energy_report_local.md"',
                     'X-Request-ID': result['request_id']})

    @app.get('/v1/copilot/corpus')
    def corpus():
        return engine.corpus_catalog('http')

    return app


if __name__ == '__main__':
    import uvicorn
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enable-openai', action='store_true')
    args = parser.parse_args()
    uvicorn.run(create_app(enable_openai=args.enable_openai), host='127.0.0.1', port=8010,
                proxy_headers=False, access_log=False)
