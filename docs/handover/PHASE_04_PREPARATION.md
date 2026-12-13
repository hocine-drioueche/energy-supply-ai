# Préparation de la phase 04 — sans démarrage

Ce dossier est un livrable de la phase 03. Il propose le protocole à utiliser après autorisation de la modélisation, dans les limites du [registre des réserves](PHASE_03_REMAINING.md).

## Problèmes séparés

La première cible proposée est l’énergie du prochain jour civil Europe/Zurich pour le canton de Neuchâtel (Swissgrid C36, MWh). La consommation finale du bloc suisse (C1) est une seconde cible, avec un modèle et une évaluation séparés. Aucune cible n’est une consommation réelle de Viteos. Les importations nettes mensuelles de gaz ne pourront constituer qu’un problème distinct, après qualification métier ; elles ne mesurent pas la consommation finale.

Le [contrat des variables](../../reports/phase03/20261213T165031751961Z/tables/phase04_feature_contract.csv) distingue calendrier connu à l’avance, retards de charge, prévisions météo reçues avant décision, variables réalisées du jour cible et publications mensuelles. Les dernières catégories ne sont pas disponibles opérationnellement par défaut.

## Découpage et prévention des fuites

- Apprentissage : 2015–2022 ; validation à origines successives : 2023–2024 ; test réservé : 2025 ; suivi : 2026 partiel. Le test n’est pas strictement aveugle après les audits antérieurs.
- Ajuster transformations, imputations éventuelles, seuils et hyperparamètres sur apprentissage/validation uniquement. Une imputation devra être justifiée et ne jamais utiliser une observation future.
- Construire les retards par date civile exacte. Décaler les statistiques glissantes avant le jour cible. Garder les lacunes ; ne pas confondre « ligne précédente » avec « veille ».
- Distinguer recherche rétrospective et simulation opérationnelle. Pour la seconde, sélectionner éditions et captures réellement connues à l’instant de décision ; laisser un résultat absent si cette condition n’est pas vérifiable.
- Ne pas utiliser la météo réalisée du jour cible comme variable connue la veille. Une expérience utilisant cette météo sera un diagnostic avec information future, explicitement séparé des modèles déployables.

## Références et évaluation

Comparer d’abord la persistance du dernier jour disponible et une référence au même jour de semaine précédent. Pour neutraliser la durée des jours de changement d’heure, calculer une puissance moyenne de référence et la multiplier par les 23, 24 ou 25 heures du jour cible. Comparer ensuite les modèles statistiques et ML ; aucun modèle n’est sélectionné en phase 03.

Évaluer MAE, RMSE et biais en MWh, avec le signe « prévu moins réalisé », et WAPE = somme des erreurs absolues d’énergie divisée par somme des énergies réalisées en valeur absolue. Un dénominateur nul reste indéfini. Rapporter les effectifs, horizons, dates, saisons, jours de semaine et jours de changement d’heure. Définir les intervalles et leurs contrôles de couverture/largeur avant sélection.

La forte structure hebdomadaire justifie ces références simples. Les corrélations météo ou marché et les écarts ENTSO-E rétrospectifs ne fixent aucun objectif de performance acquis. Un calendrier de jours fériés local devra être qualifié avant de l’utiliser comme caractéristique. Les seuils de performance seront fixés à partir des références de validation et de l’usage métier, sans consultation des scores de test.
