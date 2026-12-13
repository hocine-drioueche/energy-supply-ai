# SRC-13 - Banque nationale suisse (BNS)

## Fiche d'audit des donnees - EnergySupply AI

Generation UTC : 2026-12-09T19:28:03.845516+00:00

---

## 1. Identification de la source

- Identifiant : SRC-13
- Producteur : Banque nationale suisse (BNS / SNB)
- Cube statistique : devkum
- Domaine : taux de change
- Frequence : mensuelle
- Version : 20261201_1430
- Date d'audit : 9 decembre 2026
- Projet : EnergySupply AI
- Nature : donnees statistiques publiques indicatives
- Statut : audit technique termine avec reserves

---

## 2. Provenance et references officielles

- Portail : https://data.snb.ch/fr
- Cube : https://data.snb.ch/fr/topics/ziredev/cube/devkum
- API : https://data.snb.ch/en/help_api
- Base REST : https://data.snb.ch/api/cube/devkum
- Conditions : https://data.snb.ch/en/topics/texts/doc/introduction
- Responsabilite : https://www.snb.ch/en/srv/disclaimer_liability
- Cours actuels : https://www.snb.ch/en/srv/current_interest_exchange_rates

Les conditions specifiques aux fournisseurs tiers
doivent etre verifiees avant redistribution.

---

## 3. Inventaire physique

| file | bytes | status |
| --- | --- | --- |
| snb-data-devkum-fr-all-20261201_1430.csv | 2050510 | verified |
| snb-data-devkum-fr-all-20261201_1430.xlsx | 278290 | verified |
| snb-data-devkum-fr-selection-20261201_1430.csv | 12540 | verified |
| snb-data-devkum-fr-selection-20261201_1430 (1).csv | 9419 | verified |
| snb-data-devkum-fr-selection-20261201_1430.xlsx | 8559 | verified |

Taille totale : 2359318 octets.

---

## 4. Integrite et empreintes SHA-256

| file | sha256 |
| --- | --- |
| snb-data-devkum-fr-all-20261201_1430.csv | 20b66bf589517bdfd5060b977179fe87b5b9a34149db564f1bcb1f6de54fa8a8 |
| snb-data-devkum-fr-all-20261201_1430.xlsx | 66046f73541b944399693b31878555df9da59bae59bf35b3291b0bd34f7e42c7 |
| snb-data-devkum-fr-selection-20261201_1430.csv | bfb797c4be19cc814681a11f3eda5b3cb94f7703ae0fe9391b0f2779df44bb1d |
| snb-data-devkum-fr-selection-20261201_1430 (1).csv | f50c91cf2e78ff7cbf23e4391a570d8df5dacb5d3e8094d410fb1e1691b5622f |
| snb-data-devkum-fr-selection-20261201_1430.xlsx | 032f9eb992834a7ad09d12a989e312e7694bb350b46eb94c17f9eaad90281813 |

Les cinq empreintes correspondent aux empreintes de l'inventaire initial.

---

## 5. Structure des fichiers

Trois fichiers CSV et deux fichiers XLSX.

CSV :
- Encodage UTF-8 avec BOM.
- Separateur point-virgule.
- Trois lignes introductives avant l'en-tete.
- Colonnes : Date, D0, D1, Value.
- Date au format AAAA-MM.
- Valeurs absentes conservees.

Cle naturelle au sein d'une version :
Date + D0 + D1.

Les versions successives doivent etre distinguees.

---

## 6. Dimensions et metadonnees

D0 :
- M0 : moyenne mensuelle.
- M1 : fin de mois.

D1 :
- Monnaie ou instrument de change.
- Certains cours sont exprimes pour 100 unites.

Metadonnees API des six series prioritaires :
- Frequence P1M.
- Cours a 11 h en CHF.
- EUR1 : CHF pour 1 EUR.
- USD1 : CHF pour 1 USD.
- USD3M : cours a terme USD de maturite 3 mois.
- USD6M : cours a terme USD de maturite 6 mois.

Les cours de fin de mois ne sont pas assimiles
a des cours de cloture negociables.

---

## 7. Comparaison et redondance

Resultats des controles precedents :

| Comparaison | Cles communes |
| --- | ---: |
| CSV complet / XLSX complet | 73170 |
| CSV complet / CSV selection (1) | 286 |
| CSV complet / CSV selection | 364 |
| CSV complet / XLSX selection | 286 |
| CSV selection (1) / XLSX selection | 286 |

Concordance numerique a la tolerance retenue : 100 %.

Comparaison des fichiers complets :
- 25424 valeurs numeriques strictement identiques.
- 299 ecarts compatibles avec la precision numerique.
- 47447 valeurs absentes dans les deux formats.
- Ecart maximal rapporte : 2e-16.

Le CSV complet constitue la source canonique.
Les autres fichiers sont conserves comme references.
Ces resultats proviennent des controles anterieurs,
non recalcules par le present generateur.

---

## 8. Qualite temporelle et numerique

