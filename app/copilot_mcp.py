"""Copilot sur MCP stdio dédié ; cinq outils métier conservés, un outil ajouté."""
import argparse
import json

from app.mcp_server import create_server
from fastmcp.exceptions import ToolError
from scripts.copilot.engine import Copilot
from scripts.copilot.planning import Question


def create_copilot_server(engine=None, *, enable_openai=False):
    engine = engine or Copilot()
    server = create_server(engine.service)

    @server.tool(annotations={'readOnlyHint': True, 'destructiveHint': False,
                              'idempotentHint': False, 'openWorldHint': False})
    async def ask_energy(request: Question) -> dict:
        """Interroger les données et documents énergétiques ; préciser périmètre et paramètres."""
        if request.mode == 'openai' and not enable_openai:
            error = engine.service.reject('invalid_request', 'mcp')
            raise ToolError(json.dumps(error.payload()))
        try:
            return await engine.ask(request)
        except Exception:
            error = engine.service.reject('internal_error', 'mcp')
            raise ToolError(json.dumps(error.payload())) from None

    @server.resource('energy://corpus', mime_type='application/json')
    def corpus():
        return json.dumps(engine.corpus_catalog('mcp'))

    return server


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--enable-openai', action='store_true')
    args = parser.parse_args()
    create_copilot_server(enable_openai=args.enable_openai).run(transport='stdio', show_banner=False, log_level='CRITICAL')
