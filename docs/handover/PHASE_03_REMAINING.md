# Réserves après l’analyse exploratoire

Ces limites conditionnent les travaux suivants ; elles ne retirent aucune des 69 exigences. Les [réserves de phase 02](PHASE_02_REMAINING.md) restent applicables.

| Point | Conséquence |
|---|---|
| Disponibilité historique | Swissgrid, observations météo et publications mensuelles ne fournissent pas toujours une première disponibilité démontrée. Étiqueter les premières expériences comme rétrospectives ; aucun backtest opérationnel ne découle des seuls historiques actuels. |
| Test 2025 | Réservé aux évaluations ultérieures, mais déjà exposé à des audits descriptifs antérieurs. Ne pas le présenter comme un jeu totalement aveugle. Ne pas choisir un modèle ou une transformation sur ses scores. |
| Prévisions ENTSO-E | Zéro prévision reçue localement avant livraison dans la fenêtre explorée. Les erreurs calculées sont des écarts entre archives révisables, pas une validation historique en exploitation. |
| Météo | La température observée du jour cible est un diagnostic avec information future pour une prévision la veille. Les stations sont des proxys régionaux, pas une moyenne nationale pondérée. Historique des runs Open-Meteo insuffisant. |
| Calendrier | Jours de semaine et durée civile qualifiés ; pas encore de calendrier de jours fériés validé. Certains signalements robustes peuvent refléter des fêtes ou des fermetures. Ils restent dans les séries. |
| Corrélations | Autocorrélation, saisonnalité commune, composition des échantillons et changements de régime limitent les interprétations. Pas de test causal, de correction des comparaisons multiples ni de performance prédictive démontrée. |
| Prix et contrats | Pas de logarithme des prix spot nuls/négatifs ; variations absolues conservées. Gaz World Bank depuis avril 2015 comme contexte mensuel, pas comme contrat futures homogène de maturité qualifiée. A44 et Investing restent sous réserve. |
| Données complémentaires | Production OFEN au statut ambigu, NBCN aux unités non qualifiées, statistiques OFEN en staging, composantes tarifaires et facteurs environnementaux ambigus : aucune promotion automatique. |
| Mix et certificats | Référence nationale pondérée incluant Viteos, donc comparaison non indépendante. Ruptures de déclarations et couverture à examiner avant interprétation. Ni production propre ni GO détenues inférées. Cohortes GO 2025 hors fenêtre EDA. |
| Périmètres | Consommation cantonale NE, bloc suisse, importations nettes de gaz, prix nationaux de détail et mix déclaré décrivent des objets distincts. Aucune série n’est présentée comme le portefeuille réel de Viteos. |
| Reproductibilité et droits | Rejeu bit à bit prouvé dans le même environnement local. Une nouvelle édition, un autre catalogue ou un autre environnement peut produire une autre empreinte. Les sorties restent locales ; droits à vérifier avant toute diffusion. |

Les contrats et métriques de la [préparation de phase 04](PHASE_04_PREPARATION.md) ne constituent ni un modèle entraîné ni une autorisation de démarrer la phase suivante.
