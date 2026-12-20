"""Vues du dashboard métier local, sans transaction ni outil externe."""
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from scripts.dashboard.catalog import (EvidenceError, forecast_scores,
                                       numbers, position_totals, select)
from scripts.dashboard.current import DashboardRepository as Repository
from scripts.dashboard.freshness import caption as freshness_caption, render as render_freshness
from scripts.dashboard.export import export_csv, export_workbook

PAGES = ['Vue d’ensemble', 'Données & qualité', 'Prévisions', 'Météo', 'Marchés',
         'Court terme simulé', 'Portefeuille & risques', 'Tarifs', 'Énergie verte']
STRATEGIES = {'unhedged': 'Sans couverture', 'balanced': 'Équilibrée',
              'balanced_fx_hedged': 'Équilibrée avec couverture de change', 'high_cover': 'Couverture élevée'}
SCENARIOS = {'seasonal_mismatch': 'Décalage saisonnier', 'quarter_aligned': 'Alignement trimestriel',
             'efficiency_10pct': 'Efficacité −10 %', 'late_cancellation': 'Annulation tardive',
             'domestic_target': 'Objectif d’origine suisse', 'fossil_reference': 'Référence fossile',
             'renewable_mix': 'Mix renouvelable', 'solar_shift': 'Développement solaire',
             'efficiency_and_shift': 'Efficacité et changement de mix'}
TECHNOLOGIES = {'Photovoltaik': 'Photovoltaïque', 'Flusskraft': 'Hydraulique au fil de l’eau',
                'Speicherkraft': 'Hydraulique de stockage', 'Kernkraft': 'Nucléaire',
                'Thermische': 'Thermique', 'Wind': 'Éolien'}
PROFILES = {'household': 'Ménage', 'small_flat': 'Petit appartement',
            'small_business': 'Petite entreprise', 'heat_pump': 'Pompe à chaleur'}
COLORS = ['#007F75', '#E49C39', '#527AB7', '#9B6BA1', '#D36262', '#759441']


def formatted(value, decimals=1):
    if value is None or pd.isna(value):
        return 'Indisponible'
    return f'{float(value):,.{decimals}f}'.replace(',', '\u202f').replace('.', ',')


def metrics(items):
    for column, (label, value, unit) in zip(st.columns(len(items)), items):
        column.metric(label, f'{formatted(value)} {unit}'.strip())


def choice(label, values, key, labels=None, index=0):
    return st.selectbox(label, list(values), key=key, index=index,
                        format_func=lambda value: (labels or {}).get(value, str(value)))


def period(frame, column, key, *, recent=False):
    dates = pd.to_datetime(frame[column])
    low, high = dates.min().date(), dates.max().date()
    first = max(low, date(high.year, 1, 1)) if recent else low
    selected = st.date_input('Période inclusive', (first, high), min_value=low, max_value=high,
                             key=key, format='DD/MM/YYYY')
    if not isinstance(selected, (tuple, list)) or len(selected) != 2:
        st.info('Sélectionnez une date de début et une date de fin.')
        return None
    return selected


def line_chart(frame, x, series, unit, *, title=None):
    figure = go.Figure()
    for index, (column, label) in enumerate(series):
        figure.add_trace(go.Scatter(x=frame[x].tolist(), y=frame[column].tolist(), name=label,
                                    mode='lines', connectgaps=False,
                                    line=dict(color=COLORS[index % len(COLORS)], width=2)))
    figure.update_layout(title=title, height=355, margin=dict(l=12, r=20, t=40, b=20),
                         template='plotly_white', paper_bgcolor='rgba(0,0,0,0)',
                         plot_bgcolor='rgba(0,0,0,0)', hovermode='x unified',
                         legend=dict(orientation='h', y=1.12), yaxis_title=unit,
                         xaxis_title=None, font=dict(color='#152B3C'))
    st.plotly_chart(figure, width='stretch', config={'displaylogo': False, 'scrollZoom': False})


