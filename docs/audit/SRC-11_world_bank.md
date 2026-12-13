# SRC-11 — World Bank Commodity Price Data (Pink Sheet)

## 1. Identification

- Producteur : World Bank — Prospects Group
- Source : Commodity Markets / Pink Sheet
- Identifiant : SRC-11
- Nature : prix internationaux des matières premières et indices
- Couverture géographique : internationale
- Fréquence : mensuelle
- Format : XLSX et PDF
- Authentification : aucune pour le téléchargement testé
- Statut : audit numérique terminé, réserves documentées

### Sources officielles

- https://www.worldbank.org/en/research/commodity-markets
- https://www.worldbank.org/ext/en/legal/terms-conditions/datasets

## 2. Inventaire des fichiers bruts

Répertoire : data/raw/world_bank/

| Fichier | Taille en octets |
|---|---:|
| CMO-Historical-Data-Monthly.xlsx | 778415 |
| CMO-Historical-Data-Monthly_2026-12.xlsx | 588632 |
| documentation/CMO-Pink-Sheet-December-2026.pdf | 261183 |

Volume total : 1628230 octets.

### Version historique

- Dernière observation : décembre 2025
- SHA256 :
  83a320affafc83512d4af4c7198af6ce086326c8b6923d9f64dd905172f86290

### Version actualisée

- Publication : 2 décembre 2026
- Téléchargement : 9 décembre 2026
- Dernière observation : novembre 2026
- HTTP : 200
- SHA256 :
  d7a0549513bec7dc4e3d86973f9ff723082cfd045b2c4a3283b6a4088ecc4e14

### Documentation

Le bulletin Pink Sheet de décembre 2026 comporte trois pages.
Il documente les prix, les références méthodologiques et
plusieurs modifications historiques.

Les deux versions XLSX sont conservées sans écrasement.

## 3. Structure des données

| Feuille | Version historique | Version actualisée |
|---|---:|---:|
| Monthly Prices | 792 x 71 | 803 x 71 |
| Monthly Indices | 792 x 16 | 803 x 16 |
| Description | Métadonnées | Métadonnées |
| Index Weights | Pondérations | Pondérations |
| Mismatch Details | Absente | Présente |

Les dimensions des feuilles de données excluent les en-têtes
et la colonne temporelle.

La feuille AFOSHEET vide de l'ancienne version est absente
de la nouvelle version.

La feuille Mismatch Details documente des différences entre
deux ensembles de données. Le fichier de comparaison utilisé
par le fournisseur n'a pas été identifié avec certitude.

Total : 87 séries, dont 71 séries de prix et 16 indices.

## 4. Couverture temporelle

- Version historique : janvier 1960 à décembre 2025.
- Version actualisée : janvier 1960 à novembre 2026.
- Mois communs : 792.
- Nouveaux mois : 11.
- Mois supprimés : 0.
- Séries ajoutées : 0.
- Séries supprimées : 0.
- Doublons temporels : 0.
- Ruptures de continuité mensuelle : 0.

Les dates sources sont représentées sous la forme YYYY M MM,
sans espaces, par exemple 2026M11.

La date normalisée correspond au premier jour du mois.
Elle ne représente pas la date de publication.

## 5. Variables énergétiques candidates

| Série | Unité | Utilisation |
|---|---|---|
| Crude oil, average | USD/baril | Contexte pétrolier |
| Crude oil, Brent | USD/baril | Benchmark pétrolier |
| Crude oil, Dubai | USD/baril | Benchmark international |
| Crude oil, WTI | USD/baril | Benchmark américain |
| Coal, Australian | USD/tonne métrique | Variable explicative candidate |
| Coal, South African ** | USD/tonne métrique | Variable explicative candidate |
| Natural gas, US | USD/MMBtu | Henry Hub |
| Natural gas, Europe | USD/MMBtu | Référence TTF depuis avril 2015 |
| Liquefied natural gas, Japan | USD/MMBtu | Benchmark GNL asiatique |
| Natural gas index | Base 2010 = 100 | Indicateur gazier |
| Energy | Base 2010 = 100 | Indicateur énergétique global |

