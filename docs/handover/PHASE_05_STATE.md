# Phase 05 — Portefeuille et risques simulés

Le propriétaire autorise le commit/push de phase 04 puis toute la phase 05. La phase 04 est publiée par `6be619d` sur `origin/main`. Le portefeuille, les contrats et les couvertures de cette phase sont entièrement fictifs, sans transaction ni nomination réelle.

## Protocole fixé avant résultats

| Lot | Critère de livraison |
|---|---|
| Portefeuille | Demande synthétique 2025, cinq contrats fictifs EUR/CHF et calendriers physiques explicites. Coût moyen pondéré, couverture non plafonnée, positions longues/courtes par jour et mois. |
| Valorisation | Coût nominal de trésorerie en CHF, règlements journaliers sur un indice hypothétique ; conversion EUR/CHF et couverture de change fictive séparées. Pas de valeur de marché de contrats réels ou de courbe forward inventée. |
| Risques | Prix, volume et change, sensibilités et attribution des écarts de coût. VaR/CVaR de dépassement de budget, avec horizons 1/31/365 jours et seuils 95/97,5/99 %. Pas de VaR réglementaire. |
| Monte-Carlo | 10 000 scénarios, graine fixe, blocs de 14 jours prix/change conjoints, conditionnés sur mois et jour de semaine ; risque de volume synthétique et hypothèses de dépendance explicites. |
| Stratégies | Sans couverture, portefeuille équilibré, forte couverture physique, portefeuille équilibré avec couverture de change. Mêmes scénarios pour toutes, aucun choix commercial automatique. |
| Robustesse | Stress signés, prix négatifs, hausse/baisse du volume et du change, rupture de fourniture fictive. Sensibilité aux blocs et hypothèses de volume/dépendance, convergence Monte-Carlo. |
| Rejeu historique | Indices 2025 et demande réalisée fictive distincte ; une trajectoire ne valide pas les probabilités des mesures de risque. Aucun calibrage sur ces résultats. |
| Recette | Calculs vérifiés indépendamment, propriétés VaR/ES et bilans, tests des signes, monnaies, jours DST, couverture de change, export Excel et rejeu identique. |

## Conventions économiques

La demande simulée part de 1,4 MW, avec saisonnalité ±20 % et facteur week-end 0,88. Les obligations fixes comprennent deux blocs annuels (0,6 MW en EUR et 0,3 MW en CHF), un bloc hivernal de 0,4 MW, un bloc de pointe de semaine de 0,25 MW sur 12 heures et 8 MWh/jour au troisième trimestre. Les prix fixes et le budget de change (0,95 CHF/EUR) sont des hypothèses fictives, pas des cotations de contrats négociés.

La position ouverte est demande moins livraison contractuelle : positive = courte/achat, négative = longue/revente. Le règlement résiduel utilise le même indice d’achat/revente sans coût de transaction ; les prix négatifs gardent leur signe. Les obligations sont valorisées par jour avant sommation : les longues/courtes de jours distincts ne sont pas compensées artificiellement avant calcul du coût.

La VaR est le quantile empirique de `coût scénario − budget de la stratégie`. L’ES/CVaR moyenne exactement la masse de queue, y compris une fraction des observations au quantile en présence d’atomes. Les gains négatifs ne sont pas tronqués. Les coûts absolus et une référence budgétaire commune sont également rapportés pour éviter qu’un budget propre masque le prix de la couverture.

Les prix OFEN et le change BCE 2017–2024 servent au calibrage rétrospectif. La date de référence OFEN est utilisée comme date d’indice dans la convention du contrat fictif, sans prétendre lever la convention native de date de livraison. Les jours sans publication BCE conservent le dernier fixing antérieur seulement, avec son âge et contrôle du calendrier qualifié.

Le risque de volume n’est pas repris des intervalles sous-couvrants de phase 04 : coefficient de variation fictif nominal de 10 %, persistance 0,6 et coefficient latent supposé de 0,35 sur le score normal du rang du prix. Ce dernier n’est pas une corrélation observée de clientèle ; le conditionnement calendaire peut aussi modifier les moments simulés. Ces paramètres ne sont pas calibrés sur Viteos. Les contrats et disponibilités de gaz restent non qualifiés ; aucun portefeuille gaz réel n’est reconstitué.

Le cadre reste une simulation exploratoire de budget nominal, sans courbe forward, financement, appels de marge, fiscalité, coûts réseau, risque de base horaire ou probabilité de défaut calibrée. Les règles ES suivent une définition par masse de queue, cohérente avec [Acerbi et Tasche](https://arxiv.org/abs/cond-mat/0105191). L’[OFEN](https://energiedashboard.admin.ch/preise/strom) distingue les produits spot day-ahead et futures ; les prix fixes ici ne sont pas des futures observés.

## Livraison du 13 décembre 2026

Les lots sont terminés : cinq contrats fictifs, quatre stratégies, 10 000 scénarios, trois horizons/niveaux, sensibilités, VaR/ES, attribution prix/volume/change, neuf stress, robustesse et rejeu d’indices. Quinze tables, huit figures PNG/SVG et un classeur de douze feuilles sont conservés localement.

Les 40 artefacts sont identiques au rejeu ; 151 dépendances inchangées, recette indépendante et 92 tests réussis. L’audit vérifie notamment 36 mesures de risque, 84 règlements de scénarios reconstruits séparément, les contributions et les onze feuilles de données du classeur. Aucune action réelle ni choix automatique de stratégie.

[Rapport de clôture](PHASE_05_COMPLETION_REPORT.md) · [Rapport visuel local](../../reports/phase05/20261213T174948681145Z/index.html) · [Classeur Excel](../../reports/phase05/20261213T174948681145Z/simulated_portfolio_risk.xlsx) · [Recette](../../reports/phase05/validation/20261213T175635296578Z/report.json) · [Réserves](PHASE_05_REMAINING.md)

La phase 05 est livrée techniquement avec hypothèses documentées. Phase 06 non engagée ; aucun commit ni push de phase 05. Les sorties et dérivés restent locaux.
