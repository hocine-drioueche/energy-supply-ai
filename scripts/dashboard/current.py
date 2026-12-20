"""Compléments locaux du Dashboard, distincts du contrat REST/MCP historique."""
from io import BytesIO
import json

import pandas as pd

from scripts.dashboard.catalog import (DATASETS, Dataset, EvidenceError, Repository,
                                       contained_path, digest_bytes)
from scripts.dashboard.freshness import describe

MONITOR_DATASETS = {
    'monitor': Dataset('04', 'monitor_predictions', 'Suivi des prévisions 2026', 'CH/NE, suivi rétrospectif 2026 partiel', 'MWh/jour', 'Modèles gelés non promus ; disponibilité historique non prouvée.'),
    'monitor_metrics': Dataset('04', 'monitor_metrics', 'Scores du suivi 2026', 'CH/NE, suivi rétrospectif 2026 partiel', 'MWh ; % ; ratio de couverture', 'Scores de toute la période disponible ; aucune annualisation.'),
    'monitor_watch': Dataset('04', 'monitor_rolling_watch', 'Surveillance glissante 2026', 'CH/NE, modèles retenus, fenêtres de 28 jours', 'MWh ; ratios ; signaux booléens', 'Fenêtres chevauchantes ; les signaux ne sont pas des incidents indépendants.'),
    'monitor_drift': Dataset('04', 'monitor_feature_drift', 'Dérive des variables 2026', 'CH/NE, mois et modèles retenus', 'PSI ; effectifs', 'Petits effectifs, seuils exploratoires ; aucune action automatique.'),
}
CURRENT_DATASETS = {
    'market_spot': Dataset('maintenance', 'market_spot', 'Spot CH quotidien actualisé', 'OFEN, Day Ahead Base Suisse, édition capturée', 'EUR/MWh', 'Prix publié arrondi ; ni futures ni coût de portefeuille. Livraison du lendemain possible, disponibilité historique non prouvée.'),
    'market_gas': Dataset('maintenance', 'market_gas', 'Stockage gaz UE actualisé', 'OFEN / GIE AGSI, agrégat UE quotidien', '%', 'Ne pas sommer UE et pays membres ; pas une consommation de gaz ni un stock Viteos.'),
    'market_fx': Dataset('maintenance', 'market_fx', 'Change EUR/CHF actualisé', 'BCE, taux de référence quotidien CHF pour un EUR', 'CHF/EUR', 'Taux BCE de référence, distinct de la série mensuelle BNS et d’un taux exécuté ; jours non publiés non imputés.'),
    'weather_latest': Dataset('maintenance', 'weather_latest', 'Dernière capture météo', 'Dernier lot complet Open-Meteo, points NEU/CDF/BRL', '°C ; W/m² ; m/s ; mm selon variable', 'Prévisions de grille, pas des observations de station ; disponibilité = capture et initialisation inconnue.'),
    'demand_recent': Dataset('maintenance', 'demand_recent', 'Demande publique disponible', 'Suisse et canton de Neuchâtel, 2015–2026 partielle', 'MWh/jour', 'Agrégats qualifiés de phase 04, calendrier Europe/Zurich ; pas une consommation réelle de Viteos.'),
    'weather_observations': Dataset('maintenance', 'weather_observations', 'Observations MétéoSuisse', 'Stations NEU/CDF/BRL, observations horaires 2026', 'température : °C ; rayonnement : W/m² ; vent : m/s ; précipitations : mm', 'Disponibilité historique inconnue ; ne pas assimiler aux prévisions ni aux points de grille.'),
    'weather_forecasts': Dataset('maintenance', 'weather_forecasts', 'Prévisions Open-Meteo archivées', 'Points de grille proches de NEU/CDF/BRL, captures locales', 'température : °C ; rayonnement : W/m² ; vent : m/s ; précipitations : mm', 'Open-Meteo, DWD/NOAA selon model_name, CC BY 4.0 ; available_at = capture, run_at inconnu. Heures déjà passées à la capture conservées et signalées.'),
    'weather_evaluation': Dataset('maintenance', 'weather_evaluation', 'Évaluation météo par horizon', 'Température prévue et observée par station, J+1/J+2/J+7 civils', '°C ; heures ; jours', 'Appariement par valid_at, capture disponible à la décision seulement ; comparabilité station/grille à qualifier.'),
    'weather_features': Dataset('maintenance', 'weather_features', 'Variables météo disponibles à la décision', 'Moyennes journalières prévues par station et horizon civil', '°C ; heures', 'Dernière capture complète disponible à minuit Europe/Zurich ; aucune observation du jour cible utilisée.'),
    'model_weather_evaluation': Dataset('maintenance', 'model_weather_evaluation', 'Apport de la météo prévue', 'CH/NE, ablation prospective par horizon', 'jours ; MWh ; %', 'Candidats de recherche distincts des modèles gelés ; aucune promotion automatique.'),
    'qualification': Dataset('maintenance', 'qualification', 'Qualification J+1/J+2/J+7', 'Cibles publiques CH/NE, instant de décision explicite', 'statuts et dates', 'Diagnostic des blocages ; aucune prévision opérationnelle certifiée.'),
    'freshness': Dataset('maintenance', 'freshness', 'Fraîcheur des sources', 'Sources du complément Dashboard', 'dates UTC et civiles', 'La date de construction ne remplace jamais la date de la dernière donnée.'),
}