| indicator | value |
| --- | --- |
| rows | 73170 |
| series | 54 |
| first_month | 1914-01 |
| last_month | 2026-11 |
| expected_months | 1355 |
| observed_months | 1355 |
| missing_global_months | 0 |
| invalid_dates | 0 |
| duplicate_key_rows | 0 |
| empty_key_rows | 0 |
| valid_numeric | 25723 |
| missing_values | 47447 |
| invalid_numeric | 0 |
| infinite | 0 |
| zero | 0 |
| negative | 0 |
| missing_series_keys | 0 |
| internal_missing | 33 |

---

## 9. Classification des valeurs manquantes

| gap_type | count |
| --- | --- |
| before_first_valid | 47414 |
| internal_missing | 33 |

Les absences anterieures a la premiere valeur valide sont potentiellement structurelles. Leur cause exacte n'est pas demontree.

Aucune imputation n'est appliquee.

---

## 10. Couverture des series prioritaires

| series_id | d0 | d1 | priority | expected_months | observed_months | missing_keys | missing_values | valid_numeric | usable_positive | numeric_coverage_pct | positive_coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M0_EUR1 | M0 | EUR1 | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |
| M0_USD1 | M0 | USD1 | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |
| M0_USD3M | M0 | USD3M | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |
| M0_USD6M | M0 | USD6M | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |
| M1_EUR1 | M1 | EUR1 | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |
| M1_USD1 | M1 | USD1 | True | 143 | 143 | 0 | 0 | 143 | 143 | 100 | 100 |

Periode : janvier 2015 a novembre 2026.

858 valeurs positives sur 858 attendues.

Les 54 series totalisent 7722 valeurs positives sur cette periode.

---

## 11. Selection des variables

| source_series | target_variable | frequency | unit | instrument | aggregation | first_month | last_month | observations | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M0_EUR1 | eur_chf_monthly_avg | monthly | CHF per EUR | spot_reference | monthly_average | 2015-01 | 2026-11 | 143 | proposed_for_project |
| M0_USD1 | usd_chf_monthly_avg | monthly | CHF per USD | spot_reference | monthly_average | 2015-01 | 2026-11 | 143 | proposed_for_project |
| M1_EUR1 | eur_chf_month_end | monthly | CHF per EUR | spot_reference | month_end | 2015-01 | 2026-11 | 143 | proposed_for_project |
| M1_USD1 | usd_chf_month_end | monthly | CHF per USD | spot_reference | month_end | 2015-01 | 2026-11 | 143 | proposed_for_project |
| M0_USD3M | usd_chf_forward_3m | monthly | CHF per USD | forward | monthly_average | 2015-01 | 2026-11 | 143 | proposed_for_project |
| M0_USD6M | usd_chf_forward_6m | monthly | CHF per USD | forward | monthly_average | 2015-01 | 2026-11 | 143 | proposed_for_project |

---

## 12. Statistiques descriptives

| series | count | mean | std | min | 25% | 50% | 75% | max | median | cv_pct | first_value | last_value | total_change_pct | min_month | max_month |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf_monthly_avg | 143 | 1.040732 | 0.077204238 | 0.90912 | 0.963715 | 1.0659 | 1.093075 | 1.18815 | 1.0659 | 7.4182634 | 1.0983 | 0.91978 | -16.254211 | 2026-03 | 2018-04 |
| usd_chf_monthly_avg | 143 | 0.92781 | 0.064061135 | 0.77275 | 0.893175 | 0.93462 | 0.98097 | 1.0193 | 0.93462 | 6.9045532 | 0.9422 | 0.83117 | -11.784122 | 2026-02 | 2016-12 |
| eur_chf_month_end | 143 | 1.0399 | 0.077431588 | 0.91171 | 0.96117 | 1.06478 | 1.094585 | 1.19776 | 1.06478 | 7.446061 | 1.04424 | 0.9153 | -12.347736 | 2026-02 | 2018-04 |
| usd_chf_month_end | 143 | 0.92738147 | 0.064642523 | 0.7698 | 0.8998 | 0.93785 | 0.977325 | 1.0309 | 0.93785 | 6.9704351 | 0.9231 | 0.8397 | -9.0347741 | 2026-01 | 2015-11 |
| usd_chf_forward_3m | 143 | 0.92132168 | 0.064823661 | 0.7653 | 0.88515 | 0.9312 | 0.9758 | 1.0133 | 0.9312 | 7.0359423 | 0.9391 | 0.8218 | -12.490683 | 2026-02 | 2016-12 |
| usd_chf_forward_6m | 143 | 0.91478811 | 0.065437115 | 0.7581 | 0.88 | 0.9269 | 0.96965 | 1.0073 | 0.9269 | 7.1532537 | 0.9359 | 0.8127 | -13.1638 | 2026-02 | 2016-12 |

---

## 13. Statistiques annuelles

