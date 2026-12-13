# SRC-09 — Open-Meteo

## Identification
- Producteur : Open-Meteo
- Source : https://open-meteo.com/
- Type : API REST JSON
- Perimetre : meteorologie historique et previsionnelle
- Date audit : 2026-12-09
- Statut : audit preliminaire termine
- Authentification : aucune pour le test realise

## API identifiees

| API | Utilisation | Statut |
|---|---|---|
| Forecast API | Previsions operationnelles | Testee |
| Historical Weather API | Reanalyses historiques | A tester |
| Historical Forecast API | Archives de previsions | A tester |
| Previous Runs API | Evaluation par echeance | A tester |
| Single Runs API | Reconstruction des previsions passees | A tester |

## Documentation
- https://open-meteo.com/en/docs
- https://open-meteo.com/en/docs/historical-weather-api
- https://open-meteo.com/en/docs/historical-forecast-api
- https://open-meteo.com/en/docs/previous-runs-api
- https://open-meteo.com/en/docs/single-runs-api

## Endpoint teste
https://api.open-meteo.com/v1/forecast

## Stations de reference

| Code | Latitude demandee | Longitude demandee | Altitude station m |
|---|---:|---:|---:|
| NEU | 47.000067 | 6.953297 | 485 |
| CDF | 47.082947 | 6.792314 | 1017 |
| BRL | 46.983844 | 6.610297 | 1050 |

## Coordonnees retournees

| Code | Latitude | Longitude | Altitude m |
|---|---:|---:|---:|
| NEU | 47.005096 | 6.948215 | 492 |
| CDF | 47.088505 | 6.8161845 | 1021 |
| BRL | 46.971718 | 6.610479 | 1050 |

Les points retournes correspondent a une grille meteorologique.
Ils ne constituent pas des stations physiques supplementaires.

## Resultats du test
- Requetes reussies : 3 sur 3
- Statuts HTTP : 200
- Horizon demande : 7 jours calendaires
- Frequence : horaire
- Lignes par station : 168
- Lignes totales : 504
- Colonnes : 13
- Variables meteorologiques : 12
- Cellules meteorologiques : 6048
- Valeurs manquantes : 0
- Doublons temporels : 0
- Fuseau retourne : GMT
- Debut : 2026-12-09 00:00 UTC
- Fin : 2026-12-15 23:00 UTC

Les premieres heures de la journee sont deja passees
au moment de la requete.
La couverture future effective est donc inferieure a 168 h.

## Dictionnaire des variables

| Variable API | Unite |
|---|---|
| temperature_2m | deg C |
| relative_humidity_2m | % |
| dew_point_2m | deg C |
| shortwave_radiation | W/m2 |
| wind_speed_10m | m/s |
| wind_direction_10m | deg |
| wind_gusts_10m | m/s |
| precipitation | mm |
| sunshine_duration | s |
| surface_pressure | hPa |
| cloud_cover | % |
| apparent_temperature | deg C |

## Harmonisation avec MeteoSuisse
- Convertir sunshine_duration de secondes en minutes
- Verifier les conventions temporelles des mesures
- Verifier la hauteur et la definition des mesures de vent
- Verifier les intervalles de cumul des precipitations
- Verifier les intervalles du rayonnement solaire
- Verifier la comparabilite des pressions
- Conserver les coordonnees demandees et retournees
- Mesurer les biais entre observations et previsions
- Ne pas confondre reanalyses, observations et previsions

## Schema temporel cible
- source_id
- station_id
- model_name
- run_at
- available_at
- valid_at
- ingested_at
- lead_time_hours
- data_type
- quality_flag

Ne pas inventer les horodatages de disponibilite.
Laisser les champs inconnus a null.
L'heure d'initialisation du modele ne garantit pas
la disponibilite publique immediate de sa prevision.

## Regles de backtesting
- Utiliser uniquement les informations disponibles
  a la date de decision
- Eviter les fuites temporelles
- Evaluer les performances par horizon de prevision
- Comparer les previsions aux observations MeteoSuisse
- Archiver les versions successives des previsions
- Verifier la profondeur historique des API

## Modules concernes
- M01 : Energy Data Management
- M02 : Forecasting
- M03 : Market Intelligence
- M04 : Short-Term Operations
- M05 : Portfolio and Risk
- M07 : Green Energy and Certificates
- M08 : AI Energy Copilot

## Dependances
- requests
- pandas

## Travaux prevus en phase 02
- Pipeline automatise
- Tests des API historiques
- Validation des schemas
- Gestion des erreurs HTTP et retry
- Historisation des previsions
- Controle des valeurs manquantes
- Stockage Parquet
- Journalisation
- Tests automatises
- Gestion des limites de requetes

## Limites et reutilisation
- Test ponctuel de connectivite uniquement
- Qualite predictive non encore evaluee
- Modele meteorologique non explicitement fixe
- Couverture historique des API non verifiee
- Conditions de reutilisation a confirmer
- Conditions commerciales et quotas a verifier
- Projet GitHub prive

## Conclusion
Source retenue pour les previsions meteorologiques
operationnelles du projet EnergySupply AI.
Complementaire aux observations historiques MeteoSuisse.
Aucun telechargement massif realise pendant cet audit.
