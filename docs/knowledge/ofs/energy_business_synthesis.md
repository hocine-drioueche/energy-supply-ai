---
document_id: "OFS_KNOWLEDGE_004"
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
  - "energy_business_latest_synthesis.csv"
  - "energy_business_key_indicators.csv"
  - "energy_business_module_usage.csv"
  - "energy_business_mapping_coverage.csv"
---

# Synthese economique et energetique OFS

## Validation technique precedente

93 controles sur 93 reussis.

52 rapports produits par les trois audits precedents.

Les donnees sources n'ont pas ete modifiees.

## Synthese des indicateurs

| business_id | index_label_fr | index_value | published_mom_pct | published_yoy_pct | cumulative_change_pct | jan_nov_change_pct | annualized_log_volatility_pct | weight_pct | contribution_pp | scope | additive_rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| core_inflation_1 |     Inflation sous-jacente 1 | 100.6555 | 0.0000 | 0.6000 | 5.6608 | 0.3962 | 0.3904 | 84.2050 | 0.0350 | Swiss national consumer price statistics | False |
| core_inflation_2 |     Inflation sous-jacente 2 | 101.0043 | 0.1000 | 0.9000 | 8.6343 | 0.5986 | 0.4991 | 61.8770 | 0.0350 | Swiss national consumer price statistics | False |
| cpi_total | Total | 101.4107 | -0.3000 | 1.4000 | 8.4150 | 0.6522 | 0.8868 | 100.0000 | -0.2670 | Swiss national consumer price statistics | False |
| diesel |                     Diesel | 129.4974 | -2.9000 | 31.3000 | 50.8243 | 16.6898 | 10.3470 | 0.5300 | -0.0200 | Swiss national consumer price statistics | False |
| district_heating |             Chauffage à distance | 105.2009 | 0.4000 | 5.2000 | 45.4385 | 0.1179 | 3.9585 | 0.1440 | 0.0010 | Swiss national consumer price statistics | False |
| electricity |             Electricité | 97.0311 | 0.0000 | -3.0000 | 41.9380 | -2.9689 | 8.7121 | 2.0700 | 0.0000 | Swiss national consumer price statistics | False |
| energy_and_fuels |     Energie et carburants | 112.8483 | -2.3000 | 12.6000 | 49.8825 | 5.5897 | 6.4027 | 5.0780 | -0.1310 | Swiss national consumer price statistics | False |
| energy_total |         Energie | 108.2186 | -0.8000 | 7.4000 | 58.2821 | 2.4614 | 6.8005 | 3.3750 | -0.0300 | Swiss national consumer price statistics | False |
| gas |             Gaz | 100.2639 | 0.1000 | 0.3000 | 43.1317 | -3.0903 | 9.2896 | 0.5710 | 0.0010 | Swiss national consumer price statistics | False |
| heating_oil |             Mazout | 175.5357 | -4.5000 | 65.9000 | 117.8306 | 34.6397 | 20.5353 | 0.4190 | -0.0340 | Swiss national consumer price statistics | False |
| housing_energy |     Logement et énergie | 102.3330 | 0.0000 | 2.2000 | 20.5726 | 1.5657 | 1.0554 | 25.5950 | -0.0020 | Swiss national consumer price statistics | False |
| motor_fuels |                 Carburant | 122.0235 | -4.7000 | 22.9000 | 40.0849 | 11.7893 | 9.7374 | 1.7030 | -0.1010 | Swiss national consumer price statistics | False |
| petrol |                     Essence | 119.0651 | -5.6000 | 19.5000 | 36.0811 | 9.7745 | 9.8612 | 1.1500 | -0.0790 | Swiss national consumer price statistics | False |
| wood_heating |             Bois de chauffage | 107.8028 | 1.5000 | 9.5000 | 27.5717 | 7.8702 | 7.4636 | 0.1710 | 0.0030 | Swiss national consumer price statistics | False |
| wood_pellets |                     Pellets de bois | 118.0243 | 3.2000 | 22.4000 | 43.1840 | 17.8500 | 12.7573 | 0.0730 | 0.0030 | Swiss national consumer price statistics | False |

Les lignes comprennent des agregats et des composantes.
Ne pas additionner toutes les ponderations ou contributions.

## Utilisation dans EnergySupply AI

| module_id | module_name | proposed_usage | relevance | mandatory_limitation |
| --- | --- | --- | --- | --- |
| M01 | Energy Data Management | Catalogue, provenance, unites et qualite | direct | Preserver editions et valeurs sources |
| M02 | Forecasting | Indices macroeconomiques comme variables candidates | conditional | Disponibilite historique a reconstruire; eviter toute fuite temporelle |
| M03 | Market Intelligence | Inflation, tendances et contributions energetiques | direct | Ne pas confondre prix de detail et prix de gros |
| M04 | Short-Term Operations | Contexte economique mensuel | contextual | Pas de signal intraday ni de nomination |
| M05 | Portfolio and Risk | Scenarios macroeconomiques complementaires | conditional | Pas de mesure directe du risque de portefeuille |
| M06 | Tariff Analytics | Prix nationaux et budgets indicatifs | direct | Pas de facture ni de tarif reel Viteos |
| M07 | Green Energy and Certificates | Contexte des prix des combustibles | contextual | Pas de prix de garanties d'origine |
| M08 | AI Energy Copilot | Connaissances, limites et interpretation | direct | RAG documentaire et calculs via SQL/MCP |

## Limites de rapprochement

Le business_id est un identifiant analytique interne.
Il ne constitue pas une preuve d'equivalence officielle.

Les valeurs manquantes restent manquantes.
Aucune exposition reelle du portefeuille Viteos
n'est deduite de ces statistiques nationales.
