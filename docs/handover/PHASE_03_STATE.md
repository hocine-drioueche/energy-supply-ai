# Phase 03 — Analyse exploratoire

Le propriétaire autorise le 13 décembre 2026 le démarrage et l’exécution de toute la phase 03 sans validation intermédiaire. Cette autorisation concerne l’analyse exploratoire ; la phase 04 et une nouvelle publication Git restent distinctes.

## Critères de livraison

| Lot | Résultat attendu |
|---|---|
| Périmètre et traçabilité | Catalogue en lecture seule, empreintes des fichiers réellement utilisés, décision d’éligibilité par source, aucun brut ni rapport antérieur modifié. |
| Demande et météo | Séries CH/NE distinctes, profils horaires et calendaires, saisonnalité, autocorrélations à dates alignées, agrégations tenant compte des changements d’heure ; associations météo descriptives sans causalité. |
| Marchés et change | Prix électriques, gaz mensuel, stockage et flux ; changements de prix et dépendances par période. Pas de rendement logarithmique pour des prix pouvant être nuls ou négatifs ; pas de mélange entre spot et futures. |
| Court terme | Écarts entre archives ENTSO-E réalisé et prévision, en MW et avec horizons explicites. Aucun score opérationnel historique ne sera revendiqué à partir d’extractions rétrospectives. |
| Compléments métier | Comparaisons OFS par profil, références par filière et tendances de mix déclaré ; limites des tarifs, des GO et du corpus documentaire. Aucun portefeuille réel reconstitué. |
| Préparation de phase 04 | Cibles et covariables proposées, variables interdites ou contemporaines, découpage temporel, métriques et références simples ; aucune sélection de modèle sur le test. |
| Recette et restitution | Tableaux locaux, figures exportables, rapport de synthèse avec preuves, tests des calculs et rejeu identique. Huit modules et 69 exigences conservés. |

## Conventions de départ

- Fenêtre exploratoire : 01.01.2015–31.12.2024, intersectée avec la couverture de chaque série. Aucun remplissage des années antérieures à la source.
- Découpage proposé pour la phase 04 : apprentissage 2015–2022, validation 2023–2024, test 2025, suivi 2026 partiel. Les audits antérieurs ont déjà décrit 2025 ; ce découpage ne constitue pas un protocole aveugle au sens strict. Aucun score de test n’est calculé en phase 03.
- Les dates sont agrégées explicitement en Europe/Zurich pour les profils civils. Une énergie est sommée, une puissance est pondérée par sa durée. Les jours incomplets restent identifiables.
- Les séries historiques dont la disponibilité est inconnue sont utilisables pour description rétrospective, pas pour prouver un backtest opérationnel point-in-time.
- Pas de nouvelle analyse des cotations Investing : droits et contrat non qualifiés, audits antérieurs conservés localement. Les réserves de phase 02 restent applicables.

## Livraison du 13 décembre 2026

Les lots sont terminés : 32 tables locales, dix figures PNG/SVG, rapport HTML/Markdown, matrice des quinze sources et contrat de préparation des variables. Le catalogue et ses 151 fichiers de dépendance sont inchangés. Le rejeu reproduit les 56 artefacts à l’identique ; la recette indépendante et les 53 tests passent. Aucun modèle, score de test 2025 ou portefeuille n’est calculé.

[Rapport de clôture](PHASE_03_COMPLETION_REPORT.md) · [Rapport visuel local](../../reports/phase03/20261213T165031751961Z/index.html) · [Recette](../../reports/phase03/validation/20261213T165343576820Z/report.json) · [Réserves](PHASE_03_REMAINING.md) · [Préparation de phase 04](PHASE_04_PREPARATION.md)

La phase 03 est livrée techniquement avec les réserves documentées. La phase 04 n’est pas engagée. Les portefeuilles futurs restent simulés et les sorties analytiques demeurent locales. Aucun commit ni push de phase 03.
