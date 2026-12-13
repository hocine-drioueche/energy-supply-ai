# SRC-06 — Energy Dashboard OFEN

## Identification
- Producteur : OFEN
- Source : https://energiedashboard.ch/dashboard
- Périmètre : Suisse et Europe
- Statut : audit préliminaire terminé

## Inventaire
- 9 fichiers CSV
- 69 588 observations
- Encodage UTF-8-SIG
- Séparateur : virgule

## Couverture temporelle
| Dataset | Début | Fin | Fréquence |
|---|---|---|---|
| Flux de gaz | 2022-12-01 | 2026-12-04 | Jour |
| Stockage gaz | 2011-01-01 | 2026-12-05 | Jour |
| Consommation estimée | 2026-12-01 | 2027-03-07 | Jour |
| Consommation observée | 2017-01-01 | 2026-10-31 | Jour |
| Production électrique | 2015-01-01 | 2026-12-16 | Jour |
| Prix spot Baseload | 2017-01-01 | 2026-12-06 | Jour |
| Echanges électriques | 2017-01-01 | 2026-12-05 | Jour |
| Prévisions électriques | 2022-09-01 | 2026-12-11 | Jour |
| Importations nettes gaz | 2000-01 | 2026-10 | Mois |

## Qualité
- Dates ISO : YYYY-MM-DD
- Aucune date ISO invalide
- Aucun doublon de clé identifié
- Un jour manquant dans les flux gaziers
- 11 valeurs manquantes de production hydraulique
- Deux flux gaziers négatifs Autriche-Suisse
- Six prix spot négatifs
- Un écart de bilan électrique de 35,50 GWh
  le 2026-12-05
- Autres écarts électriques : maximum 0,03 GWh

## Dates futures au 2026-12-09
- Consommation estimée : 88 observations
- Production électrique : 42 observations
- Prévisions électriques : 2 observations

## Règles de traitement
- Utiliser le format explicite %Y-%m-%d
- Ne pas utiliser dayfirst=True pour les dates ISO
- Conserver les données brutes intactes
- Ne pas supprimer automatiquement les valeurs négatives
- Ne pas imputer automatiquement les valeurs manquantes
- Distinguer observations, estimations et prévisions
- Vérifier les dates de disponibilité pour éviter le data leakage
- Conserver les soldes publiés et recalculés
- Ne pas additionner le stockage UE et celui de ses pays membres

## Rapports techniques
- reports/audit/ofen/csv_quality.csv
- reports/audit/ofen/date_validation.csv
- reports/audit/ofen/numeric_quality.csv
- reports/audit/ofen/missing_production.csv
- reports/audit/ofen/electricity_balance_anomalies.csv

## Modules concernés
M01, M02, M03, M04, M05, M07, M08

## Réutilisation
- Accès public
- Licences individuelles non confirmées
- API CKAN inaccessible : HTTP 403
- Projet GitHub privé
- Vérification des droits avant redistribution
