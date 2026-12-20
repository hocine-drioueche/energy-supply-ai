"""Service déterministe commun ; preuves épinglées, filtres fermés, journal local."""
from dataclasses import asdict
from datetime import UTC, datetime
from decimal import Decimal
import json
import math
import os
from pathlib import Path
from threading import Lock
from uuid import uuid4

import pandas as pd
from pydantic import ValidationError

from scripts.dashboard.catalog import (DATASETS, ROOT, EvidenceError, Repository,
                                       contained_path, forecast_scores, numbers, position_totals, select)
from scripts.dashboard.export import export_csv, export_workbook
from scripts.interfaces.models import ForecastRequest, GoRequest, PositionRequest, Query, Selection

FILTERS = {
    'demand': (), 'quality': (), 'spot': (), 'gas': (), 'fx': (),
    'forecast': ('target', 'horizon', 'recipe', 'is_selected'),
    'forecast_metrics': ('target', 'horizon', 'recipe'),
    'positions': ('strategy',), 'budget': ('strategy', 'horizon_days'),
    'risk': ('strategy', 'horizon_days', 'level'), 'stress': ('strategy', 'horizon_days', 'stress'),
    'electric_tariffs': ('year', 'load_profile', 'tariff_mode'),
    'gas_tariffs': ('year', 'tier', 'bio10'),
    'feed_in': ('year', 'technology', 'capacity_kva', 'go_delivered', 'vat_registered'),
    'tariff_anomalies': (), 'production': ('year', 'technology'), 'mix': ('reporting_year', 'source_column'),
    'go': ('scenario',), 'go_quarters': ('scenario', 'quarter'), 'transition': ('scenario', 'category'),
}
DATES = {'demand': 'date', 'spot': 'period_start', 'gas': 'period_start', 'fx': 'period_start',
         'forecast': 'delivery_date', 'positions': 'date'}
POLICY = {
    'version': '1.0', 'language': 'fr', 'local_only': True, 'business_read_only': True,
    'modules': 8, 'requirements': 69,
    'limits': ['Données CH/NE publiques ; aucune consommation réelle de Viteos.',
               'Portefeuille et budgets 2025, factures et GO 2027 entièrement fictifs.',
               'Modèles rétrospectifs non promus, intervalles sous-couvrants.',
               'Production publiée non qualifiée comme réalisée ; 2026 partielle.',
               'Horizons de risque : premiers 1/31/365 jours de 2025, sans VaR roulante.',
               'Aucun prix réel de GO ni coût interne connu ; aucune conformité certifiée.',
               'Absences non imputées ; décimales sources conservées en texte.',
               'Résultats et exports locaux ; droits de redistribution à confirmer.'],
    'sensitive_actions': 'Aucune action métier sensible exposée ; validation humaine requise hors interface.',
}
MESSAGES = {
    'invalid_request': 'Requête invalide ou filtre non autorisé.',
    'evidence_unavailable': 'Preuves locales absentes, altérées ou non qualifiées pour ce calcul.',
    'export_too_large': 'Sélection trop volumineuse pour un export local ; réduire les filtres.',
    'empty_selection': 'Aucune ligne sélectionnée ; aucun export produit.',
    'internal_error': 'Service local indisponible.',
    'audit_unavailable': 'Journal local indisponible ; appel suspendu.',
    'local_access_only': 'Interface réservée à un client local sans origine distante.',
    'body_too_large': 'Corps de requête trop volumineux.',
    'route_unavailable': 'Route ou méthode non disponible.',
}


class ServiceError(ValueError):
    def __init__(self, code, request_id):
        self.code, self.request_id = code, request_id
        super().__init__(MESSAGES[code])

    def payload(self):
        return {'request_id': self.request_id, 'error': {'code': self.code, 'message': str(self)}}