def bar_chart(frame, x, series, unit):
    figure = go.Figure()
    for index, (column, label) in enumerate(series):
        figure.add_trace(go.Bar(x=frame[x].tolist(), y=frame[column].tolist(), name=label,
                                marker_color=COLORS[index % len(COLORS)]))
    figure.update_layout(height=345, margin=dict(l=12, r=20, t=35, b=20), template='plotly_white',
                         paper_bgcolor='rgba(0,0,0,0)', barmode='group', yaxis_title=unit,
                         legend=dict(orientation='h', y=1.12), xaxis_title=None)
    st.plotly_chart(figure, width='stretch', config={'displaylogo': False})


def evidence(repo, key, frame=None, filters=None):
    original, metadata = repo.evidence(key)
    selected = original if frame is None else frame
    filters = filters or {}
    st.caption(f"{metadata['scope']} · {metadata['unit']} · {len(selected):,} ligne(s) sélectionnée(s)".replace(',', ' '))
    if 'freshness' in metadata:
        st.caption(freshness_caption(metadata['freshness']))
    with st.expander('Données, sources et exports locaux'):
        st.write(metadata['limitation'])
        st.caption('Aperçu limité à 300 lignes. Les téléchargements contiennent toute la sélection. '
                   'Droits de redistribution à confirmer ; conserver ces exports localement.')
        st.dataframe(selected.head(300), hide_index=True, width='stretch')
        st.caption(f"Source : {metadata['run']}/{metadata['artifact']} — empreinte SHA-256 : {metadata['table_sha256']}")
        st.json(dict(filters=filters, manifest_sha256=metadata['manifest_sha256']))
        if not selected.empty:
            st.download_button('Télécharger CSV', export_csv(selected, metadata, filters),
                                file_name=f'{key}_selection_locale.csv', mime='text/csv', key=f'csv_{key}')
            if st.button('Préparer Excel', key=f'prepare_{key}'):
                st.download_button('Télécharger Excel', export_workbook(selected, metadata, filters),
                                    file_name=f'{key}_selection_locale.xlsx',
                                    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key=f'xlsx_{key}')


def overview(repo):
    st.title('Approvisionnement énergétique')
    st.write('Explorer les données publiques et les simulations du prototype indépendant EnergySupply AI.')
    cols = st.columns(3)
    for col, title, body in zip(cols,
        ['Données publiques', 'Simulations métier', 'Réserves conservées'],
        ['Suisse et canton de Neuchâtel. Chaque série conserve sa période et son unité.',
         'Portefeuille, factures et garanties d’origine fictifs. Aucun engagement réel.',
         'Prévisions rétrospectives, production publiée non qualifiée et anomalies tarifaires visibles.']):
        with col.container(border=True):
            st.subheader(title)
            st.write(body)
    st.subheader('Repères de lecture')
    st.dataframe(pd.DataFrame([
        ['M01 · EDM', 'Séries historiques et qualité', 'Données & qualité'],
        ['M02 · Prévisions', 'Test 2025 et monitoring 2026, modèles non promus', 'Prévisions et Météo'],
        ['M03 · Marchés', 'Indices publics et contexte européen', 'Marchés'],
        ['M04 · Court terme', 'Positions journalières entièrement fictives', 'Court terme simulé'],
        ['M05 · Risques', 'Budget fictif et risques simulés', 'Portefeuille & risques'],
        ['M06 · Tarifs', 'Tarifs publics et factures fictives', 'Tarifs'],
        ['M07 · Énergie verte', 'Production publiée, mix déclaré, GO fictives', 'Énergie verte'],
        ['M08 · Copilot', 'Documentation locale, agents et outils MCP sourcés', 'Application Copilot dédiée'],
    ], columns=['Module', 'Périmètre', 'Vue']), hide_index=True, width='stretch')
    st.subheader('Demande électrique · Suisse')
    frame = repo.table('demand_recent')
    years = sorted(pd.to_datetime(frame.date).dt.year.unique(), reverse=True)
    year = choice('Année disponible', years, 'overview_year')
    selected = select(frame, date_column='date', start=f'{year}-01-01', end=f'{year}-12-31')
    data = numbers(selected, 'ch_final_mwh')
    line_chart(data, 'date', [('ch_final_mwh', 'Consommation finale CH')], 'MWh/jour')
    st.caption(f"Série publique {year}, du {selected.date.min()} au {selected.date.max()}, calendrier Europe/Zurich. "
               'Année courante partielle, sans annualisation ; périmètre national.')
    evidence(repo, 'demand_recent', selected, {'scope': 'CH', 'year': year})


