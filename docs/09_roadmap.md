# Feuille de route

| Phase | Objet |
|---|---|
| 00 | Initialisation terminée |
| 01 | Documentation, compréhension métier et audits. Clôture validée avec la réserve A44. |
| 02 | Data Engineering et pipelines : livraison technique terminée, réserves d’exploitation documentées |
| 03 | Analyse exploratoire : livraison technique terminée, réserves méthodologiques documentées |
| 04 | Modélisation et prévisions : livraison rétrospective terminée, réserves sur disponibilité et intervalles |
| 05 | Portefeuille et risques : simulation livrée, hypothèses et limites documentées |
| 06 | Tarification |
| 07 | Transition énergétique et certificats |
| 08 | Business Intelligence et dashboard |
| 09 | API et MCP |
| 10 | RAG et agents IA |
| 11 | MLOps, DevOps et Kubernetes |
| 12 | Tests, documentation et livraison finale |

Les phases 02 à 08 sont livrées et validées avec leurs réserves. Le 14 décembre 2026, le propriétaire autorise le commit/push de phase 08, puis la réalisation complète de la phase 09 « API et MCP ». La publication de phase 09 et le passage en phase 10 « RAG et agents IA » nécessitent une nouvelle validation. [Clôture de phase 08](handover/PHASE_08_COMPLETION_REPORT.md) · [Réserves de phase 08](handover/PHASE_08_REMAINING.md) · [État courant](handover/PROJECT_STATE.md)

La phase 08 est publiée dans `3ca17e4` sur `origin/main`. La phase 09 est terminée techniquement : API locale et MCP stdio, 154 tests réussis et 67 artefacts identiques au rejeu. Sa [clôture technique](handover/PHASE_09_COMPLETION_REPORT.md) reste soumise au propriétaire avec ses [réserves](handover/PHASE_09_REMAINING.md). Aucun passage en phase 10 effectué.

Le propriétaire valide ensuite la clôture et la publication de phase 09, ainsi que la réalisation complète de phase 10 « RAG et agents IA ». Publication de phase 10 et passage en phase 11 restent soumis à sa validation explicite.

La phase 09 est publiée dans `1e66893`. La phase 10 est terminée techniquement : copilot local, dix-huit documents, sept spécialistes, 175 tests et 96 artefacts locaux identiques au rejeu. Sa [clôture](handover/PHASE_10_COMPLETION_REPORT.md) est soumise au propriétaire avec ses [réserves](handover/PHASE_10_REMAINING.md), notamment la recherche documentaire à 8/10 et la variabilité du mode OpenAI non promu. Aucun passage en phase 11 effectué.

Le propriétaire valide ensuite la phase 10 avec ses réserves, son commit/push et la réalisation complète de phase 11 « MLOps, DevOps et Kubernetes ». Publication de phase 11 et passage en phase 12 nécessitent une nouvelle validation.

La phase 10 est publiée dans `f0bea3f`. La phase 11 est terminée techniquement : MLflow/DVC locaux, surveillance, journaux et livraison Docker/Kubernetes réellement testée sur un cluster isolé, puis arrêté. Les 190 tests passent, dont 142 indépendants des données privées ; trente artefacts sont identiques au rejeu. [Clôture et preuves](handover/PHASE_11_COMPLETION_REPORT.md) · [Réserves](handover/PHASE_11_REMAINING.md). Le propriétaire autorise le commit et le push de phase 11 le 15 décembre 2026 (« ok commit et push »). La phase 12 reste soumise à une nouvelle validation.

La phase 11 est publiée dans `a8636ac`, avec CI distante verte. Le propriétaire autorise ensuite la phase 12 complète, puis précise un périmètre jusqu’au commit : réalisation et commit couverts, push différé. La livraison finale conserve les huit modules et 69 exigences, sans qualification opérationnelle totale : 209 tests locaux, 161 sans données privées, parcours navigateur et téléchargements rapprochés, dix artefacts de livraison vérifiés par recette et rejeu. [Clôture finale](handover/PHASE_12_COMPLETION_REPORT.md) · [Réserves finales](handover/PHASE_12_REMAINING.md) · [Prise en main](17_user_guide.md). Aucune nouvelle phase ou promotion automatique prévue.
