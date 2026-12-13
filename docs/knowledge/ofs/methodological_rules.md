---
document_id: "OFS_KNOWLEDGE_005"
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
  - "energy_indices_data_engineering_rules.csv"
  - "energy_weights_contributions_rules.csv"
  - "energy_prices_ter_methodological_rules.csv"
  - "energy_business_methodological_rules.csv"
---

# Regles methodologiques et gouvernance OFS

## Regles consolidees

| knowledge_rule_id | description | status | source_report |
| --- | --- | --- | --- |
| SRC-15.7.1:OFS_EN_001 | Use latest vintage for current analysis | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_002 | Preserve historical source vintage | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_003 | Never treat price indices as CHF prices | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_004 | Never treat retail CPI as wholesale prices | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_005 | Do not interpret national CPI as Viteos tariffs | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_006 | Do not impute missing observations | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_007 | Rebase only with a valid anchor | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_008 | Compare identical calendar periods | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_009 | Separate complete and partial annual means | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_010 | Preserve published and calculated returns | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_011 | Do not use index volatility as portfolio VaR | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_012 | Historical monthly patterns are descriptive | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_013 | Respect publication dates in forecasting | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.1:OFS_EN_014 | Do not infer cross-vintage semantic equivalence | audit_decision | energy_indices_data_engineering_rules.csv |
| SRC-15.7.2:OFS_W_001 | Preserve published annual weights | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_002 | Weights are percentages, not market shares | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_003 | Do not forward-fill unpublished weights | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_004 | Preserve source edition and basket year | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_005 | Cross-edition comparisons remain conditional | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_006 | Do not add parents and children together | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_007 | Preserve zero and missing as distinct values | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_W_008 | Hierarchy residuals require interpretation | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_001 | Use published monthly contributions | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_002 | Contributions expressed in percentage points | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_003 | Do not derive contributions from weight alone | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_004 | Do not sum monthly contributions into annual inflation | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_005 | Do not interpret CPI weights as Viteos exposure | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_006 | Do not impute unpublished December 2026 values | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.2:OFS_C_007 | Separate official and exploratory decompositions | audit_decision | energy_weights_contributions_rules.csv |
| SRC-15.7.3-ter:P01 | Use price indices to describe price evolution | source_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P02 | Average prices are indicative national price levels | source_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P03 | Prices include VAT and taxes | source_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P04 | Preserve original price values and annotations | engineering_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P05 | Never interpret a footnote number as a price | engineering_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P06 | Do not impute unavailable historical prices | engineering_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P07 | Gas methodology and profiles changed in May 1993 | historical_break | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P08 | Electricity type II definition changed in January 1999 | historical_break | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P09 | Electricity type IV changed in May 2000 | historical_break | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P10 | Some electricity profiles available from 2001 | historical_break | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P11 | Annual heating oil prices through 1996 use CHF/100kg | historical_unit | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P12 | Historical monthly oil unit remains unconfirmed | open_review_no_numeric_impact | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P13 | Partial-year footnotes require series-level interpretation | open_review | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P14 | Annual aggregation formula is not confirmed | open_review | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P15 | Historical profile equivalence is not confirmed | open_review | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P16 | Reference consumption applies to documented current profiles | usage_restriction | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P17 | Annualized budgets are not observed invoices | usage_restriction | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P18 | National average prices are not Viteos tariffs | usage_restriction | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P19 | Retail prices are not wholesale procurement costs | usage_restriction | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P20 | Historical point-in-time release dates are not reconstructed | open_review | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P21 | Reject duplicate periods before extracting observations | engineering_rule | energy_prices_ter_methodological_rules.csv |
| SRC-15.7.3-ter:P22 | Separate annual footnotes from annual data rows | engineering_rule | energy_prices_ter_methodological_rules.csv |

## Reserves non resolues

- Equivalence semantique entre editions.
- Hierarchie officielle des composantes.
- Formule individuelle des contributions.
- Methode officielle exacte d'arrondi.
- Formule d'agregation annuelle des prix moyens.
- Dates historiques de publication.
- Unite historique mensuelle du mazout avant 1997.

## Priorite des preuves

La documentation officielle prime sur les hypotheses
et interpretations produites pendant les audits.

Les rapports CSV constituent les preuves quantitatives.
Les syntheses Markdown constituent une couche explicative.

Ne pas transformer une hypothese en fait officiel.
Ne pas indexer les versions non validees dans le RAG.
