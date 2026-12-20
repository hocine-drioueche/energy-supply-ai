"""Serveur MCP stdio local ; aucun transport distant ni connexion automatique."""
import json
import os

# Doit précéder l’import FastMCP et la construction du serveur.
os.environ['FASTMCP_TELEMETRY_MODE'] = 'off'
os.environ['FASTMCP_LOG_ENABLED'] = 'false'
os.environ['FASTMCP_ENV_FILE'] = os.devnull

from fastmcp import FastMCP, settings
from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import Middleware

from scripts.interfaces.models import ForecastRequest, GoRequest, PositionRequest, Query
from scripts.interfaces.service import EnergyService, ServiceError

TOOLS = {'list_datasets', 'query_data', 'position_summary', 'forecast_summary', 'go_summary'}
ANNOTATIONS = {'readOnlyHint': True, 'destructiveHint': False, 'idempotentHint': True, 'openWorldHint': False}


class PublicToolError(ToolError):
    """Erreur déjà expurgée et journalisée par le service."""


def create_server(service=None):
    settings.telemetry_mode = 'off'
    service = service or EnergyService()

    class ErrorBoundary(Middleware):
        async def on_message(self, context, call_next):
            try:
                return await call_next(context)
            except PublicToolError:
                raise
            except Exception:
                error = service.reject('invalid_request', 'mcp')
                raise ToolError(json.dumps(error.payload(), ensure_ascii=False)) from None

    server = FastMCP('EnergySupply AI local', version='1.0.0', mask_error_details=True,
                     instructions='Lecture seule locale. Consulter energy://policy. Citer les preuves et limites ; '
                                  'ne jamais présenter les simulations comme des données internes réelles.',
                     middleware=[ErrorBoundary()])

    def call(operation, request=None):
        try:
            return service.invoke(operation, request, transport='mcp')
        except ServiceError as error:
            raise PublicToolError(json.dumps(error.payload(), ensure_ascii=False)) from None

    @server.tool(annotations=ANNOTATIONS)
    def list_datasets() -> dict:
        """Lister les tables autorisées du service, filtres, unités, périmètres et empreintes vérifiées."""
        return call('catalog')

    @server.tool(annotations=ANNOTATIONS)
    def query_data(request: Query) -> dict:
        """Lire une page de 1 à 500 enregistrements canoniques avec filtres fermés et citations."""
        return call('query', request)

    @server.tool(annotations=ANNOTATIONS)
    def position_summary(request: PositionRequest) -> dict:
        """Calculer les positions fictives 2025 d’une stratégie ; courts/longs bruts séparés."""
        return call('positions', request)

    @server.tool(annotations=ANNOTATIONS)
    def forecast_summary(request: ForecastRequest) -> dict:
        """Scores rétrospectifs CH/NE 2025 d’un modèle et horizon ; aucune promotion opérationnelle."""
        return call('forecast', request)

    @server.tool(annotations=ANNOTATIONS)
    def go_summary(request: GoRequest) -> dict:
        """Restituer un scénario GO fictif 2027, avec allocation trimestrielle sans report d’excédent."""
        return call('go', request)

    @server.resource('energy://catalog', mime_type='application/json')
    def catalog_resource() -> str:
        """Catalogue fermé et vérifié des sources locales."""
        return json.dumps(call('catalog'), ensure_ascii=False)

    @server.resource('energy://policy', mime_type='application/json')
    def policy_resource() -> str:
        """Périmètres, réserves et contrôle humain des actions sensibles."""
        return json.dumps(call('policy'), ensure_ascii=False)

    return server


if __name__ == '__main__':
    create_server().run(transport='stdio', show_banner=False, log_level='CRITICAL')
