# Clôture technique — phase 05

**13 décembre 2026 · Portefeuille et risques simulés livrés avec hypothèses documentées.** Après le commit/push de phase 04 (`6be619d`), le propriétaire a autorisé l’exécution intégrale de phase 05. Les huit modules et les 69 exigences restent le périmètre de référence. Aucun contrat réel, transaction ou nomination ; phase 06 non engagée.

## Livrables et preuves

Le [rapport visuel local](../../reports/phase05/20261213T174948681145Z/index.html) présente les positions, stratégies, risques et huit figures PNG/SVG. Le [classeur Excel](../../reports/phase05/20261213T174948681145Z/simulated_portfolio_risk.xlsx) contient onze feuilles de données et une feuille d’hypothèses, avec filtres, en-têtes figés, signes et valeurs manquantes conservés. Les quinze tables CSV, le [rapport textuel](../../reports/phase05/20261213T174948681145Z/report.md), les hypothèses, indices historiques et traces de tirage restent locaux.

La [recette indépendante](../../reports/phase05/validation/20261213T175635296578Z/report.json) passe avec hypothèses documentées : 40 artefacts identiques au [rejeu](../../reports/phase05/20261213T175225810050Z/manifest.json), 151 dépendances et catalogue inchangés. Elle vérifie les bilans physiques, les devises, les sensibilités, les dates de fixing, le calibrage et les blocs, les quantiles et la masse de queue sur les distributions complètes, ainsi que 84 cas de règlement financiers reconstruits séparément. L’attribution est confrontée aux six permutations des trois facteurs ; les onze feuilles de données Excel sont rapprochées des CSV. Deux figures ont été inspectées visuellement.

Les [92 tests](../../reports/phase05/validation/20261213T175635296578Z/tests.log) passent, dont vingt nouveaux : calculs réconciliés avec Decimal, prix négatifs, achats/reventes, change, couverture, jours DST, propriétés VaR/ES, interactions, scénarios et export Excel. Les [versions d’environnement](../../reports/phase05/20261213T174948681145Z/environment.json) et les [empreintes](../../reports/phase05/20261213T174948681145Z/manifest.json) sont conservées. Les audits validés et rapports antérieurs ne sont pas répétés ni remplacés.

## Portefeuille fictif et conventions

La demande synthétique 2025 représente 11 843,34 MWh, construits par calendrier et saisonnalité, sans mise à l’échelle d’une consommation Viteos ou NE. Cinq contrats fictifs combinent blocs annuels, hiver, pointe de semaine et volume quotidien d’été, en EUR/CHF. Le change budgétaire de 0,95 CHF/EUR et les prix fixes sont des hypothèses, pas des cotations négociées.

La position ouverte est demande moins livraison contractuelle : positive = courte/achat, négative = longue/revente. Le règlement est calculé par jour, puis agrégé, sans compensation physique entre jours avant valorisation. Les prix négatifs restent signés. Le coût fixe pondéré est divisé par les MWh contractuels ; il est distinct du coût net rapporté aux MWh consommés. Une couverture supérieure à 100 % reste visible.