def data_quality(repo):
    st.title('Données & qualité')
    scope = choice('Périmètre public', ['CH', 'NE'], 'demand_scope', {'CH': 'Suisse', 'NE': 'Canton de Neuchâtel'})
    frame = repo.table('demand_recent')
    dates = period(frame, 'date', 'demand_period', recent=True)
    if dates is None:
        return
    selected = select(frame, date_column='date', start=dates[0], end=dates[1])
    column = 'ch_final_mwh' if scope == 'CH' else 'ne_consumption_mwh'
    data = numbers(selected, column)
    metrics([('Jours sélectionnés', len(data), ''), ('Jours avec cible qualifiée', int(data[column].notna().sum()), ''),
             ('Valeurs absentes', int(data[column].isna().sum()), '')])
    st.caption('Les jours incomplets restent dans la table ; aucun total annuel n’est inféré sur une fenêtre partielle.')
    line_chart(data, 'date', [(column, 'Consommation finale' if scope == 'CH' else 'Consommation cantonale')], 'MWh/jour')
    evidence(repo, 'demand_recent', selected, {'scope': scope, 'start': dates[0], 'end': dates[1], 'displayed_column': column})
    st.subheader('Éligibilité analytique des sources')
    st.dataframe(repo.table('quality').drop(columns='__source_record'), hide_index=True, width='stretch')
    evidence(repo, 'quality')


