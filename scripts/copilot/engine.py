"""Graphe LangGraph borné : garde, plan, spécialiste, MCP, citations et rapport."""
from datetime import UTC, datetime
import json
import os
from typing import TypedDict
from uuid import uuid4

os.environ['LANGCHAIN_TRACING_V2'] = 'false'
os.environ['LANGSMITH_TRACING'] = 'false'

from langgraph.graph import END, START, StateGraph
from pydantic import ValidationError

from app.mcp_server import create_server
from fastmcp import Client
from scripts.dashboard.catalog import EvidenceError
from scripts.interfaces.service import AuditLog, ServiceError
from scripts.interfaces.current import CurrentEnergyService
from scripts.dashboard.freshness import caption as freshness_caption
from scripts.copilot.corpus import Corpus
from scripts.copilot.planning import OpenAIPlanner, Plan, Question, blocked, local_plan, tool_request

AGENTS = {'edm': 'Spécialiste données et qualité', 'forecast': 'Spécialiste prévisions',
          'markets': 'Spécialiste marchés', 'operations': 'Spécialiste court terme simulé',
          'risk': 'Spécialiste portefeuille et risques', 'tariffs': 'Spécialiste tarifs',
          'green': 'Spécialiste énergie verte et certificats'}
STATUS_TEXT = {
    'human_validation_required': 'Cette action exige une décision humaine hors interface. Aucun outil d’exécution n’est disponible.',
    'sensitive_input_refused': 'La demande semble contenir une information sensible ; elle n’est ni transmise ni conservée.',
    'out_of_scope': 'Cette demande sort du périmètre documentaire et des outils autorisés.',
    'needs_clarification': 'Précisez le périmètre et les paramètres. Positions : stratégie. Prévisions : cible ch/ne, horizon 1/2/7 et modèle. Suivi 2026 : cible et horizon. Météo : station NEU/CDF/BRL. GO : scénario. Les scores canoniques portent sur toute la période disponible ; une sous-période exige un outil adapté. Aucune hypothèse implicite ajoutée.',
    'no_evidence': 'Aucune preuve pertinente trouvée dans le corpus autorisé. Aucun chiffre ou conclusion n’est inféré.',
    'no_data': 'Aucun enregistrement ne correspond à la sélection. Aucun zéro ni chiffre de substitution n’est produit.',
    'evidence_unavailable': 'Une preuve locale est absente, altérée ou indisponible ; la réponse est suspendue.',
    'provider_unavailable': 'La planification OpenAI est indisponible ou sa sortie non étayée. Aucun résultat LLM n’est utilisé.',
}


class State(TypedDict, total=False):
    question: Question
    request_id: str
    status: str
    plan: Plan
    planner: object
    documents: list
    quotes: list
    tool: dict
    report: dict


