# Méthodologie

Les unités, périmètres et clés de série sont définis dans le [dictionnaire](04_data_dictionary.md). Les contrôles temporels, statistiques et de traçabilité suivent le [référentiel qualité](handover/QUALITY_STANDARDS.md). Pour une exception spécifique à une série, consulter la fiche source avant agrégation, imputation ou comparaison.

## Analyse exploratoire de phase 03

La fenêtre détaillée est 2015–2024, intersectée avec la couverture de chaque série. Les agrégations civiles utilisent Europe/Zurich et les durées réelles de 23/24/25 heures. Sommer les énergies en kWh puis convertir en MWh ; calculer une puissance moyenne par énergie divisée par durée. Une absence de créneau et une cellule absente sont distinctes et rendent l’agrégat concerné incomplet.

Les retards et variations sont alignés sur un calendrier régulier : aucune variation ne traverse silencieusement une lacune. Les prix spot non positifs sont conservés et analysés en variations absolues, sans rendement logarithmique du spot. Le contexte gaz européen est limité au régime de référence TTF à partir d’avril 2015 ; monnaies et unités ne sont pas fusionnées. Le changement de méthode BNS reste visible et la première variation qui le traverse est exclue.

Les corrélations indiquent effectifs et sous-périodes. Les associations météo sont comparées en niveaux, différences quotidiennes et après centrage par année/mois/jour de semaine. Les premières différences mensuelles n’éliminent pas nécessairement les effets saisonniers communs. Aucun résultat n’est interprété comme causal ou prédictif hors échantillon.

Les signalements MAD utilisent une référence mois/jour de semaine apprise sur 2015–2022, avec au moins 20 observations et une MAD strictement positive. Un seuil descriptif de six écarts robustes ne certifie pas une anomalie : aucune ligne n’est exclue. Les calendriers de jours fériés restent à qualifier.

La préparation de modélisation réserve 2025 aux évaluations ultérieures, avec la réserve qu’il a déjà été exposé aux audits descriptifs. Aucun modèle ni score de test n’est calculé en phase 03. Les expériences opérationnelles exigent une sélection des éditions à l’instant de décision ; à défaut, elles restent explicitement rétrospectives. [Protocole proposé](handover/PHASE_04_PREPARATION.md)