def forecasts(repo):
    st.title('Prévisions rétrospectives')
    st.warning('Modèles non promus. Les intervalles sous-couvrent ; la disponibilité historique des données n’est pas prouvée.')
    mode = choice('Période d’évaluation', ['Monitoring 2026', 'Test 2025'], 'forecast_evaluation')
    prediction_key, metric_key = ('monitor', 'monitor_metrics') if mode == 'Monitoring 2026' else ('forecast', 'forecast_metrics')
    frame = repo.table(prediction_key)
    target = choice('Cible publique', ['ch', 'ne'], 'forecast_target', {'ch': 'Suisse', 'ne': 'Canton de Neuchâtel'})
    horizon = choice('Horizon en jours civils', ['1', '2', '7'], 'forecast_horizon')
    base = select(frame, equals={'target': target, 'horizon': horizon})
    recipes = sorted(base.recipe.unique())
    chosen = base.loc[base.is_selected == 'True', 'recipe'].unique()
    recipe = choice('Modèle (choisi avant le test)', recipes, 'forecast_recipe', index=recipes.index(chosen[0]) if len(chosen) else 0)
    base = select(base, equals={'recipe': recipe})
    dates = period(base, 'delivery_date', 'forecast_period_' + prediction_key)
    if dates is None:
        return
    selected = select(base, date_column='delivery_date', start=dates[0], end=dates[1])
    if selected.empty:
        st.info('Aucune observation pour cette sélection.')
        return
    scores = forecast_scores(selected)
    metrics([('MAE de la sélection', scores['mae_mwh'], 'MWh'), ('RMSE de la sélection', scores['rmse_mwh'], 'MWh'),
             ('WAPE', scores['wape_pct'], '%'), ('Biais prévision − observé', scores['bias_mwh'], 'MWh'),
             ('Couverture intervalle nominal 90 %', 100 * scores['empirical_coverage'], '%')])
    data = numbers(selected, 'actual_mwh', 'predicted_mwh', 'lower_90_mwh', 'upper_90_mwh')
    fig = go.Figure()
    for col, label, color in [('upper_90_mwh', 'Borne haute 90 %', '#C7DFDB'),
                              ('lower_90_mwh', 'Borne basse 90 %', '#C7DFDB'),
                              ('actual_mwh', 'Observation publique', '#E49C39'),
                              ('predicted_mwh', 'Prévision rétrospective', '#007F75')]:
        fig.add_trace(go.Scatter(x=data.delivery_date.tolist(), y=data[col].tolist(), name=label,
                                 mode='lines', line=dict(color=color),
                                 fill='tonexty' if col == 'lower_90_mwh' else None,
                                 fillcolor='rgba(0,127,117,0.12)', connectgaps=False))
    fig.update_layout(height=390, template='plotly_white', hovermode='x unified', yaxis_title='MWh/jour', legend=dict(orientation='h'))
    st.plotly_chart(fig, width='stretch', config={'displaylogo': False})
    st.caption(f"{len(selected)} couples du {selected.delivery_date.min()} au {selected.delivery_date.max()}. "
               'Suivi 2026 partiel ; test 2025 conservé séparément, sans nouveau choix de modèle.')
    evidence(repo, prediction_key, selected, {'target': target, 'horizon': horizon, 'recipe': recipe, 'start': dates[0], 'end': dates[1]})
    canonical = select(repo.table(metric_key), equals={'target': target, 'horizon': horizon, 'recipe': recipe})
    with st.expander('Scores canoniques de toute la période disponible · ' + mode):
        st.dataframe(canonical, hide_index=True, width='stretch')
    evidence(repo, metric_key, canonical, {'target': target, 'horizon': horizon, 'recipe': recipe})
    if prediction_key == 'monitor':
        st.subheader('Surveillance du modèle retenu avant le test')
        st.caption('Signaux descriptifs sur fenêtres de 28 jours chevauchantes ; pas des incidents indépendants. '
                   'La dérive concerne les variables des modèles retenus, quel que soit le modèle affiché ci-dessus.')
        filters = {'target': target, 'horizon': horizon}
        for key, time_column in [('monitor_watch', 'delivery_date'), ('monitor_drift', 'month')]:
            monitored = select(repo.table(key), equals=filters)
            monitored = select(monitored, date_column=time_column, start=dates[0], end=dates[1])
            evidence(repo, key, monitored, {**filters, 'start': dates[0], 'end': dates[1]})
    st.subheader('Qualification des prochaines échéances J+1, J+2 et J+7')
    st.warning('Qualification opérationnelle bloquée. Les dates de décision et les entrées manquantes sont explicites ; aucun modèle promu.')
    qualification = select(repo.table('qualification'), equals={'target': target})
    st.dataframe(qualification.drop(columns='__source_record'), hide_index=True, width='stretch')
    evidence(repo, 'qualification', qualification, {'target': target})


