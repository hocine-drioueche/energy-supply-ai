"""Contrôles des corrections 2026 et de l'absence de fuite météo."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
import pytest

from scripts.analysis.core import civil_bounds
from scripts.dashboard.catalog import EvidenceError
from scripts.dashboard.current import DashboardRepository
from scripts.forecasting.weather_validation import decision_features
from scripts.ingestion.refresh_sources import refresh


def weather_fixture(day='2026-03-29'):
    start, end = civil_bounds(pd.Timestamp(day).date())
    times = pd.date_range(start, end, freq='h', inclusive='left')
    return pd.DataFrame(dict(valid_at=times, available_at=pd.Timestamp('2026-03-20', tz='UTC'),
                             station='NEU', model_name='test', capture_id='first', temperature_2m=5.))


def test_decision_selection_respects_dst_and_excludes_late_revision():
    first = weather_fixture()
    late = first.assign(capture_id='late', available_at=pd.Timestamp('2026-03-29', tz='UTC'), temperature_2m=99.)
    result = decision_features(pd.concat([first, late]))
    assert set(result.horizon) == {1, 2, 7}
    assert set(result.expected_hours) == {23}
    assert set(result.capture_id) == {'first'}
    assert set(result.temperature_forecast_c) == {5.}


def test_missing_hour_or_temperature_never_produces_daily_feature():
    frame = weather_fixture()
    assert decision_features(frame.iloc[:-1]).empty
    frame.loc[0, 'temperature_2m'] = float('nan')
    assert decision_features(frame).empty


def test_latest_complete_revision_is_selected_and_duplicates_refused():
    first = weather_fixture()
    later = first.assign(capture_id='second', available_at=pd.Timestamp('2026-03-21', tz='UTC'), temperature_2m=6.)
    result = decision_features(pd.concat([first, later]))
    assert set(result.capture_id) == {'second'}
    with pytest.raises(ValueError):
        decision_features(pd.concat([first, first.iloc[[0]]]))


def test_failed_capture_preserves_active_dashboard_and_hides_exception():
    with TemporaryDirectory() as temporary, patch('scripts.ingestion.refresh_sources.ROOT', Path(temporary)), patch(
        'scripts.ingestion.refresh_sources.open_meteo.capture', side_effect=RuntimeError('sensitive-query')), patch(
        'scripts.ingestion.refresh_sources.build') as builder:
        report, path = refresh(['open_meteo'])
        assert report['status'] == 'failed'
        assert not report['dashboard_activated']
        builder.assert_not_called()
        assert 'sensitive-query' not in path.read_text()


@pytest.mark.local_data
def test_current_data_monitoring_and_refusal_without_paired_history():
    repo = DashboardRepository()
    demand = repo.table('demand_recent')
    assert len(demand.loc[demand.date.str.startswith('2026')]) == 304
    monitor = repo.table('monitor')
    assert monitor.delivery_date.min().startswith('2026')
    assert len(monitor) == 5472
    qualification = repo.table('qualification')
    assert len(qualification) == 6
    assert set(qualification.operationally_qualified) == {'False'}
    assert set(qualification.recent_load_ready) == {'False'}
    assert set(repo.table('model_weather_evaluation').status) == {'blocked_insufficient_paired_history'}
    # Une table inconnue reste inaccessible même dans le complément.
    with pytest.raises(EvidenceError):
        repo.table('investing')


@pytest.mark.local_data
def test_weather_page_and_default_monitoring_have_exports():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app/dashboard.py', default_timeout=30).run()
    assert not app.exception and not app.error
    assert app.selectbox(key='overview_year').value == 2026
    for page in ('Prévisions', 'Météo'):
        app.radio(key='page').set_value(page).run()
        assert not app.exception and not app.error
    assert app.selectbox(key='weather_station').value == 'NEU'
    assert any(item.key == 'csv_weather_forecasts' for item in app.get('download_button'))