Les prix OFEN et fixings BCE 2017–2024 servent au calibrage rétrospectif. La date de référence OFEN est utilisée comme date d’indice dans la convention du contrat fictif, sans attribuer au CSV une date native de livraison non qualifiée. L’[OFEN](https://energiedashboard.admin.ch/preise/strom) distingue spot day-ahead et futures ; les prix fixes simulés ne deviennent pas des futures observés. Les fixings ne sont prolongés que depuis une date antérieure, sur les jours sans publication, avec âge conservé (quatre jours au maximum dans le jeu). Aucune absence attendue n’est remplie depuis le futur.

La simulation comporte 10 000 trajectoires communes aux stratégies, par blocs de quatorze jours prix/change conjoints, conditionnés sur mois et jour de semaine. Les innovations FX restent nulles les jours sans publication cible. Le volume est fictif : dispersion nominale 10 %, persistance 0,6 et coefficient latent supposé de 0,35 sur un score de rang du prix. Ces paramètres ne sont pas estimés sur une clientèle ; les intervalles sous-couvrants de phase 04 ne sont pas utilisés.

## Mesures de risque et résultats sous hypothèses

La perte est `coût nominal scénario − budget propre de la stratégie`. VaR = quantile empirique ; ES/CVaR = moyenne exacte de la masse de queue, y compris les fractions d’observations au quantile et les ex æquo. Cette convention est cohérente avec une définition de l’ES par moyenne des pires pertes, présentée par [Acerbi et Tasche](https://arxiv.org/abs/cond-mat/0105191). Les gains négatifs ne sont pas ramenés à zéro. Il s’agit d’un risque de dépassement de budget, pas d’une VaR de valeur de marché ou d’un calcul de capital réglementaire.

Les horizons sont les premiers 1, 31 et 365 jours de 2025, aux niveaux 95/97,5/99 %. **L’horizon d’un jour concerne le 1er janvier, sans nouveau fixing BCE ; il ne représente pas une VaR journalière roulante générique.** Les coûts absolus et une référence commune complètent les mesures relatives à chaque budget.

| Stratégie fictive | Couverture annuelle | Budget (CHF) | Coût moyen simulé (CHF) | VaR 99 % de dépassement (CHF) | ES 99 % de dépassement (CHF) |
|---|---:|---:|---:|---:|---:|
| Sans couverture | 0 % | 916 869,20 | 955 685,70 | 587 375,62 | 680 678,07 |
| Équilibrée | 91,63 % | 966 479,54 | 1 000 011,72 | 135 302,10 | 153 471,67 |
| Forte couverture | 121,22 % | 1 016 444,36 | 1 050 553,01 | 146 952,79 | 159 277,45 |
| Équilibrée, change partiellement couvert | 91,63 % | 966 479,54 | 998 587,87 | 122 395,00 | 138 258,33 |

Dans ce paramétrage, les couvertures réduisent la queue de coût mais ont un prix visible. La forte couverture physique coûte davantage et ne réduit pas davantage l’ES que l’équilibrée ; elle expose aussi aux reventes en marché négatif. Ce résultat dépend des prix fixes fictifs, des profils et des scénarios : aucune stratégie n’est sélectionnée comme recommandation commerciale.

Les contributions prix, volume et change répartissent exactement les interactions de coût selon Shapley. Leur somme égale la perte de chaque scénario. Les contributions à l’ES utilisent les mêmes poids de queue que le portefeuille ; elles peuvent être négatives. Les VaR isolées ne sont pas additionnées.

## Stress et robustesse

Neuf stress sans probabilités couvrent hausses/baisses de prix, volumes et change, combinaison adverse et défaut de livraison de 20 % avec paiement fixe conservé (take-or-pay fictif). Les prix négatifs sont conservés dans les 227 438 observations de prix simulé concernées. Six paramétrages de sensibilité explorent blocs 7/14/28 jours, coefficient latent 0/0,35/0,7 et dispersion nominale 10/20 %, avec 3 000 scénarios chacun. Les préfixes 1 000/2 500/5 000/10 000 illustrent la convergence conditionnelle de l’ES.

Un rejeu utilise les indices 2025 et une trajectoire de demande réalisée fictive distincte. Il ne valide pas les probabilités de VaR/ES : une trajectoire, des volumes fictifs et une disponibilité historique non prouvée ne suffisent pas à une validation fréquentiste ou opérationnelle.

## Couverture des exigences M05

| Exigence | Livraison |
|---|---|
| RSK-01 | Portefeuille entièrement fictif, contrats et calendriers versionnés. |
| RSK-02 | Coût fixe pondéré et coût net par MWh consommé distincts. |
| RSK-03–04 | Couverture brute non plafonnée et positions longues/courtes par jour/mois. |
| RSK-05–07 | Risques prix/volume/change, sensibilités analytiques et attribution des interactions. |
| RSK-08–09 | VaR/ES par masse de queue, trois horizons/niveaux, 10 000 trajectoires et graines conservées. |
| RSK-10 | Quatre stratégies comparées sur mêmes scénarios, neuf stress, hypothèses et convergence. |

Les [réserves](PHASE_05_REMAINING.md) conditionnent l’exploitation : absence de courbe forward et de base horaire, financement, appels de marge, fiscalité, coûts réseau, spreads, liquidité et probabilités de défaut non modélisés. Les prix de contrats, besoins clients et limites de risque de Viteos restent inconnus. Le gaz demeure non qualifié. Aucune transaction ou action réelle, aucun commit/push de phase 05, phase 06 non engagée.
