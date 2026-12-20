"""Marchés actualisés, routage borné et fraîcheur commune aux deux applications."""
import hashlib
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import pytest

from scripts.copilot.planning import local_plan, tool_request
from scripts.dashboard.catalog import select
from scripts.dashboard.current import DashboardRepository
from scripts.dashboard.freshness import describe
from scripts.ingestion.capture_market import decode
from scripts.interfaces.current import CurrentEnergyService
from scripts.interfaces.service import AuditLog, ServiceError


def receipt(raw):
    return dict(sha256=hashlib.sha256(raw).hexdigest(), retrieved_at='2026-12-20T12:00:00+00:00', url='https://example.test/public')


def test_spot_keeps_signed_values_and_missing_values():
    raw = b'Datum,Baseload_EUR_MWh\n2017-01-01,-5\n2017-01-02,\n'
    frame = decode('spot', raw, receipt(raw))
    assert frame.value.iloc[0] == -5
    assert pd.isna(frame.value.iloc[1])
    assert set(frame.unit) == {'EUR/MWh'}
    assert set(frame.data_type) == {'day_ahead_price'}
    with pytest.raises(ValueError):
        decode('spot', raw+b'2017-01-04,8\n', receipt(raw+b'2017-01-04,8\n'))
    with pytest.raises(ValueError):
        decode('spot', raw.replace(b'-5', b'-9'), receipt(raw))


def test_storage_is_eu_aggregate_without_summing_member_states():
    raw = ('Datum,Speicherregion,Speicherstand_TWh,Lagerkapazitaet_prozent\n' +
           ''.join(f'2011-01-01,{region},1.0,25.0\n' for region in ('Austria','EU','France','Germany','Italy'))).encode()
    frame = decode('gas', raw, receipt(raw))
    assert len(frame) == 1 and frame.geography.iloc[0] == 'EU' and frame.value.iloc[0] == 25


def test_rebuild_timestamp_is_not_a_data_or_capture_timestamp():
    frame = pd.DataFrame({'period_start': ['2026-10-31'], 'value': [1]})
    info = describe(frame, 'market_spot', built_at='2026-12-20T12:00:00+00:00', now=pd.Timestamp('2026-12-20', tz='UTC'))
    assert info['data_last'].startswith('2026-10-31')
    assert info['retrieved_at'] == '' and info['publication_at'] == ''
    assert info['age_days'] == '50'


def test_forecast_validity_is_not_observation_freshness():
    frame = pd.DataFrame({'valid_at': ['2026-12-20T12:00:00Z'], 'available_at': ['2026-12-19T10:00:00Z']})
    info = describe(frame, 'weather_latest', now=pd.Timestamp('2026-12-20T12:30:00Z'))
    assert info['status'] == 'Prévision valide' and info['age_days'] == ''
    assert info['retrieved_at'].startswith('2026-12-19')
    assert describe(frame, 'weather_latest', now=pd.Timestamp('2026-12-20T13:00:00Z'))['status'] == 'Prévision périmée'


def test_hourly_date_selection_includes_whole_last_utc_day():
    frame = pd.DataFrame({'timestamp': ['2026-12-01T00:00:00Z','2026-12-01T23:00:00Z','2026-12-02T00:00:00Z']})
    assert len(select(frame, date_column='timestamp', start=date(2026,12,1), end=date(2026,12,1))) == 2


@pytest.mark.parametrize('question,dataset', [
    ('Prévisions météo NEU', 'weather_latest'),
    ('Observations météo NEU en 2026', 'weather_observations'),
    ('Évaluation météo CDF horizon 2', 'weather_evaluation'),
    ('Monitoring Neuchâtel horizon 1 en 2026', 'monitor_metrics'),
    ('Dérive Suisse horizon 7 en 2026', 'monitor_drift'),
    ('Surveillance glissante Suisse horizon 2 en 2026', 'monitor_watch'),
    ('Fraîcheur des données', 'freshness'),
    ('Prix spot en 2026', 'market_spot'),
    ('Stockage gaz récent', 'market_gas'),
    ('Change EUR/CHF récent', 'market_fx'),
    ('Prix spot en 2024', 'spot'),
])
def test_explicit_intents_route_to_closed_datasets(question, dataset):
    name, request = tool_request(local_plan(question))
    assert name == 'query_data' and request['dataset'] == dataset


@pytest.mark.parametrize('question', ['Prévisions météo', 'Monitoring en 2026',
    'Prévisions météo NEU CDF', 'Monitoring Suisse horizon 1 en 2025',
    'Monitoring Suisse horizon 1 du 2026-01-01 au 2026-01-02'])
def test_missing_or_ambiguous_parameters_do_not_invent_a_selection(question):
    plan = local_plan(question)
    if plan.intent != 'clarify':
        with pytest.raises(ValueError):
            tool_request(plan)


@pytest.mark.local_data
def test_service_exposes_current_data_and_precise_provenance():
    with TemporaryDirectory() as temporary:
        service = CurrentEnergyService(audit=AuditLog(Path(temporary)))
        for dataset, equals in [('weather_latest', {'station':'NEU'}), ('monitor_metrics', {'target':'ne','horizon':'1'}), ('freshness', {})]:
            response = service.invoke('query', {'dataset': dataset, 'equals': equals, 'limit':30})
            assert response['result']['total_records'] > 0
            assert response['provenance'][0]['table_sha256']
            assert 'freshness' in response['provenance'][0]
        market = service.invoke('query', {'dataset': 'market_spot', 'limit':30})
        assert market['result']['total_records'] == 30
        assert market['result']['rows'][-1]['period_start'] >= '2026-12-19'
        assert market['provenance'][0]['freshness']['retrieved_at']
        with pytest.raises(ServiceError):
            service.invoke('query', {'dataset':'weather_latest','equals':{'station':'unknown'}})


@pytest.mark.local_data
def test_applications_show_same_freshness_table():
    from streamlit.testing.v1 import AppTest
    from scripts.dashboard.catalog import ROOT
    frames=[]
    for path in ('app/dashboard.py', 'app/copilot.py'):
        app=AppTest.from_file(ROOT/path, default_timeout=30).run()
        assert not app.exception and not app.error
        assert any(item.label == 'Fraîcheur des données · dates et périmètres' for item in app.expander)
        frames.append(app.dataframe[0].value)
    pd.testing.assert_frame_equal(frames[0], frames[1])
    assert len(DashboardRepository().table('freshness')) == 7


@pytest.mark.local_data
def test_copilot_current_questions_use_mcp_and_cite_current_sources():
    import asyncio
    from scripts.copilot.engine import Copilot
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        engine = Copilot(service=CurrentEnergyService(audit=AuditLog(root, 'tools.jsonl')),
                         audit=AuditLog(root, 'copilot.jsonl'))
        async def run():
            for question, dataset in [('Prévisions météo NEU', 'weather_latest'),
                ('Monitoring Neuchâtel horizon 1 en 2026', 'monitor_metrics'),
                ('Prix spot récent', 'market_spot'), ('Fraîcheur des données', 'freshness')]:
                result = await engine.ask({'question':question, 'mode':'local'})
                assert result['status'] == 'answered'
                assert result['tool']['provenance'][0]['dataset'] == dataset
                assert any(c['reference'] == 'D1' for c in result['citations'])
                assert 'Fraîcheur :' in result['markdown']
                assert result['tool']['result']['total_records'] > 0
        asyncio.run(run())
