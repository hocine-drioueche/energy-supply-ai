# EnergySupply AI

## Intelligent Energy Procurement & Portfolio Management Assistant

Projet indépendant de Data Science, Business Intelligence,
Intelligence Artificielle et MLOps appliqué au marché
énergétique suisse.

## Objectifs

- Prévision de la consommation d'électricité et de gaz.
- Analyse des marchés énergétiques.
- Simulation de portefeuille et gestion des risques.
- Analyse tarifaire.
- Analyse des garanties d'origine et de la transition énergétique.
- Tableaux de bord et aide à la décision.
- Assistant intelligent basé sur des agents IA.

## Périmètre et transparence

Ce projet est inspiré des problématiques métier de Viteos.
Il ne constitue pas un outil officiel de l'entreprise.

Il repose sur des données accessibles publiquement et,
lorsque nécessaire, sur des simulations explicitement identifiées.

Les données internes, les contrats commerciaux et les positions
réelles du portefeuille de Viteos ne sont pas accessibles.

Les sources, licences, hypothèses et limites seront documentées.

## État du projet

Les phases 06 et 07 sont validées avec leurs réserves : production publiée CH, mix fournisseurs, 3,86 millions de lignes GO et scénarios fictifs pour la phase 07. Les 127 tests passent ; vingt tables, sept figures et un classeur Excel sont reproduits à l’identique. Le propriétaire a autorisé la publication des phases 06–07, puis le dashboard de phase 08 selon la feuille de route. Aucune transaction réelle.

La phase 08 est validée avec ses réserves : huit vues locales Streamlit/Plotly, vingt tables, filtres et exports CSV/Excel. Les 138 tests passent et quarante exports sont identiques au rejeu. L’inspection visuelle dans un navigateur reste à effectuer. [Guide du dashboard](docs/12_dashboard.md) · [Clôture technique et preuves](docs/handover/PHASE_08_COMPLETION_REPORT.md). Lancement : `.venv/bin/python -m streamlit run app/dashboard.py`. Le propriétaire autorise sa publication puis la phase 09 API/MCP.

La phase 08 est publiée dans `3ca17e4`. La phase 09 est validée avec réserves : API FastAPI locale, cinq outils et deux ressources MCP stdio, vingt tables en lecture seule et calculs sourcés. Les **154 tests** passent ; **67 artefacts** sont identiques au rejeu. Lancement REST : `.venv/bin/python -m app.api`. [Guide API/MCP](docs/13_api_mcp.md) · [Clôture technique et preuves](docs/handover/PHASE_09_COMPLETION_REPORT.md). Le propriétaire autorise sa publication et la réalisation de phase 10.

La phase 09 est publiée dans `1e66893`. La phase 10 est validée avec réserves : corpus local de dix-huit documents, sept spécialistes LangGraph, outils MCP et rapports sourcés. Les **175 tests** passent ; les 43 contrats évalués sont vérifiés, avec document cible dans les trois premiers résultats pour 8/10 questions mesurées. OpenAI est optionnel et non promu ; les essais réels aboutis et le dernier besoin de clarification sont conservés. [Guide du copilot](docs/14_copilot.md) · [Clôture technique et réserves](docs/handover/PHASE_10_COMPLETION_REPORT.md). Lancement : `.venv/bin/python -m streamlit run app/copilot.py --server.port 8502`.

| Phase | Livraison et preuves |
|---|---|
| 00–01 | Initialisation, cadrage et audits terminés. |
| 02 | 47 vues DuckDB, quinze familles de sources. [Clôture et réserves](docs/handover/PHASE_02_COMPLETION_REPORT.md) |
| 03 | 32 tables, dix figures et analyse exploratoire. [Clôture et réserves](docs/handover/PHASE_03_COMPLETION_REPORT.md) |
| 04 | Modèles rétrospectifs et intervalles non qualifiés opérationnellement. [Clôture et réserves](docs/handover/PHASE_04_COMPLETION_REPORT.md) |
| 05 | Portefeuille fictif, VaR/ES de budget, huit figures et Excel. [Clôture et réserves](docs/handover/PHASE_05_COMPLETION_REPORT.md) |
| 06 | Tarifs publics, factures et reprise simulées, huit figures et Excel. [Clôture et réserves](docs/handover/PHASE_06_COMPLETION_REPORT.md) |
| 07 | Production, mix, garanties d’origine et transition fictive. [Clôture et réserves](docs/handover/PHASE_07_COMPLETION_REPORT.md) |
| 08 | Dashboard local et exports ; validé avec réserves. [Clôture technique et réserves](docs/handover/PHASE_08_COMPLETION_REPORT.md) |
| 09 | API locale et MCP stdio ; validé avec réserves. [Clôture technique et réserves](docs/handover/PHASE_09_COMPLETION_REPORT.md) |
| 10 | Copilot local, RAG et spécialistes ; validé avec réserves. [Clôture technique et réserves](docs/handover/PHASE_10_COMPLETION_REPORT.md) |
| 11 | MLflow/DVC locaux, surveillance et livraison Docker/Kubernetes ; 190 tests, trente artefacts identiques au rejeu. [Clôture validée avec réserves](docs/handover/PHASE_11_COMPLETION_REPORT.md) · [Exploitation](docs/15_operations.md) |

Reprendre par [l’état du projet](docs/handover/PROJECT_STATE.md) et la [procédure hors ligne](docs/08_data_workflow.md). Le [rapport visuel de phase 07](reports/phase07/20261214T134310621773Z/index.html), le [classeur Excel](reports/phase07/20261214T134310621773Z/green_energy_simulations.xlsx), les rapports antérieurs, les données et les modèles sont conservés localement et exclus de Git.

## Auteur

Hocine DRIOUECHE
