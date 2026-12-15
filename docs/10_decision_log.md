# Journal des décisions

J’ai retenu une progression allant de la préparation des données à la livraison d’un prototype local, en conservant les limites propres aux sources et aux simulations. Le [registre technique](handover/TECHNICAL_DECISIONS.md) détaille les choix DAM, les unités, les calendriers, les droits et le stockage.

| Étape | Choix et justification |
|---|---|
| Préparation des données | Distinguer staging et séries qualifiées, conserver les erreurs Excel, corrections GO et révisions. Le code et les petits manifestes sont versionnés ; bruts, Parquet, DuckDB, rapports détaillés et dérivés restent locaux. |
| Analyse exploratoire | Borner la fenêtre à 2015–2024 et réserver 2025 à l’évaluation ultérieure. Les audits antérieurs empêchent de considérer le test comme totalement aveugle. Catalogue en lecture seule et sources non qualifiées séparées. |
| Prévision | Deux cibles CH/NE, trois horizons, sélection/calibrage/test séparés et purgés. Les intervalles sous-couvrants ne sont pas ajustés sur le test. Six candidats séparés reprennent les recettes sélectionnées ; FOR-02 reste conditionnel à une cible gazière qualifiée. |
| Portefeuille | Contrats et volumes entièrement fictifs, quatre stratégies et risque de dépassement de budget en CHF. Conserver prix négatifs, surcouvertures et signes des contributions ; aucune VaR réglementaire ni valorisation de contrats réels revendiquée. |
| Tarifs et certificats | Distinguer tarifs publics, coûts simulés et coûts internes inconnus. Préserver les anomalies sources, les composantes absentes et les limites des facteurs environnementaux. |
| Restitution | Réutiliser vingt tables canoniques dans les vues, exports et interfaces locales, avec provenance, unités et populations explicites. |
| Copilot | Rechercher dans un corpus fermé, citer les passages et calculer par outils déterministes. Mode local de référence, OpenAI optionnel et non promu ; aucune action métier sensible exécutable. |
| Exploitation et livraison | Registre MLflow SQLite, cache DVC local, paquet fermé et état séparé. Contrôles Docker/Kubernetes locaux, tests sans données privées, archive autonome de sources et preuves conservées. |

La [feuille de route](09_roadmap.md) conserve les références de publication. Les [réserves finales](handover/PHASE_12_REMAINING.md) précisent les conditions d’usage ; aucune extension opérationnelle ne découle des seuls tests techniques.
