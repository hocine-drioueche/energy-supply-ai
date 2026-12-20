"""Même contrat de fraîcheur pour les vues, les réponses et leurs exports."""
import pandas as pd

DATE_COLUMNS = {'demand_recent': 'date', 'monitor': 'delivery_date', 'monitor_watch': 'delivery_date',
                'monitor_drift': 'month', 'weather_observations': 'timestamp',
                'weather_forecasts': 'valid_at', 'weather_latest': 'valid_at',
                'market_spot': 'period_start', 'market_gas': 'period_start', 'market_fx': 'period_start',
                'demand': 'date', 'spot': 'period_start', 'gas': 'period_start', 'fx': 'period_start'}
SIMULATIONS = {'positions', 'budget', 'risk', 'stress', 'go', 'go_quarters', 'transition',
               'electric_tariffs', 'gas_tariffs', 'feed_in'}
DESCRIPTION = ('La date de la donnée, la récupération et la construction du lot sont distinctes. '
               'Une date de publication inconnue reste inconnue. Les périodes simulées ne sont pas des données actuelles.')


def describe(frame, key, *, built_at='', now=None):
    now = pd.Timestamp(now or pd.Timestamp.now(tz='UTC'))
    dates = pd.to_datetime(frame[DATE_COLUMNS[key]], utc=True, errors='raise').dropna() if key in DATE_COLUMNS else pd.Series(dtype='datetime64[ns, UTC]')
    first, last = (dates.min(), dates.max()) if len(dates) else (None, None)
    forecast = key in ('weather_forecasts', 'weather_latest')
    hourly = DATE_COLUMNS.get(key) in ('timestamp', 'valid_at')
    def label(value):
        return value.isoformat() if hourly else value.date().isoformat()
    received = pd.to_datetime(frame.available_at.replace('', None), utc=True).dropna() if 'available_at' in frame else pd.Series(dtype='datetime64[ns, UTC]')
    capture = received.max().isoformat() if len(received) else ''
    valid_until = (last + pd.Timedelta(hours=1)).isoformat() if forecast and last is not None else ''
    status = ('Période simulée' if key in SIMULATIONS else
              'Prévision valide' if forecast and last is not None and last + pd.Timedelta(hours=1) > now else
              'Prévision périmée' if forecast else 'Dernière donnée datée' if last is not None else 'Dates non renseignées')
    return dict(data_first=label(first) if first is not None else '', data_last=label(last) if last is not None else '',
                date_kind='instant UTC' if hourly else 'date civile source, sans heure inférée',
                retrieved_at=capture, publication_at='', built_at=built_at,
                valid_until=valid_until, age_days=str(max(0, (now.date()-last.date()).days)) if last is not None and not forecast else '',
                status=status)


def caption(item):
    def value(key):
        return item.get(key) or 'inconnue'
    return (f"Dernière donnée : {value('data_last')} · Récupération UTC : {value('retrieved_at')} · "
            f"Lot construit : {value('built_at')} · {value('status')}" +
            (f" · Fin de validité UTC : {item['valid_until']}" if item.get('valid_until') else ''))


def current_status(frame, *, now=None):
    """Recalcul de présentation ; les dates source et la table canonique restent intactes."""
    now = pd.Timestamp(now or pd.Timestamp.now(tz='UTC'))
    result = frame.copy()
    for index, row in result.iterrows():
        if row.get('valid_until'):
            result.at[index, 'status'] = 'Prévision valide' if pd.Timestamp(row.valid_until) > now else 'Prévision périmée'
            result.at[index, 'age_days'] = ''
        elif row.get('data_last') and row.get('status') != 'Période simulée':
            result.at[index, 'age_days'] = str(max(0, (now.date()-pd.Timestamp(row.data_last).date()).days))
    return result


def render(repo):
    import streamlit as st
    with st.expander('Fraîcheur des données · dates et périmètres'):
        frame = current_status(repo.table('freshness'))
        st.caption(DESCRIPTION)
        st.dataframe(frame.drop(columns='__source_record', errors='ignore').rename(columns={
            'source': 'Source', 'dataset': 'Série', 'data_last': 'Dernière donnée (date/UTC)',
            'retrieved_at': 'Récupération (UTC)', 'publication_at': 'Publication (UTC)',
            'built_at': 'Construction du lot (UTC)', 'valid_until': 'Fin de validité (UTC)',
            'age_days': 'Âge calendaire (jours)', 'status': 'Statut', 'data_first': 'Première donnée (date/UTC)',
            'date_kind': 'Nature de la date'}),
            hide_index=True, width='stretch')
