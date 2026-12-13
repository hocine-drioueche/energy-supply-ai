---
document_id: "OFS_KNOWLEDGE_006"
source_id: "SRC-15"
organization: "OFS"
language: "fr"
audit_stage: "SRC-15.7.4"
validated_at_utc: "2026-12-10T17:38:39.383498+00:00"
reference_period: "2026-11"
document_type: "derived_audit_knowledge"
validation_status: "validated_with_reservations"
rag_indexing_allowed: false
generated_at_utc: "2026-12-10T17:35:51.907904+00:00"
source_reports:
  - "energy_business_rag_evaluation_questions.csv"
---

# Questions metier et evaluation du futur agent OFS

## Objectif

Preparer les futurs tests du module M08.

Ces questions ne constituent pas encore une evaluation executee.

| question_id | question | expected_tool | expected_answer_or_action | evidence_report |
| --- | --- | --- | --- | --- |
| OFS_Q01 | Pourquoi ne pas utiliser les prix moyens pour mesurer l'inflation ? | RAG | Utiliser les indices pour l'evolution des prix; les prix moyens decrivent des niveaux indicatifs. | energy_prices_ter_methodological_rules.csv |
| OFS_Q02 | Que represente la ponderation de l'electricite ? | RAG | Une part du panier IPC, pas une part de marche ni une exposition du portefeuille Viteos. | energy_weights_contributions_rules.csv |
| OFS_Q03 | Quel est le prix moyen national du profil H4 en novembre 2026 ? | SQL_MCP | Interroger electricity_h4 dans le snapshot des prix moyens; restituer unite et periode. | energy_prices_ter_latest_snapshot.csv |
| OFS_Q04 | Quelle est la contribution du gaz en novembre 2026 ? | SQL_MCP_RAG | Interroger gas dans les contributions publiees; exprimer en points de pourcentage. | energy_contributions_latest_snapshot.csv |
| OFS_Q05 | Peut-on sommer toutes les contributions energetiques ? | RAG | Non, les agregats et sous-composantes peuvent se chevaucher; hierarchie officielle non confirmee. | energy_weights_hierarchy_checks.csv |
| OFS_Q06 | Quel serait le budget H4 si le prix augmentait de 20 % ? | PYTHON_MCP | Appliquer un choc de 20 % au budget indicatif a consommation constante; ce n'est pas une prevision. | energy_business_budget_scenarios.csv |
| OFS_Q07 | Les prix OFS sont-ils les couts d'achat de Viteos ? | RAG | Non. Ce sont des statistiques nationales de prix a la consommation. | energy_prices_ter_methodological_rules.csv |
| OFS_Q08 | Peut-on utiliser les indices OFS dans un modele predictif historique ? | RAG | Seulement apres controle de la disponibilite temporelle et du risque de fuite de donnees. | energy_indices_audit_summary.json |
| OFS_Q09 | Pourquoi le gaz de type I est-il absent sur 2015-2026 ? | SQL_MCP_RAG | La serie historique n'est plus active sur la periode cible; ne pas imputer. | energy_prices_ter_coverage.csv |
| OFS_Q10 | Les editions LIK20B20 et LIK25B25 sont-elles parfaitement equivalentes ? | RAG | Non confirme. Conserver les editions et les reserves semantiques. | energy_weights_contributions_audit_summary.json |
| OFS_Q11 | Quelle composante contribue le plus en valeur absolue en novembre 2026 ? | SQL_MCP | Interroger le classement des six composantes candidates et preciser son perimetre. | energy_business_latest_drivers.csv |
| OFS_Q12 | Peut-on utiliser la volatilite des indices comme volatilite du marche de gros ? | RAG | Non. La volatilite descriptive de l'IPC ne mesure pas le risque de marche de gros. | energy_indices_descriptive_statistics.csv |

## Strategie d'evaluation

Verifier la pertinence des documents recuperes,
l'exactitude des chiffres, les unites, les dates,
les citations et le respect des limites methodologiques.

Les questions quantitatives doivent interroger les donnees.
Les questions methodologiques doivent recuperer les documents.

L'agent doit signaler les informations non disponibles
et ne pas inventer de valeurs.
