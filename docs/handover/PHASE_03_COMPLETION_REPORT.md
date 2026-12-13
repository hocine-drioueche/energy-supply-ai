# Clôture technique — phase 03

**13 décembre 2026 · Analyse exploratoire livrée avec réserves méthodologiques.** Le propriétaire a autorisé toute cette phase sans validation intermédiaire. Les huit modules, les 69 exigences et les périmètres national/cantonal sont conservés. La phase 04 n’est pas engagée ; aucun modèle n’est entraîné et aucun portefeuille réel n’est reconstitué.

## Livrables et preuves

Le [rapport visuel local](../../reports/phase03/20261213T165031751961Z/index.html) présente les constats et les dix figures, disponibles en PNG et SVG. Le [rapport textuel](../../reports/phase03/20261213T165031751961Z/report.md), les [résultats structurés](../../reports/phase03/20261213T165031751961Z/summary.json) et les 32 tables CSV restent locaux, avec leurs empreintes dans le [manifeste](../../reports/phase03/20261213T165031751961Z/manifest.json).

La [recette indépendante](../../reports/phase03/validation/20261213T165343576820Z/report.json) porte le statut `passed_with_documented_reservations` : 56 artefacts identiques au [rejeu](../../reports/phase03/20261213T165251982048Z/manifest.json), 151 fichiers de dépendance inchangés, catalogue ouvert en lecture seule. La recette confronte les nouveaux calculs à SQL ou NumPy : énergies et profils, changements d’heure, erreurs de prévision, corrélations météo après centrage, prix mensuels, régime gaz, corrélations de marché et pondération des références OFEN. Les audits validés de phase 02 ne sont pas répétés.

Les [53 tests](../../reports/phase03/validation/20261213T165343576820Z/tests.log) passent, dont 13 nouveaux tests de calendrier, unités, lacunes, fuite temporelle et métriques. Les dépendances sont cohérentes selon `pip check` ; leurs versions sont archivées dans [environment.json](../../reports/phase03/validation/20261213T165343576820Z/environment.json). Trois figures ont aussi été inspectées visuellement.

## Périmètre exploré

| Lot | Résultat |
|---|---|
| Demande électrique | 3 653 jours civils de 2015 à 2024, sept mesures Swissgrid dont consommation finale CH et consommation cantonale NE. Profils annuels, mensuels, hebdomadaires et horaires ; dix jours de 23 h et dix de 25 h conservés. |
| Météo | Trois stations, relevés horaires agrégés par jour civil complet ; relations avec les cibles CH/NE en niveaux, différences quotidiennes et après centrage année/mois/jour de semaine. |
| Prévision publiée | 87 648 heures ENTSO-E appariées, écarts par année/mois/heure et distribution. Disponibilité historique explicitement contrôlée. |
| Marchés et change | Spot CH, gaz européen mensuel, change mensuel BNS, stockage UE, importations nettes de gaz CH et soldes électriques. Changements à dates alignées, distributions et corrélations par sous-période. |
| Compléments | Profils et indices OFS, références OFEN mensuelles avec pondération par volume et périodes partielles signalées, tendances de mix déclaré Pronovo 2015–2024 et couverture documentaire. |
| Préparation de phase 04 | Cibles, candidats, variables interdites, fenêtres temporelles, métriques et références simples documentés. Les quinze familles sont présentes dans la matrice d’éligibilité ; une source différée n’est pas déclarée exploitable. |

La fenêtre détaillée s’arrête au 31.12.2024 et commence à la date réelle de chaque série. 2025 est réservé à une évaluation ultérieure ; il a déjà été décrit dans les audits antérieurs et ne constitue donc pas un test totalement aveugle. Aucun score de test 2025 n’est calculé ici.

## Constats utiles à la suite

La puissance moyenne de consommation est plus élevée en décembre–janvier–février qu’en juin–juillet–août : +31,36 % pour la consommation finale du bloc suisse et +15,79 % pour NE. Le week-end est inférieur au lundi–vendredi de 15,55 % et 22,25 % respectivement. Ce regroupement ne retire pas les jours fériés des jours de semaine ; aucun calendrier de jours fériés qualifié n’est encore utilisé.

L’autocorrélation à sept jours atteint 0,895 pour la cible CH et 0,840 pour NE, sur 3 646 paires quotidiennes. Cela motive une référence saisonnière hebdomadaire en phase 04, sans prouver ses performances futures. Les scores robustes signalent neuf jours CH et 35 jours NE à examiner ; les valeurs restent présentes. Leur référence mois/jour de semaine est calculée seulement sur 2015–2022, sans réajustement sur 2023–2024.

Pour NE et la station NEU, la corrélation avec la température passe de −0,399 en niveaux à −0,197 après centrage calendaire, puis −0,014 en différences quotidiennes. Le calendrier explique donc une partie de l’association observée. Ces résultats ne démontrent ni causalité, ni absence d’effet météorologique, ni gain de prévision hors échantillon.

La corrélation des variations mensuelles spot/gaz est de 0,685 sur 95 mois appariés, contre 0,400 en 2017–2020 et 0,815 en 2021–2022. Les séries gardent leurs monnaies et unités propres. Les premières différences mensuelles n’éliminent pas automatiquement les effets saisonniers communs ; les corrélations ne constituent pas une stratégie de couverture.

Les archives ENTSO-E donnent une MAE de 401,85 MW et un biais prévu moins réalisé de +109,63 MW. **Aucune des prévisions de cette fenêtre n’a été reçue localement avant sa livraison.** Ces chiffres décrivent l’écart entre archives révisables, pas une performance opérationnelle historique.

## Décisions de préparation

La cible principale proposée est l’énergie quotidienne du canton NE, distincte de toute consommation réelle de Viteos ; la consommation finale CH est une cible secondaire séparée. Les baselines à tester sont la persistance du dernier jour disponible et le même jour de semaine précédent, en puissance moyenne multipliée par la durée du jour cible. Le découpage proposé est 2015–2022 pour l’apprentissage, 2023–2024 pour la validation, 2025 pour le test et 2026 partiel pour le suivi. Aucune sélection de modèle n’est réalisée ici.

La température réalisée du jour cible, les flux réalisés contemporains et les publications mensuelles non encore disponibles sont interdits comme prédicteurs opérationnels. Les captures météo ne sont éligibles qu’après sélection à l’instant de décision ; leur historique est actuellement insuffisant. Les importations nettes de gaz ne deviennent pas une cible de consommation finale par simple changement de libellé. [Contrat de préparation](PHASE_04_PREPARATION.md)

Les [réserves de phase 03](PHASE_03_REMAINING.md) reprennent les restrictions de phase 02 : A44, droits Investing, unités de staging, disponibilité historique, statut de la production et dates d’effet tarifaires. Aucun brut ni rapport antérieur n’est remplacé. Les sorties analytiques sont exclues de Git. Aucun commit ni push de phase 03 ; le passage en phase 04 requiert une nouvelle autorisation explicite.
