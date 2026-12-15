# EnergySupply AI

Commencer par [l’état du projet](docs/handover/PROJECT_STATE.md), le [contexte](docs/handover/PROJECT_CONTEXT.md) et les [exigences](docs/02_business_requirements.md). Préserver les huit modules et les 69 exigences. Traiter les données de portefeuille comme simulées. Les données publiques nationales et cantonales gardent leur périmètre.

Travailler en français, écrire le code et nommer les variables en anglais. Rédiger les documents dans la voix de Hocine Drioueche, sans référence aux échanges avec un assistant ni aux accords conversationnels. Utiliser .venv/bin/python et .venv/bin/python -m pip. Préserver tous les bruts et rapports antérieurs. Réserver chaque secret à son service et exclure sa valeur des sorties. Conserver localement les cotations Investing et les exports dérivés. Tout commit, push et passage de phase requiert une validation explicite du propriétaire. Proscrire les réinitialisations destructives et les push forcés.

Suivre les [règles de qualité](docs/handover/QUALITY_STANDARDS.md), le [mode de travail](docs/handover/AUTONOMOUS_WORKFLOW.md) et le [registre des décisions](docs/handover/TECHNICAL_DECISIONS.md). Mettre à jour l’état après chaque lot significatif.

## Gestion du contexte et des tokens

- Utiliser PROJECT_STATE.md comme point d’entrée pour reprendre les travaux ; ne pas relire systématiquement tous les documents. Consulter uniquement les fichiers nécessaires à la mission courante.
- Privilégier les synthèses JSON, inventaires et rapports consolidés. Ne jamais afficher intégralement les CSV, XLSX, Parquet, XML ou journaux volumineux.
- Analyser les données localement avec Python, Pandas et DuckDB ; retourner uniquement les statistiques agrégées, anomalies pertinentes et résultats nécessaires.
- Limiter les sorties du terminal et éviter les recherches récursives non ciblées. Enregistrer les résultats détaillés dans les fichiers appropriés.
- Ne pas répéter les audits déjà validés ni dupliquer la documentation existante. Éviter les investigations techniques sans impact sur les objectifs métier.
- Limiter les tentatives répétitives lorsqu’une approche échoue et changer de stratégie.
- Maintenir AGENTS.md concis et référencer les documents détaillés plutôt que reproduire leur contenu. Actualiser PROJECT_STATE.md après chaque lot significatif.
- Ne pas multiplier les agents parallèles sans bénéfice démontré.

## Autonomie

Conserver la validation phase par phase. Organiser chaque phase en lots de travail cohérents, sans demander de validation humaine intermédiaire. Préserver les contrôles qualité, la reproductibilité, les tests, les règles de sécurité et les exigences méthodologiques. Aucun commit ni push sans validation humaine.