| year | eur_chf_month_end | eur_chf_monthly_avg | usd_chf_forward_3m | usd_chf_forward_6m | usd_chf_month_end | usd_chf_monthly_avg |
| --- | --- | --- | --- | --- | --- | --- |
| 2015 | 1.063505 | 1.0680833 | 0.95879167 | 0.95475833 | 0.96385833 | 0.96235 |
| 2016 | 1.0901383 | 1.09015 | 0.98038333 | 0.97521667 | 0.98844167 | 0.98511667 |
| 2017 | 1.1158758 | 1.1113833 | 0.97876667 | 0.97251667 | 0.982725 | 0.98469167 |
| 2018 | 1.15173 | 1.154745 | 0.96990833 | 0.96156667 | 0.97645833 | 0.97789167 |
| 2019 | 1.1110042 | 1.1127508 | 0.98569167 | 0.97788333 | 0.99245 | 0.99370917 |
| 2020 | 1.0711083 | 1.070215 | 0.9354 | 0.93206667 | 0.93473333 | 0.938965 |
| 2021 | 1.0797983 | 1.0814008 | 0.91161667 | 0.90925833 | 0.9137125 | 0.91384583 |
| 2022 | 1.0022075 | 1.0053425 | 0.94815 | 0.94085 | 0.9536875 | 0.9548325 |
| 2023 | 0.97154917 | 0.97166333 | 0.88955 | 0.8809 | 0.89725833 | 0.89849 |
| 2024 | 0.95295833 | 0.95250583 | 0.87140833 | 0.86274167 | 0.882375 | 0.88044083 |
| 2025 | 0.93645667 | 0.93713917 | 0.82214167 | 0.813625 | 0.82930833 | 0.83135583 |
| 2026 | 0.92270182 | 0.92364727 | 0.79339091 | 0.78528182 | 0.80322273 | 0.80150545 |

2026 est une annee incomplete : janvier a novembre.

---

## 14. Variations et volatilite

| series | observations | mean_log_change_pct | median_log_change_pct | monthly_volatility_pct | annualized_volatility_pct | min_log_change_pct | min_month | max_log_change_pct | max_month | skewness | excess_kurtosis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf_monthly_avg | 142 | -0.12491852 | -0.089976078 | 1.0850594 | 3.758756 | -3.7070726 | 2022-07 | 3.0470063 | 2017-08 | -0.22782712 | 0.87554151 |
| usd_chf_monthly_avg | 142 | -0.088298042 | -0.083898325 | 1.6779017 | 5.8124219 | -5.4269717 | 2025-04 | 4.6481136 | 2015-03 | -0.063567618 | 0.41704017 |
| eur_chf_month_end | 142 | -0.092811793 | -0.097808569 | 1.2745198 | 4.415066 | -3.4890668 | 2018-05 | 4.006597 | 2017-07 | 0.1562111 | 0.6377043 |
| usd_chf_month_end | 142 | -0.066685131 | -0.14306912 | 2.1499478 | 7.4476377 | -6.4606651 | 2025-04 | 4.6419273 | 2022-04 | -0.23586361 | -0.1764748 |
| usd_chf_forward_3m | 142 | -0.093961207 | -0.088882125 | 1.6749001 | 5.802024 | -5.7212258 | 2025-04 | 4.7193406 | 2015-03 | -0.10966111 | 0.53985173 |
| usd_chf_forward_6m | 142 | -0.099399011 | -0.12530176 | 1.6672834 | 5.7756391 | -5.7457677 | 2025-04 | 4.7612995 | 2015-03 | -0.11347749 | 0.57683821 |

Annualisation indicative par racine de 12.

Les variations des moyennes mensuelles ne sont pas des rendements directement negociables.

---

## 15. Volatilite glissante

| series | window_months | observations | mean_volatility_pct | max_volatility_pct | max_month | latest_volatility_pct |
| --- | --- | --- | --- | --- | --- | --- |
| eur_chf_monthly_avg | 6 | 137 | 3.3377025 | 6.9177259 | 2022-10 | 3.7421498 |
| eur_chf_monthly_avg | 12 | 131 | 3.4574171 | 5.4704955 | 2023-01 | 3.4551462 |
| eur_chf_monthly_avg | 24 | 119 | 3.6047479 | 4.5620257 | 2024-06 | 3.0983532 |
| usd_chf_monthly_avg | 6 | 137 | 5.4747854 | 10.329019 | 2025-04 | 2.8209275 |
| usd_chf_monthly_avg | 12 | 131 | 5.5918006 | 8.3272783 | 2025-07 | 4.4383816 |
| usd_chf_monthly_avg | 24 | 119 | 5.6779951 | 7.4436543 | 2025-06 | 6.0338049 |
| eur_chf_month_end | 6 | 137 | 4.132496 | 8.4622888 | 2022-10 | 5.2406004 |
| eur_chf_month_end | 12 | 131 | 4.223774 | 6.3977605 | 2023-04 | 4.1655188 |
| eur_chf_month_end | 24 | 119 | 4.338152 | 5.7279989 | 2024-03 | 3.6647302 |
| usd_chf_month_end | 6 | 137 | 7.3968556 | 12.265865 | 2016-03 | 6.5325376 |
| usd_chf_month_end | 12 | 131 | 7.3847713 | 10.108871 | 2016-03 | 7.382605 |
| usd_chf_month_end | 24 | 119 | 7.3167276 | 9.1445175 | 2025-06 | 8.0219475 |

Fenetres analytiques : 6, 12 et 24 mois.

---

## 16. Correlations

### Niveaux

