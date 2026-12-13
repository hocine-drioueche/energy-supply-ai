# Architecture envisagée

M01 fournit aux modules M02 à M07 des séries traçables. Les calculs de prévision, de risque et de tarification auront des entrées versionnées. M08 citera les documents et interrogera les résultats validés via des outils contrôlés. Les autorisations de redistribution s’appliquent aussi aux réponses et aux exports. [Exigences](02_business_requirements.md) · [Choix techniques](handover/TECHNICAL_DECISIONS.md)

La phase 02 matérialise les transformations locales en Parquet immuables sous `data/processed/`. Le catalogue DuckDB active des chemins précis dans une transaction. Les sources publiques nationales, cantonales, les documents fournisseurs et les futures simulations gardent des périmètres distincts.

Les séries qualifiées disposent de vues métier. Les autres tableaux et documents disposent de vues de staging par ligne ou page, sans inférence d’unité ni de date d’effet. Les reçus d’archivage associent empreinte du brut, empreinte du transformateur, nombre de lignes et empreinte Parquet. Une nouvelle version conserve les sorties précédentes. Les CSV Pronovo sont traités par blocs de 25 000 lignes ; les classes de cellules d’erreur Excel sont préservées.

La construction fonctionne hors ligne avec les archives locales. Les commandes de collecte OFS, ENTSO-E, change et Open-Meteo sont explicites ; aucun ordonnanceur ni stockage distant n’est déployé. [Reproduction et recette](08_data_workflow.md)