Les 87 séries originales restent conservées.

La sélection définitive des variables explicatives sera
réalisée pendant les phases EDA et Forecasting.

## 6. Définitions et méthodologie

### Gaz européen

La référence TTF est utilisée depuis avril 2015.

Les périodes antérieures reposent sur des références
différentes, notamment des prix d'importation et des prix spot.

La maturité exacte du produit TTF et les modalités détaillées
d'agrégation restent à préciser.

Période utilisant la référence TTF :

- Ancienne version : avril 2015 à décembre 2025, 129 mois.
- Nouvelle version : avril 2015 à novembre 2026, 140 mois.

### Gaz américain

Référence Henry Hub spot.

### GNL japonais

Prix d'importation CIF.

Les deux derniers mois peuvent être estimés puis révisés.

### Pétrole

Le prix moyen correspond à une moyenne des références
Brent, Dubai et WTI.

### Charbon

Les références et spécifications ont évolué historiquement.

Le charbon australien utilise notamment une référence
futures depuis février 2022.

Certaines observations du charbon sud-africain sont estimées.

Ces changements doivent être documentés avant modélisation.

### Indices

L'indice gaz intègre les marchés européen, américain
et japonais.

Les pondérations individuelles exactes de ces trois marchés
n'ont pas été établies pendant cet audit.

Pondérations internes de l'indice Energy :

- Pétrole : 84.570830 %
- Gaz naturel : 10.771752 %
- Charbon : 4.657419 %

Ces pondérations ne représentent pas le portefeuille Viteos.

## 7. Qualité de la version historique

| Indicateur | Résultat |
|---|---:|
| Valeurs attendues | 68904 |
| Valeurs numériques disponibles | 62499 |
| Valeurs manquantes | 6405 |
| Complétude globale | 90.70 % |
| Valeurs numériques invalides | 0 |
| Valeurs infinies | 0 |
| Valeurs négatives | 0 |
| Valeurs nulles | 0 |

Les onze séries énergétiques sélectionnées sont complètes
sur la période avril 2015 - décembre 2025.

Aucune imputation n'a été effectuée.

## 8. Qualité des nouvelles observations 2026

| Catégorie | Attendues | Disponibles | Manquantes |
|---|---:|---:|---:|
| Prix | 781 | 746 | 35 |
| Indices | 176 | 176 | 0 |
| Total | 957 | 922 | 35 |

Complétude globale des nouveaux mois : 96.34 %.

Les onze séries énergétiques sont complètes sur les
onze nouveaux mois.

Séries présentant des valeurs manquantes :

- Barley : 11.
- Sorghum : 11.
- Shrimps, Mexican : 11.
- Tobacco, US import u.v. : 2.

Aucune de ces séries ne fait partie du périmètre
énergétique prioritaire.

## 9. Statistiques descriptives historiques

Analyse effectuée sur dix séries de la feuille Monthly Prices,
entre avril 2015 et décembre 2025.

L'indice Energy de la feuille Monthly Indices n'est pas inclus
dans cette analyse descriptive approfondie.

- Observations mensuelles : 129.
- Variations logarithmiques mensuelles : 128.
- Complétude : 100 %.

### Gaz européen

- Minimum mensuel : environ 1.58 USD/MMBtu, mai 2020.
- Maximum mensuel : environ 70.04 USD/MMBtu, août 2022.
- Moyenne annuelle 2024 : environ 10.96 USD/MMBtu.
- Moyenne annuelle 2025 : environ 11.96 USD/MMBtu.
- Volatilité mensuelle : environ 16.52 %.
- Volatilité annualisée approximative : 57.24 %.

### Régimes historiques descriptifs

| Période | Mois | Prix moyen USD/MMBtu |
|---|---:|---:|
| Avril 2015 - décembre 2019 | 57 | 5.7761 |
| 2020 | 12 | 3.2420 |
| 2021-2022 | 24 | 28.2280 |
| 2023-2025 | 36 | 12.0124 |

Ces régimes sont définis a priori.
Ils ne constituent pas des ruptures structurelles
statistiquement démontrées.

