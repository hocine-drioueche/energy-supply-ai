"""Capture immuable des éditions publiques de marché, sans accès Investing."""
import argparse
from datetime import UTC, date, datetime, timedelta
import hashlib
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import numpy as np
import requests

from scripts.ingestion.build_ofen_baseload import read_prices
from scripts.ingestion.build_ofen_gas_storage import read_storage
from scripts.ingestion.build_fx import ecb_rows, positive_rate
from scripts.ingestion.capture_fx import URLS as FX_URLS
from scripts.ingestion.weather_storage import ROOT

URLS = {
    'spot': 'https://www.bfe-ogd.ch/ogd106_preise_strom_boerse.csv',
    'gas': 'https://www.bfe-ogd.ch/ogd102_fuellstand_gasspeicher.csv',
    'fx': FX_URLS['ecb'],
}
STORE = ROOT / 'data/raw/market_versions'


def decode(source, raw, receipt):
    if hashlib.sha256(raw).hexdigest() != receipt['sha256']:
        raise ValueError('Réponse de marché altérée')
    acquired = pd.Timestamp(receipt['retrieved_at'])
    if acquired.tzinfo is None or acquired.utcoffset() != timedelta(0):
        raise ValueError('Réception UTC requise')
    text = raw.decode('utf-8-sig')
    if source in ('spot', 'gas'):
        frame = pd.read_csv(BytesIO(raw), dtype=str, keep_default_na=False)
        dates = pd.to_datetime(frame['Datum'], format='%Y-%m-%d', errors='raise')
        first, last = dates.min().date(), dates.max().date()
        expected_first = date(2017, 1, 1) if source == 'spot' else date(2011, 1, 1)
        if first != expected_first:
            raise ValueError('Début de série de marché inattendu')
        if last > acquired.date() + timedelta(days=1 if source == 'spot' else 0):
            raise ValueError('Date de marché hors calendrier attendu')
        reader = read_prices if source == 'spot' else read_storage
        data = pd.DataFrame(reader(raw, receipt['sha256'], first, last))
        if source == 'spot':
            data = data.rename(columns={'price_eur_mwh': 'value'})
            data['data_type'] = 'day_ahead_price'
            data['unit'] = 'EUR/MWh'
        else:
            data = data.loc[data.geography.eq('EU')].rename(columns={'observation_date': 'period_start', 'fill_percent': 'value'})
            data['unit'] = '%'
    else:
        import io
        rows = list(ecb_rows(io.StringIO(text)))
        data = pd.DataFrame(rows)
        if data.duplicated(['series_key', 'reference_date']).any():
            raise ValueError('Doublons de change')
        data = data.loc[data.quote_currency.eq('CHF')].copy()
        data['value'] = [positive_rate(v) for v in data.value_raw]
        data['period_start'] = data.reference_date
        data['geography'] = 'ECB'
        data['data_type'] = 'daily_reference_rate'
        data['unit'] = 'CHF/EUR'
        data['source_id'] = 'SRC-14'
        if data.empty or data.period_start.max() > acquired.date():
            raise ValueError('Calendrier BCE invalide')
    data['available_at'] = receipt['retrieved_at']
    data['source_url'] = receipt['url']
    data['raw_sha256'] = receipt['sha256']
    data['publication_at'] = ''
    data['value'] = pd.to_numeric(data.value, errors='raise')
    if data.empty or data.value.notna().sum() == 0 or np.isinf(data.value).any():
        raise ValueError('Série de marché vide')
    data['period_start'] = data.period_start.astype(str)
    return data[['period_start', 'value', 'unit', 'geography', 'data_type', 'source_id',
                 'available_at', 'publication_at', 'source_url', 'raw_sha256']].sort_values('period_start').reset_index(drop=True)


def capture(source):
    params = {'startPeriod': '2015-01-01', 'endPeriod': datetime.now(UTC).date().isoformat(), 'format': 'csvdata'} if source == 'fx' else {}
    response = requests.get(URLS[source], params=params, timeout=(10, 60))
    response.raise_for_status()
    raw = response.content
    if len(raw) > 20_000_000:
        raise ValueError('Réponse trop volumineuse')
    receipt = dict(source=source, url=URLS[source], params=params, retrieved_at=datetime.now(UTC).isoformat(),
                   sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                   license='Réutilisation à qualifier ; conservation locale',
                   last_modified=response.headers.get('Last-Modified'))
    decoded = decode(source, raw, receipt)
    if any((STORE / source).glob('*/receipt.json')):
        previous, _ = latest(source)
        if not set(previous.period_start).issubset(set(decoded.period_start)):
            raise ValueError('Régression des clés historiques de marché')
    manifest = json.dumps(receipt, sort_keys=True, indent=2).encode()
    folder = STORE / source
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / hashlib.sha256(manifest).hexdigest()
    with TemporaryDirectory(dir=folder, prefix='.capture-') as temporary:
        stage = Path(temporary) / 'batch'
        stage.mkdir()
        (stage / 'data.csv').write_bytes(raw)
        (stage / 'receipt.json').write_bytes(manifest)
        stage.rename(destination)
    return destination


def latest(source):
    batches = []
    for path in (STORE / source).glob('*/receipt.json'):
        raw = path.read_bytes()
        receipt = json.loads(raw)
        if path.parent.name != hashlib.sha256(raw).hexdigest() or receipt['url'] != URLS[source] or receipt['source'] != source:
            raise ValueError('Reçu de marché invalide')
        batches.append((pd.Timestamp(receipt['retrieved_at']), path, receipt))
    if not batches:
        raise ValueError('Aucune édition de marché capturée')
    _, path, receipt = max(batches, key=lambda item: (item[0], str(item[1])))
    return decode(source, (path.parent / 'data.csv').read_bytes(), receipt), path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', nargs='+', choices=URLS, default=list(URLS))
    args = parser.parse_args()
    results = []
    for source in args.sources:
        try:
            path = capture(source)
            frame, _ = latest(source)
            results.append(dict(source=source, status='captured', rows=len(frame), last=frame.period_start.max(), path=str(path.relative_to(ROOT))))
        except Exception as error:
            results.append(dict(source=source, status='failed', error_type=type(error).__name__))
    print(json.dumps(results, ensure_ascii=False))
    raise SystemExit(0 if all(item['status'] == 'captured' for item in results) else 1)


if __name__ == '__main__':
    main()
