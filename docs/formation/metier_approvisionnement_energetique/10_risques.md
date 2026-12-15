# Chapitre 10 — Risques, scénarios, VaR et CVaR

## Objectifs et prérequis

Identifier les facteurs de risque et interpréter une mesure de queue. Distinguer une perte simulée, un coût, une valorisation de marché et une contrainte de trésorerie. Prérequis : portefeuille et statistique descriptive.

## 10.1 Cartographie des risques

Le risque de prix porte sur le prix unitaire encore exposé. Le risque de volume porte sur la quantité finale ou la disponibilité des ressources. Le risque de change porte sur la conversion des obligations et paiements. Leur interaction peut être importante : un hiver froid peut modifier à la fois besoin et prix.

Ajouter les risques de profil, de zone ou de base, de contrepartie, de liquidité, de modèle, d’exploitation et de qualité des données. Une bonne mesure statistique ne couvre pas une panne de système, une clause mal interprétée ou une limite de crédit dépassée. Les contrôles doivent être reliés aux responsabilités et au processus de décision.

## 10.2 Choisir la variable de perte

Dans EnergySupply AI, L = coût du scénario − budget propre à la stratégie. Une perte positive signifie un dépassement ; une valeur négative, un coût inférieur au budget. Ne pas tronquer les gains à zéro. Cette variable n’est ni une variation de valeur de marché de contrats négociés ni une VaR réglementaire.

Deux stratégies peuvent avoir des budgets différents. Une faible queue de dépassement ne signifie pas un faible coût absolu. Toujours présenter budget, coût attendu, quantiles et hypothèses de façon cohérente. La distribution de L dépend de l’horizon, de la mesure de risque et de la population de scénarios.

## 10.3 Sensibilités et interactions

Dans une représentation simplifiée C = Q × P × X, la sensibilité de coût au prix est Q × X, celle au change Q × P et celle au volume P × X. Les unités permettent de contrôler chaque résultat. Ces approximations locales ne remplacent pas une simulation complète lorsque les mouvements sont grands ou les contrats non linéaires.

Exemple fictif : Q = 100 MWh, P = 80 EUR/MWh et X = 0,95 CHF/EUR donnent 7 600 CHF. À prix 90 et change 1,00, le coût devient 9 000 CHF : hausse de 1 400 CHF. Les effets séparés, 950 et 400, totalisent seulement 1 350 ; l’interaction vaut 50. Une attribution doit préciser comment elle répartit cette interaction, plutôt que la faire disparaître.

Le projet utilise une attribution de Shapley pour répartir les interactions entre prix, volume et change. Cette comptabilité d’effets simulés ne démontre pas une causalité économique. Les contributions de queue doivent utiliser les mêmes scénarios et les mêmes poids que le risque total [P05].

## 10.4 VaR et ES/CVaR

La VaR au niveau α est un quantile de la distribution des pertes. Elle n’est pas une perte maximale. L’Expected Shortfall, appelée ici ES ou CVaR suivant la convention retenue, résume la masse supérieure de la distribution. Pour des distributions discrètes, la masse exacte de queue et les ex æquo au quantile doivent être traités explicitement [S25].

Exemple fictif : pertes équiprobables 0, 10, 20 et 100 CHF. À 75 %, la VaR de rang plafond(0,75 × 4) est 20 CHF. La queue de 25 % ne contient que l’observation 100 : ES = 100 CHF. À 60 %, la queue représente 1,6 observation : l’observation 100 est entière et celle de 20 compte pour 0,6 ; ES = (100 + 0,6 × 20)/1,6 = 70 CHF.

L’expression « moyenne de toutes les pertes supérieures ou égales à la VaR » ne produit pas toujours cette masse exacte. Documenter l’interpolation, les poids et la convention. Les VaR individuelles ne s’additionnent pas en général ; même une propriété mathématique d’une mesure ne certifie pas la distribution économique utilisée.

## 10.5 Simulations et stress tests

Une simulation Monte-Carlo génère des scénarios selon un modèle. Augmenter leur nombre réduit certaines erreurs numériques, mais ne corrige pas un mauvais modèle. Des trajectoires indépendantes artificielles peuvent casser saisonnalité et dépendances ; des blocs historiques peuvent préserver certains motifs, tout en restant conditionnés à l’échantillon choisi.

EnergySupply AI utilise 10 000 scénarios fictifs et des blocs de quatorze jours issus d’une fenêtre de calibration. Le calendrier de publication FX, les prix négatifs et les contraintes de volume sont explicités. Les paramètres de volume restent supposés : ils ne sont pas dérivés d’une clientèle réelle ni des intervalles non qualifiés de phase 04 [P05].

Un stress test répond à « que se passe-t-il si… ? » sans assigner nécessairement une probabilité. Défaillance de ressource, hausse simultanée de demande/prix, mouvement de change et surcouverture doivent être analysés selon les contrats. Une réserve de liquidité se justifie par des flux datés, pas uniquement par une VaR de coût à livraison.

## 10.6 Restituer une mesure de risque

Afficher variable de perte, horizon, devise, budget, nombre de scénarios, origine de calibration, niveau α, traitements de queue et limites. Présenter aussi coûts absolus et stress. Une mesure sans unité ou sans horizon est difficilement interprétable.

Les horizons 1/31/365 jours du prototype concernent les premiers jours de son année fictive 2025 ; ils ne constituent pas une VaR journalière roulante pour toutes les dates. Les résultats restent des outils d’apprentissage et d’analyse conditionnelle, sans recommandation automatique de couverture [P05].

## Exercices — chapitre 10

C10.1 — Pour pertes 0, 10, 20, 100 CHF équiprobables, calculer VaR et ES à 75 %.

C10.2 — Refaire l’ES à 60 % en respectant une masse de queue égale à 40 %.

C10.3 — Un coût de 100 MWh à 80 EUR/MWh et 0,95 CHF/EUR évolue vers 90 EUR/MWh et 1,00 CHF/EUR. Décomposer hausse totale, effets séparés et interaction.

C10.4 — Une simulation de 100 000 scénarios utilise un mauvais profil de consommation. Le nombre de scénarios suffit-il à rendre le résultat fiable ? Donner les contrôles prioritaires.
