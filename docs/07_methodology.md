# Méthodologie

Les unités, périmètres et clés de série sont définis dans le [dictionnaire](04_data_dictionary.md). Les contrôles temporels, statistiques et de traçabilité suivent le [référentiel qualité](handover/QUALITY_STANDARDS.md). Pour une exception spécifique à une série, consulter la fiche source avant agrégation, imputation ou comparaison.

## Analyse exploratoire de phase 03

La fenêtre détaillée est 2015–2024, intersectée avec la couverture de chaque série. Les agrégations civiles utilisent Europe/Zurich et les durées réelles de 23/24/25 heures. Sommer les énergies en kWh puis convertir en MWh ; calculer une puissance moyenne par énergie divisée par durée. Une absence de créneau et une cellule absente sont distinctes et rendent l’agrégat concerné incomplet.

Les retards et variations sont alignés sur un calendrier régulier : aucune variation ne traverse silencieusement une lacune. Les prix spot non positifs sont conservés et analysés en variations absolues, sans rendement logarithmique du spot. Le contexte gaz européen est limité au régime de référence TTF à partir d’avril 2015 ; monnaies et unités ne sont pas fusionnées. Le changement de méthode BNS reste visible et la première variation qui le traverse est exclue.

Les corrélations indiquent effectifs et sous-périodes. Les associations météo sont comparées en niveaux, différences quotidiennes et après centrage par année/mois/jour de semaine. Les premières différences mensuelles n’éliminent pas nécessairement les effets saisonniers communs. Aucun résultat n’est interprété comme causal ou prédictif hors échantillon.

Les signalements MAD utilisent une référence mois/jour de semaine apprise sur 2015–2022, avec au moins 20 observations et une MAD strictement positive. Un seuil descriptif de six écarts robustes ne certifie pas une anomalie : aucune ligne n’est exclue. Les calendriers de jours fériés restent à qualifier.

La préparation de modélisation réserve 2025 aux évaluations ultérieures, avec la réserve qu’il a déjà été exposé aux audits descriptifs. Aucun modèle ni score de test n’est calculé en phase 03. Les expériences opérationnelles exigent une sélection des éditions à l’instant de décision ; à défaut, elles restent explicitement rétrospectives. [Protocole proposé](handover/PHASE_04_PREPARATION.md)

## Modélisation rétrospective de phase 04

La décision est fixée à minuit Europe/Zurich, H jours civils avant la livraison, avec H=1/2/7. Le dernier jour complet disponible selon cette convention est J−H−1. Les retards hebdomadaires sont les multiples de sept strictement supérieurs à H : à H=7, la référence utilise J−14. La disponibilité réelle des sources reste à prouver ; ce sont des expériences rétrospectives.

La sélection de sept recettes utilise des origines trimestrielles croissantes de 2023 à juin 2024. Les scores ne portent que sur des dates communes. Pour chaque horizon, les étiquettes de sélection se terminent avant la première décision du calibrage. Le modèle choisi est ajusté à cette frontière, puis gelé pendant le calibrage et les évaluations 2025/2026. La médiane d’imputation météo, ses indicateurs d’absence et la standardisation Ridge sont appris sur entraînement seulement ; les cibles et retards de charge manquants ne sont pas imputés.

Le calibrage est indépendant de la sélection, de juillet à décembre 2024, avec fin purgée avant la première décision du test : 183, 182 et 177 résidus à H=1, 2 et 7. Pour n résidus absolus de puissance et un niveau p, utiliser le rang `ceil((n+1)*p)` dans les valeurs triées ; refuser un rang supérieur à n. Reconversion de la largeur en MWh selon la durée cible, borne basse limitée à zéro. Les intervalles sont mesurés par couverture, largeur et score d’intervalle. La dépendance temporelle ne permet pas de revendiquer une garantie universelle de couverture.

MAE, RMSE et biais sont calculés en MWh/jour ; biais = prévu − réalisé. WAPE = somme des erreurs absolues / somme des énergies réalisées en valeur absolue, indéfini si le dénominateur est nul. Aucun choix n’est corrigé après consultation de 2025. Les valeurs passées du test peuvent alimenter les retards aux émissions suivantes, mais ni les paramètres ni le calibrage ne sont réajustés. Les sous-couvertures observées sont conservées et interdisent une qualification opérationnelle des intervalles livrés.

La surveillance rétrospective utilise des fenêtres complètes de 28 jours et des seuils définis avant les résultats. Le PSI est calculé dans des classes de quantiles d’entraînement, avec une référence du même mois civil et pseudo-comptes de 0,5 ; il est descriptif, sans garantie de faux positifs séquentiels. Le réentraînement produit des candidats séparés, sans promotion et sans performance future déduite des scores de calibrage. [Protocole et résultats](handover/PHASE_04_COMPLETION_REPORT.md)
