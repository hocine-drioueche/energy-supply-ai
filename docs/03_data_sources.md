# Catalogue des sources — phase 01

Inventaire local du 10 décembre 2026. La cible 2015–2026 s’évalue série par série. Le nombre de fichiers comprend les documents techniques. Un répertoire vide peut correspondre à un service interrogé par API. Les fiches donnent la couverture détaillée et les limites de réutilisation.

| Famille et fiche | Chemin sous data/raw (fichiers) | Produit et grain | Évaluation pour les modules |
|---|---|---|---|
| [SRC-01 Viteos](audit/SRC-01_viteos_documents.md) | viteos/reports et documentation (19) | Rapports annuels, notices par édition | M05/M08, agrégats de contexte et citation par page |
| [SRC-02 Tarifs Viteos](audit/SRC-02_viteos_tarifs.md) | viteos/tariffs (29) | PDF par produit, profil et date d’effet | M06, contrôle sur échantillon, versions infra-annuelles |
| [SRC-03 Swissgrid](audit/SRC-03_swissgrid.md) | swissgrid (13) | XLS/XLSX par année, énergie au quart d’heure | M02/M04, 12 millésimes, doublon logique 2015 et 2026 partiel |
| [SRC-04 ENTSO-E](audit/SRC-04_entsoe.md) | entsoe (0) | XML par zone, document, processus et période | M02–M05, qualification par produit dans la fiche |
| [SRC-05 Statistiques OFEN](audit/SRC-05_ofen_statistics.md) | ofen/statistics (3) | Tableaux énergétiques annuels et gaz mensuel | M01/M03/M07, 22 tableaux prioritaires, PCI/PCS à contrôler |
| [SRC-06 Dashboard OFEN](audit/SRC-06_ofen_energy_dashboard.md) | ofen/energy_dashboard (9) | CSV par flux, zone, jour ou mois | M03/M04, séparer observations, estimations et prévisions |
| [SRC-07 Prix de référence OFEN](audit/SRC-07_ofen_reference_prices.md) | ofen/reference_prices (3) | Prix et volumes mensuels/trimestriels par filière | M03/M07, référence pondérée, disponibilité décalée |
| [SRC-08 MétéoSuisse](audit/SRC-08_meteosuisse.md) | meteosuisse (5) | Stations NEU/CDF/BRL, observations horaires et complément quotidien | M02, lacunes structurelles et contrôles physiques |
| [SRC-09 Open-Meteo](audit/SRC-09_open_meteo.md) | open_meteo (0) | Prévision par lieu, exécution et échéance | M02/M04, test ponctuel, profondeur des archives ouverte |
| [SRC-10 Pronovo](audit/SRC-10_pronovo.md) | pronovo (12) | GO par cohorte, mix fournisseurs, facteurs et guides | M07/M08, corrections et règles selon année de livraison |
| [SRC-11 World Bank](audit/SRC-11_world_bank.md) | world_bank (3) | Pink Sheet mensuelle, deux classeurs et bulletin | M03/M05, prix et indices, compositions et révisions par édition |
| [SRC-12 Investing / TTF](audit/SRC-12_investing.md) | investing (3) | Historiques exportés, fréquences propres à chaque fichier | M03/M05, identité contractuelle à confirmer, usage local |
| [SRC-13 BNS](audit/SRC-13_snb.md) | snb (5) | Cube devkum mensuel CSV/XLSX | M03/M05, six séries prioritaires, moyenne, clôture ou terme |
| [SRC-14 BCE](audit/SRC-14_ecb.md) | ecb (2) | EXR quotidien, CHF/EUR et USD/EUR | M03/M05, référence indicative, calendrier ouvré |
| [SRC-15 OFS](audit/SRC-15_ofs.md) | ofs (9) | Quatre classeurs IPC et cinq documents API | M03/M06/M08, bases, périodes, niveaux et contributions distincts |

[Manifeste des fichiers](../reports/audit/phase01/raw_manifest.csv) · [Dictionnaire](04_data_dictionary.md) · [Droits et restrictions](05_project_limitations.md)
