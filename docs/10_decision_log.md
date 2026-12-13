# Journal des décisions

Le registre du transfert réunit les choix DAM, les règles de temps et d’unités, les droits et le stockage. [Décisions et justifications](handover/TECHNICAL_DECISIONS.md)

Le 13 décembre 2026, le propriétaire autorise la poursuite de tous les lots jusqu’à la fin de la phase 02, sans validation intermédiaire. La livraison technique est documentée avec ses réserves ; cette autorisation ne déclenche ni phase 03, ni commit, ni push. Les nouveaux lots distinguent staging et séries qualifiées, conservent les erreurs Excel et les corrections GO. [Clôture technique](handover/PHASE_02_COMPLETION_REPORT.md) · [Conditions d’exploitation](handover/PHASE_02_REMAINING.md)

Le même jour, après la livraison technique, le propriétaire autorise explicitement le commit et le push. La sélection Git comprend le code, la documentation, les petits manifestes et les preuves synthétiques de recette. Les bruts, Parquet, bases DuckDB, rapports d’audit détaillés et exports dérivés restent locaux ; les exclusions sont étendues en conséquence. La phase 03 reste non engagée.

Après le commit et le push de phase 02 (`1703555`), le propriétaire autorise le démarrage et l’exécution intégrale de la phase 03. La fenêtre exploratoire est bornée à 2015–2024 ; 2025 est réservé à une évaluation ultérieure, sans garantie de protocole aveugle après les audits antérieurs. Les sources non qualifiées restent différées. Les analyses s’exécutent en lecture seule sur le catalogue et les sorties restent locales. La phase 03 est livrée avec 32 tables, dix figures et 53 tests réussis, avec rejeu identique et recette indépendante. Aucun modèle entraîné, aucun passage en phase 04, aucun nouveau commit ou push. [Clôture et décisions de préparation](handover/PHASE_03_COMPLETION_REPORT.md)

Après livraison de la phase 03, le propriétaire autorise explicitement son commit et son push. Le code, les tests et la documentation sont sélectionnés ; les sorties analytiques, figures, données et archives détaillées restent locales et exclues de Git. Cette publication ne démarre pas la phase 04.