class AuditLog:
    """Append-only pour l’application ; pas une preuve d’inviolabilité système."""
    def __init__(self, root=ROOT, relative='reports/phase09/traces/events.jsonl'):
        self.root, self.relative, self.lock = Path(root), relative, Lock()

    def append(self, event):
        raw = (json.dumps(event, ensure_ascii=False, sort_keys=True, allow_nan=False) + '\n').encode()
        with self.lock:
            path = contained_path(self.root, self.relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            descriptor = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            try:
                require(os.write(descriptor, raw) == len(raw))
            finally:
                os.close(descriptor)


def require(condition):
    if not condition:
        raise EvidenceError('Contrat de restitution non respecté.')


def json_number(value):
    return None if value is None or pd.isna(value) or not math.isfinite(float(value)) else float(value)


class EnergyService:
    filters = FILTERS
    dates = DATES
    datasets = DATASETS

    def __init__(self, repository=None, audit=None):
        self.repository = repository or Repository()
        self.audit = audit or AuditLog()

    def record(self, request_id, transport, operation, status, *, provenance=(), counts=None):
        # Aucune entrée brute, valeur de filtre, contenu de ligne, URL ou en-tête.
        safe_provenance = [{key: value for key, value in item.items() if key != 'filters'}
                           for item in provenance]
        event = dict(request_id=request_id, created_at=datetime.now(UTC).isoformat(),
                     transport=transport, operation=operation, status=status,
                     provenance=safe_provenance, counts=counts or {})
        try:
            self.audit.append(event)
        except (OSError, ValueError):
            raise ServiceError('audit_unavailable', request_id) from None

    def reject(self, code, transport, operation='rejected'):
        request_id = str(uuid4())
        self.record(request_id, transport, operation, code)
        return ServiceError(code, request_id)

    def selected(self, selection):
        frame, metadata = self.repository.evidence(selection.dataset)
        for column, value in selection.equals.items():
            if column not in self.filters[selection.dataset] or value not in set(frame[column]):
                raise ValueError('Filtre invalide')
        if (selection.start or selection.end) and selection.dataset not in self.dates:
            raise ValueError('Calendrier non autorisé')
        frame = select(frame, equals=selection.equals, date_column=self.dates.get(selection.dataset),
                       start=selection.start, end=selection.end)
        ranges = []
        for record in frame['__source_record']:
            if ranges and record == ranges[-1][1] + 1:
                ranges[-1][1] = int(record)
            else:
                ranges.append([int(record), int(record)])
        metadata = dict(metadata, filters=selection.model_dump(mode='json', exclude={'offset', 'limit'}),
                        source_record_column='__source_record', selected_records=len(frame),
                        source_record_ranges=ranges)
        return frame, metadata

    def catalog(self):
        datasets = []
        provenance = []
        for key, spec in self.datasets.items():
            frame, meta = self.repository.evidence(key)
            datasets.append(dict(key=key, **asdict(spec), rows=len(frame), columns=list(frame.columns),
                                 equality_filters=list(self.filters[key]), date_column=self.dates.get(key),
                                 table_sha256=meta['table_sha256'], manifest_sha256=meta['manifest_sha256']))
            provenance.append(meta)
        return {'datasets': datasets, 'max_page_size': 500, 'max_export_records': 10000,
                'policy': POLICY}, provenance

    def positions(self, request):
        data, meta = self.selected(Selection(dataset='positions', equals={'strategy': request.strategy},
                                             start=request.start, end=request.end))
        columns = ('demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh')
        numeric = numbers(data, *columns)
        missing = int(numeric[list(columns)].isna().any(axis=1).sum())
        totals = {key: None for key in (*columns, 'coverage_pct')}
        if len(data) and not missing:
            totals = {key: json_number(value) for key, value in position_totals(data).items()}
        return dict(strategy=request.strategy, records=len(data), missing_numeric_records=missing,
                    period={'start': None if data.empty else data.date.min(),
                            'end': None if data.empty else data.date.max()}, metrics=totals,
                    units={**{name: 'MWh' for name in columns}, 'coverage_pct': '%'},
                    convention='Position ouverte = demande − fixe ; courts et longs bruts séparés ; couverture non plafonnée.'), [meta]

    def forecasts(self, request):
        data, meta = self.selected(Selection(dataset='forecast',
            equals={'target': request.target, 'horizon': str(request.horizon), 'recipe': request.recipe},
            start=request.start, end=request.end))
        columns = ('actual_mwh', 'predicted_mwh', 'lower_90_mwh', 'upper_90_mwh')
        complete = numbers(data, *columns)[list(columns)].notna().all(axis=1)
        scored = data.loc[complete]
        scores = forecast_scores(scored)
        return dict(target=request.target, horizon=request.horizon, recipe=request.recipe,
                    records=len(data), scored_records=len(scored), missing_numeric_records=int((~complete).sum()),
                    metrics={key: int(value) if key == 'samples' else json_number(value) for key, value in scores.items()},
                    units={'mae_mwh': 'MWh', 'rmse_mwh': 'MWh', 'bias_mwh': 'MWh', 'wape_pct': '%',
                           'empirical_coverage': 'ratio', 'mean_width_mwh': 'MWh',
                           'mean_interval_score_mwh': 'MWh', 'samples': 'count'},
                    nominal_interval_coverage=.9, model_status='not_promoted'), [meta]

    def go(self, request):
        annual, meta = self.selected(Selection(dataset='go', equals={'scenario': request.scenario}))
        quarters, quarterly_meta = self.selected(Selection(dataset='go_quarters', equals={'scenario': request.scenario}))
        require(len(annual) == 1 and len(quarters) == 4)
        for column in ('demand_mwh', 'allocated_mwh', 'deficit_mwh', 'surplus_mwh'):
            require(Decimal(annual.iloc[0][column]) == sum(map(Decimal, quarters[column])))
        return dict(scenario=request.scenario, annual=annual.to_dict('records'), quarters=quarters.to_dict('records'),
                    convention='Affectation trimestrielle fictive ; aucun excédent reporté entre trimestres.'), [meta, quarterly_meta]

    def invoke(self, operation, request=None, *, transport='internal'):
        request_id = str(uuid4())
        try:
            if operation == 'health':
                result, provenance = {'status': 'ok', 'data_checks': 'performed_on_each_data_call'}, []
            elif operation == 'catalog':
                result, provenance = self.catalog()
            elif operation == 'policy':
                result, provenance = POLICY.copy(), []
            elif operation == 'query':
                query = Query.model_validate(request)
                frame, meta = self.selected(query)
                page = frame.iloc[query.offset:query.offset + query.limit]
                next_offset = query.offset + len(page)
                result = dict(rows=page.to_dict('records'), total_records=len(frame), offset=query.offset,
                              limit=query.limit, next_offset=next_offset if next_offset < len(frame) else None)
                provenance = [meta]
            elif operation == 'positions':
                result, provenance = self.positions(PositionRequest.model_validate(request))
            elif operation == 'forecast':
                result, provenance = self.forecasts(ForecastRequest.model_validate(request))
            elif operation == 'go':
                result, provenance = self.go(GoRequest.model_validate(request))
            else:
                raise ValueError('Opération invalide')
        except EvidenceError:
            self.record(request_id, transport, operation, 'evidence_unavailable')
            raise ServiceError('evidence_unavailable', request_id) from None
        except (ValidationError, ValueError, TypeError, KeyError):
            self.record(request_id, transport, operation, 'invalid_request')
            raise ServiceError('invalid_request', request_id) from None
        except Exception:
            self.record(request_id, transport, operation, 'internal_error')
            raise ServiceError('internal_error', request_id) from None
        self.record(request_id, transport, operation, 'ok', provenance=provenance,
                    counts={key: result[key] for key in ('total_records', 'records', 'scored_records') if key in result})
        return dict(request_id=request_id, operation=operation, result=result, provenance=provenance)

    def export(self, request, format):
        request_id = str(uuid4())
        try:
            selection = Selection.model_validate(request)
            if format not in ('csv', 'xlsx'):
                raise ValueError('Format invalide')
            frame, meta = self.selected(selection)
            if frame.empty:
                self.record(request_id, 'http', 'export', 'empty_selection')
                raise ServiceError('empty_selection', request_id)
            if len(frame) > 10000:
                self.record(request_id, 'http', 'export', 'export_too_large')
                raise ServiceError('export_too_large', request_id)
            content = (export_csv if format == 'csv' else export_workbook)(frame, meta, meta['filters'])
        except EvidenceError:
            self.record(request_id, 'http', 'export', 'evidence_unavailable')
            raise ServiceError('evidence_unavailable', request_id) from None
        except (ValidationError, ValueError, TypeError, KeyError) as exc:
            if isinstance(exc, ServiceError):
                raise
            self.record(request_id, 'http', 'export', 'invalid_request')
            raise ServiceError('invalid_request', request_id) from None
        self.record(request_id, 'http', 'export', 'ok', provenance=[meta], counts={'exported_records': len(frame)})
        return content, meta, request_id
