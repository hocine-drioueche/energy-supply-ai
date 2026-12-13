# SRC-08 — MeteoSuisse

## Identification
- Producteur : MeteoSuisse
- Reseau principal : SwissMetNet (SMN)
- Reseau complementaire : NBCN
- Source : https://www.meteosuisse.admin.ch/
- API : https://data.geo.admin.ch/api/stac/v1/
- Collection : ch.meteoschweiz.ogd-smn
- Authentification : aucune pour le script actuel
- Statut : audit preliminaire termine
- Date audit : 2026-12-09

## Inventaire
- 5 fichiers CSV
- Volume approximatif : 26 Mo
- 1 script Python d'acquisition

### Observations
- meteosuisse_horaire_2015_present_utc.csv
- ogd-nbcn_cdf_d_historical.csv

### Metadonnees
- ogd-smn_meta_stations.csv
- ogd-smn_meta_parameters.csv
- ogd-smn_meta_datainventory.csv

### Script
- scripts/ingestion/download_meteosuisse.py

## Stations

| Code | Station | Canton | Altitude m | Latitude | Longitude |
|---|---|---|---:|---:|---:|
| NEU | Neuchatel | NE | 485 | 47.000067 | 6.953297 |
| CDF | La Chaux-de-Fonds | NE | 1017 | 47.082947 | 6.792314 |
| BRL | La Brevine | NE | 1050 | 46.983844 | 6.610297 |

## Base horaire
- Debut : 2015-01-01 00:00 UTC
- Fin : 2026-12-08 11:00 UTC
- Frequence : horaire
- Observations : 313821
- Observations attendues : 313884
- Colonnes : 12
- Variables meteorologiques : 10
- Couverture globale : 99.9799 %
- Cle : station + timestamp
- Fuseau de stockage : UTC
- Fuseau de restitution : Europe/Zurich

## Couverture par station

| Station | Observations | Heures manquantes | Couverture |
|---|---:|---:|---:|
| NEU | 104565 | 63 | 99.9398 % |
| CDF | 104628 | 0 | 100 % |
| BRL | 104628 | 0 | 100 % |

## Dictionnaire des variables

| Code | Variable | Unite | Agregation horaire |
|---|---|---|---|
| tre200h0 | temperature_C | deg C | Moyenne |
| ure200h0 | humidite_pct | % | Moyenne |
| gre000h0 | rayonnement_Wm2 | W/m2 | Moyenne |
| fkl010h0 | vent_ms | m/s | Moyenne |
| rre150h0 | precipitations_mm | mm | Somme |
| sre000h0 | ensoleillement_min | min | Somme |
| prestah0 | pression_hPa | hPa | Moyenne QFE |
| dkl010h0 | direction_vent_deg | deg | Moyenne |
| fkl010h1 | rafales_ms | m/s | Maximum |
| tde200h0 | point_rosee_C | deg C | Moyenne |

## Qualite des donnees
- Aucune erreur de lecture
- Aucune date invalide
- Aucun doublon station/date
- Aucune station manquante
- Aucun horodatage hors grille horaire
- Aucune valeur non numerique ou infinie
- Temperature complete parmi les lignes presentes
- Pression complete parmi les lignes presentes
- 8 controles physiques sur 9 sans anomalie
- 2 points de rosee superieurs a la temperature + 0.1 C
- Aucune correction automatique

## Anomalies et disponibilite

### Neuchatel
- 63 heures consecutives manquantes
- Debut : 2026-11-27 21:00 UTC
- Fin : 2026-11-30 11:00 UTC
- Cause non confirmee
- Vent et rafales : valeurs manquantes notamment en 2023

### La Chaux-de-Fonds
- Couverture temporelle complete
- Vent et rafales : valeurs manquantes notamment en 2019

### La Brevine
- Ensoleillement : 69178 valeurs manquantes
- Proportion : 66.118 %
- Disponibilite officielle depuis le 22.11.2022 a 10:00
- Absence historique structurelle confirmee
- Rayonnement : 275 valeurs manquantes
- Rayonnement manquant notamment en 2017 et 2018

## Historique climatique NBCN
- Station : CDF
- Debut : 1901-01-01
- Fin : 2025-12-31
- Frequence : journaliere
- Observations : 45656
- Colonnes originales : 8
- Variables climatiques : 6
- Aucun jour manquant
- Aucun doublon de cle
- Aucune date invalide
- ths200dx : 21184 valeurs manquantes
- th91dxdv : 21184 valeurs manquantes
- Definitions exactes des parametres NBCN a confirmer
- Usage complementaire : climatologie et stress tests

## Audit du script d'acquisition
Points positifs :
- API STAC
- Timeouts HTTP
- Verification des reponses HTTP
- Selection des archives horaires
- Conversion des horodatages en UTC
- Harmonisation des variables

Ameliorations prevues en phase 02 :
- Retry avec backoff
- Acquisition incrementale
- Priorite explicite des versions de fichiers
- Controle des dates rejetees
- Journalisation structuree
- Controle des stations attendues
- Sauvegarde atomique
- Manifestes et checksums
- Tests automatises
- Conservation des versions sources

## Regles de traitement
- Conserver les donnees brutes intactes
- Ne pas imputer les absences structurelles
- Distinguer heures absentes et cellules manquantes
- Utiliser une moyenne circulaire pour la direction du vent
- Distinguer sommes, moyennes et maxima
- Ne pas confondre pression QFE et pression au niveau marin
- Ne pas imposer une ponderation arbitraire des stations
- Distinguer observations et previsions meteorologiques
- Eviter le data leakage dans les backtests
- Documenter les dates de disponibilite des observations

## Indicateurs et features envisages
- Temperature horaire et journaliere
- HDD et CDD
- Temperature retardee
- Moyennes mobiles causales
- Rayonnement solaire
- Humidite et point de rosee
- Vent et rafales
- Interactions temperature/calendrier
- Anomalies climatiques
- Scenarios de froid et de chaleur

## Modules concernes
- M01 : Energy Data Management
- M02 : Forecasting
- M03 : Market Intelligence
- M04 : Short-Term Operations
- M05 : Portfolio and Risk
- M07 : Green Energy and Certificates
- M08 : AI Energy Copilot

## Rapports techniques
Repertoire : reports/audit/meteosuisse/

- file_inventory.csv
- station_coverage.csv
- variable_quality.csv
- annual_quality.csv
- missing_hours.csv
- selected_stations.csv
- selected_parameters.csv
- parameter_availability.csv
- daily_quality.csv
- physical_checks.csv
- flag_dewpoint_above_temperature.csv
- errors.json

## Reutilisation
- Donnees issues des services Open Data MeteoSuisse
- Attribution du producteur a conserver
- Conditions exactes de redistribution a confirmer
- Projet GitHub prive

## Conclusion
Source retenue pour le projet EnergySupply AI.
Base horaire prioritaire pour la modelisation energetique.
Historique NBCN complementaire pour les analyses climatiques.
Aucune modification des donnees brutes pendant cet audit.