def weather(repo):
    st.title('Météo · observations et prévisions')
    st.caption('Observations MétéoSuisse et prévisions Open-Meteo, CC BY 4.0. '
               'Les stations physiques et les points de grille conservent leurs périmètres.')
    station = choice('Station de référence', ['NEU', 'CDF', 'BRL'], 'weather_station')
    variable = choice('Variable météo', ['temperature', 'radiation', 'wind', 'precipitation'], 'weather_variable',
                      {'temperature': 'Température (°C)', 'radiation': 'Rayonnement (W/m²)',
                       'wind': 'Vent (m/s)', 'precipitation': 'Précipitations (mm)'})
    observed_column, predicted_column, unit = {
        'temperature': ('temperature_C', 'temperature_2m', '°C'),
        'radiation': ('rayonnement_Wm2', 'shortwave_radiation', 'W/m²'),
        'wind': ('vent_ms', 'wind_speed_10m', 'm/s'),
        'precipitation': ('precipitations_mm', 'precipitation', 'mm'),
    }[variable]
    st.subheader('Observations horaires · 2026 disponible')
    observations = select(repo.table('weather_observations'), equals={'station': station})
    dates = period(observations, 'timestamp', 'weather_observation_period_' + station, recent=True)
    if dates is None:
        return
    # Les bornes du filtre sont des dates UTC inclusives pour cette vue horaire.
    observations = select(observations, date_column='timestamp', start=pd.Timestamp(dates[0], tz='UTC'),
                          end=pd.Timestamp(dates[1], tz='UTC') + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1))
    data = numbers(observations, observed_column)
    line_chart(data, 'timestamp', [(observed_column, 'Observation · ' + station)], unit)
    st.caption('Horaires UTC. Disponibilité historique inconnue ; valeurs absentes conservées. '
               'Les conventions de cumul et de mesure restent à qualifier avant comparaison des variables autres que la température.')
    evidence(repo, 'weather_observations', observations, {'station': station, 'start_utc': dates[0], 'end_utc': dates[1]})
    st.subheader('Prévisions archivées · capture identifiable')
    forecasts = select(repo.table('weather_forecasts'), equals={'station': station})
    captures = forecasts.groupby('capture_id').available_at.max().sort_values(ascending=False)
    labels = {capture: f'{stamp} · {capture[:10]}' for capture, stamp in captures.items()}
    capture = choice('Capture disponible en UTC', list(captures.index), 'weather_capture_' + station, labels)
    forecasts = select(forecasts, equals={'capture_id': capture})
    data = numbers(forecasts, predicted_column)
    line_chart(data, 'valid_at', [(predicted_column, 'Prévision · ' + station)], unit)
    valid_end = pd.to_datetime(forecasts.valid_at, utc=True).max()
    if valid_end + pd.Timedelta(hours=1) <= pd.Timestamp.now(tz='UTC'):
        st.warning('Cette capture est périmée : sa période de validité est entièrement passée. Actualiser les sources hors du Dashboard.')
    st.caption(f"Modèle : {', '.join(forecasts.model_name.unique())}. Capture : {forecasts.available_at.max()}. "
               f"Validité UTC : {forecasts.valid_at.min()} → {forecasts.valid_at.max()}. "
               'Les heures passées à la capture restent marquées par future_at_capture=False ; run_at inconnu.')
    evidence(repo, 'weather_forecasts', forecasts, {'station': station, 'capture_id': capture})
    st.subheader('Évaluation à la décision · J+1/J+2/J+7')
    evaluation = select(repo.table('weather_evaluation'), equals={'station': station})
    st.dataframe(evaluation.drop(columns='__source_record'), hide_index=True, width='stretch')
    evidence(repo, 'weather_evaluation', evaluation, {'station': station})
    st.subheader('Apport des prévisions météo aux modèles de charge')
    st.info('Comparaison chronologique de candidats avec et sans température prévue, sur les mêmes jours. '
            'Au moins 180 jours appariés par cible/horizon/modèle météo, découpage 60/20/20 avec purge ; '
            'absence de résultat si l’historique est insuffisant. Les anciens modèles restent gelés.')
    contribution = repo.table('model_weather_evaluation')
    st.dataframe(contribution.drop(columns='__source_record'), hide_index=True, width='stretch')
    evidence(repo, 'model_weather_evaluation')


def markets(repo):
    st.title('Marchés & contexte')
    keys = ['market_spot', 'market_gas', 'market_fx', 'spot', 'gas', 'fx']
    key = choice('Indicateur', keys, 'market_indicator', {k: repo.datasets[k].label for k in keys})
    st.info(repo.datasets[key].limitation)
    frame = repo.table(key)
    date_column = 'period_start'
    # La série BNS exportée porte également period_start.
    if date_column not in frame:
        raise EvidenceError('Calendrier mensuel absent.')
    dates = period(frame, date_column, 'market_period_' + key, recent=key.startswith('market_'))
    if dates is None:
        return
    selected = select(frame, date_column=date_column, start=dates[0], end=dates[1])
    value = 'value' if key.startswith('market_') else 'rate' if key == 'fx' else 'mean'
    data = numbers(selected, value)
    line_chart(data, date_column, [(value, repo.datasets[key].label)], repo.datasets[key].unit)
    if 'complete' in data:
        st.caption(f"Mois complets : {(data.complete == 'True').sum()} / {len(data)}. Les absences ne sont pas remplacées par zéro.")
    evidence(repo, key, selected, {'start': dates[0], 'end': dates[1]})