| series | eur_chf_monthly_avg | usd_chf_monthly_avg | eur_chf_month_end | usd_chf_month_end | usd_chf_forward_3m | usd_chf_forward_6m |
| --- | --- | --- | --- | --- | --- | --- |
| eur_chf_monthly_avg | 1 | 0.801538 | 0.99369243 | 0.79222639 | 0.8105725 | 0.81791844 |
| usd_chf_monthly_avg | 0.801538 | 1 | 0.79914381 | 0.98543873 | 0.99926077 | 0.99734386 |
| eur_chf_month_end | 0.99369243 | 0.79914381 | 1 | 0.79815578 | 0.80799145 | 0.81520925 |
| usd_chf_month_end | 0.79222639 | 0.98543873 | 0.79815578 | 1 | 0.98499565 | 0.98318206 |
| usd_chf_forward_3m | 0.8105725 | 0.99926077 | 0.80799145 | 0.98499565 | 1 | 0.99938477 |
| usd_chf_forward_6m | 0.81791844 | 0.99734386 | 0.81520925 | 0.98318206 | 0.99938477 | 1 |

### Variations logarithmiques

| series | eur_chf_monthly_avg | usd_chf_monthly_avg | eur_chf_month_end | usd_chf_month_end | usd_chf_forward_3m | usd_chf_forward_6m |
| --- | --- | --- | --- | --- | --- | --- |
| eur_chf_monthly_avg | 1 | 0.33511183 | 0.58012456 | 0.15468698 | 0.34018177 | 0.34440567 |
| usd_chf_monthly_avg | 0.33511183 | 1 | 0.24911308 | 0.62457842 | 0.9990396 | 0.9983277 |
| eur_chf_month_end | 0.58012456 | 0.24911308 | 1 | 0.39777465 | 0.24926396 | 0.25044681 |
| usd_chf_month_end | 0.15468698 | 0.62457842 | 0.39777465 | 1 | 0.62317286 | 0.62119333 |
| usd_chf_forward_3m | 0.34018177 | 0.9990396 | 0.24926396 | 0.62317286 | 1 | 0.99962294 |
| usd_chf_forward_6m | 0.34440567 | 0.9983277 | 0.25044681 | 0.62119333 | 0.99962294 | 1 |

La forte colinearite des series USD doit etre prise en compte dans les modeles.

---

## 17. Taux a terme et scenarios de change

### Ecarts spot / terme

| variable | count | mean | std | min | 25% | 50% | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| usd_spot | 143 | 0.92781 | 0.064061135 | 0.77275 | 0.893175 | 0.93462 | 0.98097 | 1.0193 |
| usd_forward_3m | 143 | 0.92132168 | 0.064823661 | 0.7653 | 0.88515 | 0.9312 | 0.9758 | 1.0133 |
| usd_forward_6m | 143 | 0.91478811 | 0.065437115 | 0.7581 | 0.88 | 0.9269 | 0.96965 | 1.0073 |
| forward_3m_minus_spot | 143 | -0.0064883217 | 0.0025924862 | -0.01144 | -0.008645 | -0.00726 | -0.0041 | -0.00055 |
| forward_6m_minus_spot | 143 | -0.013021888 | 0.004915515 | -0.02108 | -0.017225 | -0.0146 | -0.008735 | -0.00295 |
| forward_3m_relative_pct | 143 | -0.70881312 | 0.30398062 | -1.3670475 | -0.99713064 | -0.75995542 | -0.41492676 | -0.059701493 |
| forward_6m_relative_pct | 143 | -1.4207224 | 0.57509543 | -2.4066727 | -1.9705249 | -1.5691723 | -0.89652658 | -0.3202171 |
| forward_6m_minus_3m | 143 | -0.0065335664 | 0.0023655373 | -0.0101 | -0.0086 | -0.0073 | -0.00465 | -0.0021 |

### Scenarios hypothetiques

| currency | reference_month | foreign_currency_amount | reference_rate | shock_pct | scenario_rate | reference_cost_chf | scenario_cost_chf | additional_cost_chf |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR | 2026-11 | 1000000 | 0.91978 | -10 | 0.827802 | 919780 | 827802 | -91978 |
| EUR | 2026-11 | 1000000 | 0.91978 | -5 | 0.873791 | 919780 | 873791 | -45989 |
| EUR | 2026-11 | 1000000 | 0.91978 | -2 | 0.9013844 | 919780 | 901384.4 | -18395.6 |
| EUR | 2026-11 | 1000000 | 0.91978 | 0 | 0.91978 | 919780 | 919780 | 0 |
| EUR | 2026-11 | 1000000 | 0.91978 | 2 | 0.9381756 | 919780 | 938175.6 | 18395.6 |
| EUR | 2026-11 | 1000000 | 0.91978 | 5 | 0.965769 | 919780 | 965769 | 45989 |
| EUR | 2026-11 | 1000000 | 0.91978 | 10 | 1.011758 | 919780 | 1011758 | 91978 |
| USD | 2026-11 | 1000000 | 0.83117 | -10 | 0.748053 | 831170 | 748053 | -83117 |
| USD | 2026-11 | 1000000 | 0.83117 | -5 | 0.7896115 | 831170 | 789611.5 | -41558.5 |
| USD | 2026-11 | 1000000 | 0.83117 | -2 | 0.8145466 | 831170 | 814546.6 | -16623.4 |
| USD | 2026-11 | 1000000 | 0.83117 | 0 | 0.83117 | 831170 | 831170 | 0 |
| USD | 2026-11 | 1000000 | 0.83117 | 2 | 0.8477934 | 831170 | 847793.4 | 16623.4 |
| USD | 2026-11 | 1000000 | 0.83117 | 5 | 0.8727285 | 831170 | 872728.5 | 41558.5 |
| USD | 2026-11 | 1000000 | 0.83117 | 10 | 0.914287 | 831170 | 914287 | 83117 |

