# Rapport de clôture technique — phase 02

**13 décembre 2026 · Phase 02 livrée techniquement avec réserves d’exploitation documentées.** Le propriétaire a autorisé la poursuite de tous les lots jusqu’à la fin de cette phase. Les huit modules et les 69 exigences restent le périmètre de référence ; leur implémentation applicative ne fait pas partie de cette clôture. La phase 03 n’est pas engagée.

## Résultat

Le catalogue local `data/processed/energy_supply.duckdb` comprend 47 vues et les requêtes de disponibilité déjà livrées. Les quinze familles logiques sont représentées. Les produits temporels qualifiés sont séparés des documents et tableaux préparatoires, dont la présence ne prouve ni l’unité d’une mesure ni sa disponibilité historique.

| Lot | Livraison |
|---|---|
| Demande, météo et change | Lots Swissgrid, observations MétéoSuisse, captures Open-Meteo, charge et prévision ENTSO-E, BNS et BCE conservés. Observations, prévisions et versions restent séparées. |
| Tableau de bord et références OFEN | Les neuf CSV du dashboard et les références par filière sont intégrés. Production : 26 208 lignes, six filières, 11 absences conservées et 42 lignes après le repère d’audit du 09.12.2026 signalées. |
| World Bank | Deux éditions de 87 séries : 68 904 et 69 861 cellules mensuelles. Édition récente explicitement activée ; pas de fusion des révisions ni de conversion d’unité implicite. |
| OFS | Prix moyens existants complétés par 3 861 indices, 260 poids et 899 contributions. Éditions, bases et grains distincts, cellules manquantes conservées. |
| Pronovo | 3 862 132 enregistrements des quatre cohortes GO, 8 844 couples fournisseur–année et 229 944 cellules d’indicateurs. Décimaux exacts, corrections signées et provenance par ligne. |
| Documentation et tableaux complémentaires | 75 fichiers : 17 tableaux et 58 PDF, soit 3 894 233 lignes tabulaires et 604 pages. Les 29 grilles tarifaires représentent 110 pages. Toutes les feuilles des classeurs complémentaires sont archivées. |
| Investing | Trois exports conservés en staging local dédié. Aucune promotion en prix applicatifs ou diffusion de cotations. |

Les détails historiques restent dans [l’état de phase 02](PHASE_02_STATE.md). Les règles des nouveaux produits sont définies dans le [dictionnaire](../04_data_dictionary.md).

## Preuves de recette

La [recette consolidée](../../reports/phase02/completion/20261213T150429739154Z/report.json) porte le statut `passed_with_documented_reservations`.

- 75 fichiers complémentaires réconciliés avec les lignes, cellules ou pages sources. Les cellules des produits OFS, World Bank et production OFEN sont également rapprochées des bruts.
- Rejeu des nouveaux lots identique ; fichiers Parquet identifiés par empreinte et reçus immuables. Les anciens audits validés sont référencés par leurs empreintes, sans réexécution.
- 115 fichiers du manifeste initial relus, tailles et empreintes inchangées. Les bruts et rapports antérieurs sont conservés.
- 47 vues interrogeables, quinze familles représentées, clés fournisseurs contrôlées et conversions des six champs GO forcées sur tout le lot.
- 40 tests automatisés réussis. Les tests ajoutés couvrent notamment les coordonnées Excel, les cellules d’erreur, les absences, les dates futures, les interruptions et les corrections signées. [Journal des tests](../../reports/phase02/completion/20261213T150429739154Z/tests.log)
- Exclusions Git vérifiées pour les données locales, le catalogue, les rapports et la fiche Investing. Aucun secret lu ou ajouté par ce lot.

La réconciliation a détecté quatre erreurs Excel `#VALUE!` sur « Rice, Thai 25% » dans l’édition World Bank récente : `Monthly Prices!AH350`, `AH360`, `AH372`, `AH584`. Elles sont désormais conservées et signalées ; aucune ne concerne les onze séries énergétiques candidates. Calamine les présentait comme vides : les nouveaux lecteurs complémentaires utilisent openpyxl et préservent les types Excel. Les audits antérieurs restent intacts.

## Limites de clôture

Les [réserves détaillées](PHASE_02_REMAINING.md) conditionnent les usages ultérieurs. A44 reste non intégré. Les disponibilités historiques inconnues ne permettent pas un backtest opérationnel point-in-time. La production OFEN n’est pas promue en réalisé confirmé. Les tarifs restent un corpus de pages, sans grille de facturation certifiée ; les statistiques OFEN et facteurs environnementaux ambigus restent en staging. Les erreurs, lacunes et divergences connues sont conservées.

Les actualisations STAC, l’historique des runs météo, l’ordonnancement complet et le stockage distant ne sont pas industrialisés. Aucun modèle, portefeuille réel, transaction énergétique ou service applicatif n’est livré par cette phase. Les portefeuilles futurs seront simulés ; les séries nationales et cantonales gardent leur périmètre.

Toutes les données et archives dérivées restent locales. Les droits doivent être qualifiés avant redistribution, indexation partagée ou déploiement. Aucun commit ni push n’a été réalisé. Tout démarrage de phase 03 exige une nouvelle validation explicite du propriétaire.

## Reprise

La [procédure hors ligne](../08_data_workflow.md) décrit les trois commandes de construction, tests et recette. Partir de [PROJECT_STATE.md](PROJECT_STATE.md), puis consulter seulement les sources nécessaires à la mission suivante. Le prochain objectif de la feuille de route est l’analyse exploratoire, après autorisation de la phase 03 et dans les limites documentées.