def short_term(repo):
    st.title('Court terme simulé')
    st.warning('Portefeuille et demande 2025 entièrement fictifs. Aucune prévision opérationnelle, transaction ou nomination.')
    frame = repo.table('positions')
    strategy = choice('Stratégie fictive', list(STRATEGIES), 'ops_strategy', STRATEGIES, index=1)
    base = select(frame, equals={'strategy': strategy})
    dates = period(base, 'date', 'ops_period')
    if dates is None:
        return
    selected = select(base, date_column='date', start=dates[0], end=dates[1])
    if selected.empty:
        st.info('Aucune position pour cette sélection.')
        return
    totals = position_totals(selected)
    metrics([('Besoin fictif', totals['demand_mwh'], 'MWh'), ('Besoin résiduel brut à l’achat', totals['short_mwh'], 'MWh'),
             ('Excédent brut', totals['long_mwh'], 'MWh'), ('Couverture pondérée', totals['coverage_pct'], '%')])
    st.caption('Position ouverte = demande − volume fixe. Besoins courts et excédents longs sont présentés séparément ; aucune compensation entre jours.')
    data = numbers(selected, 'demand_mwh', 'fixed_mwh', 'open_mwh')
    line_chart(data, 'date', [('demand_mwh', 'Demande fictive'), ('fixed_mwh', 'Volume fixe fictif')], 'MWh/jour')
    line_chart(data, 'date', [('open_mwh', 'Position ouverte signée')], 'MWh/jour')
    evidence(repo, 'positions', selected, {'strategy': strategy, 'start': dates[0], 'end': dates[1]})


def portfolio(repo):
    st.title('Portefeuille & risques')
    st.warning('Risque de budget simulé. Les prix fixes hypothétiques ne sont pas des futures observés ; coûts internes inconnus.')
    horizon = choice('Horizon du budget en jours', ['1', '31', '365'], 'risk_horizon')
    level = choice('Niveau de VaR / ES', ['0.95', '0.975', '0.99'], 'risk_level')
    risks = select(repo.table('risk'), equals={'horizon_days': horizon, 'level': level})
    data = numbers(risks, 'var_chf', 'es_chf')
    data['strategy_label'] = data.strategy.map(STRATEGIES)
    bar_chart(data, 'strategy_label', [('var_chf', 'VaR de budget'), ('es_chf', 'ES / CVaR de budget')], 'CHF')
    st.caption('Perte = coût simulé − budget propre à chaque stratégie. Horizons : premiers 1, 31 ou 365 jours de 2025 ; aucune VaR journalière roulante. Les stratégies sont des univers distincts ; aucun total entre stratégies.')
    evidence(repo, 'risk', risks, {'horizon_days': horizon, 'level': level})
    budgets = select(repo.table('budget'), equals={'horizon_days': horizon})
    st.subheader('Budgets des stratégies fictives')
    st.dataframe(budgets[['strategy', 'demand_mwh', 'coverage_ratio', 'net_open_mwh', 'budget_cost_chf']], hide_index=True, width='stretch')
    evidence(repo, 'budget', budgets, {'horizon_days': horizon})
    st.subheader('Stress tests fictifs')
    stresses = select(repo.table('stress'), equals={'horizon_days': horizon})
    stress = choice('Choc hypothétique', sorted(stresses.stress.unique()), 'risk_stress')
    stresses = select(stresses, equals={'stress': stress})
    st.caption('Chocs exploratoires sans probabilité estimée, appliqués à chaque stratégie indépendante.')
    st.dataframe(stresses.drop(columns='__source_record'), hide_index=True, width='stretch')
    evidence(repo, 'stress', stresses, {'horizon_days': horizon, 'stress': stress})


