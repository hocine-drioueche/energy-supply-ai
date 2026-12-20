"""Construit un complément immuable, puis active son pointeur après contrôle."""
import argparse
from datetime import UTC, datetime
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd
import pyarrow.parquet as pq

from scripts.dashboard.catalog import ROOT, EvidenceError, Repository, digest_bytes
from scripts.dashboard.current import CURRENT_DATASETS, DashboardRepository
from scripts.dashboard.freshness import describe
from scripts.ingestion.capture_market import latest as latest_market
from scripts.forecasting.features import feature_frame
from scripts.forecasting.weather_validation import (decision_features, evaluate_model_contribution,
                                                    evaluate_weather)
from scripts.ingestion.open_meteo import build_archives
from scripts.ingestion.weather_storage import digest


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def build(*, activate=False, now=None):
    now = pd.Timestamp(now or datetime.now(UTC))
    if now.tzinfo is None:
        raise ValueError('Instant UTC requis')
    now = now.tz_convert('UTC')
    repo = Repository()
    source, source_manifest = repo.manifest('04')
    inputs = {}

    def verified_bytes(path, expected=None):
        raw = path.read_bytes()
        checksum = digest_bytes(raw)
        if expected is not None and checksum != expected:
            raise EvidenceError('Dépendance du complément altérée.')
        inputs[str(path.relative_to(ROOT))] = checksum
        return raw

    daily = pd.read_parquet(BytesIO(verified_bytes(source / 'daily_data.parquet', source_manifest['artifacts']['daily_data.parquet'])))
    inputs[str((source / 'manifest.json').relative_to(ROOT))] = repo.sources['04']['manifest_sha256']
    demand = daily[['hours', 'ch_mwh', 'ne_mwh']].rename(columns={'ch_mwh': 'ch_final_mwh', 'ne_mwh': 'ne_consumption_mwh'})
    demand = demand.rename_axis('date').reset_index()
    demand['date'] = demand.date.dt.strftime('%Y-%m-%d')
    # Les observations auditées sont épinglées au fichier référencé par le catalogue de phase 04.
    weather_paths = [ROOT / path for path in source_manifest['inputs']['files']
                     if '/meteosuisse_hourly/' in path and path.endswith('.parquet')]
    if len(weather_paths) != 1:
        raise EvidenceError('Observation horaire épinglée absente ou ambiguë.')
    weather_path = weather_paths[0]
    observation_table = pq.read_table(BytesIO(verified_bytes(weather_path, source_manifest['inputs']['files'][str(weather_path.relative_to(ROOT))])))
    observations = observation_table.to_pandas()
    observations = observations.loc[observations.timestamp.ge(pd.Timestamp('2026-01-01', tz='UTC'))].copy()
    for path in sorted((ROOT / 'data/raw/open_meteo/forecasts').glob('*/receipt.json')):
        verified_bytes(path)
        for station in json.loads(path.read_bytes()):
            verified_bytes(path.parent / f'{station}.json')
    paths = build_archives()
    if not paths:
        raise EvidenceError('Aucune capture Open-Meteo locale.')
    forecasts = pd.concat([pd.read_parquet(BytesIO(verified_bytes(path, path.stem))) for path in paths], ignore_index=True)
    if forecasts.duplicated(['station', 'model_name', 'capture_id', 'valid_at']).any():
        raise EvidenceError('Capture météo dupliquée.')
    if pd.to_datetime(forecasts.available_at, utc=True).gt(now).any():
        raise EvidenceError('Capture postérieure à la date de construction.')
    features = decision_features(forecasts)
    weather_evaluation = evaluate_weather(forecasts, observations, features)
    contribution = evaluate_model_contribution(daily, features)
    # Décision suivante : minuit civil, sans déduire une disponibilité passée des observations.
    decision_day = now.tz_convert('Europe/Zurich').date() + pd.Timedelta(days=1)
    issue = pd.Timestamp(decision_day).tz_localize('Europe/Zurich').tz_convert('UTC')
    qualification = []
    for target in ('ch', 'ne'):
        for horizon in (1, 2, 7):
            delivery = pd.Timestamp(decision_day) + pd.Timedelta(days=horizon)
            frame = feature_frame(daily, target, horizon, through=delivery)
            forecast_ready = features.loc[features.station.eq('NEU') & features.horizon.eq(horizon)
                                          & features.delivery_date.eq(delivery.strftime('%Y-%m-%d'))]
            ready = bool(frame.loc[delivery, 'history_ready'])
            qualification.append(dict(target=target, horizon=horizon, evaluated_at=now.isoformat(),
                                      issue_at=issue.isoformat(), delivery_date=delivery.strftime('%Y-%m-%d'),
                                      latest_load_date=str(daily[target + '_mwh'].dropna().index.max().date()),
                                      recent_load_ready=ready, weather_forecast_ready=not forecast_ready.empty,
                                      historical_load_availability_proven=False, promoted=False,
                                      status='blocked_insufficient_recent_history' if not ready else 'blocked_unproven_availability_or_unpromoted_model',
                                      operationally_qualified=False))
    markets = {}
    for market in ('spot', 'gas', 'fx'):
        market_frame, receipt_path = latest_market(market)
        verified_bytes(receipt_path)
        verified_bytes(receipt_path.parent / 'data.csv')
        if pd.to_datetime(market_frame.available_at, utc=True).gt(now).any():
            raise EvidenceError('Capture marché postérieure à la construction.')
        markets['market_' + market] = market_frame
    last_capture = forecasts.groupby('capture_id').available_at.max().idxmax()
    latest_weather = forecasts.loc[forecasts.capture_id.eq(last_capture)].copy()
    tables = dict(demand_recent=demand, weather_observations=observations, weather_forecasts=forecasts,
                  weather_features=features, weather_evaluation=weather_evaluation,
                  model_weather_evaluation=contribution, qualification=pd.DataFrame(qualification),
                  weather_latest=latest_weather, **markets)
    freshness = []
    for key in ('demand_recent', 'weather_observations', 'weather_latest', 'monitor', 'market_spot', 'market_gas', 'market_fx'):
        frame = tables[key] if key in tables else pd.read_csv(BytesIO(verified_bytes(
            source / 'tables/monitor_predictions.csv', source_manifest['artifacts']['tables/monitor_predictions.csv'])))
        spec = DashboardRepository.datasets[key]
        freshness.append(dict(dataset=key, source=spec.label, **describe(frame, key, built_at=now.isoformat(), now=now)))
    tables['freshness'] = pd.DataFrame(freshness)
    run = ROOT / 'reports/maintenance' / datetime.now(UTC).strftime('%Y%m%dT%H%M%S%fZ')
    (run / 'tables').mkdir(parents=True, exist_ok=False)
    for name, frame in tables.items():
        frame.to_csv(run / 'tables' / f'{name}.csv', index=False, lineterminator='\n')
    artifacts = {str(path.relative_to(run)): digest(path) for path in sorted((run / 'tables').glob('*.csv'))}
    code = {str(path.relative_to(ROOT)): digest(path) for folder in ('scripts/dashboard', 'scripts/forecasting', 'scripts/ingestion')
            for path in sorted((ROOT / folder).glob('*.py'))}
    manifest = dict(schema_version=1, built_at=now.isoformat(), inputs=inputs, code=code,
                    source_config_sha256=repo.config_sha256, artifacts=artifacts,
                    tables={name: dict(rows=len(frame), columns=list(frame.columns)) for name, frame in tables.items()})
    for path, checksum in inputs.items():
        if digest(ROOT / path) != checksum:
            raise EvidenceError('Dépendance modifiée pendant la construction.')
    write_json(run / 'manifest.json', manifest)
    pointer = dict(schema_version=1, run=str(run.relative_to(ROOT)), manifest_sha256=digest(run / 'manifest.json'))
    if activate:
        # Relecture de chaque CSV avant remplacement atomique du seul pointeur mutable.
        for key in CURRENT_DATASETS:
            frame = pd.read_csv(run / 'tables' / f'{key}.csv', dtype=str, keep_default_na=False)
            if list(frame.columns) != manifest['tables'][key]['columns'] or len(frame) != manifest['tables'][key]['rows']:
                raise EvidenceError('Échec de relecture du complément.')
        with NamedTemporaryFile(mode='w', dir=ROOT / 'config', prefix='.dashboard-current-', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(pointer, stream, indent=2)
            stream.write('\n')
        temporary.replace(ROOT / 'config/dashboard_current.json')
        active = DashboardRepository()
        for key in CURRENT_DATASETS:
            active.evidence(key)
    return pointer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--activate', action='store_true', help='Activer après validation des fichiers, sans promouvoir de modèle')
    args = parser.parse_args()
    print(json.dumps(build(activate=args.activate), ensure_ascii=False))


if __name__ == '__main__':
    main()