Les montants sont fictifs. Aucune exposition interne Viteos n'est utilisee.

Les cours a terme ne constituent ni des previsions certaines ni des prix executables.

---

## 18. Rupture methodologique avril 2018

| regime | series | months | return_observations | first_month | last_month | mean_level | std_level | monthly_volatility_pct | annualized_volatility_pct | min_level | max_level |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| before_2018_04 | eur_chf_monthly_avg | 39 | 38 | 2015-01 | 2018-03 | 1.0956538 | 0.036621829 | 1.1946452 | 4.1383722 | 1.0382 | 1.1725 |
| before_2018_04 | usd_chf_monthly_avg | 39 | 38 | 2015-01 | 2018-03 | 0.97509487 | 0.022834933 | 1.7506777 | 6.0645256 | 0.9316 | 1.0193 |
| before_2018_04 | eur_chf_month_end | 39 | 38 | 2015-01 | 2018-03 | 1.0954159 | 0.0388094 | 1.2787214 | 4.429621 | 1.03424 | 1.1752 |
| before_2018_04 | usd_chf_month_end | 39 | 38 | 2015-01 | 2018-03 | 0.97559231 | 0.025590545 | 2.2001218 | 7.6214455 | 0.9231 | 1.0309 |
| before_2018_04 | usd_chf_forward_3m | 39 | 38 | 2015-01 | 2018-03 | 0.97018462 | 0.022583058 | 1.7462458 | 6.049173 | 0.9272 | 1.0133 |
| before_2018_04 | usd_chf_forward_6m | 39 | 38 | 2015-01 | 2018-03 | 0.96485897 | 0.022427036 | 1.7489816 | 6.05865 | 0.9198 | 1.0073 |
| from_2018_04 | eur_chf_monthly_avg | 104 | 103 | 2018-04 | 2026-11 | 1.0201362 | 0.078435614 | 1.0154896 | 3.5177593 | 0.90912 | 1.18815 |
| from_2018_04 | usd_chf_monthly_avg | 104 | 103 | 2018-04 | 2026-11 | 0.91007817 | 0.065584103 | 1.6504761 | 5.717417 | 0.77275 | 1.01077 |
| from_2018_04 | eur_chf_month_end | 104 | 103 | 2018-04 | 2026-11 | 1.0190815 | 0.078138223 | 1.2345189 | 4.2764988 | 0.91171 | 1.19776 |
| from_2018_04 | usd_chf_month_end | 104 | 103 | 2018-04 | 2026-11 | 0.9093024 | 0.065644234 | 2.1149806 | 7.3265077 | 0.7698 | 1.01825 |
| from_2018_04 | usd_chf_forward_3m | 104 | 103 | 2018-04 | 2026-11 | 0.90299808 | 0.066045371 | 1.6482577 | 5.7097322 | 0.7653 | 1.0022 |
| from_2018_04 | usd_chf_forward_6m | 104 | 103 | 2018-04 | 2026-11 | 0.89601154 | 0.066426875 | 1.6368553 | 5.6702331 | 0.7581 | 0.9938 |

La variation traversant avril 2018 est exclue des comparaisons par regime.

Les differences observees ne permettent pas d'isoler un effet causal de la methodologie.

---

## 19. Documentation API

API REST accessible par GET.

Endpoints testes :

- /api/cube/devkum/lastUpdate
- /api/cube/devkum/dimensions/fr
- /api/cube/devkum/data/csv/fr
- /api/cube/devkum/data/json/fr

Parametres verifies :
dimSel, fromDate, toDate.

Aucune cle necessaire pour les requetes testees.

Les quotas numeriques et les garanties
de disponibilite restent non confirmes.


| endpoint | http_status | content_type | bytes | etag |
| --- | --- | --- | --- | --- |
| last_update | 200 | application/json | 65 | "044259c0040e751d3f21f1efc3ff123ba7297669c0e3b3ffec95d039d03b08a68" |
| dimensions | 200 | application/json | 1977 | "00afc43e2d2d6331bebd32850b4d263e0a6032ead4232926ef99bbed33c76eb62" |
| csv_selection | 200 | text/csv;charset=UTF-8 | 349 | "0cc205c197f63ac80265851694f55cbb3b45e45fafe626b70c6dfcd32a2574d05" |
| json_selection | 200 | application/json | 1296 | "032adf3934cc96f6b62e0dca3df5ba037cdc2c3ec37f4024c5b7ab290f95b4dff" |

---

## 20. Tests API et concordance locale

### Series spot

