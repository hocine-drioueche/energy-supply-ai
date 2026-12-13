---
document_id: "OFS_KNOWLEDGE_003"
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
  - "energy_prices_ter_audit_summary.json"
  - "energy_prices_ter_latest_snapshot.csv"
  - "energy_prices_ter_source_footnotes.csv"
  - "energy_prices_ter_series_catalogue.csv"
---

# Prix moyens nationaux et profils de consommation OFS

## Perimetre

23 series mensuelles et 25 series annuelles.

8 306 prix numeriques sur 10 884 cellules examinees.

22 series mensuelles actives sont completes
de janvier 2015 a novembre 2026.

Le gaz de type I est une serie historique inactive
sur cette periode cible.

## Prix moyens de novembre 2026

| business_id | profile | price_original | unit_original | price_chf_mwh | price_chf_litre | price_chf_tonne |
| --- | --- | --- | --- | --- | --- | --- |
| gas_type_1 | I | Non disponible | CHF/kWh | Non disponible | Non disponible | Non disponible |
| gas_type_2 | II | 0.1491 | CHF/kWh | 149.1000 | Non disponible | Non disponible |
| gas_type_3 | III | 0.1431 | CHF/kWh | 143.1000 | Non disponible | Non disponible |
| gas_type_4 | IV | 0.1395 | CHF/kWh | 139.5000 | Non disponible | Non disponible |
| gas_type_5 | V | 0.1352 | CHF/kWh | 135.2000 | Non disponible | Non disponible |
| electricity_h1 | H1 | 0.3587 | CHF/kWh | 358.7000 | Non disponible | Non disponible |
| electricity_h2 | H2 | 0.3245 | CHF/kWh | 324.5000 | Non disponible | Non disponible |
| electricity_h3 | H3 | 0.2894 | CHF/kWh | 289.4000 | Non disponible | Non disponible |
| electricity_h4 | H4 | 0.2978 | CHF/kWh | 297.8000 | Non disponible | Non disponible |
| electricity_h5 | H5 | 0.2775 | CHF/kWh | 277.5000 | Non disponible | Non disponible |
| electricity_h6 | H6 | 0.2543 | CHF/kWh | 254.3000 | Non disponible | Non disponible |
| electricity_h7 | H7 | 0.2684 | CHF/kWh | 268.4000 | Non disponible | Non disponible |
| heating_oil_quantity_1 | Non disponible | 173.7000 | CHF/100L | Non disponible | 1.7370 | Non disponible |
| heating_oil_quantity_2 | Non disponible | 165.0300 | CHF/100L | Non disponible | 1.6503 | Non disponible |
| heating_oil_quantity_3 | Non disponible | 161.1900 | CHF/100L | Non disponible | 1.6119 | Non disponible |
| heating_oil_quantity_4 | Non disponible | 160.0000 | CHF/100L | Non disponible | 1.6000 | Non disponible |
| heating_oil_quantity_5 | Non disponible | 159.2600 | CHF/100L | Non disponible | 1.5926 | Non disponible |
| heating_oil_quantity_6 | Non disponible | 158.3800 | CHF/100L | Non disponible | 1.5838 | Non disponible |
| heating_oil_quantity_7 | Non disponible | 157.7000 | CHF/100L | Non disponible | 1.5770 | Non disponible |
| wood_pellets | Non disponible | 3624.1900 | CHF/6000kg | Non disponible | Non disponible | 604.0317 |
| petrol_95 | Non disponible | 2.0000 | CHF/L | Non disponible | 2.0000 | Non disponible |
| petrol_98 | Non disponible | 2.1100 | CHF/L | Non disponible | 2.1100 | Non disponible |
| diesel | Non disponible | 2.3400 | CHF/L | Non disponible | 2.3400 | Non disponible |

## Budgets indicatifs

| business_id | reference_consumption_kwh | price_chf_mwh | recalculated_budget_chf |
| --- | --- | --- | --- |
| gas_type_2 | 20000.00 | 149.10 | 2982.00 |
| gas_type_3 | 50000.00 | 143.10 | 7155.00 |
| gas_type_4 | 100000.00 | 139.50 | 13950.00 |
| gas_type_5 | 500000.00 | 135.20 | 67600.00 |
| electricity_h1 | 1600.00 | 358.70 | 573.92 |
| electricity_h2 | 2500.00 | 324.50 | 811.25 |
| electricity_h3 | 4500.00 | 289.40 | 1302.30 |
| electricity_h4 | 4500.00 | 297.80 | 1340.10 |
| electricity_h5 | 7500.00 | 277.50 | 2081.25 |
| electricity_h6 | 25000.00 | 254.30 | 6357.50 |
| electricity_h7 | 13000.00 | 268.40 | 3489.20 |

Formule : consommation annuelle en MWh multipliee
par le prix moyen en CHF/MWh.

Ces budgets ne sont ni des factures observees,
ni des tarifs Viteos, ni des previsions.

## Regle fondamentale

Utiliser les indices pour mesurer l'evolution des prix.
Utiliser les prix moyens pour decrire des niveaux indicatifs.

## Notes historiques de la source

| footnote_id | source_cell | source_text |
| --- | --- | --- |
| 1 | A69 | 1) Ab Mai 1993 neue Berechnung und Definition der Haushaltstypen / A partir de mai 1993 nouvelle méthode de calculation et nouvelle définition des types de consommation |
| 2 | A70 | 2) Verbrauchstyp I-VII = private Haushalte / Typ de consommation I à VII = consommation des ménages |
| 3 | A71 | 3) Verbrauchstyp II: Ab Januar 1999 geänderte Definition der Erhebungsposition / Type de consommation II: à partir de janvier 1999, changement d'enquête et nouvelle définition du typ II |
| 4 | A72 | 4)  Neuer Vebrauchstyp IV ab Mai 2000, nicht vergleichbar mit früheren Jahren / Ce type de consommation n'est plus comprable avec les années précédentes |
| 5 | A73 | 5) Erst ab 2001 erhältlich / Ces types de consommation sont  à disposition qu'à partir de 2001 |
| 6 | A74 | 6) Bis 1996 handelt es sich um Durchschnittspreise pro 100 Kilogramm (ca. 120 Liter) / Jusqu'en 1996, prix moyens pour 100 kg de mazout (ca. 120 litres). |
| 7 | A75 | 7) Oktober bis Dezember 1977 / octobre - décembre 1977 |
| 8 | A76 | 8) Juni bis Dezember 1993 / juin - décembre 1993 |
| 9 | A77 | 9) Juni bis Dezember 2000 / juin - décembre 2000 |
| 10 | A78 | 10) Nicht mehr im Verkauf / n'est plus en vente |
| 11 | A79 | 11)  Von 1970 - 1976 wurde nur Normalbenzin erhoben, die Preise für Superbenzin lagen während dieser Periode rund 4 - 5 Rappen höher. /   De 1970 à 1976, seul le prix de l'essence normale était relevé. Durant cette période, les prix de l'essence super étaient supérieurs d'environ 4-5 cts. |

L'equivalence historique des profils et la formule
d'agregation annuelle ne sont pas confirmees.