def tariffs(repo):
    st.title('Tarifs & factures fictives')
    st.warning('Tarifs publics de vente, coûts d’approvisionnement inconnus. Deux totaux GC-MT 2026 et le désaccord gaz 2027 PDF/site restent non résolus.')
    key = choice('Simulation tarifaire', ['electric_tariffs', 'gas_tariffs', 'feed_in'], 'tariff_kind',
                 {key: repo.datasets[key].label for key in ('electric_tariffs', 'gas_tariffs', 'feed_in')})
    frame = repo.table(key)
    filters = {}
    if key == 'electric_tariffs':
        filters['load_profile'] = choice('Profil fictif', sorted(frame.load_profile.unique()), 'tariff_profile', PROFILES)
        filters['tariff_mode'] = choice('Mode tarifaire', ['simple', 'double'], 'tariff_mode', {'simple': 'Simple', 'double': 'Double HP/HC'})
    elif key == 'gas_tariffs':
        filters['tier'] = choice('Catégorie fictive', sorted(frame.tier.unique()), 'tariff_tier')
        filters['bio10'] = choice('Option biogaz 10 %', ['False', 'True'], 'tariff_bio', {'False': 'Sans option', 'True': 'Avec option (assiette supposée)'})
    else:
        for col, label in [('technology', 'Filière'), ('capacity_kva', 'Puissance fictive (kVA)'),
                           ('go_delivered', 'GO livrées'), ('vat_registered', 'Assujetti TVA')]:
            available = select(frame, equals=filters)
            filters[col] = choice(label, sorted(available[col].unique()), 'feed_' + col)
    selected = select(frame, equals=filters)
    data = numbers(selected, 'ttc_chf')
    bar_chart(data, 'year', [('ttc_chf', 'Montant TTC fictif')], 'CHF')
    st.caption('Chaque année conserve ses tarifs et conditions. Aucun changement de contrat proposé ou exécuté.')
    evidence(repo, key, selected, filters)
    with st.expander('Écarts des totaux imprimés et composantes'):
        st.dataframe(repo.table('tariff_anomalies'), hide_index=True, width='stretch')
    evidence(repo, 'tariff_anomalies')


