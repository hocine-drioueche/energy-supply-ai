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

La phase 05 est livrée en simulation : cinq contrats fictifs, quatre stratégies, 10 000 scénarios, risques de budget et stress tests. Les 92 tests passent et le rejeu est identique, y compris le classeur Excel. Aucune transaction réelle ; la phase 06 n’est pas engagée.

| Phase | Livraison et preuves |
|---|---|
| 00–01 | Initialisation, cadrage et audits terminés. |
| 02 | 47 vues DuckDB, quinze familles de sources. [Clôture et réserves](docs/handover/PHASE_02_COMPLETION_REPORT.md) |
| 03 | 32 tables, dix figures et analyse exploratoire. [Clôture et réserves](docs/handover/PHASE_03_COMPLETION_REPORT.md) |
| 04 | Modèles rétrospectifs et intervalles non qualifiés opérationnellement. [Clôture et réserves](docs/handover/PHASE_04_COMPLETION_REPORT.md) |
| 05 | Portefeuille fictif, VaR/ES de budget, huit figures et Excel. [Clôture et réserves](docs/handover/PHASE_05_COMPLETION_REPORT.md) |

Reprendre par [l’état du projet](docs/handover/PROJECT_STATE.md) et la [procédure hors ligne](docs/08_data_workflow.md). Le [rapport visuel de phase 05](reports/phase05/20261213T174948681145Z/index.html), le [classeur Excel](reports/phase05/20261213T174948681145Z/simulated_portfolio_risk.xlsx), les données et les modèles sont conservés localement et exclus de Git.

## Auteur

Hocine DRIOUECHE
