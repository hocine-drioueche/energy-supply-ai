# SRC-03 — Swissgrid

## 1. Identification

- Producteur : Swissgrid SA
- Source : Energy Statistic Switzerland
- URL : https://www.swissgrid.ch/en/home/customers/topics/energy-data-ch.html
- Domaine : electricite
- Formats : XLS et XLSX
- Granularite : 15 minutes
- Feuille principale : Zeitreihen0h15
- Acces : public
- Licence de redistribution : a confirmer

## 2. Inventaire

- 13 fichiers physiques
- 12 fichiers canoniques
- Deux fichiers 2015 identiques sur les valeurs
  analysees de toutes les feuilles
- Conservation des fichiers bruts
- Exclusion du doublon logique 2015 (1)
- Periode : janvier 2015 a octobre 2026
- 414912 observations
- 65 colonnes
- 1 variable temporelle
- 60 variables energetiques
- 4 variables de prix

## 3. Qualite des donnees

- Valeurs numeriques analysees : 26554368
- Valeurs manquantes : 0
- Valeurs non numeriques : 0
- Valeurs infinies : 0
- Dates invalides : 0
- Lignes identiques : 0
- Variables constantes sur une annee : 0
- Differences textuelles de schema : 0

## 4. Normalisation temporelle

Fuseau source retenu : Europe/Zurich.
Fuseau de stockage cible : UTC.

- 2015-2020 : fin d'intervalle avec convention
  particuliere lors du passage a l'heure d'hiver.
- 2021-2024 : fin d'intervalle.
- Depuis 2025 : debut d'intervalle, confirme
  dans la feuille Einstellungen du classeur 2025.

La grille UTC candidate a ete confrontee
aux horodatages originaux.

- Ecarts historiques expliques : 6
- Ecarts inexpliques : 0
- Doublons UTC reconstruits : 0
- Intervalles UTC anormaux : 0

Debut UTC : 2014-12-31 23:00:00
Fin UTC : 2026-10-31 22:45:00

La fonction definitive de normalisation sera
implementee et testee en phase Data Engineering.

## 5. Variables prioritaires

| Colonne | Variable | Unite |
|---|---|---|
| C1 | Consommation finale CH | kWh |
| C2 | Production CH | kWh |
| C3 | Consommation totale CH | kWh |
| C19 | Importations CH | kWh |
| C20 | Exportations CH | kWh |
| C35 | Production Neuchatel | kWh |
| C36 | Consommation Neuchatel | kWh |

Les volumes energetiques correspondent
a des intervalles de 15 minutes.

## 6. Anomalies et particularites

- C7 et C9 : valeurs negatives coherentes
  avec le sens des energies de reglage.
- C21 a C24 : prix negatifs et extremes
  a examiner lors de l'analyse exploratoire.
- C47 : une valeur negative en 2019.
- C47 : production des cantons AI et AR.
- Valeur minimale C47 : -993.683 kWh.
- Proportions importantes de zeros dans
  certaines variables de reglage et de flux.

Aucune suppression, correction ou imputation
automatique a ce stade.

## 7. Utilisation dans EnergySupply AI

- M01 : Energy Data Management
- M02 : Forecasting
- M03 : Market Intelligence
- M04 : Short-Term Operations
- M05 : Portfolio and Risk Management
- M07 : Green Energy and Certificates
- M08 : AI Energy Copilot

## 8. Limites

- Les donnees cantonales ne correspondent pas
  directement au portefeuille de Viteos.
- L'annee 2026 est incomplete.
- Les donnees historiques peuvent etre revisees.
- La disponibilite effective des observations
  a la date de prevision doit etre consideree.
- Les definitions et perimetres de mesure
  doivent etre respectes.
- Les prix de reglage ne sont pas des prix
  spot day-ahead.
- Les droits de redistribution restent
  a confirmer.
- Les anomalies metier seront approfondies
  en phase Data Engineering et EDA.

## 9. Rapports techniques

- reports/audit/swissgrid/annual_summary.csv
- reports/audit/swissgrid/variable_quality.csv
- reports/audit/swissgrid/schema_inventory.csv

Moteur de lecture : python-calamine 0.10.0.
Duree observee de l'audit consolide : 50 secondes.

## 10. Conclusion

Source exploitable pour le projet,
avec reserves documentees.

Audit structurel termine.
Validation metier approfondie reportee
aux phases Data Engineering et EDA.
