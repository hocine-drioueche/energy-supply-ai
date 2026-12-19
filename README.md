# EnergySupply AI

J’ai conçu EnergySupply AI comme un prototype indépendant de Data Science, Business Intelligence, IA et MLOps pour l’approvisionnement énergétique suisse. Le cas d’usage est inspiré de Viteos, sans affiliation officielle ni accès à ses systèmes internes.

Mon parcours professionnel s’inscrit entièrement dans le domaine de la santé, avec plus de treize ans dans le secteur hospitalier en France. Ce projet de portfolio applique mes compétences statistiques et data à un autre domaine métier ; il ne représente pas une expérience professionnelle dans l’énergie.

Les huit modules et les 69 exigences sont conservés dans le [cahier des charges](docs/02_business_requirements.md) et la [matrice de traçabilité](docs/16_requirements_coverage.md). Les portefeuilles, factures et GO sont simulés ; les séries publiques CH/NE gardent leur périmètre. Les modèles et le LLM ne sont pas promus pour l’exploitation.

## Démarrer

Python 3.12 et un environnement `.venv` sont requis. Le [guide de prise en main](docs/17_user_guide.md) couvre installation, restauration des preuves, parcours, téléchargements et incidents.

```bash
.venv/bin/python -m pip install -r requirements.lock -r requirements-dev.txt
.venv/bin/python -m scripts.release.doctor
.venv/bin/python -m pytest -q -m 'not local_data'
```

Un clone neuf contient le code et la documentation, sans les données métier. Le diagnostic `source_only` est attendu tant que les preuves locales approuvées ne sont pas restaurées. Aucun secret n’est requis pour les tests synthétiques. Bruts, rapports détaillés, modèles, cotations Investing et exports restent locaux et exclus de Git.

Avec les preuves présentes, lancer séparément les applications :

```bash
.venv/bin/python -m streamlit run app/dashboard.py --server.port=8501
.venv/bin/python -m streamlit run app/copilot.py --server.port=8502
```

Ouvrir respectivement `http://127.0.0.1:8501` et `http://127.0.0.1:8502`. Le mode local du copilot fait référence. Exemple : « Couverture GO du scénario décalage saisonnier en 2027 ». Les sources et hypothèses accompagnent les réponses ; les actions sensibles sont refusées sans exécuteur métier.

## Fonctionnalités et limites

| Module | Livraison |
|---|---|
| M01 — EDM | Collectes explicites, archives versionnées, qualité et traçabilité sur quinze familles de sources. |
| M02 — Prévisions | Expériences CH/NE rétrospectives, références, tests temporels, intervalles et candidats séparés. Gaz final conditionnel, modèles non promus. |
| M03 — Marchés | Spot CH et contexte gaz/FX/météo, volatilité et échanges. Futures TTF homogènes non qualifiés. |
| M04 — Court terme | Positions et ajustements fictifs ; demande réelle de demain et service de piquet non qualifiés. Alertes/rapport quotidien/incidents métier partiels. |
| M05 — Portefeuille et risques | Contrats fictifs, quatre stratégies, 10 000 scénarios et risque de dépassement de budget. |
| M06 — Tarifs | Tarifs publics, comparaisons, factures et reprise simulées ; anomalies conservées. |
| M07 — Énergie verte | Production publiée CH, mix déclaré, données Pronovo, GO et transition simulées. Veille documentaire sans certification de conformité. |
| M08 — Copilot | Corpus local, sept spécialistes, MCP/REST, rapports et citations ; recherche imparfaite, LLM optionnel non promu, refus des actions sensibles. |

Le dashboard propose huit vues et des exports CSV/Excel locaux. L’infrastructure ajoute MLflow SQLite, DVC local, journaux segmentés, sondes et livraison Docker/Kubernetes testée sur cluster isolé. Aucune transaction, notification externe, exposition publique ou consommation réelle de Viteos n’est créée. Le respect technique des tests ne signifie pas qualification opérationnelle des 69 exigences.

## Documentation et preuves

Phase 12 terminée techniquement : 209 tests locaux, 161 tests sans données privées et parcours Chromium des huit vues avec téléchargements rapprochés. Dix artefacts de livraison, dont l’archive des sources, sont vérifiés par recette et rejeu. La livraison `4e6740a` est publiée sur `origin/main`, avec [CI distante réussie](https://github.com/hocine-drioueche/energy-supply-ai/actions/runs/49626035430). Les réserves fonctionnelles et statistiques restent explicites.

- [Guide utilisateur et livraison](docs/17_user_guide.md), [dashboard](docs/12_dashboard.md), [API/MCP](docs/13_api_mcp.md), [copilot](docs/14_copilot.md), [exploitation](docs/15_operations.md).
- [Architecture](docs/06_architecture.md), [méthodologie](docs/07_methodology.md), [workflow des données](docs/08_data_workflow.md), [dictionnaire](docs/04_data_dictionary.md).
- [Matrice des 69 exigences](docs/16_requirements_coverage.md), [clôture finale](docs/handover/PHASE_12_COMPLETION_REPORT.md), [réserves finales](docs/handover/PHASE_12_REMAINING.md).
- [État courant](docs/handover/PROJECT_STATE.md), [feuille de route](docs/09_roadmap.md) et [décisions techniques](docs/handover/TECHNICAL_DECISIONS.md).

Les clôtures et rapports de phases antérieures sont conservés. Les résultats détaillés sont locaux ; le code, la configuration et la documentation autorisée sont versionnés. L’exploitation, la promotion des modèles et le transfert des données restent conditionnés par leur qualification métier, statistique et juridique.