| Date | D0 | D1 | Value_local | Value_api | absolute_difference | status |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-10 | M0 | EUR1 | 0.92841 | 0.92841 | 0 | exact |
| 2026-10 | M0 | USD1 | 0.82854 | 0.82854 | 0 | exact |
| 2026-10 | M1 | EUR1 | 0.91961 | 0.91961 | 0 | exact |
| 2026-10 | M1 | USD1 | 0.82122 | 0.82122 | 0 | exact |
| 2026-11 | M0 | EUR1 | 0.91978 | 0.91978 | 0 | exact |
| 2026-11 | M0 | USD1 | 0.83117 | 0.83117 | 0 | exact |
| 2026-11 | M1 | EUR1 | 0.9153 | 0.9153 | 0 | exact |
| 2026-11 | M1 | USD1 | 0.8397 | 0.8397 | 0 | exact |

### Series a terme

| Date | D0 | D1 | Value_local | Value_api | _merge | absolute_difference | exact_match |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10 | M0 | USD3M | 0.8194 | 0.8194 | both | 0 | True |
| 2026-10 | M0 | USD6M | 0.8104 | 0.8104 | both | 0 | True |
| 2026-11 | M0 | USD3M | 0.8218 | 0.8218 | both | 0 | True |
| 2026-11 | M0 | USD6M | 0.8127 | 0.8127 | both | 0 | True |

12 observations sur 12 strictement identiques.

Le test porte uniquement sur octobre et novembre 2026.

La concordance historique exhaustive entre API et fichiers locaux n'a pas ete testee.

---

## 21. Versionnement et ETag

Version declaree : 20261201_1430.

Date d'edition et de publication :
1er decembre 2026 a 14 h 30.

Fuseau horaire non confirme.

La requete conditionnelle CSV retourne HTTP 304
avec un corps de zero octet.


```json
{
  "status": "tested",
  "etag_sent": "\"0cc205c197f63ac80265851694f55cbb3b45e45fafe626b70c6dfcd32a2574d05\"",
  "http_status": 304,
  "etag_received": "\"0cc205c197f63ac80265851694f55cbb3b45e45fafe626b70c6dfcd32a2574d05\"",
  "bytes": 0
}
```

### Metadonnees des taux a terme

```json
[
  {
    "metadata": {
      "key": "EPB@SNB.devkum{M0,USD3M}",
      "frequency": "P1M",
      "scale": "",
      "unit": "Cours à 11h en CHF"
    },
    "header": [
      {
        "dim": "Moyenne mensuelle/Fin de mois",
        "dimItem": "Moyenne mensuelle"
      },
      {
        "dim": "Monnaie",
        "dimItem": "USD cours à terme - Cours de change à 3 mois du dollar des États-Unis (CHF pour 1 USD)"
      }
    ]
  },
  {
    "metadata": {
      "key": "EPB@SNB.devkum{M0,USD6M}",
      "frequency": "P1M",
      "scale": "",
      "unit": "Cours à 11h en CHF"
    },
    "header": [
      {
        "dim": "Moyenne mensuelle/Fin de mois",
        "dimItem": "Moyenne mensuelle"
      },
      {
        "dim": "Monnaie",
        "dimItem": "USD cours à terme - Cours de change à 6 mois du dollar des États-Unis (CHF pour 1 USD)"
      }
    ]
  }
]
```

---

## 22. Strategie d'actualisation

Proposition pour la phase Data Engineering :

1. Controle quotidien leger de lastUpdate.
2. Comparaison de la version et de l'ETag.
3. Requete conditionnelle si necessaire.
4. HTTP 304 : aucun nouveau traitement.
5. HTTP 200 : verification du contenu.
6. Calcul SHA-256.
7. Validation du schema et des cles.
8. Detection des revisions historiques.
9. Conservation des versions.
10. Integration des donnees validees.

Prevoir timeout, retries limites, backoff,
journalisation et ecriture atomique.

Le pipeline de production n'est pas encore implemente.

---

## 23. Architecture cible

Source BNS -> API REST -> ingestion versionnee
-> controles qualite -> Parquet / DuckDB
-> modules analytiques -> tableau de bord / agent IA.

Champs proposes :

- source_id
- cube_id
- series_id
- observation_month
- currency
- quote_multiplier
- aggregation
- instrument
- maturity_months
- exchange_rate
- published_at
- available_at
- ingested_at
- source_version
- source_sha256
- methodology_regime
- quality_flag
- license_status

Schema propose, non encore implemente.

---

## 24. Integration dans les modules

| Module | Utilisation |
| --- | --- |
| M01 - EDM | Normalisation des prix en CHF |
| M02 - Forecasting | Variables macroeconomiques candidates |
| M03 - Market Intelligence | Suivi EUR/USD et taux a terme |
| M05 - Portfolio & Risk | Exposition et scenarios de change |
| M06 - Tariff Analytics | Contexte des couts d'approvisionnement |
| M08 - AI Energy Copilot | Explication des indicateurs |

Formule de cout :

Cout CHF = volume MWh x prix devise/MWh x CHF/devise.

Aucune transaction reelle ni recommandation
automatique de couverture.

---

## 25. Prevention du data leakage

Distinguer le mois observe de la date effective
de disponibilite de l'information.