### Corrélations avec le gaz européen

| Série | Niveaux | Variations logarithmiques |
|---|---:|---:|
| Indice gaz | 0.9923 | 0.7799 |
| Charbon australien | 0.9158 | 0.4595 |
| Charbon sud-africain | 0.8894 | 0.5222 |
| Gaz américain | 0.8385 | 0.2122 |
| GNL japonais | 0.8284 | 0.1086 |
| Brent | 0.7006 | 0.1539 |

Les corrélations ne démontrent ni causalité ni capacité
prédictive hors échantillon.

L'indice gaz contemporain contient une composante du prix
européen : risque de fuite de la variable cible.

### Saisonnalité

Analyse descriptive sur les années complètes 2016-2025.

Les valeurs extrêmes de 2022 influencent fortement
les moyennes mensuelles.

Une analyse STL et des tests complémentaires seront
réalisés pendant la phase EDA si nécessaire.

### Ecarts entre marchés

- Europe - USA : moyenne 8.34 USD/MMBtu.
- Europe - Japon : moyenne 0.18 USD/MMBtu.
- Ratio Europe / USA : moyenne 3.33.

Ces écarts ne représentent pas des profits d'arbitrage.

## 10. Actualisation du marché gazier en 2026

| Mois | Europe | USA | GNL Japon |
|---|---:|---:|---:|
| Janvier | 11.76 | 7.58 | 11.49 |
| Février | 11.24 | 3.61 | 11.32 |
| Mars | 17.91 | 3.06 | 11.42 |
| Avril | 15.41 | 2.77 | 15.65 |
| Mai | 16.17 | 2.93 | 12.88 |
| Juin | 15.17 | 3.15 | 11.79 |
| Juillet | 18.06 | 2.89 | 13.85 |
| Août | 21.11 | 2.77 | 15.27 |
| Septembre | 25.42 | 2.95 | 16.26 |
| Octobre | 28.50 | 2.96 | 16.20 |
| Novembre | 28.37 | 2.94 | 16.66 |

Unité : USD/MMBtu.

Gaz européen :

- Décembre 2025 : 9.48 USD/MMBtu.
- Novembre 2026 : 28.37 USD/MMBtu.
- Evolution : +199.2616 %.
- Moyenne janvier-novembre 2025 : 12.1873 USD/MMBtu.
- Moyenne janvier-novembre 2026 : 19.0109 USD/MMBtu.
- Evolution à période comparable : environ +56 %.

Les trois contrôles XLSX/PDF sur le gaz européen,
de septembre à novembre 2026, sont conformes.

Ce contrôle ne couvre pas toutes les séries du bulletin.

## 11. Comparaison des versions

| Type de différence | Prix | Indices | Total |
|---|---:|---:|---:|
| Différences numériques | 38176 | 12623 | 50799 |
| Manquantes devenues numériques | 14 | 0 | 14 |
| Numériques devenues manquantes | 0 | 0 | 0 |

La comparaison utilise une tolérance numérique de 1e-10.

Les 50799 différences ne constituent pas nécessairement
des corrections économiques.

### Classification des onze séries énergétiques

- Différences analysées : 5530.
- Compatibles avec un arrondi : 5526.
- Pourcentage compatible : 99.93 %.
- Révisions potentielles : 4.

Seuils de classification :

- Deux décimales : 0.005.
- Une décimale : 0.05.

Ces seuils reposent sur la précision apparente des valeurs
de la nouvelle version.

Une différence compatible avec un arrondi ne prouve pas
que celui-ci en est la seule cause.

### Révisions potentielles

| Série | Mois | Ancienne valeur | Nouvelle valeur |
|---|---|---:|---:|
| GNL Japon | 2024-12 | 12.760000 | 12.64 |
| GNL Japon | 2025-12 | 11.060695 | 11.32 |
| Indice gaz | 2024-12 | 111.227020 | 111.10 |
| Indice gaz | 2025-12 | 104.199933 | 104.40 |

La concordance temporelle des révisions est compatible
avec la composition de l'indice gaz.

