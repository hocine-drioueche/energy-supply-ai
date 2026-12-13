---
document_id: "OFS_KNOWLEDGE_001"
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
  - "energy_indices_audit_summary.json"
  - "energy_indices_latest_snapshot.csv"
  - "energy_indices_descriptive_statistics.csv"
  - "energy_indices_ytd_comparison.csv"
---

# Indices des prix energetiques OFS

## Perimetre

Indices nationaux suisses des prix a la consommation.

Edition LIK25B25, base decembre 2025 = 100.

Periode cible : janvier 2015 a novembre 2026.

- 27 series analytiques.
- 3 861 observations attendues.
- 3 730 indices numeriques.
- 131 valeurs manquantes.
- 26 series completes.

## Definition des mesures

- MoM : variation par rapport au mois precedent.
- YoY : variation par rapport au meme mois de l'annee precedente.
- Variation cumulee : rapport entre les indices de debut et de fin.
- Janvier-novembre : comparaison des moyennes des onze memes mois.
- Volatilite : mesure descriptive des rendements logarithmiques.

## Resultats

Toutes les variations du tableau sont exprimees en pourcentage.

| business_id | published_mom_pct | published_yoy_pct | cumulative_change_pct | jan_nov_change_pct | annualized_log_volatility_pct |
| --- | --- | --- | --- | --- | --- |
| core_inflation_1 | 0.0000 | 0.6000 | 5.6608 | 0.3962 | 0.3904 |
| core_inflation_2 | 0.1000 | 0.9000 | 8.6343 | 0.5986 | 0.4991 |
| cpi_total | -0.3000 | 1.4000 | 8.4150 | 0.6522 | 0.8868 |
| diesel | -2.9000 | 31.3000 | 50.8243 | 16.6898 | 10.3470 |
| district_heating | 0.4000 | 5.2000 | 45.4385 | 0.1179 | 3.9585 |
| electricity | 0.0000 | -3.0000 | 41.9380 | -2.9689 | 8.7121 |
| energy_and_fuels | -2.3000 | 12.6000 | 49.8825 | 5.5897 | 6.4027 |
| energy_total | -0.8000 | 7.4000 | 58.2821 | 2.4614 | 6.8005 |
| gas | 0.1000 | 0.3000 | 43.1317 | -3.0903 | 9.2896 |
| heating_oil | -4.5000 | 65.9000 | 117.8306 | 34.6397 | 20.5353 |
| housing_energy | 0.0000 | 2.2000 | 20.5726 | 1.5657 | 1.0554 |
| motor_fuels | -4.7000 | 22.9000 | 40.0849 | 11.7893 | 9.7374 |
| petrol | -5.6000 | 19.5000 | 36.0811 | 9.7745 | 9.8612 |
| wood_heating | 1.5000 | 9.5000 | 27.5717 | 7.8702 | 7.4636 |
| wood_pellets | 3.2000 | 22.4000 | 43.1840 | 17.8500 | 12.7573 |

## Limites

Ces indices ne representent pas les prix de gros.
La volatilite observee ne mesure pas directement le risque
d'un portefeuille d'approvisionnement.

Les dates historiques de publication ne sont pas reconstruites.
L'equivalence semantique entre editions n'est pas confirmee.