Une moyenne mensuelle ne peut pas etre utilisee
avant sa publication.

Les dates historiques de disponibilite ne sont
pas reconstruites artificiellement.

Les revisions historiques doivent etre historisees.

Les jointures avec les autres sources doivent
respecter la disponibilite effective des donnees.

La version actuelle ne constitue pas une archive
complete des informations disponibles dans le passe.

La validation des modeles sera chronologique.

---

## 26. Licence et conditions d'utilisation

Statut : conditions examinees, reserves ouvertes.

Les conditions generales du portail statistique
prevoient une reutilisation non commerciale
compatible avec la finalite des donnees,
sous reserve des conditions applicables.

Les droits specifiques des fournisseurs tiers,
notamment Bloomberg lorsqu'il est concerne,
restent a confirmer pour le cube devkum.

L'audit ne constitue pas une autorisation juridique
de redistribution.

- Attribution BNS obligatoire dans le projet.
- Usage statistique local retenu sous reserve.
- Prototype pedagogique conditionnel.
- Publication GitHub privee a verifier.
- Redistribution publique non autorisee par cet audit.
- Exploitation commerciale non validee.
- Transactions financieres reelles exclues.

Le caractere prive du depot ne dispense pas
du respect des droits applicables.

---

## 27. Registre des reserves

| ID | Reserve | Traitement |
| --- | --- | --- |
| SNB-001 | 47414 absences avant disponibilite | Conservation |
| SNB-002 | 33 lacunes historiques internes | Aucune imputation |
| SNB-003 | Rupture avril 2018 | Analyse de sensibilite |
| SNB-004 | Frequence mensuelle | Complement BCE quotidien |
| SNB-005 | Versions historiques indisponibles | Controle as-of |
| SNB-006 | Droits des fournisseurs tiers | Verification avant diffusion |
| SNB-007 | Cours indicatifs | Simulation uniquement |
| SNB-008 | Multiplicateurs monetaires | Normalisation explicite |
| SNB-009 | Conventions detaillees des forwards | A confirmer |
| SNB-010 | Quotas API inconnus | Limitation des appels |
| SNB-011 | Fuseau horaire de publication | A confirmer |
| SNB-012 | Test API limite a deux mois | Etendre en phase 02 |

SNB-012 : les six series prioritaires sont testees,
mais pas sur la totalite de leur historique.

---

## 28. Decisions Data Engineering

- Conserver les cinq fichiers bruts sans modification.
- Utiliser le CSV complet comme source canonique.
- Ne pas dupliquer les observations des autres exports.
- Conserver les 54 series dans le catalogue.
- Prioriser les six series EUR/USD selectionnees.
- Normaliser explicitement les multiplicateurs.
- Ne pas imputer les absences historiques.
- Conserver la rupture methodologique.
- Utiliser l'API pour les actualisations autorisees.
- Completer les analyses avec les donnees BCE.
- Ne pas assimiler les forwards a des previsions.
- Ne pas calculer de performance reelle de couverture
  sans contrats, prix executables et conventions.

Ces decisions sont des propositions d'architecture
pour la phase suivante.

---

## 29. Inventaire des rapports d'audit

Nombre de rapports : 40

