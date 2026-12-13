# SRC-07 — Prix de marché de référence OFEN

## Identification
- Producteur : OFEN
- Source : https://www.bfe.admin.ch/fr/prix-de-marche-de-reference
- Périmètre : marché suisse
- Référence réglementaire : art. 15 OEneR
- Statut : audit préliminaire terminé

## Fichiers
- ogd60_rmp_monatspreise.csv
- ogd60_rmp_quartalspreise.csv
- 11515-rapport_rmp_FR.pdf

## Structure
- Série mensuelle : 39 observations
- Série trimestrielle : 13 observations
- 11 variables par fichier CSV
- Rapport méthodologique du 13 octobre 2026

## Couverture
- Mensuelle : juillet 2023 à septembre 2026
- Trimestrielle : T3 2023 à T3 2026, à confirmer

## Technologies
- Photovoltaïque
- Hydroélectricité
- Eolien
- Biomasse

## Unités
- Prix : CHF/MWh hors TVA
- Volume : MWh
- Durée : jours

## Méthodologie
Prix de référence = somme(prix * volume) / somme(volume)

Les prix day-ahead suisses sont pondérés par les volumes
effectivement injectés au quart d'heure, pour chaque
technologie concernée.

Depuis janvier 2026, le prix trimestriel sert également
de référence nationale dans les conditions prévues
par l'article 15 LEne.

## Publication
- Publication trimestrielle
- Au plus tard 10 jours ouvrables après la fin du trimestre
- Heure de publication : 12h00
- Formats XML et CSV disponibles sur I14Y

## Qualité et limites
- Aucun doublon identifié
- Aucune valeur manquante identifiée
- Vérifier la cohérence des agrégations trimestrielles
- Ne pas confondre prix de référence et prix Baseload
- Ne pas confondre prix de référence et prix des GO
- Respecter les dates de publication dans les backtests

## Indicateurs envisagés
- Capture Price
- Capture Rate
- Valorisation de la production
- Risque de profil
- Cannibalisation des prix photovoltaïques

## Modules concernés
M03, M05, M06, M07, M08

## Réutilisation
- Accès public
- Droits de redistribution non confirmés
- API CKAN inaccessible : HTTP 403
- Projet GitHub privé