class DashboardRepository(Repository):
    datasets = {**DATASETS, **MONITOR_DATASETS, **CURRENT_DATASETS}

    def evidence(self, key):
        if key not in CURRENT_DATASETS:
            frame, metadata = super().evidence(key)
            date_frame = self.table('monitor') if key == 'monitor_metrics' else frame
            metadata['freshness'] = describe(date_frame, 'monitor' if key == 'monitor_metrics' else key)
            return frame, metadata
        spec = CURRENT_DATASETS[key]
        try:
            config_raw = (self.root / 'config/dashboard_current.json').read_bytes()
            config = json.loads(config_raw)
            if config['schema_version'] != 1:
                raise EvidenceError('Configuration du complément inconnue.')
            run = contained_path(self.root, config['run'])
            if not run.is_relative_to((self.root / 'reports/maintenance').resolve()):
                raise EvidenceError('Lot complémentaire hors contrat.')
            manifest_raw = (run / 'manifest.json').read_bytes()
            if digest_bytes(manifest_raw) != config['manifest_sha256']:
                raise EvidenceError('Manifeste complémentaire altéré.')
            manifest = json.loads(manifest_raw)
            relative = f'tables/{spec.table}.csv'
            raw = contained_path(run, relative).read_bytes()
            if digest_bytes(raw) != manifest['artifacts'][relative]:
                raise EvidenceError('Table complémentaire altérée.')
            frame = pd.read_csv(BytesIO(raw), dtype=str, keep_default_na=False)
            expected = manifest['tables'][spec.table]
            if len(frame) != expected['rows'] or list(frame) != expected['columns'] or any(c.startswith('__') for c in frame):
                raise EvidenceError('Schéma du complément invalide.')
            frame.insert(0, '__source_record', range(1, len(frame) + 1))
            return frame, dict(dataset=key, label=spec.label, phase=spec.phase,
                               run=config['run'], artifact=relative, table_sha256=digest_bytes(raw),
                               manifest_sha256=config['manifest_sha256'], config_sha256=digest_bytes(config_raw),
                               scope=spec.scope, unit=spec.unit, limitation=spec.limitation,
                               distribution='local_only_rights_to_confirm', built_at=manifest['built_at'],
                               freshness=describe(frame, key, built_at=manifest['built_at']))
        except (OSError, KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, EvidenceError):
                raise
            raise EvidenceError('Complément local absent ou invalide ; reconstruire le lot de maintenance.') from exc
