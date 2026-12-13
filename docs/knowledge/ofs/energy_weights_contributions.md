---
document_id: "OFS_KNOWLEDGE_002"
source_id: "SRC-15"
organization: "OFS"
language: "fr"
audit_stage: "SRC-15.7.4"
validated_at_utc: "2026-12-10T17:38:39.383498+00:00"
reference_period: "2026-11"
document_type: "derived_audit_knowledge"
validation_status: "validated_with_reservations"
rag_indexing_allowed: true
generated_at_utc: "2026-12-10T17:35:51.907904+00:00"
source_reports:
  - "energy_weights_contributions_audit_summary.json"
  - "energy_weights_all_observations.csv"
  - "energy_contributions_latest_snapshot.csv"
  - "energy_weights_hierarchy_checks.csv"
  - "energy_contributions_monthly_decomposition.csv"
---

# Ponderations et contributions energetiques OFS

## Ponderations

Les poids sont des pourcentages du panier IPC.

77 poids numeriques sont disponibles sur 260 cellules.
Les annees disponibles sont 2021, 2022 et 2026.

Ne pas interpoler les annees absentes.
Ne pas assimiler ces poids a des parts de marche.

## Contributions

872 contributions numeriques sur 899 cellules.
Les contributions sont exprimees en points de pourcentage.

Les contributions mensuelles publiees ne doivent pas etre
additionnees pour reconstruire une inflation annuelle.

## Decomposition de novembre 2026

| edition | period | cpi_total | district_heating | electricity | energy_and_fuels | energy_total | gas | heating_oil | motor_fuels | wood_heating | candidate_energy_children_sum_pp | energy_decomposition_residual_pp | energy_plus_fuels_candidate_pp | energy_and_fuels_residual_pp | other_cpi_components_residual_pp | decomposition_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIK25B25 | 2026-11 | -0.2670 | 0.0010 | 0.0000 | -0.1310 | -0.0300 | 0.0010 | -0.0340 | -0.1010 | 0.0030 | -0.0290 | -0.0010 | -0.1310 | 0.0000 | -0.1360 | exploratory_not_official_hierarchy |

## Principaux contributeurs candidats

| business_id | contribution_pp | rank_by_absolute_contribution |
| --- | --- | --- |
| motor_fuels | -0.1010 | 1 |
| heating_oil | -0.0340 | 2 |
| wood_heating | 0.0030 | 3 |
| gas | 0.0010 | 4 |
| district_heating | 0.0010 | 4 |
| electricity | 0.0000 | 6 |

## Exception hierarchique

| edition | year | parent | parent_minus_children_pp | candidate_children |
| --- | --- | --- | --- | --- |
| LIK25B25 | 2026 | motor_fuels | 0.0230 | diesel\|petrol |

Cette verification est exploratoire.
La hierarchie officielle et la formule individuelle
des contributions ne sont pas confirmees.