Le lien causal exact et les pondérations individuelles
n'ont pas été vérifiés.

La classification détaillée des arrondis ne couvre pas
les 76 autres séries du classeur.

## 12. Anomalies et réserves

### WB-001 — Date de mise à jour incohérente

Dans l'ancienne version, certaines feuilles indiquent
janvier 2025 alors que les données vont jusqu'à décembre 2025
et que la description indique janvier 2026.

Cause probable : en-tête non actualisé.

Cette explication reste non confirmée.

### WB-002 — Prix du riz à zéro

Série : Rice, Thai 25%.

Quatre observations auparavant manquantes sont devenues
nulles entre mars et juin 2008.

Ces zéros sont économiquement suspects.

Traitement proposé :

- Conservation des valeurs originales.
- Indicateur suspicious_zero.
- Exclusion des transformations logarithmiques concernées
  tant que les valeurs ne sont pas validées.
- Aucune correction silencieuse.

Sur les 14 observations historiques devenues numériques,
10 sont positives et 4 sont des zéros suspects.

### WB-003 — Réduction apparente de précision

La version actualisée présente une précision numérique
inférieure pour de nombreuses séries historiques.

Les deux versions doivent rester disponibles.

Aucune fusion automatique n'a été effectuée.

### WB-004 — Révisions historiques potentielles

Quatre différences énergétiques dépassent les seuils
d'arrondi proposés.

Leur origine exacte reste à confirmer.

### WB-005 — Droits de réutilisation spécifiques

Les droits applicables aux séries issues de fournisseurs
tiers ne sont pas intégralement confirmés.

Le bulletin PDF comporte également la mention
Official Use Only malgré son accessibilité publique.

La redistribution doit faire l'objet d'une vérification.

## 13. Conditions de réutilisation

Les conditions générales World Bank prévoient une licence
CC BY 4.0 sous réserve des exceptions applicables et des
conditions propres aux fournisseurs tiers.

- Téléchargement public : confirmé.
- Analyse locale : envisagée selon les droits applicables.
- Attribution : à respecter.
- Stockage sur GitHub privé : prévu sous réserve des droits.
- Redistribution publique : non validée.
- Droits spécifiques Bloomberg et S&P Global : non confirmés.

Le caractère privé du dépôt ne dispense pas de respecter
les conditions de licence.

Les fichiers soumis à des restrictions devront faire
l'objet d'une décision avant publication ou redistribution.

## 14. Conversions et normalisation

Conversion énergétique :

USD/MWh = USD/MMBtu x 3.41214

Conversion monétaire :

CHF/MWh = USD/MWh x USD/CHF

Le taux USD/CHF devra être disponible à la date pertinente.

Les valeurs converties représentent des références de marché,
pas des coûts réels d'approvisionnement de Viteos.

## 15. Intégration dans EnergySupply AI

### M01 — Energy Data Management

- Ingestion mensuelle.
- Normalisation des unités et dates.
- Contrôles de qualité.
- Historisation des versions.
- Gestion des valeurs manquantes et révisions.
- Traçabilité des fichiers et empreintes SHA256.

### M02 — Forecasting

- Prévision mensuelle du marché gazier.
- Variables explicatives candidates.
- Analyse des retards temporels.
- Validation chronologique hors échantillon.
- Comparaison avec des modèles de référence simples.

La disponibilité réelle des variables doit être contrôlée.

Les données mensuelles ne doivent pas être transformées
en données quotidiennes artificiellement indépendantes.

### M03 — Market Intelligence

- Suivi des marchés internationaux.
- Comparaison TTF, Henry Hub et GNL japonais.
- Indicateurs de variation et de volatilité.
- Ecarts entre marchés.
- Analyse des périodes de tension.

### M05 — Portfolio & Risk

- Scénarios historiques de stress.
- Sensibilité des coûts aux prix énergétiques.
- Sensibilité au taux de change.
- Simulation de couvertures sur un portefeuille fictif.

Les volatilités calculées sur les moyennes mensuelles
ne sont pas des volatilités directement observées
sur des contrats futures négociables.