| file | bytes | sha256 |
| --- | --- | --- |
| api_connectivity.json | 2986 | 9fe61fbdbdcfbef83114b101290073d3e30f96ed5ff8232ad4afd72158daa1b4 |
| api_endpoint_summary.csv | 1528 | a5a0186737a3f45aea3198e609cca33de885dde4ba2a8446ed2b7aec1b2fc945 |
| api_forward_comparison.csv | 264 | f7b086c41c622786d81d0b86daffac8732992d5a77f1fe7190132b6abf9d8928 |
| api_forward_metadata.json | 1431 | 72857aa505874449f3aee153b4d9e4cb5440a812816bdaf493e403ff366472c1 |
| api_local_comparison.csv | 422 | dbe9faaf292560dd71692c70d3fc9fa820d60873583116281330a0da5f382135 |
| cross_file_anomalies.csv | 134 | 33b254368cf9e38de6eb585698f46320674eed66c8018a14a1bd55acdf0d8e4f |
| cross_file_comparison_summary.csv | 505 | 28fbd8c5368303eb274bdf732222a3a4a646d2f7efd68e1e822be71639558813 |
| csv_structure_inventory.csv | 461 | 9d91adbc6cbcd8a3d2f40ebbf4961af0e8c57f7b4423a71b9a7ade8821be2a5f |
| duplicate_keys.csv | 21 | cbbdd00bc82850552a52820d81dbd0bdd8c5e9e5ac58ae5c20f0a5678fbf9899 |
| empty_keys.csv | 21 | cbbdd00bc82850552a52820d81dbd0bdd8c5e9e5ac58ae5c20f0a5678fbf9899 |
| excel_sheet_inventory.csv | 395 | 0ee22e54435ccab6525d7452e894a6682b3970b661d1eb4b88004dd0e4b1afe0 |
| file_inventory.csv | 691 | 3c740f5d390c85beda9912201df8b6703eb926b77696f80bf47ad49030460458 |
| file_previews.json | 50816 | d142626ede127656685305b5b1d99e76f69af8755d2719754b3da84c326251b6 |
| file_series_scope.csv | 8967 | e561c7fdc62b82bbdf85250cdb83de19a2b9bad95a7d03955c84878cf85445bb |
| fx_annual_statistics.csv | 8648 | ba95d756178391a12cb637b0f0a1430e3eab7896598ef777275c277eb47827a7 |
| fx_correlation_levels.csv | 825 | ae7d5ae2c83d6047c78053efcc9b2056089dcff28e8b7d16b1d6bc03968337b1 |
| fx_correlation_returns.csv | 839 | 67c5dfdb9799b839b24d8d232fce0a619427e7f1e9b40e4f1b0687f3666087ce |
| fx_currency_shock_scenarios.csv | 1262 | b13961bb28d5fa3a62777e19cdbf6da422956e0ec24dd81a90391e086d91bec2 |
| fx_descriptive_statistics.csv | 1204 | e39841ce812b36574d73f3d8f8e327d2b0fc0073f71d113090b05c2aecc555db |
| fx_forward_spreads.csv | 19459 | 251a8a93bccfc1051533c0b36b73c942998d77b7635d1981be5cddd16671d937 |
| fx_forward_spreads_summary.csv | 1221 | a583fdfb7ec182336d319fce4cfc0a28e747b3603e8c6ba968efad26b2c690a0 |
| fx_methodological_regimes.csv | 1900 | fbfbce626d028f6bc6de5c124177ed84140fe8c0d028e62ced7b769374542335 |
| fx_monthly_log_changes.csv | 17820 | cb70ffe956a7a7ef5eb84dfc2486fc721614e97b3b260b5dba001f5a8bf5e671 |
| fx_monthly_simple_changes.csv | 17808 | 08ed730ede7bcd9a158233cfac377b607dcf8551b690ec9797df5d04155a5cf3 |
| fx_return_statistics.csv | 1368 | ab9de9e68c34b02a43ba4a686e964b6f78c9fdf3f4ff1b24841368fae28f2d15 |
| fx_rolling_volatility.csv | 29809 | 659480189e900e5c1209ccc28f43dc96df7dd7c0a09c72f33c058551b31b1eb7 |
| fx_rolling_volatility_summary.csv | 1157 | ac9ec9e139e81ebc48b062c016f0db5a997eef7689efd72e1098bdb9c207a663 |
| invalid_dates.csv | 21 | cbbdd00bc82850552a52820d81dbd0bdd8c5e9e5ac58ae5c20f0a5678fbf9899 |
| methodological_break_levels.csv | 671 | 70da07fc3f943b37102bf78667fd1d43d44ae8b7c3cd490d8ddaf0971d1ad332 |
| methodological_break_returns.csv | 1432 | 0f28ad2e7056a720e182da60984cb1e3f5b2195daa3afec8cd10b7275a81e5b6 |
| numeric_anomalies.csv | 120 | 30722eb9e2594ef6a00346a67ac9522b7fb5503d3822ef770a18f1bf97fb0b65 |
| priority_annual_coverage.csv | 2115 | fc264d56ec7727b222e472a12850aafa5026b68c79d943a543cd0364cbcba79d |
| priority_period_quality.csv | 480 | 9da6af43b719cbed693815249ef7439a0419f0758fa15938efadbee4655cb06a |
| priority_series_coverage.csv | 476 | 208d8adbea5a3862948a622d8d2ca7d1bc55f396c0c2cd10282ca078829a06b7 |
| selected_series_catalogue.csv | 801 | 1860e0985386e4e42ff7f8fd6066be636ed3e4245c1dac15c19a3d0bc910f98a |
| series_catalogue.csv | 6032 | 25316ed8b15446ceef71ed1e6b87a4d8729831dedd3edde7557dffdd52e3a807 |
| series_missing_detail.csv | 2153686 | ad781120b8efeb0abd0fb487ade075e6c87ac9dba3245a719bc86e5f356054f7 |
| series_quality.csv | 5284 | 8560f2bd1bd8bfc9ce969bf803a677fc2a80a87ceba94f5ec33df8103b332740 |
| study_period_quality.csv | 3192 | 99099c13a7bfae87df87156335f2c9bdb0bcc7cab4259ca7e2fee85599018e15 |
| temporal_numeric_summary.csv | 310 | aef88896879008f708388d6a9ada5fbde437de5e7d8884ba3082cf1558498338 |

---

## 30. Validation finale

Statut : audit validé le 9 décembre 2026, avec réserves documentées.

Critere technique :
- Inventaire physique valide.
- Cinq empreintes SHA-256 verifiees.
- Structure CSV/XLSX auditee.
- Redondance documentee.
- Qualite temporelle et numerique validee.
- Six series prioritaires selectionnees.
- Analyses statistiques realisees.
- Quatre endpoints API accessibles.
- Douze observations API strictement concordantes.
- Requete conditionnelle HTTP 304 validee.
- Quarante rapports d'audit inventories.

Les droits de redistribution, les conventions
detaillees des forwards et certaines metadonnees
restent soumis aux reserves documentees.

Exploitation financiere et applicative conditionnelle.
