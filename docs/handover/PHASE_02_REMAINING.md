# Réserves d’exploitation après Data Engineering

Ces réserves qualifient les usages des produits livrés. Une archive de pages ou de lignes est une donnée préparatoire ; elle ne certifie ni une règle réglementaire, ni une composante tarifaire, ni l’homogénéité d’un historique. Aucun point ci-dessous ne supprime un module ou une des 69 exigences.

| Source | Produit livré en phase 02 | Réserve et condition avant exploitation |
|---|---|---|
| SRC-01 | Pages des rapports et annexes Viteos, identifiées par PDF, empreinte et numéro | Vérifier l’exercice dans le document. Les chiffres publiés ne sont ni un portefeuille ni des positions internes. |
| SRC-02 | 29 grilles tarifaires, texte par page dans `viteos_tariff_pages` | Extraction des composantes, TVA, profils et dates d’effet à qualifier en phase 06. `effective_from` reste nul ; le nom de fichier ne prouve pas une date d’effet. |
| SRC-03 | Quarts d’heure Swissgrid et dictionnaires par millésime | Édition 2026 partielle ; disponibilité historique inconnue. Les séries CH et NE restent distinctes. |
| SRC-04 | Charge réalisée, prévision J−1, versions et requêtes à date | Journée prévue absente le 31.08.2015. A44 reste non intégré, faute de prix qualifiés. Utiliser le Baseload OFEN uniquement au grain quotidien. |
| SRC-05 | Toutes les feuilles des deux classeurs statistiques OFEN en staging | Les bases PCI/PCS, unités, périmètres et notes dépendent du tableau. Les lignes ne sont pas promues automatiquement en séries homogènes. |
| SRC-06 | Neuf fichiers du tableau de bord intégrés | Production publiée sans statut réalisé/estimé confirmé, 11 cellules absentes ; 42 lignes après le repère d’audit du 09.12.2026. Solde électrique du 05.12.2026 divergent ; convention du jour de consommation à confirmer. Gaz : lacune et flux signés conservés. Stockages supérieurs à 100 % signalés. |
| SRC-07 | Prix et volumes mensuels/trimestriels par filière | Heure de première publication inconnue. Choisir une fréquence pour les volumes, pondérer les prix. |
| SRC-08 | Historiques horaires et NBCN journalier | Actualisation incrémentale STAC non industrialisée ; unités NBCN à qualifier avant agrégation. Lacunes et cellules absentes conservées. |
| SRC-09 | Captures prospectives et sélection à date de réception | Run et initialisation non fournis. Captures prospectives locales seulement ; aucun historique de runs n’est reconstruit. Pas d’ordonnanceur déployé. |
| SRC-10 | Quatre cohortes GO, fournisseur × année, indicateurs, référentiel et guides archivés | Date d’évaluation distincte des transactions ; fuseau de transaction inconnu. `Ex Domain Cancellations` conserve son unité non qualifiée. Pas de jointure automatique avec les facteurs environnementaux aux clés ambiguës. Aucune position réelle ni prix de GO déduit. |
| SRC-11 | 87 séries mensuelles, deux éditions distinctes | Cellules d’erreur Excel signalées et conservées dans `value_raw` ; aucune imputation. Révisions et définitions par série à respecter. Les dates d’observation et libellés de mise à jour ne prouvent pas la disponibilité historique. |
| SRC-12 | Trois exports conservés en staging local dédié | Droits, identité de contrat, devise, unité et rollover non qualifiés. Aucune promotion en prix applicatif et aucun scraping. Cotations et exports dérivés restent locaux. |
| SRC-13–14 | Change BNS/BCE, taux croisé et comparaison mensuelle | Conventions de fixing distinctes ; disponibilité attestée par réception locale uniquement. Pas de taux mensuel rétrospectif utilisé comme information connue au début du mois. |
| SRC-15 | Prix moyens, 27 indices, poids et contributions, autres cellules archivées | Éditions, bases et mesures séparées ; poids manquants conservés ; les contributions ne sont pas additionnées sans hiérarchie. Les conversions s’appliquent aux seules unités qualifiées. |

Toutes les archives et données dérivées sont locales. Vérifier les licences et droits tiers avant tout transfert, export partagé, indexation partagée ou déploiement. Le contrôle Git exclut `data/` et les rapports Investing. L’autorisation de terminer la phase 02 n’autorise pas un commit, un push ou le démarrage de la phase 03.

La phase 02 livre une base locale reproductible et ses contrats d’usage. L’industrialisation de toutes les actualisations, l’ordonnancement, le stockage distant, les modèles et les applications sont des travaux ultérieurs selon la [feuille de route](../09_roadmap.md). Les réserves historiques restent dans le [registre de phase 01](PHASE_01_REMAINING.md).