### M08 — AI Energy Copilot

- Interrogation des séries via des outils déterministes.
- Explication des évolutions historiques.
- Citation de la source et de sa version.
- Présentation des limites et indicateurs de qualité.

## 16. Architecture et stratégie de versionnement

Architecture proposée :

Bronze : fichiers originaux immuables.

Silver : observations normalisées, versionnées et contrôlées.

Gold : séries métier consolidées selon des règles validées.

Champs de traçabilité proposés :

- source_id
- series_id
- observation_month
- value
- unit
- published_at
- available_at
- ingested_at
- source_version
- source_sha256
- quality_flag
- revision_status

Les dates inconnues restent nulles.

La date d'observation ne doit pas être assimilée
à la date de disponibilité.

La conservation de deux versions ne suffit pas à reconstruire
l'intégralité des informations disponibles historiquement.

### Consolidation proposée

- Préserver la précision historique lorsque cela est justifié.
- Intégrer les révisions confirmées.
- Conserver les valeurs concurrentes en cas d'incertitude.
- Utiliser la version 2026 pour les nouveaux mois.
- Ne pas remplacer les valeurs manquantes par zéro.

La politique définitive sera validée en phase Data Engineering.

## 17. Automatisation future

Fréquence de publication : mensuelle.

Stratégie proposée :

- Vérification quotidienne pendant les sept premiers jours
  de chaque mois.
- Vérification périodique de rattrapage.
- Détection des nouvelles versions.
- Téléchargement HTTPS.
- Validation du format avant enregistrement.
- Calcul SHA256.
- Enregistrement atomique.
- Contrôles du schéma et de la qualité.
- Comparaison avec la version précédente.
- Journalisation et alertes.

Le téléchargement HTTP a été testé avec succès.

Le collecteur de production et sa planification
ne sont pas encore développés.

## 18. Rapports d'audit

Répertoire : reports/audit/world_bank/

Inventaire et qualité :

- duplicate_dates.csv
- invalid_dates.csv
- invalid_values.csv
- missing_months.csv
- sheet_inventory.csv
- sheet_previews.json
- temporal_quality.csv
- variable_quality.csv
- price_series_catalogue.csv
- series_description.csv
- index_weights_raw.csv

Statistiques descriptives :

- energy_descriptive_ttf_period.csv
- energy_return_statistics.csv
- energy_correlation_levels.csv
- energy_correlation_log_returns.csv
- gas_annual_statistics.csv
- gas_europe_seasonality.csv
- gas_market_spreads.csv
- gas_market_regimes.csv

Actualisation et révisions :

- download_metadata_2026-12.json
- version_comparison_summary.csv
- version_comparison_details.csv
- version_2026_quality.csv
- version_2026_new_observations.csv
- energy_revision_classification.csv
- energy_potential_revisions.csv

Total : 26 rapports.

Les rapports descriptifs historiques concernent
la version arrêtée à décembre 2025.

Ils ne doivent pas être présentés comme des statistiques
recalculées sur la version de novembre 2026.

## 19. Limites

- Données mensuelles, non intrajournalières.
- Références de marché internationales.
- Absence de portefeuille réel Viteos.
- Absence de contrats et coûts réels d'approvisionnement.
- Changements historiques de méthodologie.
- Révisions et précision numérique variables.
- Année 2026 incomplète.
- Historique des dates de disponibilité incomplet.
- Droits spécifiques de redistribution non confirmés.
- Capacité prédictive non évaluée.
- Risque de fuite temporelle et de la variable cible.

## 20. Conclusion

SRC-11 constitue une source pertinente pour l'analyse
des marchés énergétiques internationaux, la prévision
mensuelle et la simulation des risques d'approvisionnement.

L'audit numérique est terminé.

Les deux versions historiques sont conservées.
Les anomalies et réserves sont documentées.
Aucune imputation ni fusion des versions n'a été effectuée.

Source retenue pour la suite du projet, sous réserve
des contrôles et décisions de réutilisation documentés.

Statut : audit validé le 9 décembre 2026, avec réserves documentées.
