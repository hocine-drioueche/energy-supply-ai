"""Contrat fermé de lecture des tables canoniques ; aucune requête arbitraire."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'config/dashboard_sources.json'


class EvidenceError(ValueError):
    """Une preuve locale est absente, altérée ou hors contrat."""


@dataclass(frozen=True)
class Dataset:
    phase: str
    table: str
    label: str
    scope: str
    unit: str
    limitation: str


DATASETS = {
    'demand': Dataset('03', 'electricity_daily', 'Demande électrique', 'Suisse et canton de Neuchâtel, séries publiques', 'MWh/jour', 'Pas une consommation réelle de Viteos ; calendrier civil Europe/Zurich, jours incomplets conservés.'),
    'quality': Dataset('03', 'source_eligibility', 'Éligibilité des sources', 'Quinze familles de sources, audit rétrospectif', 'statut par source', 'Éligibilité analytique sans preuve de disponibilité opérationnelle.'),
    'spot': Dataset('03', 'spot_monthly', 'Prix spot électrique', 'Indice public CH, mensuel 2017–2024', 'EUR/MWh', 'Moyenne des observations journalières ; ni prix de portefeuille ni futures.'),
    'gas': Dataset('03', 'gas_storage_eu_monthly', 'Stockage gaz européen', 'Stockage européen, mensuel 2015–2024', '%', 'Contexte européen ; pas un stock ni une consommation de Viteos.'),
    'fx': Dataset('03', 'snb_monthly_eur_context', 'Change EUR/CHF', 'BNS, contexte mensuel', 'CHF/EUR', 'Série de contexte ; pas un taux exécuté ni un fixing de contrat.'),
    'forecast': Dataset('04', 'test_predictions', 'Prévisions rétrospectives', 'CH ou NE, test 2025', 'MWh/jour', 'Modèles non promus ; disponibilité historique non prouvée, intervalles sous-couvrants.'),
    'forecast_metrics': Dataset('04', 'test_metrics', 'Scores rétrospectifs', 'CH ou NE, test 2025', 'MAE/RMSE/biais : MWh ; WAPE : %', 'Aucune performance opérationnelle ni consommation réelle de Viteos.'),
    'positions': Dataset('05', 'portfolio_daily_positions', 'Positions journalières fictives', 'Portefeuille électrique entièrement simulé, 2025', 'MWh ; CHF', 'Contrats, demande et prix hypothétiques ; pas une prévision opérationnelle ni une nomination.'),
    'budget': Dataset('05', 'budget_summary', 'Budget fictif', 'Quatre stratégies indépendantes, 2025', 'CHF ; MWh ; ratio', 'Ne pas sommer les univers de stratégie ou les horizons ; coûts internes inconnus.'),
    'risk': Dataset('05', 'budget_risk_metrics', 'VaR et ES de budget', '10 000 scénarios fictifs, pertes par rapport au budget propre, 2025', 'CHF', 'Risque de budget nominal, pas une VaR de marché ; horizons des premiers 1, 31 ou 365 jours de 2025, sans mesure journalière roulante.'),
    'stress': Dataset('05', 'deterministic_stresses', 'Stress tests fictifs', 'Portefeuille et chocs hypothétiques', 'CHF ; MWh', 'Chocs exploratoires sans probabilité estimée.'),
    'electric_tariffs': Dataset('06', 'electric_annual_comparison', 'Factures électriques fictives', 'Tarifs publics Viteos et profils fictifs', 'CHF TTC ; kWh', 'Ni factures réelles ni coûts réels d’approvisionnement.'),
    'gas_tariffs': Dataset('06', 'gas_annual_comparison', 'Factures gaz fictives', 'Tarifs publics Viteos et profils fictifs', 'CHF TTC ; kWh', 'Assiette biogaz supposée ; désaccord PDF/site gaz 2027 conservé.'),
    'feed_in': Dataset('06', 'feed_in_scenarios', 'Reprise électrique fictive', 'Injection et capacités fictives, tarifs publics', 'CHF ; kWh ; kVA', 'GO/TVA et puissance conditionnent chaque scénario ; aucun paiement réel.'),
    'tariff_anomalies': Dataset('06', 'unit_reconciliation', 'Rapprochements tarifaires', 'Totaux imprimés et composantes des PDF publics', 'unités et écarts natifs', 'Deux totaux GC-MT 2026 non rapprochés ; aucun montant source corrigé.'),
    'production': Dataset('07', 'production_annual', 'Production publiée CH', 'Suisse, six filières 2015–2026', 'GWh/an', 'Non qualifiée comme réalisée ; 2026 partielle, sans annualisation. Stockage hydraulique non qualifié renouvelable net.'),
    'mix': Dataset('07', 'viteos_declared', 'Mix déclaré du fournisseur', 'Déclarations annuelles Pronovo/Viteos', 'unité native par indicateur', 'Mix déclaré et non production propre ; composantes absentes non imputées.'),
    'go': Dataset('07', 'simulated_coverage', 'Couverture GO fictive', 'Cinq univers fictifs de ventes et lots, 2027', 'MWh ; %', 'Aucun prix réel de GO ni annulation réelle ; excédents trimestriels non reportés.'),
    'go_quarters': Dataset('07', 'simulated_quarters', 'Allocation GO trimestrielle fictive', 'Trimestres 2027, par scénario indépendant', 'MWh ; %', 'Aucun excédent reporté entre trimestres ; pas une certification réglementaire.'),
    'transition': Dataset('07', 'transition_scenarios', 'Transition fictive', 'Quatre mix et volumes hypothétiques', 'MWh ; tonnes de CO₂ direct ; gCO₂/kWh', 'Attribution directe seulement, sans émissions physiques évitées ni coût inféré.'),
}


def digest_bytes(data):
    return sha256(data).hexdigest()


def contained_path(root, relative):
    """Refuser les chemins absolus, traversées et liens sortant du répertoire."""
    relative = Path(relative)
    if relative.is_absolute() or '..' in relative.parts:
        raise EvidenceError('Chemin de preuve hors contrat.')
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise EvidenceError('Chemin de preuve hors contrat.')
    return path


class Repository:
    datasets = DATASETS

    def __init__(self, root=ROOT, config_path=None):
        self.root = Path(root).resolve()
        try:
            raw = (config_path or self.root / 'config/dashboard_sources.json').read_bytes()
            config = json.loads(raw)
            if config['schema_version'] != 1 or set(config['sources']) != {'03', '04', '05', '06', '07'}:
                raise EvidenceError('Configuration de restitution non reconnue.')
            self.config_sha256 = digest_bytes(raw)
            self.sources = config['sources']
        except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise EvidenceError('Configuration locale absente ou invalide.') from exc

    def manifest(self, phase):
        try:
            source = self.sources[phase]
            run = contained_path(self.root, source['run'])
            if not run.is_relative_to((self.root / f'reports/phase{phase}').resolve()):
                raise EvidenceError('Lot hors phase autorisée.')
            raw = contained_path(run, 'manifest.json').read_bytes()
            if digest_bytes(raw) != source['manifest_sha256']:
                raise EvidenceError(f'Manifeste de phase {phase} altéré.')
            return run, json.loads(raw)
        except (OSError, KeyError, json.JSONDecodeError) as exc:
            raise EvidenceError(f'Lot canonique de phase {phase} indisponible.') from exc

    def evidence(self, key):
        if key not in self.datasets:
            raise EvidenceError('Table non autorisée dans le dashboard.')
        spec = self.datasets[key]
        run, manifest = self.manifest(spec.phase)
        relative = f'tables/{spec.table}.csv'
        try:
            raw = contained_path(run, relative).read_bytes()
            checksum = digest_bytes(raw)
            if checksum != manifest['artifacts'][relative]:
                raise EvidenceError(f'Table de preuve altérée : {spec.label}.')
            frame = pd.read_csv(BytesIO(raw), dtype=str, keep_default_na=False)
            expected = manifest['tables'][spec.table]
            if len(frame) != expected['rows'] or not set(expected['columns']).issubset(frame.columns):
                raise EvidenceError(f'Schéma ou nombre de lignes invalide : {spec.label}.')
            if any(name.startswith('__') for name in frame.columns):
                raise EvidenceError('Colonnes de traçabilité réservées.')
            frame.insert(0, '__source_record', range(1, len(frame) + 1))
            metadata = dict(dataset=key, label=spec.label, phase=spec.phase,
                            run=str(run.relative_to(self.root)), artifact=relative,
                            table_sha256=checksum, manifest_sha256=self.sources[spec.phase]['manifest_sha256'],
                            config_sha256=self.config_sha256, scope=spec.scope, unit=spec.unit,
                            limitation=spec.limitation, distribution='local_only_rights_to_confirm')
            return frame, metadata
        except (OSError, KeyError, pd.errors.ParserError, UnicodeError) as exc:
            raise EvidenceError(f'Table de preuve indisponible : {spec.label}.') from exc

    def table(self, key):
        return self.evidence(key)[0]


def numbers(frame, *columns):
    """Copie numérique pour calcul/graphique ; texte exact conservé à l’export."""
    result = frame.copy()
    for column in columns:
        try:
            result[column] = pd.to_numeric(result[column].replace('', np.nan), errors='raise')
        except (KeyError, ValueError, TypeError) as exc:
            raise EvidenceError(f'Colonne numérique invalide : {column}.') from exc
        if np.isinf(result[column]).any():
            raise EvidenceError(f'Valeur non finie : {column}.')
    return result


def select(frame, *, equals=None, date_column=None, start=None, end=None):
    """Filtrage inclusif sans agrégation ni transformation des observations."""
    selected = frame.copy()
    for column, value in (equals or {}).items():
        if column not in selected:
            raise EvidenceError('Filtre de colonne non autorisé.')
        selected = selected[selected[column].astype(str) == str(value)]
    if date_column:
        try:
            dates = pd.to_datetime(selected[date_column], errors='raise')
            if getattr(dates.dt, 'tz', None) is not None:
                if start is not None and pd.Timestamp(start).tzinfo is None:
                    start = pd.Timestamp(start).tz_localize('UTC')
                if end is not None and pd.Timestamp(end).tzinfo is None:
                    end = pd.Timestamp(end).tz_localize('UTC') + pd.Timedelta(days=1) - pd.Timedelta(nanoseconds=1)
            if start is not None:
                selected = selected[dates >= pd.Timestamp(start)]
                dates = dates.loc[selected.index]
            if end is not None:
                selected = selected[dates <= pd.Timestamp(end)]
            if start is not None and end is not None and pd.Timestamp(start) > pd.Timestamp(end):
                raise EvidenceError('La date de début dépasse la date de fin.')
        except (KeyError, ValueError) as exc:
            raise EvidenceError('Période de sélection invalide.') from exc
    return selected.reset_index(drop=True)


def position_totals(frame):
    """Soldes bruts séparés ; taux pondéré par le besoin de la sélection."""
    data = numbers(frame, 'demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh')
    totals = {name: data[name].sum(min_count=1) for name in
              ('demand_mwh', 'fixed_mwh', 'short_mwh', 'long_mwh', 'open_mwh')}
    totals['coverage_pct'] = 100 * totals['fixed_mwh'] / totals['demand_mwh'] if totals['demand_mwh'] > 0 else None
    return totals


def forecast_scores(frame):
    from scripts.forecasting.metrics import interval_metrics, point_metrics
    data = numbers(frame, 'actual_mwh', 'predicted_mwh', 'lower_90_mwh', 'upper_90_mwh')
    if data.empty:
        return {}
    scores = point_metrics(data.actual_mwh, data.predicted_mwh)
    scores.update(interval_metrics(data.actual_mwh, data.lower_90_mwh, data.upper_90_mwh, .90))
    return scores
