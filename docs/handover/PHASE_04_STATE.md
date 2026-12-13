# Phase 04 — Modélisation et prévisions

Le propriétaire autorise le 13 décembre 2026 l’exécution intégrale de la phase 04 sans validation intermédiaire. Les huit modules et les 69 exigences restent le périmètre de référence. La phase 05 et toute nouvelle publication Git restent distinctes.

## Protocole gelé avant évaluation

Les cibles sont l’énergie quotidienne du canton NE (C36) et la consommation finale du bloc suisse (C1), en MWh, sans assimilation à une consommation réelle de Viteos. Les modèles prédisent une puissance moyenne puis multiplient par les 23/24/25 heures du jour civil cible.

L’horizon vaut un, deux ou sept jours civils. L’instant de décision est minuit Europe/Zurich, H jours avant la livraison. Seules les journées terminées avant cet instant alimentent les variables : à H=1, le dernier jour complet est donc J−2, pas J−1. La disponibilité réelle historique demeure inconnue : il s’agit d’une convention rétrospective, pas d’une preuve d’exploitation en temps réel.

| Lot | Critère de livraison |
|---|---|
| Données et caractéristiques | Catalogue en lecture seule ; retards calendaires exacts, saisonnalité connue, météo observée retardée seulement ; pas d’imputation des cibles, traitement appris des seules absences météo. |
| Sélection | Origines trimestrielles croissantes de 2023 à juin 2024 ; comparer persistance, référence hebdomadaire, régressions Ridge et LightGBM, avec/sans météo retardée. Jeu de candidats fixé avant les scores. |
| Calibrage | Modèle choisi puis gelé avant juillet 2024. Intervalles 80/90/95 % calibrés sur juillet–décembre 2024 ; fin purgée pour que les résidus soient connus avant la première décision du test. |
| Test | Année 2025 avec modèle, prétraitement, recette et intervalles gelés. Les observations passées de 2025 peuvent devenir des retards aux décisions ultérieures, sans réajustement des paramètres. Test déjà exposé aux audits descriptifs, donc non totalement aveugle. |
| Surveillance | Scores et couverture 2026 partiel avec le même modèle gelé ; signaux de dérive, biais et qualité définis avant les résultats. Aucune action automatique de portefeuille. |
| Réentraînement contrôlé | Même recette choisie, nouveau candidat séparé, historique entraînement/calibrage distinct et versionné. Aucune promotion automatique ni performance future inventée. |
| Utilisation | Inférence reproductible depuis les versions locales. Refus du mode opérationnel lorsque disponibilité ou fraîcheur ne sont pas prouvées. |
| Recette | Tests anti-fuite, DST, métriques, intervalles, sérialisation, refus ; vérification indépendante des scores et rejeu des artefacts. |

Pour chaque horizon H, la sélection s’arrête avant `2024-07-01 − H jours` et le calibrage avant `2025-01-01 − H jours` : la journée précédente se termine au plus tard à l’instant de décision concerné. Les candidats sont sélectionnés sur MAE énergétique, jamais sur 2025 ou 2026.

Les importations nettes de gaz ne sont pas une cible de consommation finale : FOR-02 demeure conditionnel à la qualification d’une cible gazière. Les cotations Investing, prix A44, variables réalisées du jour cible et publications mensuelles non disponibles restent exclus. L’historique de runs météo est insuffisant pour tester une covariable météorologique future ; l’étude porte sur la météo passée.

## Livraison du 13 décembre 2026

Les lots sont terminés : sept recettes comparées, six choix de modèle/horizon, calibrage purgé 80/90/95 %, test 2025 et suivi 2026 gelés, six candidats séparés et inférence avec refus explicites. Le lot conserve 17 tables et huit figures PNG/SVG. Les 66 artefacts sont identiques au rejeu ; 151 dépendances inchangées, recette indépendante et 72 tests réussis.

Les prévisions ponctuelles améliorent la référence hebdomadaire sur le test rétrospectif, mais les intervalles nominaux à 90 % sous-couvrent. Aucun recalibrage sur le test ni promotion. FOR-02 demeure conditionnel à une cible de consommation finale gazière qualifiée. Les expériences ne constituent pas une preuve d’exploitation en temps réel.

[Rapport de clôture](PHASE_04_COMPLETION_REPORT.md) · [Rapport visuel local](../../reports/phase04/20261213T171851501627Z/index.html) · [Recette](../../reports/phase04/validation/20261213T172324345128Z/report.json) · [Réserves](PHASE_04_REMAINING.md)

La phase 04 est livrée techniquement avec réserves. La phase 05 n’est pas engagée ; aucun commit ni push de phase 04. Les données, modèles et dérivés restent locaux.