def green(repo):
    st.title('Énergie verte & certificats')
    mode = choice('Analyse', ['Production publiée', 'Couverture GO fictive', 'Mix déclaré', 'Transition fictive'], 'green_mode')
    if mode == 'Production publiée':
        st.warning('Production publiée CH non qualifiée comme réalisée. 2026 partielle, sans annualisation ; stockage hydraulique non qualifié renouvelable net.')
        frame = repo.table('production')
        technology = choice('Filière publiée', sorted(frame.technology.unique()), 'green_technology', TECHNOLOGIES)
        selected = select(frame, equals={'technology': technology})
        data = numbers(selected, 'published_gwh')
        line_chart(data, 'year', [('published_gwh', TECHNOLOGIES[technology])], 'GWh/an')
        st.caption('Les années incomplètes restent sans total annuel qualifié ; aucun remplacement des absences par zéro.')
        evidence(repo, 'production', selected, {'technology': technology})
    elif mode == 'Couverture GO fictive':
        st.info('Un total annuel égal aux ventes ne garantit pas la couverture de chaque trimestre. Aucun achat ni annulation réelle.')
        frame = repo.table('go')
        scenario = choice('Scénario fictif', sorted(frame.scenario.unique()), 'go_scenario', SCENARIOS,
                          index=sorted(frame.scenario.unique()).index('seasonal_mismatch'))
        selected = select(frame, equals={'scenario': scenario})
        row = numbers(selected, 'demand_mwh', 'allocated_mwh', 'deficit_mwh', 'coverage_pct').iloc[0]
        metrics([('Ventes fictives', row.demand_mwh, 'MWh'), ('GO affectées', row.allocated_mwh, 'MWh'),
                 ('Déficit', row.deficit_mwh, 'MWh'), ('Couverture', row.coverage_pct, '%')])
        quarters = select(repo.table('go_quarters'), equals={'scenario': scenario})
        data = numbers(quarters, 'demand_mwh', 'allocated_mwh', 'surplus_mwh')
        bar_chart(data, 'quarter', [('demand_mwh', 'Ventes fictives'), ('allocated_mwh', 'GO affectées'),
                                   ('surplus_mwh', 'Excédent non reporté')], 'MWh/trimestre')
        evidence(repo, 'go', selected, {'scenario': scenario})
        evidence(repo, 'go_quarters', quarters, {'scenario': scenario})
    elif mode == 'Mix déclaré':
        frame = repo.table('mix')
        indicators = dict(zip(frame.source_column, frame.indicator_raw))
        column = choice('Indicateur déclaré (unité native)', sorted(indicators), 'mix_indicator', indicators)
        selected = select(frame, equals={'source_column': column})
        units = selected.unit.unique()
        if len(units) != 1:
            raise EvidenceError('Unités hétérogènes pour cet indicateur.')
        data = numbers(selected, 'value')
        line_chart(data, 'reporting_year', [('value', indicators[column])], units[0])
        st.caption('Déclaration fournisseur Pronovo ; les valeurs absentes ne sont pas imputées et le mix ne mesure pas une production propre.')
        evidence(repo, 'mix', selected, {'source_column': column})
    else:
        frame = repo.table('transition')
        scenario = choice('Scénario de transition fictif', sorted(frame.scenario.unique()), 'transition_scenario', SCENARIOS)
        selected = select(frame, equals={'scenario': scenario})
        data = numbers(selected, 'attributed_mwh', 'direct_co2_tonnes')
        metrics([('Volume attribué fictif', data.attributed_mwh.sum(min_count=1), 'MWh'),
                 ('CO₂ direct attribué', data.direct_co2_tonnes.sum(min_count=1), 't')])
        st.warning('Facteurs directs de marquage, hypothèses RPC et déchets conservées. Aucune émission physique évitée ni rentabilité inférée.')
        bar_chart(data, 'category', [('attributed_mwh', 'Volume fictif attribué')], 'MWh')
        evidence(repo, 'transition', selected, {'scenario': scenario})


def main():
    st.set_page_config(page_title='EnergySupply AI · Dashboard', page_icon='⚡', layout='wide')
    st.markdown('''<style>
      .block-container {padding-top:4rem; max-width:1420px;}
      h1 {letter-spacing:-0.035em;} h2,h3 {letter-spacing:-0.02em;}
      [data-testid="stMetric"] {background:white; border:1px solid #DDE6EB; border-radius:12px; padding:16px;}
      [data-testid="stSidebar"] {border-right:1px solid #DDE6EB;}
      </style>''', unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('### ⚡ EnergySupply AI')
        st.caption('APPROVISIONNEMENT · PROTOTYPE LOCAL')
        page = st.radio('Navigation', PAGES, key='page', label_visibility='collapsed')
        st.divider()
        st.caption('Projet indépendant, sans affiliation officielle à Viteos. Huit modules · 69 exigences.')
        st.caption('Données historiques, prévisions rétrospectives et simulations. Aucun accès aux systèmes internes.')
        st.caption('Copilot local disponible dans l’application dédiée.')
    st.caption('CONSULTATION LOCALE · DONNÉES PUBLIQUES ET SIMULATIONS · AUCUNE TRANSACTION RÉELLE')
    try:
        repo = Repository()
        render_freshness(repo)
        view = dict(zip(PAGES, [overview, data_quality, forecasts, weather, markets, short_term, portfolio, tariffs, green]))[page]
        view(repo)
    except EvidenceError as exc:
        st.error(str(exc))
        st.info('La vue est suspendue jusqu’à restauration des preuves locales. Les rapports antérieurs sont conservés.')
    st.divider()
    st.caption('Chaque export conserve la provenance, la sélection et les limites. Les fichiers restent locaux ; droits de redistribution à confirmer.')