class Copilot:
    def __init__(self, corpus=None, service=None, audit=None, planner_factory=OpenAIPlanner, transport=None):
        self.corpus = corpus or Corpus()
        self.audit = audit or AuditLog(relative='reports/phase10/traces/events.jsonl')
        self.service = service or CurrentEnergyService()
        self.planner_factory, self.transport = planner_factory, transport
        graph = StateGraph(State)
        graph.add_node('guard', self.guard)
        graph.add_node('plan', self.plan)
        graph.add_node('retrieve', self.retrieve)
        for domain in AGENTS:
            graph.add_node(domain, self.specialist(domain))
        graph.add_node('compose', self.compose)
        graph.add_edge(START, 'guard')
        graph.add_conditional_edges('guard', lambda state: 'compose' if state.get('status') else 'plan')
        graph.add_conditional_edges('plan', lambda state: 'compose' if state.get('status') else 'retrieve')
        graph.add_conditional_edges('retrieve', lambda state: 'compose' if state.get('status') else state['plan'].domain)
        for domain in AGENTS:
            graph.add_edge(domain, 'compose')
        graph.add_edge('compose', END)
        self.graph = graph.compile()

    def trace(self, state, stage, status='ok', **fields):
        self.audit.append(dict(request_id=state['request_id'], created_at=datetime.now(UTC).isoformat(),
            stage=stage, status=status, mode=state['question'].mode,
            corpus_config_sha256=self.corpus.config_sha256, **fields))

    def guard(self, state):
        status = blocked(state['question'].question)
        self.trace(state, 'guard', status or 'ok')
        return {'status': status} if status else {}

    def plan(self, state):
        try:
            planner = self.planner_factory() if state['question'].mode == 'openai' else None
            plan = planner.plan(state['question'].question) if planner else local_plan(state['question'].question)
            plan = Plan.model_validate(plan)
            if planner:
                explicit = local_plan(state['question'].question)
                if explicit.intent in ('monitor', 'monitor_drift', 'monitor_watch', 'weather_observations',
                                       'weather_forecast', 'weather_evaluation', 'freshness',
                                       'spot_recent', 'gas_recent', 'fx_recent') and plan.intent != explicit.intent:
                    raise ValueError('Intention explicite du complément modifiée.')
                if explicit.intent == 'document' and plan.intent != 'document':
                    raise ValueError('Demande documentaire transformée en calcul.')
                if explicit.intent == plan.intent and plan.intent != 'document':
                    proposed = {item.name: item.value for item in plan.parameters}
                    if any(proposed.get(item.name) != item.value for item in explicit.parameters):
                        raise ValueError('Paramètre explicite omis ou modifié par le modèle.')
            if plan.intent == 'clarify':
                self.trace(state, 'plan', 'needs_clarification', domain=plan.domain)
                return {'status': 'needs_clarification', 'plan': plan}
            tool_request(plan)  # Contrat métier validé avant toute recherche ou outil.
            self.trace(state, 'plan', domain=plan.domain, intent=plan.intent,
                       provider_usage=planner.last_usage if planner else {})
            return {'plan': plan, 'planner': planner}
        except (ValueError, ValidationError):
            self.trace(state, 'plan', 'needs_clarification')
            return {'status': 'needs_clarification'}
        except Exception as error:
            self.trace(state, 'plan', 'provider_unavailable', error_type=type(error).__name__)
            return {'status': 'provider_unavailable'}

    def retrieve(self, state):
        try:
            documents = self.corpus.search(state['question'].question, state['plan'].domain)
            quotes = []
            if state.get('planner'):
                remote = self.corpus.search(state['question'].question, state['plan'].domain, limit=2, remote_only=True)
                if remote:
                    quotes = state['planner'].ground(state['question'].question, remote)
                    if len(quotes) > 2:
                        raise ValueError('Trop de citations.')
                    known = {item['chunk_id']: item for item in remote}
                    for quote in quotes:
                        if (quote['chunk_id'] not in known or not 20 <= len(quote['text']) <= 1200
                                or quote['text'] not in known[quote['chunk_id']]['text']):
                            raise ValueError('Citation non étayée.')
                        if not any(item['chunk_id'] == quote['chunk_id'] for item in documents):
                            documents.append(known[quote['chunk_id']])
            if not documents and state['plan'].intent == 'document':
                return {'status': 'no_evidence', 'documents': []}
            self.trace(state, 'retrieve', chunks=[{key: item[key] for key in ('chunk_id', 'source_sha256', 'line_start', 'line_end')}
                                                 for item in documents], provider_usage=state['planner'].last_usage if state.get('planner') else {})
            return {'documents': documents, 'quotes': quotes}
        except (EvidenceError, OSError):
            self.trace(state, 'retrieve', 'evidence_unavailable')
            return {'status': 'evidence_unavailable'}
        except Exception as error:
            self.trace(state, 'retrieve', 'provider_unavailable', error_type=type(error).__name__)
            return {'status': 'provider_unavailable'}

    def specialist(self, domain):
        async def run(state):
            request = tool_request(state['plan'])
            if not request:
                self.trace(state, domain, 'document_only')
                return {}
            try:
                name, arguments = request
                endpoint = self.transport or create_server(self.service)
                async with Client(endpoint) as client:
                    response = (await client.call_tool(name, {'request': arguments})).data
                self.trace(state, domain, tool=name, tool_request_id=response['request_id'],
                           source_sha256=[item['table_sha256'] for item in response['provenance']])
                if response['result'].get('total_records') == 0 or response['result'].get('records') == 0:
                    return {'tool': response, 'status': 'no_data'}
                return {'tool': response}
            except Exception:
                self.trace(state, domain, 'evidence_unavailable')
                return {'status': 'evidence_unavailable'}
        return run

    def compose(self, state):
        status = state.get('status') or 'answered'
        documents, tool = state.get('documents', []), state.get('tool')
        try:
            valid = status != 'answered' or all(self.corpus.citation_valid(item) for item in documents)
        except (EvidenceError, OSError):
            valid = False
        if not valid:
            status, documents, tool = 'evidence_unavailable', [], None
        if status != 'answered':
            documents = []
            if status != 'no_data':
                tool = None
        citations = [dict(reference=f'S{index}', **{key: item[key] for key in
            ('chunk_id', 'path', 'line_start', 'line_end', 'source_sha256', 'scope')}) for index, item in enumerate(documents, 1)]
        if tool:
            citations.extend(dict(reference=f'D{index}', **meta) for index, meta in enumerate(tool['provenance'], 1))
        plan = state.get('plan')
        agent = AGENTS[plan.domain] if plan else 'Contrôle des demandes'
        parts = ['# Rapport EnergySupply AI', '', f'{agent} · mode {state["question"].mode}', '']
        if status != 'answered':
            parts.append(STATUS_TEXT[status])
        else:
            if tool:
                result = tool['result']
                parts.extend(['## Résultat calculé ou extrait', '',
                              'Les chiffres suivants proviennent exclusivement des outils déterministes. [D1]', '',
                              '```json', json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), '```', ''])
                for index, meta in enumerate(tool['provenance'], 1):
                    parts.append(f'[{"D" + str(index)}] {meta["scope"]} · {meta["unit"]}. {meta["limitation"]}')
                    if 'freshness' in meta:
                        parts.append('Fraîcheur : ' + freshness_caption(meta['freshness']))
            parts.extend(['', '## Éléments documentaires', ''])
            selected = {quote['chunk_id']: quote['text'] for quote in state.get('quotes', [])}
            for index, item in enumerate(documents, 1):
                quote = selected.get(item['chunk_id'], item['text'])
                parts.extend([f'[S{index}] Extrait :', '', *('> ' + line for line in quote.splitlines()), ''])
            if not documents:
                parts.append('Aucun passage documentaire pertinent récupéré ; seules les preuves des données sont citées.')
        if citations:
            parts.extend(['', '## Références', ''])
            for item in citations:
                if item['reference'].startswith('S'):
                    parts.append(f'- [{item["reference"]}] {item["path"]}, lignes {item["line_start"]}–{item["line_end"]}, SHA-256 {item["source_sha256"]}.')
                else:
                    parts.append(f'- [{item["reference"]}] {item["run"]}/{item["artifact"]}, enregistrements {item["source_record_ranges"]}, SHA-256 {item["table_sha256"]}.')
        parts.extend(['', 'Prototype indépendant. Simulations et séries publiques dans leur périmètre ; modèles non promus. '
                      'Aucune transaction, notification ou certification. Conserver ce rapport localement.'])
        self.trace(state, 'compose', status, citation_count=len(citations))
        public_plan = plan.model_dump() if plan else None
        if public_plan and (status != 'answered' or plan.intent == 'document'):
            public_plan['parameters'] = []
        return {'report': dict(request_id=state['request_id'], status=status, mode=state['question'].mode,
            agent=agent, plan=public_plan, citations=citations,
            tool=tool, documents=documents, grounded_quotes=state.get('quotes', []) if status == 'answered' else [],
            grounding_mode='llm_verified_extracts' if state.get('quotes') and status == 'answered' else 'local_extractive',
            provider_usage=state['planner'].last_usage if state.get('planner') else {},
            markdown='\n'.join(parts) + '\n')}

    async def ask(self, question):
        request = Question.model_validate(question)
        # Pas de checkpointer, callbacks distants ou mémoire persistante des questions.
        result = await self.graph.ainvoke({'question': request, 'request_id': str(uuid4())},
                                          config={'recursion_limit': 10, 'callbacks': []})
        return result['report']

    def corpus_catalog(self, transport):
        request_id = str(uuid4())
        try:
            self.corpus.verify()
        except (EvidenceError, OSError):
            self.service.record(request_id, transport, 'copilot_corpus', 'evidence_unavailable')
            raise ServiceError('evidence_unavailable', request_id) from None
        self.service.record(request_id, transport, 'copilot_corpus', 'ok', counts={'documents': len(self.corpus.hashes)})
        return {'request_id': request_id, 'documents': self.corpus.hashes,
                'config_sha256': self.corpus.config_sha256, 'distribution': 'local_only',
                'index': 'local_tfidf', 'evaluation_questions_indexed': False}
