# SRC-14 — Banque centrale européenne (BCE)

## EnergySupply AI

Intelligent Energy Procurement & Portfolio Management Assistant

- Identifiant : SRC-14
- Producteur : European Central Bank (ECB)
- Dataset : EXR — Exchange Rates
- Nature : statistiques officielles de référence
- Fréquence : quotidienne
- Période auditée : 2015-01-02 au 2026-12-07
- Date de génération UTC : 2026-12-09T20:05:16.654849+00:00
- Statut : audit validé le 9 décembre 2026, avec réserves documentées.
- Exploitation financière et applicative conditionnelle.

Cette fiche consolide les résultats de l'audit.
Les rapports associés ne constituent pas encore
des jeux de données de production.


## 1. Identification de la source

La BCE constitue la source quotidienne de référence
retenue pour les taux EUR/CHF et EUR/USD.

Le taux USD/CHF est calculé par triangulation.

Les taux de référence ne sont pas des cotations
exécutables et ne constituent pas des prix de transaction.

La source est destinée à l'analyse économique,
à la conversion indicative des coûts énergétiques
et à l'étude du risque de change.


## 2. Provenance et références officielles

- Portail : https://data.ecb.europa.eu/
- Dataset EXR : https://data.ecb.europa.eu/data/datasets/exr
- API : https://data-api.ecb.europa.eu/service/data/
- Producteur : European Central Bank

Les références documentaires et leurs conditions
de consultation sont consignées ci-dessous.

Source : `license_references.csv`

| reference_id | title | url | category | finding | review_date | review_method | local_document_archived |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ECB-LIC-01 | Policy regarding the reuse of ESCB statistics | https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html | reuse_policy | Free reuse of public statistics for commercial and non-commercial purposes, subject to attribution, preservation of statistics and metadata, and third-party restrictions. | 2026-12-09 | documentary_review | False |
| ECB-LIC-02 | Disclaimer and copyright | https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html | copyright_disclaimer | Accurate reproduction, source attribution and explicit disclosure of user modifications. Additional conditions apply to sold documents and named-author publications. | 2026-12-09 | documentary_review | False |
| ECB-LIC-03 | Exchange Rates EXR - Data information | https://data.ecb.europa.eu/data/datasets/exr/data-information | dataset_metadata | Official EXR dataset metadata. Underlying data sources may differ by series. | 2026-12-09 | documentary_review | False |
| ECB-LIC-04 | Exchange rates methodology | https://data.ecb.europa.eu/methodology/exchange-rates | methodology | Reference rates normally updated around 16:00 CET on TARGET working days. | 2026-12-09 | documentary_review | False |
| ECB-LIC-05 | Framework for the euro foreign exchange reference rates | https://www.ecb.europa.eu/stats/pdf/exchange/Frameworkfortheeuroforeignexchangereferencerates.en.pdf | reference_rate_framework | Reference rate determination and validation using market information. | 2026-12-09 | documentary_review | False |


## 3. Inventaire physique

Deux fichiers CSV officiels sont conservés dans
`data/raw/ecb/`.

Volume total : 1,281,654 octets.

Les fichiers bruts sont conservés sans transformation.

Source : `file_inventory.csv`

| filename | extension | bytes | empty |
| --- | --- | --- | --- |
| data (2).csv | .csv | 646935 | False |
| data (3).csv | .csv | 634719 | False |


## 4. Intégrité SHA-256

Les empreintes SHA-256 ont été recalculées avant
la génération de cette fiche.

Les deux fichiers correspondent à l'inventaire initial.

Source : `file_inventory.csv`

| filename | sha256 |
| --- | --- |
| data (2).csv | 8584f8686e010fcbda210679851bec4e677019d2e8670fc99e2d98a36481a8e3 |
| data (3).csv | aa870c4a6b19ae425209cfca9d468f690be073868bba3e8b3ddb3d2f29516e31 |


## 5. Structure des fichiers CSV

Les deux fichiers possèdent un schéma identique
de 32 colonnes et 3 055 observations chacun.

Aucune ligne malformée, aucun doublon exact et
aucun en-tête dupliqué n'ont été détectés.

Source : `csv_structure_inventory.csv`

| filename | bytes | ascii_compatible | utf8_bom | delimiter | rows | columns | blank_rows | malformed_rows | duplicate_headers | empty_headers | exact_duplicate_rows | empty_columns | constant_columns | constant_with_blanks_columns | variable_columns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| data (2).csv | 646935 | True | False | , | 3055 | 32 | 0 | 0 | 0 | 0 | 0 | 13 | 16 | 1 | 2 |
| data (3).csv | 634719 | True | False | , | 3055 | 32 | 0 | 0 | 0 | 0 | 0 | 13 | 16 | 1 | 2 |

Source : `schema_comparison.csv`

| column | present_in_a | present_in_b | position_a | position_b |
| --- | --- | --- | --- | --- |
| KEY | True | True | 1 | 1 |
| FREQ | True | True | 2 | 2 |
| CURRENCY | True | True | 3 | 3 |
| CURRENCY_DENOM | True | True | 4 | 4 |
| EXR_TYPE | True | True | 5 | 5 |
| EXR_SUFFIX | True | True | 6 | 6 |
| TIME_PERIOD | True | True | 7 | 7 |
| OBS_VALUE | True | True | 8 | 8 |
| OBS_STATUS | True | True | 9 | 9 |
| OBS_CONF | True | True | 10 | 10 |
| OBS_PRE_BREAK | True | True | 11 | 11 |
| OBS_COM | True | True | 12 | 12 |
| TIME_FORMAT | True | True | 13 | 13 |
| BREAKS | True | True | 14 | 14 |
| COLLECTION | True | True | 15 | 15 |
| COMPILING_ORG | True | True | 16 | 16 |
| DISS_ORG | True | True | 17 | 17 |
| DOM_SER_IDS | True | True | 18 | 18 |
| PUBL_ECB | True | True | 19 | 19 |
| PUBL_MU | True | True | 20 | 20 |
| PUBL_PUBLIC | True | True | 21 | 21 |
| UNIT_INDEX_BASE | True | True | 22 | 22 |
| COMPILATION | True | True | 23 | 23 |
| COVERAGE | True | True | 24 | 24 |
| DECIMALS | True | True | 25 | 25 |
| NAT_TITLE | True | True | 26 | 26 |
| SOURCE_AGENCY | True | True | 27 | 27 |
| SOURCE_PUB | True | True | 28 | 28 |
| TITLE | True | True | 29 | 29 |
| TITLE_COMPL | True | True | 30 | 30 |
| UNIT | True | True | 31 | 31 |
| UNIT_MULT | True | True | 32 | 32 |

Source : `constant_metadata_comparison.csv`

| column | value_a | value_b | same_value |
| --- | --- | --- | --- |
| KEY | EXR.D.CHF.EUR.SP00.A | EXR.D.USD.EUR.SP00.A | False |
| FREQ | D | D | True |
| CURRENCY | CHF | USD | False |
| CURRENCY_DENOM | EUR | EUR | True |
| EXR_TYPE | SP00 | SP00 | True |
| EXR_SUFFIX | A | A | True |
| OBS_STATUS | A | A | True |
| OBS_CONF | F | F | True |
| OBS_PRE_BREAK |  |  | True |
| OBS_COM |  |  | True |
| TIME_FORMAT | P1D | P1D | True |
| BREAKS |  |  | True |
| COLLECTION | A | A | True |
| COMPILING_ORG |  |  | True |
| DISS_ORG |  |  | True |
| DOM_SER_IDS |  |  | True |
| PUBL_ECB |  |  | True |
| PUBL_MU |  |  | True |
| PUBL_PUBLIC |  |  | True |
| UNIT_INDEX_BASE | 99Q1=100 | 99Q1=100 | True |
| COMPILATION |  |  | True |
| COVERAGE |  |  | True |
| DECIMALS | 4 | 4 | True |
| NAT_TITLE |  |  | True |
| SOURCE_AGENCY | 4F0 | 4F0 | True |
| SOURCE_PUB |  |  | True |
| TITLE | Swiss franc/Euro ECB reference exchange rate | US dollar/Euro ECB reference exchange rate | False |
| TITLE_COMPL | ECB reference exchange rate, Swiss franc/Euro, 2.15 pm (C.E.T.) | ECB reference exchange rate, US dollar/Euro, 2.15 pm (C.E.T.) | False |
| UNIT | CHF | USD | False |
| UNIT_MULT | 0 | 0 | True |


## 6. Catalogue des séries

Deux séries officielles sont retenues :

- EXR.D.CHF.EUR.SP00.A : CHF pour un EUR.
- EXR.D.USD.EUR.SP00.A : USD pour un EUR.

Le multiplicateur déclaré est nul, soit un facteur 1.
Les valeurs ne nécessitent donc aucun changement d'échelle.

Le catalogue historique est conservé tel quel.
Son statut de licence initial doit être interprété
à la lumière de la section 29.

Source : `series_catalogue.csv`

| source_id | producer | filename | series_key | dataset | target_variable | frequency | base_currency | quote_currency | exchange_rate_type | series_suffix | unit | unit_multiplier_exponent | unit_multiplier_factor | declared_decimals | reference_time_label | publication_time | source_agency_code | title | title_complement | observations | first_date_label | last_date_label | api_url | license_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SRC-14 | ECB | data (2).csv | EXR.D.CHF.EUR.SP00.A | EXR | eur_chf_daily | D | EUR | CHF | SP00 | A | CHF/EUR | 0 | 1 | 4 | 2.15 pm (C.E.T.) |  | 4F0 | Swiss franc/Euro ECB reference exchange rate | ECB reference exchange rate, Swiss franc/Euro, 2.15 pm (C.E.T.) | 3055 | 2015-01-02 | 2026-12-07 | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A | pending_review |
| SRC-14 | ECB | data (3).csv | EXR.D.USD.EUR.SP00.A | EXR | eur_usd_daily | D | EUR | USD | SP00 | A | USD/EUR | 0 | 1 | 4 | 2.15 pm (C.E.T.) |  | 4F0 | US dollar/Euro ECB reference exchange rate | ECB reference exchange rate, US dollar/Euro, 2.15 pm (C.E.T.) | 3055 | 2015-01-02 | 2026-12-07 | https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A | pending_review |


## 7. Dictionnaire SDMX

Le dictionnaire de travail décrit les 32 champs.

Les définitions provisoires doivent être confrontées
aux listes de codes et structures SDMX officielles
avant leur intégration définitive au catalogue de production.

Source : `sdmx_data_dictionary.csv`

| column | working_definition | target_field | classification | total_blank_count | definition_status |
| --- | --- | --- | --- | --- | --- |
| KEY | Identifiant complet de serie | series_key | constant | 0 | provisional_pending_sdmx_codelist_review |
| FREQ | Frequence statistique | frequency | constant | 0 | provisional_pending_sdmx_codelist_review |
| CURRENCY | Monnaie cotee | quote_currency | constant | 0 | provisional_pending_sdmx_codelist_review |
| CURRENCY_DENOM | Monnaie de reference | base_currency | constant | 0 | provisional_pending_sdmx_codelist_review |
| EXR_TYPE | Code du type de change | exchange_rate_type | constant | 0 | provisional_pending_sdmx_codelist_review |
| EXR_SUFFIX | Suffixe statistique | series_suffix | constant | 0 | provisional_pending_sdmx_codelist_review |
| TIME_PERIOD | Date de reference | observation_date | variable | 0 | provisional_pending_sdmx_codelist_review |
| OBS_VALUE | Valeur du taux | exchange_rate | variable | 0 | provisional_pending_sdmx_codelist_review |
| OBS_STATUS | Statut de l'observation | observation_status | constant | 0 | provisional_pending_sdmx_codelist_review |
| OBS_CONF | Code de confidentialite | confidentiality_code | constant_with_blanks | 1444 | provisional_pending_sdmx_codelist_review |
| OBS_PRE_BREAK | Valeur avant rupture | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| OBS_COM | Commentaire observation | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| TIME_FORMAT | Format temporel | time_format | constant | 0 | provisional_pending_sdmx_codelist_review |
| BREAKS | Information de rupture | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| COLLECTION | Code de collecte | metadata | constant | 0 | provisional_pending_sdmx_codelist_review |
| COMPILING_ORG | Organisme compilateur | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| DISS_ORG | Organisme diffuseur | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| DOM_SER_IDS | Identifiants domestiques | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| PUBL_ECB | Information publication BCE | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| PUBL_MU | Information publication union monetaire | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| PUBL_PUBLIC | Information publication publique | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| UNIT_INDEX_BASE | Base d'indice declaree | metadata | constant | 0 | provisional_pending_sdmx_codelist_review |
| COMPILATION | Methode de compilation | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| COVERAGE | Couverture statistique | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| DECIMALS | Precision decimale declaree | declared_decimals | constant | 0 | provisional_pending_sdmx_codelist_review |
| NAT_TITLE | Titre national | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| SOURCE_AGENCY | Code organisme source | source_agency_code | constant | 0 | provisional_pending_sdmx_codelist_review |
| SOURCE_PUB | Publication source | metadata | empty | 6110 | provisional_pending_sdmx_codelist_review |
| TITLE | Titre de la serie | title | constant | 0 | provisional_pending_sdmx_codelist_review |
| TITLE_COMPL | Titre complementaire | title_complement | constant | 0 | provisional_pending_sdmx_codelist_review |
| UNIT | Unite declaree | unit | constant | 0 | provisional_pending_sdmx_codelist_review |
| UNIT_MULT | Exposant multiplicateur | unit_multiplier | constant | 0 | provisional_pending_sdmx_codelist_review |


## 8. Métadonnées et flags

Les 16 contrôles de cohérence des métadonnées sont satisfaits.

OBS_STATUS est égal à A pour toutes les observations.

OBS_CONF contient 2 333 valeurs F et 722 valeurs absentes
par série.

La transition observée intervient le 25 octobre 2017.

Les codes et valeurs absentes sont conservés sans modification.
La signification normative et la cause de cette transition
restent à documenter.

Source : `metadata_consistency_checks.csv`

| filename | series_key | check | passed |
| --- | --- | --- | --- |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | key_consistent | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | daily_frequency | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | daily_time_format | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | base_currency_eur | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | quote_currency_correct | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | unit_consistent | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | unit_multiplier_zero | True |
| data (2).csv | EXR.D.CHF.EUR.SP00.A | declared_decimals_four | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | key_consistent | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | daily_frequency | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | daily_time_format | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | base_currency_eur | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | quote_currency_correct | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | unit_consistent | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | unit_multiplier_zero | True |
| data (3).csv | EXR.D.USD.EUR.SP00.A | declared_decimals_four | True |

Source : `observation_flags_summary.csv`

| series_key | field | code | count | percentage |
| --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | OBS_CONF | F | 2333 | 76.36661211129297 |
| EXR.D.CHF.EUR.SP00.A | OBS_CONF | <MISSING> | 722 | 23.633387888707038 |
| EXR.D.CHF.EUR.SP00.A | OBS_STATUS | A | 3055 | 100.0 |
| EXR.D.USD.EUR.SP00.A | OBS_CONF | F | 2333 | 76.36661211129297 |
| EXR.D.USD.EUR.SP00.A | OBS_CONF | <MISSING> | 722 | 23.633387888707038 |
| EXR.D.USD.EUR.SP00.A | OBS_STATUS | A | 3055 | 100.0 |

Source : `confidentiality_annual_coverage.csv`

| series_key | year | observations | missing_conf | nonmissing_conf | missing_pct |
| --- | --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 2015 | 256 | 256 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2016 | 257 | 257 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2017 | 255 | 209 | 46 | 81.96078431372548 |
| EXR.D.CHF.EUR.SP00.A | 2018 | 255 | 0 | 255 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2019 | 255 | 0 | 255 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2020 | 257 | 0 | 257 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2021 | 258 | 0 | 258 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2022 | 257 | 0 | 257 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2023 | 255 | 0 | 255 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2024 | 256 | 0 | 256 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2025 | 255 | 0 | 255 | 0.0 |
| EXR.D.CHF.EUR.SP00.A | 2026 | 239 | 0 | 239 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2015 | 256 | 256 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2016 | 257 | 257 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2017 | 255 | 209 | 46 | 81.96078431372548 |
| EXR.D.USD.EUR.SP00.A | 2018 | 255 | 0 | 255 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2019 | 255 | 0 | 255 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2020 | 257 | 0 | 257 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2021 | 258 | 0 | 258 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2022 | 257 | 0 | 257 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2023 | 255 | 0 | 255 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2024 | 256 | 0 | 256 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2025 | 255 | 0 | 255 | 0.0 |
| EXR.D.USD.EUR.SP00.A | 2026 | 239 | 0 | 239 | 0.0 |

Source : `confidentiality_transitions.csv`

| series_key | date | previous_code | new_code |
| --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 2017-10-25 | <MISSING> | F |
| EXR.D.USD.EUR.SP00.A | 2017-10-25 | <MISSING> | F |


## 9. Couverture temporelle

La période disponible s'étend du 2 janvier 2015
au 7 décembre 2026.

L'année 2026 et le mois de décembre 2026 sont partiels.

La couverture est de 100 % relativement au calendrier
attendu reconstruit jusqu'à la dernière observation.

Source : `annual_coverage.csv`

| series_key | year | expected | observed | usable | observed_expected | missing_expected | unexpected | coverage_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 2015 | 256 | 256 | 256 | 256 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2016 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2017 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2018 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2019 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2020 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2021 | 258 | 258 | 258 | 258 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2022 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2023 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2024 | 256 | 256 | 256 | 256 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2025 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.CHF.EUR.SP00.A | 2026 | 239 | 239 | 239 | 239 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2015 | 256 | 256 | 256 | 256 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2016 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2017 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2018 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2019 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2020 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2021 | 258 | 258 | 258 | 258 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2022 | 257 | 257 | 257 | 257 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2023 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2024 | 256 | 256 | 256 | 256 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2025 | 255 | 255 | 255 | 255 | 0 | 0 | 100.0 |
| EXR.D.USD.EUR.SP00.A | 2026 | 239 | 239 | 239 | 239 | 0 | 0 | 100.0 |


## 10. Calendrier TARGET

Le calendrier théorique exclut les week-ends et les
jours fériés TARGET retenus dans le script d'audit :

- 1er janvier.
- Vendredi saint.
- Lundi de Pâques.
- 1er mai.
- 25 décembre.
- 26 décembre.

Il couvre 4 359 jours calendaires et comporte
3 055 dates attendues de publication.

Cette reconstruction n'est pas une validation
indépendante du calendrier institutionnel.

Les écarts entre observations successives peuvent
atteindre cinq jours calendaires.

Aucune interpolation n'est effectuée.

Source : `observation_gap_distribution.csv`

| series_key | gap_days | count |
| --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 1 | 2420 |
| EXR.D.CHF.EUR.SP00.A | 2 | 8 |
| EXR.D.CHF.EUR.SP00.A | 3 | 598 |
| EXR.D.CHF.EUR.SP00.A | 4 | 13 |
| EXR.D.CHF.EUR.SP00.A | 5 | 15 |
| EXR.D.USD.EUR.SP00.A | 1 | 2420 |
| EXR.D.USD.EUR.SP00.A | 2 | 8 |
| EXR.D.USD.EUR.SP00.A | 3 | 598 |
| EXR.D.USD.EUR.SP00.A | 4 | 13 |
| EXR.D.USD.EUR.SP00.A | 5 | 15 |

Source : `missing_expected_dates.csv`

_Aucune observation._

Source : `unexpected_observation_dates.csv`

_Aucune observation._


## 11. Qualité numérique

Toutes les observations de taux sont positives,
finies et numériquement exploitables.

La précision décimale observée ne dépasse pas
les quatre décimales déclarées.

Aucune correction, imputation ou suppression
d'observation extrême n'est appliquée.

Source : `temporal_numeric_summary.csv`

| series_key | rows | first_date | last_date | invalid_dates | duplicate_key_rows | outside_period | ascending_order | blank_values | invalid_numeric | infinite_values | zero_values | negative_values | usable_positive | precision_above_declared | expected_publications | distinct_dates | missing_expected_dates | unexpected_dates | coverage_pct | max_gap_calendar_days | minimum_rate | maximum_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 3055 | 2015-01-02 | 2026-12-07 | 0 | 0 | 0 | True | 0 | 0 | 0 | 0 | 0 | 3055 | 0 | 3055 | 3055 | 0 | 0 | 100.0 | 5.0 | 0.9008 | 1.2022 |
| EXR.D.USD.EUR.SP00.A | 3055 | 2015-01-02 | 2026-12-07 | 0 | 0 | 0 | True | 0 | 0 | 0 | 0 | 0 | 3055 | 0 | 3055 | 3055 | 0 | 0 | 100.0 | 5.0 | 0.9565 | 1.2493 |

Source : `decimal_precision_distribution.csv`

| series_key | decimal_places | observations |
| --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 1 | 1 |
| EXR.D.CHF.EUR.SP00.A | 2 | 23 |
| EXR.D.CHF.EUR.SP00.A | 3 | 280 |
| EXR.D.CHF.EUR.SP00.A | 4 | 2751 |
| EXR.D.USD.EUR.SP00.A | 0 | 1 |
| EXR.D.USD.EUR.SP00.A | 1 | 1 |
| EXR.D.USD.EUR.SP00.A | 2 | 29 |
| EXR.D.USD.EUR.SP00.A | 3 | 259 |
| EXR.D.USD.EUR.SP00.A | 4 | 2765 |

Source : `temporal_numeric_anomalies.csv`

_Aucune observation._


## 12. Alignement des séries officielles

Les deux séries présentent exactement les mêmes dates.

La jointure est effectuée sur la date d'observation,
avec une relation un-à-un.

Aucune date n'est perdue.

Aucune divergence entre les flags correspondants
n'a été détectée.

Source : `cross_series_alignment_summary.csv`

| chf_dates | usd_dates | common_dates | chf_only_dates | usd_only_dates | identical_date_sets | status_mismatches | confidentiality_mismatches | flag_comparison_performed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3055 | 3055 | 3055 | 0 | 0 | True | 0 | 0 | True |

Source : `cross_series_date_mismatches.csv`

_Aucune observation._

Source : `cross_series_flag_mismatches.csv`

_Aucune observation._


## 13. Construction du taux USD/CHF

Le taux croisé est obtenu par triangulation :

    USD/CHF = EUR/CHF / EUR/USD

En termes d'unités :

    (CHF/EUR) / (USD/EUR) = CHF/USD

Le taux inverse CHF/USD est également calculé.

Le taux USD/CHF dérivé possède un identifiant distinct :

`DERIVED.ECB.D.CHF.USD.CROSS`

Il ne doit jamais être présenté comme une série
directement publiée par la BCE.

Les données parentes et la formule sont conservées.

Source : `derived_series_catalogue.csv`

| series_id | source_id | producer | upstream_provider | data_type | target_variable | frequency | base_currency | quote_currency | unit | formula | parent_series_1 | parent_series_2 | join_type | decimal_working_precision | observations | first_date | last_date | publication_time | license_status | is_direct_ecb_quote | is_tradable_quote |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DERIVED.ECB.D.CHF.USD.CROSS | SRC-14 | EnergySupply AI | ECB | derived_reference_rate | usd_chf_daily | D | USD | CHF | CHF/USD | eur_chf_daily / eur_usd_daily | EXR.D.CHF.EUR.SP00.A | EXR.D.USD.EUR.SP00.A | exact_date_one_to_one | 40 | 3055 | 2015-01-02 | 2026-12-07 |  | pending_review | False | False |

Source : `cross_rate_lineage.json`

```json
{
  "derived_series_id": "DERIVED.ECB.D.CHF.USD.CROSS",
  "source_id": "SRC-14",
  "formula": "EUR_CHF / EUR_USD",
  "unit": "CHF per USD",
  "parents": [
    {
      "series_key": "EXR.D.CHF.EUR.SP00.A",
      "filename": "data (2).csv",
      "sha256": "8584f8686e010fcbda210679851bec4e677019d2e8670fc99e2d98a36481a8e3"
    },
    {
      "series_key": "EXR.D.USD.EUR.SP00.A",
      "filename": "data (3).csv",
      "sha256": "aa870c4a6b19ae425209cfca9d468f690be073868bba3e8b3ddb3d2f29516e31"
    }
  ],
  "join": {
    "key": "date",
    "validation": "one_to_one",
    "unmatched_dates": 0
  },
  "observations": 3055,
  "first_date": "2015-01-02",
  "last_date": "2026-12-07",
  "decimal_working_precision": 40,
  "float_tolerance": 1e-12,
  "decimal_tolerance": "1E-35",
  "max_decimal_triangle_residual": "1E-39",
  "max_decimal_inverse_residual": "5E-40",
  "imputation": false,
  "interpolation": false,
  "rounding_before_calculation": false,
  "historical_available_at_verified": false,
  "purpose": "audit_only",
  "production_dataset": false
}
```


## 14. Validation numérique du taux dérivé

Les 12 contrôles du taux croisé sont satisfaits.

Les calculs Float64 et Decimal ont été comparés.

La précision Decimal de travail ne représente pas
une précision économique supplémentaire.

Les résidus numériques sont documentés dans
`cross_rate_numerical_residuals.csv`.

Source : `cross_rate_validation_checks.csv`

| check | passed |
| --- | --- |
| expected_rows | True |
| unique_dates | True |
| all_dates_matched | True |
| finite_cross_rates | True |
| positive_cross_rates | True |
| finite_inverse_rates | True |
| positive_inverse_rates | True |
| float_decimal_agreement | True |
| triangle_identity_float | True |
| inverse_identity_float | True |
| triangle_identity_decimal | True |
| inverse_identity_decimal | True |

Source : `cross_rate_preliminary_statistics.csv`

| variable | observations | missing | minimum | minimum_date | maximum | maximum_date | mean | median | std | first_value | last_value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | 3055 | 0 | 0.9008 | 2026-03-09 | 1.2022 | 2015-01-02 | 1.040546481178396 | 1.0656 | 0.07754117426572217 | 1.2022 | 0.9259 |
| eur_usd | 3055 | 0 | 0.9565 | 2022-09-28 | 1.2493 | 2018-02-15 | 1.1222695908346971 | 1.1207 | 0.05121751272773693 | 1.2043 | 1.0865 |
| usd_chf | 3055 | 0 | 0.7670253909534219 | 2026-02-10 | 1.0311655731377847 | 2016-12-20 | 0.9278844357506115 | 0.9366611509468651 | 0.06458541987474557 | 0.9982562484430789 | 0.8521859180855959 |
| chf_usd | 3055 | 0 | 0.9697763638064938 | 2016-12-20 | 1.303737805546421 | 2026-02-10 | 1.0832741832747732 | 1.0676219452350575 | 0.08003585790172824 | 1.0017467975378473 | 1.173452856679987 |


## 15. Agrégation mensuelle

Les moyennes mensuelles sont calculées sur les
observations quotidiennes disponibles.

Le taux de fin de mois correspond à la dernière
observation disponible du mois.

La moyenne des taux USD/CHF quotidiens est retenue,
et non le rapport des moyennes EUR/CHF et EUR/USD.

Ces deux méthodes ne sont pas mathématiquement
équivalentes.

La comparaison mensuelle exclut décembre 2026,
qui ne comporte que cinq observations.

La période comparable comprend 143 mois complets,
de janvier 2015 à novembre 2026.

Source : `ecb_monthly_aggregation.csv`

| month | observations | eur_chf_mean | eur_usd_mean | usd_chf_mean | usd_chf_eom |
| --- | --- | --- | --- | --- | --- |
| 2015-01 | 21 | 1.094047619047619 | 1.1621333333333335 | 0.9404722405669762 | 0.9259619637328614 |
| 2015-02 | 20 | 1.061835 | 1.1349649999999998 | 0.9355866375229498 | 0.9462633451957295 |
| 2015-03 | 22 | 1.060809090909091 | 1.083768181818182 | 0.9791286909744655 | 0.9724881494562692 |
| 2015-04 | 20 | 1.0379399999999999 | 1.0779300000000003 | 0.9630436294447339 | 0.9349977708426215 |
| 2015-05 | 20 | 1.0391249999999999 | 1.1149550000000004 | 0.932133277377498 | 0.942661804922516 |
| 2015-06 | 22 | 1.0454772727272725 | 1.1213227272727273 | 0.9324061886665581 | 0.9306461703458753 |
| 2015-07 | 23 | 1.0491782608695652 | 1.0995782608695652 | 0.9542079846183916 | 0.9633445791921218 |
| 2015-08 | 21 | 1.0776999999999999 | 1.113904761904762 | 0.96770221926363 | 0.9652251448952297 |
| 2015-09 | 22 | 1.0912863636363637 | 1.122118181818182 | 0.9725508740031338 | 0.9742926001963759 |
| 2015-10 | 22 | 1.0882272727272726 | 1.123509090909091 | 0.9687554705636764 | 0.9893800490151585 |
| 2015-11 | 21 | 1.0832904761904762 | 1.0735999999999999 | 1.009171582272595 | 1.0306267132999338 |
| 2015-12 | 22 | 1.0826772727272729 | 1.0877181818181816 | 0.9954857838944615 | 0.9952236612473592 |
| 2016-01 | 20 | 1.094085 | 1.0859649999999998 | 1.0074834584008172 | 1.0205128205128204 |
| 2016-02 | 21 | 1.101804761904762 | 1.109295238095238 | 0.9933825428458872 | 1.0023879500367376 |
| 2016-03 | 21 | 1.0919809523809523 | 1.1099666666666668 | 0.9839891611582303 | 0.9601229688186209 |
| 2016-04 | 21 | 1.0929666666666669 | 1.1339190476190477 | 0.9639067026041068 | 0.9632552836972726 |
| 2016-05 | 22 | 1.1058636363636365 | 1.131109090909091 | 0.9778307577698219 | 0.990138067061144 |
| 2016-06 | 22 | 1.0893499999999998 | 1.122890909090909 | 0.9701998263043847 | 0.9788326427670689 |
| 2016-07 | 21 | 1.0866571428571428 | 1.106852380952381 | 0.9817792754504735 | 0.9739044362458383 |
| 2016-08 | 23 | 1.0881130434782607 | 1.1211739130434784 | 0.9705610789811302 | 0.9842795544376571 |
| 2016-09 | 22 | 1.091872727272727 | 1.1212090909090908 | 0.9738493229751076 | 0.974464653704865 |
| 2016-10 | 21 | 1.0886666666666667 | 1.102604761904762 | 0.9874198192807824 | 0.9884889457336014 |
| 2016-11 | 22 | 1.0757500000000002 | 1.0798954545454547 | 0.9964609287923345 | 1.015796897038082 |
| 2016-12 | 21 | 1.0750285714285712 | 1.0542904761904761 | 1.0197665393810642 | 1.0187837966037379 |
| 2017-01 | 22 | 1.0713499999999998 | 1.0614409090909092 | 1.0094320858947892 | 0.991910739191074 |
| 2017-02 | 20 | 1.0659700000000003 | 1.064265 | 1.0016454525822596 | 1.0048126828347645 |
| 2017-03 | 23 | 1.0706434782608694 | 1.0684695652173912 | 1.0021316921750174 | 1.000467683097933 |
| 2017-04 | 18 | 1.07265 | 1.0722666666666667 | 1.000408855568046 | 0.9909423604757548 |
| 2017-05 | 22 | 1.0904045454545452 | 1.10575 | 0.9862754561768735 | 0.9710364495143033 |
| 2017-06 | 22 | 1.087390909090909 | 1.122945454545455 | 0.9683704264277755 | 0.9577637574483 |
| 2017-07 | 21 | 1.1059285714285716 | 1.1511142857142858 | 0.960783369868851 | 0.9686194252579516 |
| 2017-08 | 23 | 1.1397782608695652 | 1.1806739130434785 | 0.9653895133561893 | 0.9679492600422832 |
| 2017-09 | 21 | 1.1469952380952382 | 1.191457142857143 | 0.9627257500070227 | 0.9704387599525663 |
| 2017-10 | 22 | 1.1545590909090908 | 1.1755863636363637 | 0.9821520712115397 | 0.9986251933321876 |
| 2017-11 | 22 | 1.1639727272727272 | 1.1738000000000002 | 0.9916881784057492 | 0.9873407038568655 |
| 2017-12 | 19 | 1.1689368421052633 | 1.1836210526315791 | 0.9876147754096749 | 0.9757358459101141 |
| 2018-01 | 22 | 1.1722954545454547 | 1.2199499999999999 | 0.9611411380512486 | 0.9336919001364694 |
| 2018-02 | 20 | 1.154235 | 1.2347799999999998 | 0.9348011956413675 | 0.9431799574259045 |
| 2018-03 | 21 | 1.168452380952381 | 1.2336190476190476 | 0.947182782934593 | 0.9560100641181722 |
| 2018-04 | 20 | 1.18899 | 1.2276299999999998 | 0.9685964549483257 | 0.990810497557745 |
| 2018-05 | 22 | 1.177963636363636 | 1.1812227272727271 | 0.9972122498405832 | 0.9852124113172067 |
| 2018-06 | 21 | 1.1562047619047617 | 1.1678285714285714 | 0.9900797994062953 | 0.9923657574197976 |
| 2018-07 | 22 | 1.1622045454545455 | 1.1685727272727275 | 0.9945628887610851 | 0.9877300613496933 |
| 2018-08 | 23 | 1.1413000000000002 | 1.1548956521739129 | 0.9882816717213024 | 0.9682430692644409 |
| 2018-09 | 20 | 1.1285749999999999 | 1.16587 | 0.96804092786857 | 0.9775397373876986 |
| 2018-10 | 23 | 1.1413217391304349 | 1.148404347826087 | 0.9938710908495361 | 1.0071567414737586 |
| 2018-11 | 22 | 1.1377045454545456 | 1.1366863636363636 | 1.0009121489441994 | 0.9983273175455586 |
| 2018-12 | 19 | 1.1292894736842105 | 1.138421052631579 | 0.9919921777069844 | 0.9841921397379912 |
| 2019-01 | 22 | 1.1297 | 1.1416409090909092 | 0.9895617935638904 | 0.9931232590529248 |
| 2019-02 | 20 | 1.1367600000000002 | 1.135115 | 1.0014672665260107 | 0.9929046951646812 |
| 2019-03 | 21 | 1.131052380952381 | 1.1302476190476192 | 1.000719295208074 | 0.9951935914552739 |
| 2019-04 | 20 | 1.1319449999999998 | 1.1238249999999999 | 1.0072519387798162 | 1.019522196469959 |
| 2019-05 | 22 | 1.1303818181818182 | 1.1184590909090912 | 1.0106580385943367 | 1.0056497175141244 |
| 2019-06 | 20 | 1.116705 | 1.12934 | 0.9888535506366594 | 0.975834797891037 |
| 2019-07 | 23 | 1.1075652173913042 | 1.1218391304347828 | 0.9872868086682607 | 0.9901354138642275 |
| 2019-08 | 22 | 1.0892136363636367 | 1.1126227272727272 | 0.9789894727667904 | 0.9884922073214933 |
| 2019-09 | 21 | 1.0903095238095237 | 1.100390476190476 | 0.9908456503755894 | 0.9961428965010561 |
| 2019-10 | 23 | 1.0980739130434782 | 1.1052565217391306 | 0.9935278318769751 | 0.9868208714362561 |
| 2019-11 | 21 | 1.0977619047619047 | 1.105095238095238 | 0.9933740622663145 | 1.0014569295210345 |
| 2019-12 | 20 | 1.0925249999999997 | 1.1113450000000002 | 0.9830907319651105 | 0.9661741142958874 |
| 2020-01 | 22 | 1.07645 | 1.1100363636363637 | 0.9697480752909083 | 0.9676076728193992 |
| 2020-02 | 20 | 1.06478 | 1.0904999999999998 | 0.9764547357285039 | 0.9669308554249795 |
| 2020-03 | 22 | 1.0591136363636364 | 1.106340909090909 | 0.9576147195839834 | 0.9661372763782403 |
| 2020-04 | 20 | 1.054465 | 1.0861899999999998 | 0.9708087419250498 | 0.9707613093048917 |
| 2020-05 | 20 | 1.0574299999999999 | 1.0901850000000004 | 0.9699774313205223 | 0.9626436781609197 |
| 2020-06 | 22 | 1.0712409090909094 | 1.125459090909091 | 0.9518423936813926 | 0.9511519914270405 |
| 2020-07 | 23 | 1.071108695652174 | 1.1463391304347825 | 0.9345477875774162 | 0.9089297771775826 |
| 2020-08 | 21 | 1.076742857142857 | 1.1828095238095235 | 0.9103455814644692 | 0.9023450586264656 |
| 2020-09 | 22 | 1.0785681818181816 | 1.179240909090909 | 0.9146776890343628 | 0.922787837376153 |
| 2020-10 | 22 | 1.073909090909091 | 1.1775181818181817 | 0.9120232078915683 | 0.9145153017609849 |
| 2020-11 | 21 | 1.0785238095238094 | 1.1837904761904763 | 0.9110961334176461 | 0.9047579298831386 |
| 2020-12 | 22 | 1.081390909090909 | 1.2169727272727273 | 0.8886170667679796 | 0.8802868551870263 |
| 2021-01 | 20 | 1.0793649999999997 | 1.2170850000000002 | 0.886867383180727 | 0.8897495056031642 |
| 2021-02 | 20 | 1.0857650000000003 | 1.2097900000000001 | 0.8974857416129591 | 0.9063608613150731 |
| 2021-03 | 23 | 1.1064695652173913 | 1.1899086956521738 | 0.9299337706194237 | 0.944136460554371 |
| 2021-04 | 20 | 1.10313 | 1.1979100000000003 | 0.9209522115240286 | 0.9102797550074493 |
| 2021-05 | 21 | 1.0968285714285713 | 1.214590476190476 | 0.9030773537052719 | 0.9000901565445456 |
| 2021-06 | 22 | 1.094 | 1.204709090909091 | 0.9082119063481197 | 0.9239313362504209 |
| 2021-07 | 22 | 1.085595454545455 | 1.1821818181818182 | 0.9183040858670729 | 0.9058111176520056 |
| 2021-08 | 22 | 1.0761772727272725 | 1.177181818181818 | 0.9142212925272196 | 0.9125401385837418 |
| 2021-09 | 22 | 1.085731818181818 | 1.177031818181818 | 0.9224655152695747 | 0.9353139303912256 |
| 2021-10 | 21 | 1.0708190476190478 | 1.1601476190476188 | 0.9230112788429763 | 0.9112065264061828 |
| 2021-11 | 22 | 1.0522454545454547 | 1.1414045454545454 | 0.921969147073127 | 0.9178914019185073 |
| 2021-12 | 23 | 1.040813043478261 | 1.130378260869565 | 0.9207703343404785 | 0.9121490376125727 |
| 2022-01 | 21 | 1.0400761904761904 | 1.1314476190476193 | 0.919282869778649 | 0.9325923269989244 |
| 2022-02 | 20 | 1.0461449999999999 | 1.13419 | 0.9223734876968761 | 0.9229395481739443 |
| 2022-03 | 23 | 1.0245391304347826 | 1.101895652173913 | 0.9298087046984833 | 0.9248716331861994 |
| 2022-04 | 19 | 1.0210894736842104 | 1.0818736842105263 | 0.9440124944025542 | 0.970493358633776 |
| 2022-05 | 22 | 1.035459090909091 | 1.05785 | 0.9789577465428679 | 0.9596751610193224 |
| 2022-06 | 22 | 1.024472727272727 | 1.056581818181818 | 0.969643417103054 | 0.9588909213439877 |
| 2022-07 | 21 | 0.9875857142857143 | 1.0178904761904761 | 0.970286850421982 | 0.9554814669543048 |
| 2022-08 | 23 | 0.9690391304347825 | 1.0128434782608695 | 0.9568419687734256 | 0.9796 |
| 2022-09 | 22 | 0.9639636363636362 | 0.9903772727272725 | 0.973476980690373 | 0.9808165777595403 |
| 2022-10 | 21 | 0.9790523809523812 | 0.9825666666666665 | 0.9964557701683897 | 1.001109542061731 |
| 2022-11 | 22 | 0.9841545454545454 | 1.0201272727272728 | 0.9652116813243722 | 0.9496915959907478 |
| 2022-12 | 21 | 0.986490476190476 | 1.0588809523809526 | 0.9316623627940734 | 0.9232139508719295 |
| 2023-01 | 22 | 0.9960909090909091 | 1.0769000000000002 | 0.9250080620142537 | 0.9260592633619498 |
| 2023-02 | 20 | 0.990485 | 1.07151 | 0.9244558640433883 | 0.9367172050098879 |
| 2023-03 | 23 | 0.9907869565217394 | 1.0705826086956522 | 0.9255343535662298 | 0.9165977011494254 |
| 2023-04 | 18 | 0.9845611111111112 | 1.096772222222222 | 0.8977249671802157 | 0.8960021855932975 |
| 2023-05 | 22 | 0.9750636363636365 | 1.0867499999999999 | 0.8972881494882475 | 0.9102312084620425 |
| 2023-06 | 22 | 0.9763999999999999 | 1.0839863636363638 | 0.9008002323339386 | 0.9007914595987484 |
| 2023-07 | 21 | 0.9663142857142857 | 1.1058142857142859 | 0.8740088614155772 | 0.8726299555474916 |
| 2023-08 | 23 | 0.9587521739130433 | 1.0908869565217392 | 0.8788912064776871 | 0.881854987118145 |
| 2023-09 | 21 | 0.9599952380952381 | 1.0683809523809522 | 0.8986220209101574 | 0.912686426279026 |
| 2023-10 | 22 | 0.9547318181818181 | 1.0562545454545456 | 0.9039068342697859 | 0.9046991242113193 |
| 2023-11 | 22 | 0.9634454545454545 | 1.080822727272727 | 0.8915169723381781 | 0.8747598572866161 |
| 2023-12 | 19 | 0.9441315789473683 | 1.0903052631578949 | 0.8660470589541354 | 0.8380090497737557 |
| 2024-01 | 22 | 0.9368227272727271 | 1.0905136363636367 | 0.8590872820048212 | 0.862600350650549 |
| 2024-02 | 21 | 0.9462190476190476 | 1.0794714285714286 | 0.8765655887445194 | 0.8806576759652688 |
| 2024-03 | 20 | 0.9655650000000003 | 1.0872199999999999 | 0.8881314952436167 | 0.9033391915641477 |
| 2024-04 | 21 | 0.9760666666666666 | 1.0727761904761903 | 0.9098709723035615 | 0.91313677924986 |
| 2024-05 | 22 | 0.9830045454545453 | 1.0812227272727273 | 0.9091581533184973 | 0.904718024327313 |
| 2024-06 | 20 | 0.9615500000000001 | 1.0758999999999999 | 0.8937188338616922 | 0.8999532928538067 |
| 2024-07 | 23 | 0.9675999999999998 | 1.084408695652174 | 0.8923026615192543 | 0.8804026597709642 |
| 2024-08 | 22 | 0.9450090909090908 | 1.1012181818181814 | 0.8582168319731608 | 0.8492829439884549 |
| 2024-09 | 21 | 0.9413571428571428 | 1.1106 | 0.8476196785436484 | 0.8430689531975706 |
| 2024-10 | 23 | 0.938582608695652 | 1.0904347826086958 | 0.8607952275687027 | 0.8649145377687925 |
| 2024-11 | 21 | 0.9355380952380953 | 1.063014285714286 | 0.8801808613784979 | 0.8813671653096004 |
| 2024-12 | 20 | 0.9339249999999998 | 1.0478750000000001 | 0.8912951629695074 | 0.9059582250457215 |
| 2025-01 | 22 | 0.9413954545454545 | 1.0353727272727273 | 0.9092646564260337 | 0.909169633407101 |
| 2025-02 | 20 | 0.9413449999999999 | 1.04125 | 0.9040846897658156 | 0.9023148592834502 |
| 2025-03 | 21 | 0.9547619047619046 | 1.0806809523809524 | 0.8835229236238569 | 0.8812760055478502 |
| 2025-04 | 20 | 0.9369949999999999 | 1.1213950000000001 | 0.8359357698512493 | 0.8255517453618219 |
| 2025-05 | 21 | 0.9356047619047619 | 1.1278047619047618 | 0.8296234804852431 | 0.8237939853602612 |
| 2025-06 | 21 | 0.9380333333333333 | 1.1516190476190478 | 0.814600517705634 | 0.7975255972696246 |
| 2025-07 | 23 | 0.9324695652173913 | 1.1676869565217394 | 0.7985989096473 | 0.8122488205486632 |
| 2025-08 | 21 | 0.9386666666666666 | 1.1631428571428575 | 0.8070247036261342 | 0.8032252530451193 |
| 2025-09 | 22 | 0.9349590909090909 | 1.1732227272727271 | 0.7969358130244184 | 0.7975470573205009 |
| 2025-10 | 23 | 0.9289304347826087 | 1.1630434782608696 | 0.7987180119449498 | 0.8037908949281634 |
| 2025-11 | 20 | 0.928965 | 1.1560199999999998 | 0.8036052279032155 | 0.8056372125194535 |
| 2025-12 | 21 | 0.9331619047619049 | 1.1708714285714286 | 0.7970057159945951 | 0.7926808510638298 |
| 2026-01 | 21 | 0.9271952380952381 | 1.1738238095238096 | 0.7900037423302277 | 0.7682691500964846 |
| 2026-02 | 20 | 0.9140349999999999 | 1.182395 | 0.7730469683069521 | 0.7711986446421008 |
| 2026-03 | 22 | 0.9094272727272728 | 1.155831818181818 | 0.7868401528569162 | 0.7996173247521309 |
| 2026-04 | 20 | 0.921345 | 1.1706400000000001 | 0.7870755847478874 | 0.7853358400273458 |
| 2026-05 | 20 | 0.9149450000000001 | 1.1673199999999997 | 0.7838162866504266 | 0.7824630711095842 |
| 2026-06 | 22 | 0.9205454545454547 | 1.1518 | 0.7993019051327394 | 0.8095488853782693 |
| 2026-07 | 23 | 0.9255739130434781 | 1.1417478260869565 | 0.8106714784220833 | 0.8101001306051371 |
| 2026-08 | 21 | 0.9361857142857143 | 1.1593095238095241 | 0.8075544183413335 | 0.808554674025526 |
| 2026-09 | 22 | 0.9429863636363638 | 1.1513227272727273 | 0.8191150935219871 | 0.834698370761779 |
| 2026-10 | 22 | 0.9281909090909092 | 1.1201590909090908 | 0.8286244301910336 | 0.8229502327246688 |
| 2026-11 | 21 | 0.9194809523809523 | 1.106352380952381 | 0.831180428834691 | 0.8401872590416744 |


## 16. Comparaison BCE et BNS

La comparaison indépendante porte sur 572 couples
de valeurs mensuelles.

M0 représente la moyenne mensuelle.
M1 représente la valeur de fin de mois.

La différence signée est définie par BCE moins BNS.

Les différences relatives utilisent la BNS
comme dénominateur.

Les corrélations élevées ne prouvent pas
l'interchangeabilité des deux sources.

Les horaires de référence, calendriers,
dates de fin de mois et méthodes d'agrégation
ne sont pas établis comme strictement identiques.

La séparation avant et après avril 2018 est exploratoire.
La portée exacte du changement méthodologique BNS
reste à confirmer pour chaque série.

Aucune fusion ou correction automatique n'est retenue.

Source : `ecb_snb_comparison_summary.csv`

| comparison_id | period | months | first_month | last_month | ecb_mean | snb_mean | mean_bias | median_bias | difference_std | mae | rmse | mean_relative_bias_pct | mape_pct | absolute_difference_q95 | maximum_absolute_difference | maximum_difference_month | maximum_relative_difference_pct | level_correlation | return_correlation | return_pairs | same_direction_count | same_direction_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR_CHF_M0 | full_period | 143 | 2015-01 | 2026-11 | 1.040718672930172 | 1.0407319580419583 | -1.3285111786272956e-05 | 3.304347826094123e-05 | 0.00048717572456974563 | 0.0002873417929180521 | 0.00048565106735241995 | -0.0012366392019157674 | 0.027267445954252973 | 0.0006842857142854486 | 0.0042523809523811185 | 2015-01 | 0.3871784532806263 | 0.9999800903793392 | 0.9987661870061331 | 142 | 140 | 98.59154929577466 |
| EUR_CHF_M1 | full_period | 143 | 2015-01 | 2026-11 | 1.0400825174825177 | 1.0398999999999998 | 0.0001825174825174795 | 8.999999999992347e-05 | 0.0016193293119272764 | 0.0012482517482517537 | 0.001623946673140102 | 0.016988137338568805 | 0.11975003343788924 | 0.003244999999999987 | 0.0047199999999998354 | 2016-09 | 0.43677076711711216 | 0.9997825996638767 | 0.9854534721562265 | 142 | 138 | 97.1830985915493 |
| USD_CHF_M0 | full_period | 143 | 2015-01 | 2026-11 | 0.927958942299614 | 0.9278099999999999 | 0.00014894229961396496 | 0.0001291470731270561 | 0.0004834205205583545 | 0.0003782405678730483 | 0.0005042271063190599 | 0.01607291086816057 | 0.04052957996877422 | 0.0009396895151356001 | 0.0020834584008171397 | 2016-01 | 0.20722681527920625 | 0.9999715549881039 | 0.9990463511056278 | 142 | 140 | 98.59154929577466 |
| USD_CHF_M1 | full_period | 143 | 2015-01 | 2026-11 | 0.9276884528069983 | 0.9273814685314684 | 0.00030698427552987366 | 0.00017325905292475685 | 0.001819540438482525 | 0.001403749449791827 | 0.00183897112886113 | 0.031721541080134794 | 0.15094855559923187 | 0.0034949334596381387 | 0.006064653704864975 | 2016-09 | 0.6262550294160445 | 0.9996106670393801 | 0.992891453145007 | 142 | 135 | 95.07042253521126 |

Source : `ecb_snb_methodological_periods.csv`

| comparison_id | period | months | first_month | last_month | ecb_mean | snb_mean | mean_bias | median_bias | difference_std | mae | rmse | mean_relative_bias_pct | mape_pct | absolute_difference_q95 | maximum_absolute_difference | maximum_difference_month | maximum_relative_difference_pct | level_correlation | return_correlation | return_pairs | same_direction_count | same_direction_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR_CHF_M0 | before_2018_04 | 39 | 2015-01 | 2018-03 | 1.0955716742779211 | 1.095653846153846 | -8.217187592474709e-05 | -4.28571428572333e-05 | 0.0007880729168365913 | 0.0004225799219849882 | 0.0007822317761982641 | -0.0075510120373923845 | 0.03871913006378913 | 0.0007635000000002281 | 0.0042523809523811185 | 2015-01 | 0.3871784532806263 | 0.9997688501702893 | 0.9980728645075246 | 38 | 37 | 97.36842105263158 |
| EUR_CHF_M0 | from_2018_04 | 104 | 2018-04 | 2026-11 | 1.0201487974247656 | 1.02013625 | 1.2547424765654847e-05 | 3.4999999999840714e-05 | 0.00030920499553486244 | 0.0002366274945179511 | 0.00030797055385684176 | 0.001131250611387964 | 0.02297306441317691 | 0.000652488038277743 | 0.0009950000000000792 | 2025-04 | 0.10607788995619134 | 0.9999922582259329 | 0.999102226753771 | 103 | 102 | 99.02912621359224 |
| EUR_CHF_M1 | before_2018_04 | 39 | 2015-01 | 2018-03 | 1.0962461538461539 | 1.0954158974358972 | 0.0008302564102563894 | 0.0006899999999998574 | 0.0017987766122964431 | 0.0015241025641025568 | 0.0019600915729523806 | 0.07570292355454482 | 0.13923012045612235 | 0.0033590000000000455 | 0.0047199999999998354 | 2016-09 | 0.43587470449171056 | 0.9989334675916021 | 0.9825029719662076 | 38 | 37 | 97.36842105263158 |
| EUR_CHF_M1 | from_2018_04 | 104 | 2018-04 | 2026-11 | 1.0190211538461538 | 1.0190815384615386 | -6.038461538461172e-05 | -0.00015999999999999348 | 0.0014842355575988106 | 0.0011448076923077023 | 0.0014783163500310937 | -0.005029907492422195 | 0.11244500080605185 | 0.00301100000000003 | 0.0042600000000000415 | 2022-08 | 0.43677076711711216 | 0.9998204056354595 | 0.9861685941422452 | 103 | 100 | 97.0873786407767 |
| USD_CHF_M0 | before_2018_04 | 39 | 2015-01 | 2018-03 | 0.9753594035083128 | 0.9750948717948716 | 0.00026453171344121586 | 0.00038254284588723486 | 0.0006408539575269312 | 0.0005474385589079881 | 0.0006856677126487728 | 0.02698898222926461 | 0.056207113149724514 | 0.001259962099854884 | 0.0020834584008171397 | 2016-01 | 0.20722681527920625 | 0.9996131648849143 | 0.9985374064386605 | 38 | 38 | 100.0 |
| USD_CHF_M0 | from_2018_04 | 104 | 2018-04 | 2026-11 | 0.9101837693463518 | 0.9100781730769232 | 0.00010559626942874587 | 0.00010219976764674898 | 0.0004046082081197212 | 0.00031479132123494585 | 0.00041627426141139465 | 0.011979384107746556 | 0.034650505025917856 | 0.0008883848330317909 | 0.0012822534571320654 | 2022-05 | 0.13081015436342788 | 0.9999811045159375 | 0.9992598913900498 | 103 | 101 | 98.05825242718447 |
| USD_CHF_M1 | before_2018_04 | 39 | 2015-01 | 2018-03 | 0.9759129423485677 | 0.9755923076923076 | 0.00032063465626006537 | 0.0003676830979331136 | 0.0023547267608035978 | 0.0018639042136789224 | 0.0023463528994126306 | 0.032601821402592344 | 0.1912550047374301 | 0.004046700162790841 | 0.006064653704864975 | 2016-09 | 0.6262550294160445 | 0.9958423887531859 | 0.9888240889159144 | 38 | 36 | 94.73684210526315 |
| USD_CHF_M1 | from_2018_04 | 104 | 2018-04 | 2026-11 | 0.9096042692289098 | 0.9093024038461538 | 0.00030186538275605174 | 0.00011107221559703007 | 0.0015870019706390257 | 0.0012311914133341661 | 0.0016079430631588917 | 0.031391435959213225 | 0.13583363717240754 | 0.0030857577511955556 | 0.004616577759540386 | 2022-09 | 0.5652266361932321 | 0.9997163304743565 | 0.9944420707631944 | 103 | 98 | 95.14563106796116 |

Source : `ecb_snb_annual_comparison.csv`

| comparison_id | period | months | first_month | last_month | ecb_mean | snb_mean | mean_bias | median_bias | difference_std | mae | rmse | mean_relative_bias_pct | mape_pct | absolute_difference_q95 | maximum_absolute_difference | maximum_difference_month | maximum_relative_difference_pct | level_correlation | return_correlation | return_pairs | same_direction_count | same_direction_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR_CHF_M0 | 2015 | 12 | 2015-01 | 2015-12 | 1.0676328024029111 | 1.0680833333333333 | -0.0004505309304222808 | -0.0002913636363636174 | 0.0012722906861316627 | 0.0007294113495200557 | 0.0012987717570008578 | -0.04124202744898974 | 0.06754097331185645 | 0.002286071428571421 | 0.0042523809523811185 | 2015-01 | 0.3871784532806263 | 0.9985211796788573 | 0.9983314478576946 | 11 | 10 | 90.9090909090909 |
| EUR_CHF_M0 | 2016 | 12 | 2016-01 | 2016-12 | 1.0901782640849487 | 1.0901500000000002 | 2.826408494884432e-05 | -8.095238095251478e-05 | 0.0004522802405830641 | 0.000343920650605493 | 0.0004339467976431139 | 0.002492122577728324 | 0.03154017930193066 | 0.0008107500000001488 | 0.0008850000000000247 | 2016-01 | 0.08095499451152806 | 0.9988443932826696 | 0.9970574556923283 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2017 | 12 | 2017-01 | 2017-12 | 1.111548305290565 | 1.1113833333333334 | 0.00016497195723171507 | 0.00012413043478276542 | 0.00028648524764323215 | 0.00024822554574843725 | 0.00032007821028143507 | 0.015053625893617953 | 0.02231080013424436 | 0.0006077597402598166 | 0.0007045454545453467 | 2017-05 | 0.06465499261680709 | 0.9999761753683919 | 0.9992100769697051 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2018 | 12 | 2018-01 | 2018-12 | 1.1548780447908307 | 1.154745 | 0.00013304479083081633 | 0.00017814229249013547 | 0.0004744962680291065 | 0.00039828402528065593 | 0.00047337659325633063 | 0.011451206699226167 | 0.03436896999715835 | 0.000823500000000088 | 0.0008399999999999519 | 2018-04 | 0.07102210453403357 | 0.9997123404925815 | 0.9985635147340614 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2019 | 12 | 2019-01 | 2019-12 | 1.1126661162086706 | 1.1127508333333334 | -8.471712466282903e-05 | -6.722943722925478e-05 | 0.0002933273558025537 | 0.0002553692985758175 | 0.00029333913945252076 | -0.007729129993230337 | 0.022921860409853237 | 0.00045494047619067937 | 0.0005250000000003308 | 2019-12 | 0.048030739673421224 | 0.9998861515870616 | 0.9980152025623276 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2020 | 12 | 2020-01 | 2020-12 | 1.070310257465964 | 1.070215 | 9.525746596396785e-05 | 5.750000000004363e-05 | 0.00035014337666050766 | 0.0002679630936695913 | 0.00034850777660787357 | 0.008947866350941212 | 0.02505866648952361 | 0.0006077826086956505 | 0.0006799999999997919 | 2020-05 | 0.06434823752068056 | 0.9992937420606046 | 0.99593240704614 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2021 | 12 | 2021-01 | 2021-12 | 1.0814116856452727 | 1.0814008333333334 | 1.0852311939331857e-05 | 4.678571428551326e-05 | 0.0002225061702668589 | 0.0001607080117950003 | 0.00021330967823960604 | 0.0009658319377581051 | 0.014849102908126384 | 0.0003741894409937216 | 0.0005509523809521522 | 2021-10 | 0.051425033457363205 | 0.9999359099333194 | 0.9997130882647647 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2022 | 12 | 2022-01 | 2022-12 | 1.0051722913715448 | 1.0053425 | -0.00017020862845527432 | -8.40476190477335e-05 | 0.00022962017567109032 | 0.00019462719298252162 | 0.00027803348153219385 | -0.016730822613171836 | 0.019195484517855046 | 0.000546236842105463 | 0.0006305263157895258 | 2022-04 | 0.06171224168945756 | 0.9999732854495234 | 0.9998453574817074 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2023 | 12 | 2023-01 | 2023-12 | 0.9717298468737171 | 0.9716633333333334 | 6.651354038366326e-05 | 0.00012022727272720246 | 0.0002763928551394048 | 0.000236671257909817 | 0.00027285706373265326 | 0.006862737022943798 | 0.024422187159940083 | 0.00042287747035570366 | 0.00044818181818195857 | 2023-10 | 0.04692118953306796 | 0.9998582867673598 | 0.998793683683801 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2024 | 12 | 2024-01 | 2024-12 | 0.9526033270594141 | 0.9525058333333334 | 9.749372608063485e-05 | 0.00011654761904750233 | 0.00022179768948605517 | 0.00020705894347197717 | 0.00023366583782114797 | 0.010326812330113077 | 0.021731468747405235 | 0.00036022727272710383 | 0.0003727272727270803 | 2024-01 | 0.03980215417022588 | 0.9999211940995604 | 0.9997591121982962 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2025 | 12 | 2025-01 | 2025-12 | 0.9371073430735931 | 0.9371391666666667 | -3.182359307361363e-05 | 2.5734989648085183e-05 | 0.0003590768811875642 | 0.0002342117604617703 | 0.00034525970485402334 | -0.0033273429879501666 | 0.024988594902233287 | 0.0006530833333333092 | 0.0009950000000000792 | 2025-04 | 0.10607788995619134 | 0.9987483689951276 | 0.9982233396322757 | 11 | 11 | 100.0 |
| EUR_CHF_M0 | 2026 | 11 | 2026-01 | 2026-11 | 0.9236282561641258 | 0.9236472727272727 | -1.901656314697651e-05 | -8.499999999989072e-05 | 0.0001899888067401647 | 0.00016113298427525543 | 0.00018214264971037222 | -0.0019718148274357602 | 0.01746411971787769 | 0.0003031601731602329 | 0.0003072727272727116 | 2026-03 | 0.03379891843460837 | 0.9998490597330644 | 0.9998028181656843 | 10 | 10 | 100.0 |
| EUR_CHF_M1 | 2015 | 12 | 2015-01 | 2015-12 | 1.0645833333333334 | 1.063505 | 0.0010783333333333478 | 0.0013199999999999878 | 0.002151932887316656 | 0.0019599999999999804 | 0.0023254497772832164 | 0.10187116404028422 | 0.18429599660717458 | 0.0034605000000000104 | 0.0036199999999999566 | 2015-06 | 0.3488551383856253 | 0.9951119897923955 | 0.9793331672176637 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2016 | 12 | 2016-01 | 2016-12 | 1.0908499999999999 | 1.0901383333333332 | 0.000711666666666666 | 0.000140000000000029 | 0.0020337284762601895 | 0.0015500000000000513 | 0.0020731256594813713 | 0.06495317211120115 | 0.1421219210933636 | 0.0038674999999999894 | 0.0047199999999998354 | 2016-09 | 0.43587470449171056 | 0.9843268607185085 | 0.9561128605295283 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2017 | 12 | 2017-01 | 2017-12 | 1.1162833333333333 | 1.1158758333333334 | 0.0004074999999999311 | 0.0005399999999998739 | 0.0011454584235143421 | 0.0009424999999999573 | 0.0011699537027876684 | 0.03627499893526371 | 0.08314480731633782 | 0.001898500000000014 | 0.0020799999999998597 | 2017-11 | 0.17810964018426295 | 0.9996345394302413 | 0.9966944490292131 | 11 | 10 | 90.9090909090909 |
| EUR_CHF_M1 | 2018 | 12 | 2018-01 | 2018-12 | 1.1515833333333332 | 1.1517300000000001 | -0.00014666666666668382 | -1.5000000000098268e-05 | 0.0021215574610662724 | 0.0015599999999999503 | 0.002036524817755299 | -0.013250215295291232 | 0.1352451320399121 | 0.003671999999999997 | 0.004089999999999927 | 2018-05 | 0.35359517243167377 | 0.9951393277641538 | 0.9917915633364901 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2019 | 12 | 2019-01 | 2019-12 | 1.1111416666666667 | 1.1110041666666668 | 0.00013750000000003112 | -8.999999999992347e-05 | 0.0011470366959335468 | 0.0008741666666666759 | 0.0011067783578175491 | 0.01143644143205559 | 0.07831263281623864 | 0.0018970000000000365 | 0.0026999999999999247 | 2019-04 | 0.2366345311130521 | 0.9989277759898456 | 0.9966351159951078 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2020 | 12 | 2020-01 | 2020-12 | 1.0709000000000002 | 1.0711083333333333 | -0.0002083333333333104 | -0.0003049999999999997 | 0.0018308112128151916 | 0.0014466666666666887 | 0.001765205370488124 | -0.019787528193879352 | 0.13508420899702142 | 0.0029105000000001157 | 0.0029600000000000737 | 2020-02 | 0.2781013942651052 | 0.9815053431836626 | 0.9497699864845056 | 11 | 10 | 90.9090909090909 |
| EUR_CHF_M1 | 2021 | 12 | 2021-01 | 2021-12 | 1.0798833333333333 | 1.0797983333333334 | 8.499999999996473e-05 | -0.000260000000000038 | 0.001230546811196379 | 0.0009816666666667324 | 0.0011812211195764489 | 0.006928396246425443 | 0.09083605718939587 | 0.0021985000000000142 | 0.0022699999999999942 | 2021-02 | 0.20705444528563427 | 0.9988698653103996 | 0.998041719141077 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2022 | 12 | 2022-01 | 2022-12 | 1.0016999999999998 | 1.0022075000000001 | -0.0005074999999999849 | -0.0009949999999999681 | 0.0023743137764607033 | 0.0019575000000000287 | 0.0023291933510695964 | -0.0496762918922698 | 0.19607602919948297 | 0.004221500000000033 | 0.0042600000000000415 | 2022-08 | 0.43677076711711216 | 0.9963545237298971 | 0.9791488652680858 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2023 | 12 | 2023-01 | 2023-12 | 0.9716583333333334 | 0.9715491666666666 | 0.0001091666666666787 | 3.0000000000030003e-05 | 0.0012315655840753007 | 0.0009824999999999973 | 0.0011841769293479566 | 0.010952468890695793 | 0.10181629500060708 | 0.0021169999999999523 | 0.0021499999999999853 | 2023-06 | 0.22519367733731915 | 0.9983760236250309 | 0.991827687144194 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2024 | 12 | 2024-01 | 2024-12 | 0.9533999999999999 | 0.9529583333333335 | 0.00044166666666667354 | 0.0006249999999999867 | 0.0008187333158142724 | 0.0007899999999999944 | 0.0008997407033881099 | 0.04632791202941614 | 0.08314679312497113 | 0.0015225000000000043 | 0.0015499999999999403 | 2024-08 | 0.16488484655070904 | 0.9989359476340963 | 0.9944816665947619 | 11 | 11 | 100.0 |
| EUR_CHF_M1 | 2025 | 12 | 2025-01 | 2025-12 | 0.9366249999999999 | 0.9364566666666666 | 0.0001683333333333259 | 0.00020499999999995522 | 0.0009849673121787527 | 0.000831666666666675 | 0.000957940499196075 | 0.018132593971937425 | 0.08889280980869176 | 0.0016700000000000159 | 0.0017800000000000038 | 2025-02 | 0.18984236684371109 | 0.9902600311416058 | 0.9819299951608856 | 11 | 10 | 90.9090909090909 |
| EUR_CHF_M1 | 2026 | 11 | 2026-01 | 2026-11 | 0.9225909090909091 | 0.9227018181818182 | -0.0001109090909091009 | -0.00019999999999997797 | 0.0015110820927100753 | 0.0010890909090909083 | 0.0014450228057338347 | -0.012786700717702685 | 0.11787114393634535 | 0.0026299999999999657 | 0.003249999999999975 | 2026-04 | 0.3523990241257766 | 0.9931244872185457 | 0.9789750329843968 | 10 | 9 | 90.0 |
| USD_CHF_M0 | 2015 | 12 | 2015-01 | 2015-12 | 0.9625537149307557 | 0.9623499999999998 | 0.0002037149307558365 | 0.0004888854695766498 | 0.0008379304320783382 | 0.0007222258141669676 | 0.0008277176841163476 | 0.02123634976774431 | 0.0753251610229259 | 0.0014418832849761418 | 0.0017277594330238344 | 2015-01 | 0.18337501942515755 | 0.9994337429381163 | 0.9988976786585108 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2016 | 12 | 2016-01 | 2016-12 | 0.9855524511620118 | 0.9851166666666665 | 0.0004357844953450374 | 0.0004245411134756738 | 0.0006520203394704901 | 0.0005799009903970457 | 0.000761321946272452 | 0.04369960087848255 | 0.05846487804961493 | 0.0013334568847980055 | 0.0020834584008171397 | 2016-01 | 0.20722681527920625 | 0.9994571357842253 | 0.9985891225214099 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2017 | 12 | 2017-01 | 2017-12 | 0.9848848022569823 | 0.9846916666666665 | 0.00019313559031565916 | 0.0001268981483132925 | 0.0004266185569193501 | 0.0003734784681609556 | 0.0004518161129584297 | 0.019770864164960475 | 0.037922603116728716 | 0.0007675651279763495 | 0.0008320858947892251 | 2017-01 | 0.08249909724263585 | 0.9997024665740947 | 0.9988149681244121 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2018 | 12 | 2018-01 | 2018-12 | 0.9780562105561743 | 0.9778916666666667 | 0.00016454388950756793 | 0.00011185540158148433 | 0.0004521583304447872 | 0.0003745396920375547 | 0.00046312480432637664 | 0.017109796347796604 | 0.03851412588337251 | 0.0008520623294986982 | 0.0010364549483257157 | 2018-04 | 0.10712048331118647 | 0.9997996170363386 | 0.9994718661709006 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2019 | 12 | 2019-01 | 2019-12 | 0.9938022034356523 | 0.9937091666666666 | 9.303676898565298e-05 | 2.6422922366597934e-05 | 0.00030478625355165074 | 0.00023399872442680011 | 0.00030628300481934996 | 0.00929586342551421 | 0.023533833271828623 | 0.0005729698701065265 | 0.0007119387798162347 | 2019-04 | 0.07073129531029414 | 0.9995211973856771 | 0.9988715131061261 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2020 | 12 | 2020-01 | 2020-12 | 0.9389794636403169 | 0.938965 | 1.4463640316865941e-05 | 7.69604975311422e-05 | 0.000497248551086393 | 0.00041407851140944546 | 0.0004762988994867331 | 0.0015009327436747942 | 0.043933000637988856 | 0.0007628128162640524 | 0.0007823936813925458 | 2020-06 | 0.08226543870970768 | 0.9998681125959348 | 0.9980443856675822 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2021 | 12 | 2021-01 | 2021-12 | 0.9139391684092483 | 0.9138458333333332 | 9.333507591491319e-05 | 0.00018562844126690514 | 0.0002912639538079856 | 0.00025603095800103004 | 0.0002940689878553125 | 0.010342598717620652 | 0.02797900065684558 | 0.0005129983613437416 | 0.0005487211570237571 | 2021-10 | 0.059413698841846455 | 0.9997580720042124 | 0.999420215034559 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2022 | 12 | 2022-01 | 2022-12 | 0.9548345278662586 | 0.9548325000000001 | 2.027866258386135e-06 | 6.29557528040725e-05 | 0.0006286297974917359 | 0.0004941533443225029 | 0.0006018706250888594 | 0.00017383465484997924 | 0.0513265724933615 | 0.001025687648323786 | 0.0012822534571320654 | 2022-05 | 0.13081015436342788 | 0.99968202429895 | 0.9990122368098959 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M0 | 2023 | 12 | 2023-01 | 2023-12 | 0.8986503819159829 | 0.8984900000000001 | 0.00016038191598288787 | 5.0900725000746494e-05 | 0.0002943813755269021 | 0.00021251447063012444 | 0.0003242854509687832 | 0.017627933166815702 | 0.023468124057011545 | 0.0006197394070007519 | 0.0008980620142536866 | 2023-01 | 0.09718128948433483 | 0.9999015841812536 | 0.999800734270933 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M0 | 2024 | 12 | 2024-01 | 2024-12 | 0.8805785624524568 | 0.8804408333333335 | 0.00013772911912332542 | 0.00013912715419139854 | 0.0003040256403670254 | 0.00023640486846268627 | 0.00032202215413697655 | 0.016068708876660363 | 0.027195612762039228 | 0.0006398975869289832 | 0.0008968319731608165 | 2024-08 | 0.10460877772136619 | 0.9999234569592549 | 0.9997752166758632 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2025 | 12 | 2025-01 | 2025-12 | 0.8315767016665371 | 0.8313558333333333 | 0.0002208683332038016 | 0.00022525139511697656 | 0.0005352938975780184 | 0.0004439733040215166 | 0.0005580717525532023 | 0.027674291483157143 | 0.05454713472537506 | 0.0009464319570403445 | 0.0009980119449498615 | 2025-10 | 0.12510805106426584 | 0.9999315829593955 | 0.9988221671075173 | 11 | 11 | 100.0 |
| USD_CHF_M0 | 2026 | 11 | 2026-01 | 2026-11 | 0.8015664081214797 | 0.8015054545454546 | 6.09535760252527e-05 | 6.015285691618466e-05 | 0.00025290004017504777 | 0.00018116467758239556 | 0.00024871543175764997 | 0.0076742694017854825 | 0.022655397764509394 | 0.00047422336451768965 | 0.0006514784220833514 | 2026-07 | 0.08042744896216777 | 0.9999149829979146 | 0.9992157807969275 | 10 | 10 | 100.0 |
| USD_CHF_M1 | 2015 | 12 | 2015-01 | 2015-12 | 0.9642593293618377 | 0.9638583333333334 | 0.0004009960285043061 | -6.435375397212395e-05 | 0.002426879927133987 | 0.0018703370180134515 | 0.002357908355698952 | 0.04026776747024833 | 0.1943570950945601 | 0.0043808077036604325 | 0.004923661247359212 | 2015-12 | 0.4971888566453814 | 0.996997227023649 | 0.994496959934441 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M1 | 2016 | 12 | 2016-01 | 2016-12 | 0.9892473347214539 | 0.9884416666666668 | 0.0008056680547871934 | 0.0008340521050465011 | 0.0026937439744700253 | 0.002172648906008471 | 0.0027019751228497062 | 0.07995346007508741 | 0.22024676656342998 | 0.004651654231978179 | 0.006064653704864975 | 2016-09 | 0.6262550294160445 | 0.9925598044015629 | 0.9816446086707079 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M1 | 2017 | 12 | 2017-01 | 2017-12 | 0.9821369050761749 | 0.982725 | -0.0005880949238251387 | -0.000648741299566824 | 0.0020152388224527955 | 0.0015912092970557234 | 0.0020170797848184097 | -0.05907977644609152 | 0.1621604352794768 | 0.0036962604639367456 | 0.0039492600422832425 | 2017-08 | 0.4096742782451496 | 0.9919421323180458 | 0.9822426072971039 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2018 | 12 | 2018-01 | 2018-12 | 0.9770383045612032 | 0.9764583333333334 | 0.0005799712278697355 | 0.0004615133451727482 | 0.0013966029572911503 | 0.001188242923754912 | 0.0014575063614880896 | 0.06039892969785791 | 0.12195578322752271 | 0.002589553503234759 | 0.0029100641181722953 | 2018-03 | 0.3053262111186964 | 0.998249660679447 | 0.9943314474431663 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2019 | 12 | 2019-01 | 2019-12 | 0.9926208908739963 | 0.9924499999999999 | 0.00017089087399623412 | 7.206524459041352e-05 | 0.0017065561841159258 | 0.001250741951026359 | 0.0016428156316410393 | 0.016743776125221734 | 0.12621687061528128 | 0.003066721084900631 | 0.0030928965010561527 | 2019-09 | 0.3114542571931074 | 0.9924946664418217 | 0.9911525772489326 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M1 | 2020 | 12 | 2020-01 | 2020-12 | 0.9349046286272354 | 0.9347333333333334 | 0.0001712952939018353 | -0.00030042665947765945 | 0.0016518065919092567 | 0.0013202908769082793 | 0.001590734110413035 | 0.017552280562213824 | 0.14031581027147594 | 0.0029071648905711783 | 0.003230855424979473 | 2020-02 | 0.3352553102603998 | 0.9987278193030915 | 0.9870929286316256 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M1 | 2021 | 12 | 2021-01 | 2021-12 | 0.9141216856532716 | 0.9137124999999999 | 0.00040918565327166534 | 0.0005053116275849368 | 0.0011708812138113134 | 0.0009696682331042095 | 0.0011933770629163805 | 0.04435173751581728 | 0.10566504620605592 | 0.0021974408966869362 | 0.002210861315073087 | 2021-02 | 0.24452373113676792 | 0.9970580939559072 | 0.9982277798155744 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2022 | 12 | 2022-01 | 2022-12 | 0.9549480069162007 | 0.9536874999999999 | 0.001260506916200647 | 0.001142842816350187 | 0.0018256358426706923 | 0.0016851167381674765 | 0.0021550123889813875 | 0.1299819976554621 | 0.17444673925830081 | 0.003832466730986399 | 0.004616577759540386 | 2022-09 | 0.4729131079225964 | 0.9980823167531993 | 0.9960518919442389 | 11 | 10 | 90.9090909090909 |
| USD_CHF_M1 | 2023 | 12 | 2023-01 | 2023-12 | 0.8975865352826421 | 0.8972583333333333 | 0.0003282019493087522 | -4.397856004323408e-05 | 0.00159103583210015 | 0.0012001947004753506 | 0.0015582560616399978 | 0.0362110951397624 | 0.1344195805061406 | 0.0029059101417872766 | 0.0030364262790260055 | 2023-09 | 0.33380160270719567 | 0.9982844518736419 | 0.9974090352527745 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2024 | 12 | 2024-01 | 2024-12 | 0.8824499833076707 | 0.8823750000000001 | 7.498330767075068e-05 | 1.1123025688564159e-05 | 0.0014395388067088835 | 0.0010343637611146168 | 0.001380291686968741 | 0.008939928766767816 | 0.11616026623730948 | 0.0026940855770313907 | 0.0028608084358523467 | 2024-03 | 0.31569283114680496 | 0.9981510153969291 | 0.9913881177614065 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2025 | 12 | 2025-01 | 2025-12 | 0.82956349297132 | 0.8293083333333334 | 0.0002551596379866035 | -0.00011132868427676801 | 0.001223018778376686 | 0.0009205187161940576 | 0.0011984295816182204 | 0.033047911348169916 | 0.11184510976873847 | 0.0022863560807935496 | 0.0025252530451193023 | 2025-08 | 0.3153806725514303 | 0.9996332510206659 | 0.9963870910700108 | 11 | 11 | 100.0 |
| USD_CHF_M1 | 2026 | 11 | 2026-01 | 2026-11 | 0.8029930530149728 | 0.8032227272727273 | -0.00022967425775446214 | -0.0002953259744739034 | 0.002226520811091746 | 0.0016632885325778507 | 0.0021352922332184237 | -0.0331135382242664 | 0.20837903766824092 | 0.004082145288895611 | 0.004464159972654147 | 2026-04 | 0.5652266361932321 | 0.9974365042062117 | 0.9879550441022196 | 10 | 8 | 80.0 |

Source : `ecb_snb_largest_differences.csv`

| month | observations | last_publication | ecb_rate | snb_rate | comparison_id | snb_aggregation | snb_currency | difference | absolute_difference | relative_difference_pct | absolute_relative_difference_pct | ecb_return_pct | snb_return_pct | return_difference_pp | methodological_period | year |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015-01 | 21 | 2015-01-30 | 1.094047619047619 | 1.0983 | EUR_CHF_M0 | M0 | EUR1 | -0.0042523809523811185 | 0.0042523809523811185 | -0.3871784532806263 | 0.3871784532806263 |  |  |  | before_2018_04 | 2015 |
| 2025-04 | 20 | 2025-04-30 | 0.9369949999999999 | 0.93799 | EUR_CHF_M0 | M0 | EUR1 | -0.0009950000000000792 | 0.0009950000000000792 | -0.10607788995619134 | 0.10607788995619134 | -1.860872817955106 | -1.7688086461125963 | -0.0920641718425097 | from_2018_04 | 2025 |
| 2016-01 | 20 | 2016-01-29 | 1.094085 | 1.0932 | EUR_CHF_M0 | M0 | EUR1 | 0.0008850000000000247 | 0.0008850000000000247 | 0.08095499451152806 | 0.08095499451152806 | 1.0536590690585879 | 0.9418282548476542 | 0.11183081421093366 | before_2018_04 | 2016 |
| 2018-04 | 20 | 2018-04-30 | 1.18899 | 1.18815 | EUR_CHF_M0 | M0 | EUR1 | 0.0008399999999999519 | 0.0008399999999999519 | 0.07069814417371138 | 0.07069814417371138 | 1.7576770249617901 | 1.7077555213148576 | 0.049921503646932486 | from_2018_04 | 2018 |
| 2018-08 | 23 | 2018-08-31 | 1.1413000000000002 | 1.14049 | EUR_CHF_M0 | M0 | EUR1 | 0.0008100000000001994 | 0.0008100000000001994 | 0.07102210453403357 | 0.07102210453403357 | -1.7986976162074342 | -1.8477400254742093 | 0.04904240926677517 | from_2018_04 | 2018 |
| 2016-06 | 22 | 2016-06-30 | 1.0893499999999998 | 1.0901 | EUR_CHF_M0 | M0 | EUR1 | -0.0007500000000002505 | 0.0007500000000002505 | -0.06880102742869924 | 0.06880102742869924 | -1.4932796251387548 | -1.3841143477474116 | -0.10916527739134319 | before_2018_04 | 2016 |
| 2017-05 | 22 | 2017-05-31 | 1.0904045454545452 | 1.0897 | EUR_CHF_M0 | M0 | EUR1 | 0.0007045454545453467 | 0.0007045454545453467 | 0.06465499261680709 | 0.06465499261680709 | 1.6552039765576065 | 1.6226802200876467 | 0.032523756469959864 | before_2018_04 | 2017 |
| 2018-06 | 21 | 2018-06-29 | 1.1562047619047617 | 1.15552 | EUR_CHF_M0 | M0 | EUR1 | 0.0006847619047616327 | 0.0006847619047616327 | 0.059260065144838045 | 0.059260065144838045 | -1.8471601148948746 | -1.9599192275712163 | 0.11275911267634164 | from_2018_04 | 2018 |
| 2020-05 | 20 | 2020-05-29 | 1.0574299999999999 | 1.05675 | EUR_CHF_M0 | M0 | EUR1 | 0.0006799999999997919 | 0.0006799999999997919 | 0.06434823752068056 | 0.06434823752068056 | 0.2811852455984587 | 0.22097456421541484 | 0.06021068138304386 | from_2018_04 | 2020 |
| 2015-06 | 22 | 2015-06-30 | 1.0454772727272725 | 1.0448 | EUR_CHF_M0 | M0 | EUR1 | 0.000677272727272582 | 0.000677272727272582 | 0.06482319365166367 | 0.06482319365166367 | 0.611309777675717 | 0.48086170417387386 | 0.13044807350184318 | before_2018_04 | 2015 |
| 2016-09 | 22 | 2016-09-30 | 1.0876 | 1.08288 | EUR_CHF_M1 | M1 | EUR1 | 0.0047199999999998354 | 0.0047199999999998354 | 0.43587470449171056 | 0.43587470449171056 | -0.7392534452861144 | -1.1619098036710018 | 0.42265635838488747 | before_2018_04 | 2016 |
| 2022-08 | 23 | 2022-08-31 | 0.9796 | 0.97534 | EUR_CHF_M1 | M1 | EUR1 | 0.0042600000000000415 | 0.0042600000000000415 | 0.43677076711711216 | 0.43677076711711216 | 0.5336617405582889 | 0.17357366610177838 | 0.3600880744565105 | from_2018_04 | 2022 |
| 2022-09 | 22 | 2022-09-30 | 0.9561 | 0.96029 | EUR_CHF_M1 | M1 | EUR1 | -0.004190000000000027 | 0.004190000000000027 | -0.436326526361831 | 0.436326526361831 | -2.39893834218049 | -1.543051653782268 | -0.8558866883982219 | from_2018_04 | 2022 |
| 2018-05 | 22 | 2018-05-31 | 1.1526 | 1.15669 | EUR_CHF_M1 | M1 | EUR1 | -0.004089999999999927 | 0.004089999999999927 | -0.35359517243167377 | 0.35359517243167377 | -3.6931818181818232 | -3.428900614480357 | -0.26428120370146635 | from_2018_04 | 2018 |
| 2015-06 | 22 | 2015-06-30 | 1.0413 | 1.03768 | EUR_CHF_M1 | M1 | EUR1 | 0.0036199999999999566 | 0.0036199999999999566 | 0.3488551383856253 | 0.3488551383856253 | 0.6962576153176636 | 0.33261138613860375 | 0.36364622917905987 | before_2018_04 | 2015 |
| 2018-09 | 20 | 2018-09-28 | 1.1316 | 1.13493 | EUR_CHF_M1 | M1 | EUR1 | -0.003330000000000055 | 0.003330000000000055 | -0.29341016626576577 | 0.29341016626576577 | 0.31025618296249835 | 0.5003187871918335 | -0.19006260422933519 | from_2018_04 | 2018 |
| 2015-10 | 22 | 2015-10-30 | 1.09 | 1.08667 | EUR_CHF_M1 | M1 | EUR1 | 0.003330000000000055 | 0.003330000000000055 | 0.3064407777890302 | 0.3064407777890302 | -0.13742556115435844 | -0.5381904718319452 | 0.4007649106775868 | before_2018_04 | 2015 |
| 2026-04 | 20 | 2026-04-30 | 0.919 | 0.92225 | EUR_CHF_M1 | M1 | EUR1 | -0.003249999999999975 | 0.003249999999999975 | -0.3523990241257766 | 0.3523990241257766 | -0.04350663476179184 | 0.5155200976545427 | -0.5590267324163345 | from_2018_04 | 2026 |
| 2015-08 | 21 | 2015-08-31 | 1.0825 | 1.0793 | EUR_CHF_M1 | M1 | EUR1 | 0.0032000000000000917 | 0.0032000000000000917 | 0.296488464745677 | 0.296488464745677 | 2.460955986748692 | 2.4373113646286138 | 0.023644622120078118 | before_2018_04 | 2015 |
| 2016-01 | 20 | 2016-01-29 | 1.1144 | 1.11123 | EUR_CHF_M1 | M1 | EUR1 | 0.003170000000000117 | 0.003170000000000117 | 0.2852694761660608 | 0.2852694761660608 | 2.8518689432395217 | 2.7309118139208 | 0.12095712931872171 | before_2018_04 | 2016 |
| 2016-01 | 20 | 2016-01-29 | 1.0074834584008172 | 1.0054 | USD_CHF_M0 | M0 | USD1 | 0.0020834584008171397 | 0.0020834584008171397 | 0.20722681527920625 | 0.20722681527920625 | 1.205208020090387 | 0.9640490058244744 | 0.24115901426591257 | before_2018_04 | 2016 |
| 2015-01 | 21 | 2015-01-30 | 0.9404722405669762 | 0.9422 | USD_CHF_M0 | M0 | USD1 | -0.0017277594330238344 | 0.0017277594330238344 | -0.18337501942515755 | 0.18337501942515755 |  |  |  | before_2018_04 | 2015 |
| 2022-05 | 22 | 2022-05-31 | 0.9789577465428679 | 0.98024 | USD_CHF_M0 | M0 | USD1 | -0.0012822534571320654 | 0.0012822534571320654 | -0.13081015436342788 | 0.13081015436342788 | 3.7017785619913646 | 3.8488838978292472 | -0.14710533583788266 | from_2018_04 | 2022 |
| 2015-07 | 23 | 2015-07-31 | 0.9542079846183916 | 0.953 | USD_CHF_M0 | M0 | USD1 | 0.0012079846183916665 | 0.0012079846183916665 | 0.12675599353532702 | 0.12675599353532702 | 2.338229434428407 | 2.2641914368494387 | 0.07403799757896845 | before_2018_04 | 2015 |
| 2018-04 | 20 | 2018-04-30 | 0.9685964549483257 | 0.96756 | USD_CHF_M0 | M0 | USD1 | 0.0010364549483257157 | 0.0010364549483257157 | 0.10712048331118647 | 0.10712048331118647 | 2.2607750478094824 | 2.160278745644595 | 0.10049630216488747 | from_2018_04 | 2018 |
| 2025-10 | 23 | 2025-10-31 | 0.7987180119449498 | 0.79772 | USD_CHF_M0 | M0 | USD1 | 0.0009980119449498615 | 0.0009980119449498615 | 0.12510805106426584 | 0.12510805106426584 | 0.22363142569385985 | 0.13934045517880467 | 0.08429097051505519 | from_2018_04 | 2025 |
| 2015-09 | 22 | 2015-09-30 | 0.9725508740031338 | 0.9716 | USD_CHF_M0 | M0 | USD1 | 0.0009508740031337615 | 0.0009508740031337615 | 0.0978668179429561 | 0.0978668179429561 | 0.5010482194815369 | 0.3615328994938549 | 0.13951531998768196 | before_2018_04 | 2015 |
| 2015-04 | 20 | 2015-04-30 | 0.9630436294447339 | 0.9621 | USD_CHF_M0 | M0 | USD1 | 0.0009436294447339177 | 0.0009436294447339177 | 0.09808018342520713 | 0.09808018342520713 | -1.642793401725695 | -1.8064911206368661 | 0.16369771891117102 | before_2018_04 | 2015 |
| 2025-04 | 20 | 2025-04-30 | 0.8359357698512493 | 0.83684 | USD_CHF_M0 | M0 | USD1 | -0.0009042301487507398 | 0.0009042301487507398 | -0.10805293111595285 | 0.10805293111595285 | -5.386068940625122 | -5.282339758463406 | -0.10372918216171545 | from_2018_04 | 2025 |
| 2023-01 | 22 | 2023-01-31 | 0.9250080620142537 | 0.92411 | USD_CHF_M0 | M0 | USD1 | 0.0008980620142536866 | 0.0008980620142536866 | 0.09718128948433483 | 0.09718128948433483 | -0.7142395191175654 | -0.8518856284534193 | 0.13764610933585386 | from_2018_04 | 2023 |
| 2016-09 | 22 | 2016-09-30 | 0.974464653704865 | 0.9684 | USD_CHF_M1 | M1 | USD1 | 0.006064653704864975 | 0.006064653704864975 | 0.6262550294160445 | 0.6262550294160445 | -0.9971659665733545 | -1.4451455322613493 | 0.4479795656879948 | before_2018_04 | 2016 |
| 2015-12 | 22 | 2015-12-31 | 0.9952236612473592 | 0.9903 | USD_CHF_M1 | M1 | USD1 | 0.004923661247359212 | 0.004923661247359212 | 0.4971888566453814 | 0.4971888566453814 | -3.435099400753805 | -3.9383063342710245 | 0.5032069335172196 | before_2018_04 | 2015 |
| 2022-09 | 22 | 2022-09-30 | 0.9808165777595403 | 0.9762 | USD_CHF_M1 | M1 | USD1 | 0.004616577759540386 | 0.004616577759540386 | 0.4729131079225964 | 0.4729131079225964 | 0.1241912780257648 | -0.0921093030396114 | 0.2163005810653762 | from_2018_04 | 2022 |
| 2026-04 | 20 | 2026-04-30 | 0.7853358400273458 | 0.7898 | USD_CHF_M1 | M1 | USD1 | -0.004464159972654147 | 0.004464159972654147 | -0.5652266361932321 | 0.5652266361932321 | -1.7860399321903309 | -1.275000000000015 | -0.5110399321903158 | from_2018_04 | 2026 |
| 2017-08 | 23 | 2017-08-31 | 0.9679492600422832 | 0.964 | USD_CHF_M1 | M1 | USD1 | 0.0039492600422832425 | 0.0039492600422832425 | 0.4096742782451496 | 0.4096742782451496 | -0.06918767043000429 | -0.6288011545201533 | 0.559613484090149 | before_2018_04 | 2017 |
| 2015-02 | 20 | 2015-02-27 | 0.9462633451957295 | 0.9502 | USD_CHF_M1 | M1 | USD1 | -0.003936654804270523 | 0.003936654804270523 | -0.414297495713589 | 0.414297495713589 | 2.1924638654730932 | 2.935759939334859 | -0.7432960738617655 | before_2018_04 | 2015 |
| 2026-07 | 23 | 2026-07-31 | 0.8101001306051371 | 0.8064 | USD_CHF_M1 | M1 | USD1 | 0.0037001306051370753 | 0.0037001306051370753 | 0.45884556115291114 | 0.45884556115291114 | 0.06809288936395763 | -0.3829524397776396 | 0.45104532914159723 | from_2018_04 | 2026 |
| 2016-07 | 21 | 2016-07-29 | 0.9739044362458383 | 0.9774 | USD_CHF_M1 | M1 | USD1 | -0.0034955637541617124 | 0.0034955637541617124 | -0.3576390172050043 | 0.3576390172050043 | -0.5034779497442021 | -0.19401613397324047 | -0.30946181577096166 | before_2018_04 | 2016 |
| 2017-01 | 22 | 2017-01-31 | 0.991910739191074 | 0.9954 | USD_CHF_M1 | M1 | USD1 | -0.003489260808925976 | 0.003489260808925976 | -0.3505385582605963 | 0.3505385582605963 | -2.6377586198611636 | -2.027559055118111 | -0.6101995647430525 | before_2018_04 | 2017 |
| 2020-02 | 20 | 2020-02-28 | 0.9669308554249795 | 0.9637 | USD_CHF_M1 | M1 | USD1 | 0.003230855424979473 | 0.003230855424979473 | 0.3352553102603998 | 0.3352553102603998 | -0.06994750180593368 | -0.6750837413037836 | 0.6051362394978499 | from_2018_04 | 2020 |

Source : `ecb_snb_comparison_methodology.json`

```json
{
  "source_ids": [
    "SRC-13",
    "SRC-14"
  ],
  "period_start": "2015-01",
  "period_end": "2026-11",
  "months": 143,
  "comparisons": 4,
  "matched_pairs": 572,
  "ecb_daily_observations": 3050,
  "excluded_incomplete_month": "2026-12",
  "excluded_daily_observations": 5,
  "monthly_mean_method": "arithmetic_mean_of_daily_reference_rates",
  "usd_chf_method": "mean_of_daily_cross_rates",
  "month_end_method": "last_available_ecb_publication_in_month",
  "difference_convention": "ECB_minus_SNB",
  "relative_difference_denominator": "SNB",
  "ecb_reference_time_label": "14:15 CET",
  "snb_reference_time_label": "11:00",
  "same_fixing_time_verified": false,
  "same_month_end_observation_date_verified": false,
  "same_monthly_calendar_verified": false,
  "same_aggregation_method_verified": false,
  "methodological_break_reference": "2018-04",
  "break_scope_verified_for_all_series": false,
  "imputation": false,
  "interpolation": false,
  "automatic_source_correction": false,
  "source_fusion": false,
  "purpose": "descriptive_cross_source_audit",
  "production_dataset": false
}
```


## 17. Statistiques descriptives

Les statistiques portent sur 3 055 observations
par variable.

Les niveaux, quantiles, extrêmes et évolutions
sont décrits sans suppression des valeurs atypiques.

Ces statistiques ne démontrent pas la stationnarité
des séries.

Source : `fx_level_statistics.csv`

| variable | observations | missing | mean | std | minimum | minimum_date | q01 | q05 | q25 | median | q75 | q95 | q99 | maximum | maximum_date | first_value | last_value | total_change_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | 3055 | 0 | 1.040546481178396 | 0.07754117426572217 | 0.9008 | 2026-03-09 | 0.913416 | 0.92437 | 0.9620500000000001 | 1.0656 | 1.09415 | 1.15939 | 1.186466 | 1.2022 | 2015-01-02 | 1.2022 | 0.9259 | -22.982864747962072 |
| eur_usd | 3055 | 0 | 1.1222695908346971 | 0.05121751272773693 | 0.9565 | 2022-09-28 | 0.992378 | 1.04295 | 1.0867 | 1.1207 | 1.162 | 1.2085899999999998 | 1.2338 | 1.2493 | 2018-02-15 | 1.2043 | 1.0865 | -9.78161587644274 |
| usd_chf | 3055 | 0 | 0.9278844357506115 | 0.06458541987474557 | 0.7670253909534219 | 2026-02-10 | 0.779420159187953 | 0.7972984369274184 | 0.892313999316602 | 0.9366611509468651 | 0.9818222712959556 | 1.005355543172148 | 1.019722453185073 | 1.0311655731377847 | 2016-12-20 | 0.9982562484430789 | 0.8521859180855959 | -14.632548565090408 |

Source : `fx_annual_statistics.csv`

| variable | year | partial_year | observations | return_observations | mean_rate | median_rate | minimum_rate | maximum_rate | first_rate | last_rate | within_year_change_pct | compounded_return_pct | daily_log_volatility_pct | annualized_log_volatility_pct | minimum_simple_return_pct | maximum_simple_return_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | 2015 | False | 256 | 255 | 1.06785703125 | 1.06755 | 0.9816 | 1.2022 | 1.2022 | 1.0835 | -9.873565130593908 | -9.873565130593912 | 1.0684819767294371 | 16.96162554468476 | -14.40466278101582 | 2.017114914425422 |
| eur_chf | 2016 | False | 257 | 257 | 1.0901552529182879 | 1.0893 | 1.0687 | 1.1169 | 1.0891 | 1.0739 | -1.395647782572751 | -0.8860175357637133 | 0.2745882701707528 | 4.358953654843364 | -0.8937620934303947 | 1.0152757078986552 |
| eur_chf | 2017 | False | 255 | 255 | 1.1116741176470588 | 1.0954 | 1.0637 | 1.1772 | 1.0711 | 1.1702 | 9.25217066567081 | 8.96731539249463 | 0.28435696214282336 | 4.514026832398314 | -1.6117790555845946 | 1.179775280898876 |
| eur_chf | 2018 | False | 255 | 255 | 1.1549580392156862 | 1.1539 | 1.1217 | 1.1986 | 1.1718 | 1.1269 | -3.8317118962280183 | -3.7002221842419996 | 0.3018779661392166 | 4.792164148166067 | -1.192707445902197 | 0.990013026487202 |
| eur_chf | 2019 | False | 255 | 255 | 1.1124490196078434 | 1.1116 | 1.0829 | 1.147 | 1.1239 | 1.0854 | -3.4255716700774097 | -3.682669269677886 | 0.23762673097164774 | 3.7722074100733787 | -0.6293897655751279 | 0.7642976368268384 |
| eur_chf | 2020 | False | 257 | 257 | 1.0705229571984436 | 1.0729 | 1.0511 | 1.0866 | 1.0865 | 1.0802 | -0.5798435342843966 | -0.479086051225343 | 0.27270370842066405 | 4.329037164516887 | -0.837860233864296 | 1.064537591483683 |
| eur_chf | 2021 | False | 258 | 258 | 1.081146511627907 | 1.083 | 1.0331 | 1.1114 | 1.0811 | 1.0331 | -4.439922301359733 | -4.360303647472703 | 0.22508253957275215 | 3.5730745450341397 | -0.8125677139761533 | 0.7582678604056259 |
| eur_chf | 2022 | False | 257 | 257 | 1.0047093385214005 | 0.996 | 0.9437 | 1.0571 | 1.0372 | 0.9847 | -5.061704589278815 | -4.684928854902709 | 0.509450435280476 | 8.087274942394474 | -2.80785816962148 | 1.5374267320072965 |
| eur_chf | 2023 | False | 255 | 255 | 0.9717972549019608 | 0.9707 | 0.926 | 1.0056 | 0.9873 | 0.926 | -6.208852425807754 | -5.961206458819943 | 0.31946455561719944 | 5.071342601177234 | -1.440983259165074 | 0.9561015729413036 |
| eur_chf | 2024 | False | 256 | 256 | 0.9526257812500001 | 0.94825 | 0.9267 | 0.9924 | 0.9305 | 0.9412 | 1.1499193981730382 | 1.6414686825053986 | 0.34024289056339885 | 5.401188442731112 | -1.3860157219693803 | 1.1182439428453206 |
| eur_chf | 2025 | False | 255 | 255 | 0.9370309803921569 | 0.9358 | 0.9185 | 0.9641 | 0.9371 | 0.9314 | -0.6082595240636035 | -1.0412239694007688 | 0.29421676916322914 | 4.670546416504809 | -1.3734535542042403 | 1.5259844200192108 |
| eur_chf | 2026 | True | 239 | 239 | 0.9237179916317991 | 0.9223 | 0.9008 | 0.9478 | 0.9296 | 0.9259 | -0.3980206540447506 | -0.5905089113163035 | 0.2648734300600579 | 4.204735349085441 | -1.6742608879940724 | 0.7484865162355581 |
| eur_usd | 2015 | False | 256 | 255 | 1.109512890625 | 1.1117499999999998 | 1.0552 | 1.2043 | 1.2043 | 1.0887 | -9.59893714190816 | -9.598937141908156 | 0.7066443755908531 | 11.217631699055513 | -3.615080048201069 | 2.1647455721113484 |
| eur_usd | 2016 | False | 257 | 257 | 1.106903112840467 | 1.1136 | 1.0364 | 1.1569 | 1.0898 | 1.0541 | -3.2758304276014005 | -3.1781023238725066 | 0.575059173934954 | 9.12878138026875 | -2.8360698920010585 | 2.497027348394787 |
| eur_usd | 2017 | False | 255 | 255 | 1.1296811764705883 | 1.1375 | 1.0385 | 1.206 | 1.0465 | 1.1993 | 14.601051122790265 | 13.774784176074375 | 0.4598094049290671 | 7.299248015585451 | -1.259252956691903 | 1.6757117014186473 |
| eur_usd | 2018 | False | 255 | 255 | 1.1809545098039216 | 1.1699 | 1.1261 | 1.2493 | 1.2065 | 1.145 | -5.097389142146691 | -4.527641123988996 | 0.4604460421023636 | 7.309354317400982 | -1.181747606314154 | 1.1742792355037501 |
| eur_usd | 2019 | False | 255 | 255 | 1.1194745098039216 | 1.1193 | 1.0889 | 1.1535 | 1.1397 | 1.1234 | -1.4302009300693141 | -1.886462882096075 | 0.3155063973759643 | 5.0085087870403395 | -1.0223298358891686 | 1.21317157712304 |
| eur_usd | 2020 | False | 257 | 257 | 1.1421961089494164 | 1.1336 | 1.0707 | 1.2281 | 1.1193 | 1.2271 | 9.631019387116968 | 9.230906177674928 | 0.4865971379128474 | 7.724490093559162 | -1.568522004122963 | 1.4223700009236229 |
| eur_usd | 2021 | False | 258 | 258 | 1.1827403100775191 | 1.1855 | 1.1206 | 1.2338 | 1.2296 | 1.1326 | -7.8887443070917325 | -7.701083856246436 | 0.32958746513314086 | 5.232038807918775 | -1.5423952490926984 | 0.9121817729496717 |
| eur_usd | 2022 | False | 257 | 257 | 1.0530486381322957 | 1.0524 | 0.9565 | 1.1464 | 1.1355 | 1.0666 | -6.067811536767942 | -5.82730001765849 | 0.6419161669943928 | 10.190103242513828 | -1.81818181818183 | 3.5563592525617915 |
| eur_usd | 2023 | False | 255 | 255 | 1.0812686274509804 | 1.0815 | 1.0469 | 1.1255 | 1.0683 | 1.105 | 3.435364597959367 | 3.6002250140633776 | 0.48402771231651176 | 7.683701726718033 | -1.7509546428238987 | 1.8666666666666831 |
| eur_usd | 2024 | False | 256 | 256 | 1.08238046875 | 1.0841500000000002 | 1.0389 | 1.1196 | 1.0956 | 1.0389 | -5.17524644030668 | -5.981900452488692 | 0.37763046128071676 | 5.994697728188295 | -1.8537212076718323 | 1.209044762344269 |
| eur_usd | 2025 | False | 255 | 255 | 1.129983137254902 | 1.1544 | 1.0198 | 1.1837 | 1.0321 | 1.175 | 13.845557601007652 | 13.100394648185592 | 0.4948240947897309 | 7.855088985217678 | -1.2975471027372842 | 2.7214662593723737 |
| eur_usd | 2026 | True | 239 | 239 | 1.1508895397489538 | 1.1561 | 1.0801 | 1.1974 | 1.1721 | 1.0865 | -7.303131132155949 | -7.531914893617023 | 0.35561322711203924 | 5.645184971181528 | -1.121559830903296 | 1.2892619191831933 |
| usd_chf | 2015 | False | 256 | 255 | 0.9628496702950953 | 0.9624372439989348 | 0.8558271647443622 | 1.0306267132999338 | 0.9982562484430789 | 0.9952236612473592 | -0.3037884511566502 | -0.30378845115664693 | 1.1606549333295955 | 18.424825869302175 | -13.914836372263528 | 2.425482690162295 |
| usd_chf | 2016 | False | 257 | 257 | 0.9852575767635411 | 0.98214607754734 | 0.9488287665312471 | 1.0311655731377847 | 0.9993576803083133 | 1.0187837966037379 | 1.9438602092327395 | 2.367320661051174 | 0.551083252631636 | 8.74817542893534 | -2.192639811255359 | 2.2753711440275604 |
| usd_chf | 2017 | False | 255 | 255 | 0.984650310697384 | 0.9864565587734242 | 0.9450531208499335 | 1.030524795377949 | 1.023506927854754 | 0.9757358459101141 | -4.667392144063632 | -4.225425535538579 | 0.4686069322297485 | 7.438904431924877 | -1.455445382578513 | 1.4274345148164391 |
| usd_chf | 2018 | False | 255 | 255 | 0.9785602983412643 | 0.9878700483501569 | 0.9241175058032498 | 1.0095018204422341 | 0.9712391214256113 | 0.9841921397379912 | 1.3336590368566714 | 0.8666581086799762 | 0.41592016586472264 | 6.6025279448087515 | -1.2052973923750376 | 1.0682548995583296 |
| usd_chf | 2019 | False | 255 | 255 | 0.9937189426034991 | 0.9931412894375858 | 0.9661741142958874 | 1.0220264317180616 | 0.9861367026410458 | 0.9661741142958874 | -2.0243226209606724 | -1.8307426684895642 | 0.33321320828367385 | 5.289595696083412 | -1.185940649456707 | 0.8811717126151031 |
| usd_chf | 2020 | False | 257 | 257 | 0.9384015667540498 | 0.9422404753582663 | 0.8802868551870263 | 0.9849631082469412 | 0.9706959706959708 | 0.8802868551870263 | -9.313844729789377 | -8.889418360318272 | 0.460993101832122 | 7.318038621384415 | -1.9992634090233774 | 1.790928733018382 |
| usd_chf | 2021 | False | 258 | 258 | 0.9143176172861153 | 0.9173059914398238 | 0.877046522937267 | 0.9449174186957262 | 0.8792290175666883 | 0.9121490376125727 | 3.744191716623768 | 3.6195226860199936 | 0.3914948823626494 | 6.214788589716344 | -1.1208755299980444 | 1.836879914214351 |
| usd_chf | 2022 | False | 257 | 257 | 0.9551303257525278 | 0.9564352496518798 | 0.91106840220145 | 1.0139444273556855 | 0.9134302069572875 | 0.9232139508719295 | 1.0710992301461664 | 1.2130597964908996 | 0.6227482994186312 | 9.885822777900527 | -3.3360300191561776 | 1.8777140882276777 |
| usd_chf | 2023 | False | 255 | 255 | 0.8989707558034025 | 0.8984382394699479 | 0.8369623897786577 | 0.9418198962753418 | 0.9241786015164279 | 0.8380090497737557 | -9.323906829403095 | -9.229160913101673 | 0.5203202953474232 | 8.25982862153376 | -1.8755155445979277 | 1.3702442066880982 |
| usd_chf | 2024 | False | 256 | 256 | 0.8803332433258464 | 0.8821609823230541 | 0.8430689531975706 | 0.9154981549815497 | 0.8493063161737862 | 0.9059582250457215 | 6.670374138645063 | 8.108405904484046 | 0.42946407672085585 | 6.81753086423609 | -2.5458043373716266 | 1.6228045857405782 |
| usd_chf | 2025 | False | 255 | 255 | 0.8310374017454197 | 0.8088939169785049 | 0.7871082199881727 | 0.9170326988775013 | 0.9079546555566321 | 0.7926808510638298 | -12.695986940243442 | -12.503597941966355 | 0.5038887365493875 | 7.9989857121373324 | -2.820481484478654 | 1.4879216940594464 |
| usd_chf | 2026 | True | 239 | 239 | 0.8030132662143156 | 0.8026925055736581 | 0.7670253909534219 | 0.8539024164429219 | 0.7931063902397407 | 0.8521859180855959 | 7.449130226777845 | 7.506812728212919 | 0.44310426235034145 | 7.034062098310345 | -1.4758179672332283 | 1.409312155839726 |


## 18. Rendements simples et logarithmiques

Le rendement simple est défini par :

    R(t) = S(t) / S(t-1) - 1

Le rendement logarithmique est défini par :

    r(t) = ln(S(t) / S(t-1))

Chaque série contient 3 054 rendements exploitables.

La première observation ne possède pas de rendement.

Les rendements relient deux publications successives,
et non nécessairement deux jours calendaires consécutifs.

Les rendements annuels et mensuels composés incluent
la transition depuis la période précédente,
lorsqu'elle est disponible.

Les résultats Jarque-Bera sont exploratoires.
Une p-value affichée à zéro correspond à la
précision numérique, et non à une probabilité
mathématiquement nulle.

Source : `fx_return_statistics.csv`

| variable | return_type | observations | mean_pct | median_pct | std_pct | annualized_volatility_pct | minimum_pct | minimum_date | q01_pct | q05_pct | q95_pct | q99_pct | maximum_pct | maximum_date | skewness | excess_kurtosis | positive_pct | negative_pct | zero_pct | jarque_bera_statistic | jarque_bera_pvalue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | simple | 3054 | -0.007652153282434997 | 0.0 | 0.4151353753936857 | 6.59006978230281 | -14.40466278101582 | 2015-01-15 | -0.9234089461987479 | -0.4984338265036192 | 0.5044305280265978 | 0.874668674431621 | 2.017114914425422 | 2015-01-26 | -13.782465460221099 | 474.710012552447 | 48.755730189914864 | 49.47609692206942 | 1.768172888015717 | 28678316.181712158 | 0.0 |
| eur_chf | log | 3054 | -0.008550826887722993 | 0.0 | 0.4286165798396538 | 6.804077268328709 | -15.553937606487315 | 2015-01-15 | -0.9276988553362107 | -0.4996801510373003 | 0.5031625308959468 | 0.870865194584917 | 1.997040649914275 | 2015-01-26 | -15.751583425150944 | 567.532341367667 | 48.755730189914864 | 49.47609692206942 | 1.768172888015717 | 40978176.78701181 | 0.0 |
| eur_usd | simple | 3054 | -0.00217624980742158 | -0.009526077659144372 | 0.48885461432010235 | 7.760326420544314 | -3.615080048201069 | 2015-01-23 | -1.259036246072655 | -0.7654286235162572 | 0.7905474968068191 | 1.287594257708521 | 3.5563592525617915 | 2022-11-11 | 0.09469327179065248 | 4.164954090762211 | 48.65749836280288 | 50.687622789783894 | 0.6548788474132285 | 2202.648819350605 | 0.0 |
| eur_usd | log | 3054 | -0.003370562035689252 | -0.0095265314187392 | 0.4887889931390341 | 7.759284716589245 | -3.6820428643639254 | 2015-01-23 | -1.267029268529513 | -0.7683730720599941 | 0.7874390268663302 | 1.2793752273787948 | 3.494581235375618 | 2022-11-11 | 0.04959031350057202 | 4.1643972239773 | 48.65749836280288 | 50.687622789783894 | 0.6548788474132285 | 2198.7516754030526 | 0.0 |
| usd_chf | simple | 3054 | -0.003610939355380566 | 0.03420750653135851 | 0.5540736051978074 | 8.795645804270299 | -13.914836372263528 | 2015-01-15 | -1.36033821496589 | -0.819352016906244 | 0.7435496028683863 | 1.2262328604564994 | 2.425482690162295 | 2015-01-23 | -5.493221413709563 | 131.32317357745117 | 53.01244269810085 | 46.92206941715782 | 0.06548788474132286 | 2202627.1175891357 | 0.0 |
| usd_chf | log | 3054 | -0.005180264852033739 | 0.03420165704130073 | 0.5636290706224109 | 8.947334115320162 | -14.983310499203114 | 2015-01-15 | -1.3696761749202493 | -0.822727160004484 | 0.7407988993706394 | 1.218775516469574 | 2.396535005431316 | 2015-01-23 | -6.466404289715062 | 164.3980336603586 | 53.01244269810085 | 46.92206941715782 | 0.06548788474132286 | 3449083.1092058173 | 0.0 |

Source : `fx_autocorrelation.csv`

| variable | lag_observations | return_autocorrelation | absolute_return_autocorrelation | squared_return_autocorrelation |
| --- | --- | --- | --- | --- |
| eur_chf | 1 | 0.03715286582556565 | 0.11712861434645556 | 0.008543480427042551 |
| eur_chf | 2 | -0.006485704802642799 | 0.05388197549028248 | -0.0007173953617546613 |
| eur_chf | 5 | 0.025950368845585624 | 0.04880116227312471 | 0.0002725715200647666 |
| eur_chf | 10 | -0.06547121576020944 | 0.12915327486065586 | 0.10076514716460667 |
| eur_chf | 20 | -0.02972594944714965 | 0.10103350563312806 | 0.0605534387329695 |
| eur_chf | 60 | 0.02683993613372206 | 0.01818261816354066 | -0.004647182011035085 |
| eur_chf | 252 | 0.0264363099858291 | -0.029267109885865256 | -0.008059774451445026 |
| eur_usd | 1 | -0.007377603032513326 | 0.06797576367008268 | 0.033828071803194804 |
| eur_usd | 2 | -0.023337277646742132 | 0.0932700211420772 | 0.04573357248418001 |
| eur_usd | 5 | 0.00029681815870793093 | 0.07362697998851749 | 0.04640183783141652 |
| eur_usd | 10 | -0.046392804519733134 | 0.05455783612558267 | 0.017098431082769032 |
| eur_usd | 20 | -0.004827207182166404 | 0.09878035209112815 | 0.06826767937756359 |
| eur_usd | 60 | -0.024071535045722566 | 0.06261670267159157 | 0.05920325668892226 |
| eur_usd | 252 | 0.03508379695303007 | -0.05651179507582874 | -0.03352265464831713 |
| usd_chf | 1 | 0.027788771723971494 | 0.058450190958173935 | 0.0003190098643851897 |
| usd_chf | 2 | 0.008555278320806237 | 0.04590261323392079 | -0.0005753054265147932 |
| usd_chf | 5 | -0.006403715618807559 | 0.04725235402953311 | 0.0021877656073927337 |
| usd_chf | 10 | -0.0533676061802396 | 0.08142893589328717 | 0.06928419146142857 |
| usd_chf | 20 | -0.02450869403994342 | 0.05977359329461862 | 0.019473834581553603 |
| usd_chf | 60 | -0.004633306052639087 | 0.027874903898607733 | -0.0025119690592737094 |
| usd_chf | 252 | 0.02384142814409197 | -0.02521218794987455 | -0.0067908625411152185 |


## 19. Volatilité historique et glissante

La volatilité historique est calculée à partir
des rendements logarithmiques.

L'annualisation utilise la racine carrée de 252.

Il s'agit d'une convention, et non d'une garantie
sur la volatilité future.

Les fenêtres glissantes sont définies en nombre
d'observations : 20, 60 et 252.

Les valeurs extrêmes sont conservées.

Les résultats constituent des mesures descriptives
et non des prévisions de volatilité validées.

Source : `fx_rolling_volatility_summary.csv`

| variable | window_observations | available_values | mean_pct | median_pct | minimum_pct | minimum_date | maximum_pct | maximum_date | latest_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | 20 | 3035 | 4.858950284025854 | 4.247450724910597 | 1.823868301701266 | 2021-08-06 | 57.50156940036902 | 2015-02-04 | 6.621937160510245 |
| eur_chf | 60 | 2995 | 4.869678361686899 | 4.461122969285954 | 2.578719355554279 | 2017-03-27 | 33.45672603406038 | 2015-04-10 | 6.155280510788502 |
| eur_chf | 252 | 2803 | 4.890000470053339 | 4.66886113791156 | 3.18850002694009 | 2026-08-04 | 17.07852094110453 | 2016-01-08 | 4.136522289336261 |
| eur_usd | 20 | 3035 | 7.325531015778709 | 6.873354975803178 | 2.8681138985862638 | 2021-08-03 | 18.14586644465928 | 2022-11-17 | 5.437870906364945 |
| eur_usd | 60 | 2995 | 7.412189116856856 | 6.96951820318163 | 3.545108845106408 | 2021-09-10 | 14.429558570323822 | 2022-11-29 | 5.392541241713622 |
| eur_usd | 252 | 2803 | 7.454782271390186 | 7.3214688078949886 | 4.883837059987861 | 2020-02-25 | 11.345836902050975 | 2016-01-08 | 5.595912353656084 |
| usd_chf | 20 | 3035 | 7.576595018362939 | 6.885757538667211 | 3.4443030598613373 | 2019-11-28 | 56.21040896021561 | 2015-01-30 | 7.021917010239054 |
| usd_chf | 60 | 2995 | 7.634020081761075 | 6.867191188275817 | 4.189260444587639 | 2019-05-30 | 33.34977839554094 | 2015-04-10 | 6.414583862558939 |
| usd_chf | 252 | 2803 | 7.5987595637921554 | 7.281536154581753 | 5.240927428569415 | 2019-12-24 | 18.534949499647638 | 2016-01-07 | 6.981553095778612 |

Source : `fx_drawdown_summary.csv`

| variable | peak_date | peak_rate | trough_date | trough_rate | maximum_drawdown_pct | peak_to_trough_calendar_days | recovered | recovery_date | duration_calendar_days | duration_censored | latest_drawdown_pct | maximum_runup_pct | runup_trough_date | runup_peak_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | 2015-01-02 | 1.2022 | 2026-03-09 | 0.9008 | -25.07070370986524 | 4084 | False |  | 4357 | True | -22.982864747962072 | 22.106764466177676 | 2015-01-23 | 2018-04-25 |
| eur_usd | 2018-02-15 | 1.2493 | 2022-09-28 | 0.9565 | -23.437124789882336 | 1686 | False |  | 3217 | True | -13.031297526614905 | 25.185572399372713 | 2022-09-28 | 2026-01-28 |
| usd_chf | 2016-12-20 | 1.0311655731377847 | 2026-02-10 | 0.7670253909534219 | -25.61569054139361 | 3339 | False |  | 3639 | True | -17.35702390718522 | 20.487595581965024 | 2015-01-22 | 2016-12-20 |


## 20. VaR et Expected Shortfall

Les mesures de risque sont historiques et empiriques.

Pour une dette en devise étrangère, une hausse du taux
exprimé en CHF par devise augmente le coût en CHF.

Pour un actif en devise étrangère, le signe de la perte
est inversé.

Les niveaux de confiance étudiés sont 95 % et 99 %.

La VaR repose sur un quantile empirique interpolé.

L'Expected Shortfall utilise une moyenne de queue
avec pondération fractionnaire.

Les estimations fondées sur moins de dix observations
effectives de queue sont signalées comme fragiles.

Aucun backtesting de modèle prédictif n'a été réalisé.

Source : `fx_historical_risk.csv`

| variable | exposure | period | observations | confidence | var_pct | expected_shortfall_pct | effective_tail_observations | small_tail_sample | worst_loss_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eur_chf | foreign_currency_payable | full_period | 3054 | 0.95 | 0.5044305280265978 | 0.7275088398796157 | 152.70000000000013 | False | 2.017114914425422 |
| eur_chf | foreign_currency_payable | full_period | 3054 | 0.99 | 0.874668674431621 | 1.110766928497698 | 30.540000000000028 | False | 2.017114914425422 |
| eur_chf | foreign_currency_asset | full_period | 3054 | 0.95 | 0.4984338265036192 | 0.8393774918372774 | 152.70000000000013 | False | 14.40466278101582 |
| eur_chf | foreign_currency_asset | full_period | 3054 | 0.99 | 0.9234089461987465 | 1.6742565968188035 | 30.540000000000028 | False | 14.40466278101582 |
| eur_usd | foreign_currency_payable | full_period | 3054 | 0.95 | 0.7905474968068191 | 1.120526337708458 | 152.70000000000013 | False | 3.5563592525617915 |
| eur_usd | foreign_currency_payable | full_period | 3054 | 0.99 | 1.287594257708521 | 1.7473998169172322 | 30.540000000000028 | False | 3.5563592525617915 |
| eur_usd | foreign_currency_asset | full_period | 3054 | 0.95 | 0.7654286235162568 | 1.0947103308940245 | 152.70000000000013 | False | 3.615080048201069 |
| eur_usd | foreign_currency_asset | full_period | 3054 | 0.99 | 1.2590362460726547 | 1.6795762856607246 | 30.540000000000028 | False | 3.615080048201069 |
| usd_chf | foreign_currency_payable | full_period | 3054 | 0.95 | 0.7435496028683863 | 1.0453152659164657 | 152.70000000000013 | False | 2.425482690162295 |
| usd_chf | foreign_currency_payable | full_period | 3054 | 0.99 | 1.2262328604564994 | 1.543047228938258 | 30.540000000000028 | False | 2.425482690162295 |
| usd_chf | foreign_currency_asset | full_period | 3054 | 0.95 | 0.8193520169062438 | 1.2732881009657828 | 152.70000000000013 | False | 13.914836372263528 |
| usd_chf | foreign_currency_asset | full_period | 3054 | 0.99 | 1.3603382149658858 | 2.3094939681413877 | 30.540000000000028 | False | 13.914836372263528 |

Source : `fx_risk_methodology.json`

```json
{
  "source_id": "SRC-14",
  "purpose": "descriptive_fx_risk_audit",
  "production_dataset": false,
  "observations": 3055,
  "returns_per_series": 3054,
  "period_start": "2015-01-02",
  "period_end": "2026-12-07",
  "partial_year": 2026,
  "partial_month": "2026-12",
  "return_horizon": "successive_ecb_publications",
  "annualization_factor": 252,
  "annualization_is_convention": true,
  "rolling_windows_observations": [
    20,
    60,
    252
  ],
  "volatility_return_type": "log",
  "portfolio_return_type": "simple",
  "standard_deviation_ddof": 1,
  "var_method": "empirical_linear_quantile",
  "es_method": "fractional_weight_upper_tail_mean",
  "confidence_levels": [
    0.95,
    0.99
  ],
  "minimum_effective_tail_sample": 10,
  "payable_loss_sign": 1,
  "asset_loss_sign": -1,
  "annual_returns_include_previous_year_transition": true,
  "first_observation_has_no_return": true,
  "usd_chf_is_derived": true,
  "log_return_covariance_rank": 2,
  "log_return_covariance_eigenvalues": [
    -2.541098841762901e-20,
    2.5353817251689848e-05,
    4.867664090610967e-05
  ],
  "max_triangle_residual": 2.0296264668928643e-16,
  "portfolio_reference_exposure_chf": 10000000,
  "portfolio_weights": {
    "A_EUR70_USD30": [
      0.7,
      0.3
    ],
    "B_EUR50_USD50": [
      0.5,
      0.5
    ],
    "C_EUR30_USD70": [
      0.3,
      0.7
    ]
  },
  "portfolio_is_fictitious": true,
  "portfolio_weights_constant_each_observation": true,
  "portfolio_is_not_actual_viteos": true,
  "hedging_included": false,
  "transaction_costs_included": false,
  "energy_price_risk_included": false,
  "portfolio_backtest_performed": false,
  "predictive_model_validated": false,
  "jarque_bera_pvalues_exploratory": true,
  "imputation": false,
  "winsorization": false,
  "stress_scenarios_are_not_forecasts": true
}
```


## 21. Corrélations, portefeuille et stress tests

Les corrélations sont calculées sur les niveaux
et sur les rendements.

La relation triangulaire impose une dépendance
algébrique entre les trois rendements logarithmiques.

Les trois séries ne constituent donc pas trois
facteurs de risque indépendants.

Trois portefeuilles fictifs sont étudiés avec
une exposition de référence constante de 10 millions CHF :

- A : 70 % EUR et 30 % USD.
- B : 50 % EUR et 50 % USD.
- C : 30 % EUR et 70 % USD.

Les pondérations sont constantes à chaque observation.

Les scénarios de stress ne sont pas des prévisions.

Les simulations excluent les couvertures,
les coûts de transaction et le risque de prix énergétique.

Elles ne représentent pas le portefeuille réel de Viteos.

Source : `fx_level_correlation.csv`

| variable | eur_chf | eur_usd | usd_chf |
| --- | --- | --- | --- |
| eur_chf | 1.0 | 0.39360520513439284 | 0.7979985158313573 |
| eur_usd | 0.39360520513439284 | 1.0 | -0.23890155736576435 |
| usd_chf | 0.7979985158313573 | -0.23890155736576435 | 1.0 |

Source : `fx_log_return_correlation.csv`

| variable | eur_chf_log | eur_usd_log | usd_chf_log |
| --- | --- | --- | --- |
| eur_chf_log | 1.0 | 0.2504715678597669 | 0.5432452837065378 |
| eur_usd_log | 0.2504715678597669 | 1.0 | -0.6767442388212741 |
| usd_chf_log | 0.5432452837065378 | -0.6767442388212741 | 1.0 |

Source : `fx_simple_return_correlation.csv`

| variable | eur_chf_simple | eur_usd_simple | usd_chf_simple |
| --- | --- | --- | --- |
| eur_chf_simple | 1.0 | 0.25699862145412805 | 0.5235355459906594 |
| eur_usd_simple | 0.25699862145412805 | 1.0 | -0.6887852331632345 |
| usd_chf_simple | 0.5235355459906594 | -0.6887852331632345 | 1.0 |

Source : `fx_spearman_correlation.csv`

| variable | eur_chf_log | eur_usd_log | usd_chf_log |
| --- | --- | --- | --- |
| eur_chf_log | 1.0 | 0.286356579459938 | 0.33429290275268336 |
| eur_usd_log | 0.286356579459938 | 1.0 | -0.7488062608749886 |
| usd_chf_log | 0.33429290275268336 | -0.7488062608749886 | 1.0 |

Source : `fx_log_return_covariance.csv`

| variable | eur_chf_log | eur_usd_log | usd_chf_log |
| --- | --- | --- | --- |
| eur_chf_log | 1.8371217251344174e-05 | 5.247456153831536e-06 | 1.3123761097512692e-05 |
| eur_usd_log | 5.247456153831536e-06 | 2.3891467981387114e-05 | -1.8644011827555557e-05 |
| usd_chf_log | 1.3123761097512692e-05 | -1.8644011827555557e-05 | 3.17677729250682e-05 |

Source : `fx_portfolio_summary.csv`

| portfolio | eur_weight | usd_weight | reference_exposure_chf | observations | mean_daily_cost_change_pct | daily_volatility_pct | annualized_volatility_pct | worst_cost_increase_pct | worst_cost_increase_chf | worst_cost_increase_date | largest_cost_decrease_pct | largest_cost_decrease_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_EUR70_USD30 | 0.7 | 0.3 | 10000000 | 3054 | -0.006439789104318668 | 0.40330143863255624 | 6.402211860097927 | 1.8919071426521161 | 189190.7142652116 | 2015-01-26 | -14.257714858390132 | 2015-01-15 |
| B_EUR50_USD50 | 0.5 | 0.5 | 10000000 | 3054 | -0.0056315463189077816 | 0.42431638469229493 | 6.735813786634959 | 1.8084352948032456 | 180843.52948032456 | 2015-01-26 | -14.159749576639674 | 2015-01-15 |
| C_EUR30_USD70 | 0.3 | 0.7 | 10000000 | 3054 | -0.004823303533496895 | 0.46531292957809084 | 7.386613760919237 | 1.724963446954375 | 172496.3446954375 | 2015-01-26 | -14.061784294889215 | 2015-01-15 |

Source : `fx_portfolio_historical_risk.csv`

| portfolio | eur_weight | usd_weight | observations | confidence | var_pct | expected_shortfall_pct | effective_tail_observations | small_tail_sample | worst_loss_pct | var_chf | expected_shortfall_chf | weighted_standalone_es_pct | es_diversification_difference_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A_EUR70_USD30 | 0.7 | 0.3 | 3054 | 0.95 | 0.48395903064530604 | 0.6723867691110431 | 152.70000000000013 | False | 1.8919071426521161 | 48395.903064530605 | 67238.67691110431 | 0.8228507676906707 | 0.15046399857962756 |
| A_EUR70_USD30 | 0.7 | 0.3 | 3054 | 0.99 | 0.7705770777695501 | 0.9780907730481591 | 30.540000000000028 | False | 1.8919071426521161 | 77057.70777695501 | 97809.07730481592 | 1.2404510186298658 | 0.2623602455817068 |
| B_EUR50_USD50 | 0.5 | 0.5 | 3054 | 0.95 | 0.5119974656787145 | 0.7091255414881691 | 152.70000000000013 | False | 1.8084352948032456 | 51199.74656787145 | 70912.55414881691 | 0.8864120528980407 | 0.17728651140987162 |
| B_EUR50_USD50 | 0.5 | 0.5 | 3054 | 0.99 | 0.8085027885943613 | 1.0196695604172823 | 30.540000000000028 | False | 1.8084352948032456 | 80850.27885943613 | 101966.95604172822 | 1.326907078717978 | 0.3072375183006957 |
| C_EUR30_USD70 | 0.3 | 0.7 | 3054 | 0.95 | 0.5814346358212912 | 0.8113271147343963 | 152.70000000000013 | False | 1.724963446954375 | 58143.463582129116 | 81132.71147343963 | 0.9499733381054106 | 0.1386462233710143 |
| C_EUR30_USD70 | 0.3 | 0.7 | 3054 | 0.99 | 0.9284638216051845 | 1.1895922552076559 | 30.540000000000028 | False | 1.724963446954375 | 92846.38216051845 | 118959.2255207656 | 1.4133631388060899 | 0.223770883598434 |

Source : `fx_stress_testing.csv`

| scenario | scenario_type | date | portfolio | eur_chf_shock_pct | usd_chf_shock_pct | cost_change_pct | cost_change_chf | stressed_cost_chf |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SNB_floor_removal_2015 | historical | 2015-01-15 | A_EUR70_USD30 | -14.40466278101582 | -13.914836372263528 | -14.257714858390132 | -1425771.4858390132 | 8574228.514160987 |
| SNB_floor_removal_2015 | historical | 2015-01-15 | B_EUR50_USD50 | -14.40466278101582 | -13.914836372263528 | -14.159749576639674 | -1415974.9576639675 | 8584025.042336032 |
| SNB_floor_removal_2015 | historical | 2015-01-15 | C_EUR30_USD70 | -14.40466278101582 | -13.914836372263528 | -14.061784294889215 | -1406178.4294889215 | 8593821.570511078 |
| largest_EUR_CHF_increase | historical | 2015-01-26 | A_EUR70_USD30 | 2.017114914425422 | 1.5997556751810693 | 1.8919071426521161 | 189190.7142652116 | 10189190.71426521 |
| largest_EUR_CHF_increase | historical | 2015-01-26 | B_EUR50_USD50 | 2.017114914425422 | 1.5997556751810693 | 1.8084352948032456 | 180843.52948032456 | 10180843.529480325 |
| largest_EUR_CHF_increase | historical | 2015-01-26 | C_EUR30_USD70 | 2.017114914425422 | 1.5997556751810693 | 1.724963446954375 | 172496.3446954375 | 10172496.344695436 |
| largest_USD_CHF_increase | historical | 2015-01-23 | A_EUR70_USD30 | -1.2772804988434028 | 2.425482690162295 | -0.16645154214169344 | -16645.154214169343 | 9983354.84578583 |
| largest_USD_CHF_increase | historical | 2015-01-23 | B_EUR50_USD50 | -1.2772804988434028 | 2.425482690162295 | 0.5741010956594461 | 57410.109565944615 | 10057410.109565945 |
| largest_USD_CHF_increase | historical | 2015-01-23 | C_EUR30_USD70 | -1.2772804988434028 | 2.425482690162295 | 1.3146537334605857 | 131465.37334605856 | 10131465.373346059 |
| CHF_weakening_5pct | hypothetical |  | A_EUR70_USD30 | 5.0 | 5.0 | 5.0 | 499999.99999999994 | 10500000.0 |
| CHF_weakening_5pct | hypothetical |  | B_EUR50_USD50 | 5.0 | 5.0 | 5.0 | 500000.0 | 10500000.0 |
| CHF_weakening_5pct | hypothetical |  | C_EUR30_USD70 | 5.0 | 5.0 | 5.0 | 499999.99999999994 | 10500000.0 |
| CHF_weakening_10pct | hypothetical |  | A_EUR70_USD30 | 10.0 | 10.0 | 10.0 | 999999.9999999999 | 11000000.0 |
| CHF_weakening_10pct | hypothetical |  | B_EUR50_USD50 | 10.0 | 10.0 | 10.0 | 1000000.0 | 11000000.0 |
| CHF_weakening_10pct | hypothetical |  | C_EUR30_USD70 | 10.0 | 10.0 | 10.0 | 999999.9999999999 | 11000000.0 |
| CHF_strengthening_10pct | hypothetical |  | A_EUR70_USD30 | -10.0 | -10.0 | -10.0 | -999999.9999999999 | 9000000.0 |
| CHF_strengthening_10pct | hypothetical |  | B_EUR50_USD50 | -10.0 | -10.0 | -10.0 | -1000000.0 | 9000000.0 |
| CHF_strengthening_10pct | hypothetical |  | C_EUR30_USD70 | -10.0 | -10.0 | -10.0 | -999999.9999999999 | 9000000.0 |
| EUR_increase_10pct | hypothetical |  | A_EUR70_USD30 | 10.0 | 0.0 | 6.999999999999999 | 699999.9999999999 | 10700000.0 |
| EUR_increase_10pct | hypothetical |  | B_EUR50_USD50 | 10.0 | 0.0 | 5.0 | 500000.0 | 10500000.0 |
| EUR_increase_10pct | hypothetical |  | C_EUR30_USD70 | 10.0 | 0.0 | 3.0 | 300000.0 | 10300000.0 |
| USD_increase_10pct | hypothetical |  | A_EUR70_USD30 | 0.0 | 10.0 | 3.0 | 300000.0 | 10300000.0 |
| USD_increase_10pct | hypothetical |  | B_EUR50_USD50 | 0.0 | 10.0 | 5.0 | 500000.0 | 10500000.0 |
| USD_increase_10pct | hypothetical |  | C_EUR30_USD70 | 0.0 | 10.0 | 6.999999999999999 | 699999.9999999999 | 10700000.0 |
| EUR_up5_USD_up15 | hypothetical |  | A_EUR70_USD30 | 5.0 | 15.0 | 7.999999999999999 | 799999.9999999999 | 10800000.0 |
| EUR_up5_USD_up15 | hypothetical |  | B_EUR50_USD50 | 5.0 | 15.0 | 10.0 | 1000000.0 | 11000000.0 |
| EUR_up5_USD_up15 | hypothetical |  | C_EUR30_USD70 | 5.0 | 15.0 | 12.0 | 1200000.0 | 11200000.000000002 |
| EUR_up10_USD_down5 | hypothetical |  | A_EUR70_USD30 | 10.0 | -5.0 | 5.499999999999999 | 549999.9999999999 | 10550000.0 |
| EUR_up10_USD_down5 | hypothetical |  | B_EUR50_USD50 | 10.0 | -5.0 | 2.5 | 250000.0 | 10250000.0 |
| EUR_up10_USD_down5 | hypothetical |  | C_EUR30_USD70 | 10.0 | -5.0 | -0.4999999999999998 | -49999.99999999998 | 9950000.0 |
| severe_joint_increase | hypothetical |  | A_EUR70_USD30 | 15.0 | 20.0 | 16.499999999999996 | 1649999.9999999998 | 11650000.0 |
| severe_joint_increase | hypothetical |  | B_EUR50_USD50 | 15.0 | 20.0 | 17.5 | 1750000.0 | 11750000.0 |
| severe_joint_increase | hypothetical |  | C_EUR30_USD70 | 15.0 | 20.0 | 18.5 | 1850000.0 | 11850000.0 |


## 22. Documentation et tests API

Les essais API sont documentés dans les rapports
générés lors de SRC-14.8.

Les résultats enregistrés localement sont reproduits
ci-dessous.

La disponibilité observée pendant les essais
ne constitue pas un engagement de disponibilité future.
| filename | bytes | format |
| --- | --- | --- |
| api_audit_metadata.json | 8805 | .json |
| api_complementary_metadata.json | 2511 | .json |
| api_complementary_validation.csv | 407 | .csv |
| api_conditional_requests.csv | 418 | .csv |
| api_cross_format_comparison.csv | 409 | .csv |
| api_csv_quality.csv | 789 | .csv |
| api_history_decoded_observations.csv | 481 | .csv |
| api_history_xml_attributes.csv | 1793 | .csv |
| api_incremental_extra_fields.csv | 37 | .csv |
| api_incremental_field_comparison.csv | 495 | .csv |
| api_incremental_schema.csv | 697 | .csv |
| api_json_decoded_observations.csv | 210 | .csv |
| api_local_comparison_summary.csv | 413 | .csv |
| api_local_only_observations.csv | 16 | .csv |
| api_local_revisions.csv | 16 | .csv |
| api_multicurrency_validation.csv | 125 | .csv |
| api_new_observations.csv | 418 | .csv |
| api_request_inventory.csv | 5088 | .csv |
| api_schema_comparison.csv | 131 | .csv |
| api_xml_decoded_observations.csv | 885 | .csv |
Source : `api_audit_metadata.json`

```json
{
  "source_id": "SRC-14",
  "provider": "European Central Bank",
  "run_id": "20261209T195134420637Z",
  "started_at": "2026-12-09T19:51:34.420637+00:00",
  "completed_at": "2026-12-09T19:51:43.504749+00:00",
  "endpoint": "https://data-api.ecb.europa.eu/service/data/EXR",
  "dataflow": "EXR",
  "authentication": "none_requested",
  "snapshot_directory": "reports/audit/ecb/api_snapshots/20261209T195134420637Z",
  "requests": [
    {
      "test_id": "T01_latest_eur_chf",
      "series_key": "D.CHF.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:34.430548+00:00",
      "parameters": "{\"lastNObservations\": 5, \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.682044,
      "content_type": "text/csv",
      "bytes": 1386,
      "sha256": "e7f72b6f54c201b336155bf3ae8cf8116dc28ee8d49a4b88955f4b5241412e2f",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-214dab97\"",
      "http_date": "Wed, 09 Dec 2026 19:51:36 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A?lastNObservations=5&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T01_latest_eur_chf.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:35.120302+00:00"
    },
    {
      "test_id": "T02_latest_eur_usd",
      "series_key": "D.USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:35.120329+00:00",
      "parameters": "{\"lastNObservations\": 5, \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 1.249036,
      "content_type": "text/csv",
      "bytes": 1365,
      "sha256": "321a756c33a9fb05711b23fd974437b57a2da9e15d54e56d93aac9835d6f1f70",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-62ad4472\"",
      "http_date": "Wed, 09 Dec 2026 19:51:37 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=5&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T02_latest_eur_usd.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:36.371867+00:00"
    },
    {
      "test_id": "T03_latest_multicurrency",
      "series_key": "D.CHF+USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:36.371894+00:00",
      "parameters": "{\"lastNObservations\": 5, \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 1.953688,
      "content_type": "text/csv",
      "bytes": 2425,
      "sha256": "2381135935abb4d9a0b7fc5acd4b26f0f18893adfacf496e7e7d161761314552",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-dd190fd1\"",
      "http_date": "Wed, 09 Dec 2026 19:51:39 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=5&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T03_latest_multicurrency.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:38.328440+00:00"
    },
    {
      "test_id": "T04_full_eur_chf",
      "series_key": "D.CHF.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:38.328453+00:00",
      "parameters": "{\"startPeriod\": \"2015-01-01\", \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.673947,
      "content_type": "text/csv",
      "bytes": 647359,
      "sha256": "398b397518dcbabafd4746b7f96d5c1b80ce91fb80512a5b03d4e0bde2e81638",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-214daea9\"",
      "http_date": "Wed, 09 Dec 2026 19:51:40 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A?startPeriod=2015-01-01&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T04_full_eur_chf.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:39.010817+00:00"
    },
    {
      "test_id": "T05_full_eur_usd",
      "series_key": "D.USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:39.010831+00:00",
      "parameters": "{\"startPeriod\": \"2015-01-01\", \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.701631,
      "content_type": "text/csv",
      "bytes": 635134,
      "sha256": "d4093c6c390c3461c830fd1655690ccc5dce4a768e23bc61be2fbd1242fb12c8",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-62ad4785\"",
      "http_date": "Wed, 09 Dec 2026 19:51:41 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?startPeriod=2015-01-01&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T05_full_eur_usd.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:39.720791+00:00"
    },
    {
      "test_id": "T06_json",
      "series_key": "D.CHF+USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:39.720809+00:00",
      "parameters": "{\"lastNObservations\": 2, \"format\": \"jsondata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.587839,
      "content_type": "application/vnd.sdmx.data+json;version=1.0.0-wd",
      "bytes": 3580,
      "sha256": "275241e50a23ba4168df936cdc4ebf32e3a0c6b716816667521635897f1857e6",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-dd1912e1\"",
      "http_date": "Wed, 09 Dec 2026 19:51:41 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=2&format=jsondata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T06_json.json",
      "error": null,
      "completed_at": "2026-12-09T19:51:40.309176+00:00"
    },
    {
      "test_id": "T07_xml",
      "series_key": "D.CHF+USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:40.309194+00:00",
      "parameters": "{\"lastNObservations\": 2, \"format\": \"structurespecificdata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.82783,
      "content_type": "application/vnd.sdmx.structurespecificdata+xml;version=2.1",
      "bytes": 2721,
      "sha256": "35d875468588b1f9cb4759ab097f6da7128277ee71a654b7465e696407e135a0",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-dd1912e2\"",
      "http_date": "Wed, 09 Dec 2026 19:51:42 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=2&format=structurespecificdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T07_xml.xml",
      "error": null,
      "completed_at": "2026-12-09T19:51:41.137951+00:00"
    },
    {
      "test_id": "T08_incremental",
      "series_key": "D.CHF+USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:41.137974+00:00",
      "parameters": "{\"updatedAfter\": \"2026-12-02T19:51:34+00:00\", \"format\": \"csvdata\"}",
      "status_code": 200,
      "elapsed_seconds": 1.419229,
      "content_type": "text/csv",
      "bytes": 2512,
      "sha256": "8f26ec14bc353c18b8076e157764257093fa8dc221faa7512079e47fdf084b51",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-dd1912e4\"",
      "http_date": "Wed, 09 Dec 2026 19:51:44 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?updatedAfter=2026-12-02T19%3A51%3A34%2B00%3A00&format=csvdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T08_incremental.csv",
      "error": null,
      "completed_at": "2026-12-09T19:51:42.559977+00:00"
    },
    {
      "test_id": "T09_history",
      "series_key": "D.CHF+USD.EUR.SP00.A",
      "requested_at": "2026-12-09T19:51:42.559989+00:00",
      "parameters": "{\"startPeriod\": \"2026-12-01\", \"endPeriod\": \"2026-12-07\", \"includeHistory\": \"true\", \"format\": \"genericdata\"}",
      "status_code": 200,
      "elapsed_seconds": 0.844728,
      "content_type": "application/vnd.sdmx.genericdata+xml;version=2.1",
      "bytes": 5359,
      "sha256": "895f1037b21ef3425a65ea578a11156b1433db96ae80f5e046b1d1715259cdae",
      "last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "etag": "\"myra-dd1912e5\"",
      "http_date": "Wed, 09 Dec 2026 19:51:45 GMT",
      "url": "https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?startPeriod=2026-12-01&endPeriod=2026-12-07&includeHistory=true&format=genericdata",
      "snapshot_file": "reports/audit/ecb/api_snapshots/20261209T195134420637Z/T09_history.xml",
      "error": null,
      "completed_at": "2026-12-09T19:51:43.405461+00:00"
    }
  ],
  "documentation": [
    "https://data.ecb.europa.eu/help/api/data",
    "https://data.ecb.europa.eu/help/api/data-examples",
    "https://data.ecb.europa.eu/help/api/status-codes",
    "https://data.ecb.europa.eu/help/api/content-negotiation"
  ]
}
```


Source : `api_complementary_metadata.json`

```json
{
  "source_id": "SRC-14",
  "source_snapshot": "reports/audit/ecb/api_snapshots/20261209T195134420637Z",
  "audited_at": "2026-12-09T19:55:15.682242+00:00",
  "incremental_extra_columns": [
    "ACTION"
  ],
  "incremental_missing_columns": [],
  "cache_results": [
    {
      "test_id": "T12_etag",
      "request_header": "If-None-Match",
      "request_value": "\"myra-dd190fd1\"",
      "status_code": 200,
      "bytes": 2425,
      "elapsed_seconds": 0.96933,
      "response_etag": "\"myra-dd197d61\"",
      "response_last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "same_body_sha256": true,
      "cache_confirmed": false,
      "error": null
    },
    {
      "test_id": "T13_last_modified",
      "request_header": "If-Modified-Since",
      "request_value": "Wed, 9 Dec 2026 14:57:02 GMT",
      "status_code": 200,
      "bytes": 2425,
      "elapsed_seconds": 0.015728,
      "response_etag": "\"myra-dd197d61\"",
      "response_last_modified": "Wed, 9 Dec 2026 14:57:02 GMT",
      "same_body_sha256": true,
      "cache_confirmed": false,
      "error": null
    }
  ],
  "json_observations": 4,
  "xml_observations": 4,
  "history_observations": 10,
  "history_duplicate_keys": 0,
  "history_version_candidates": [],
  "checks": [
    {
      "test": "incremental_schema",
      "passed": true,
      "details": "['ACTION']"
    },
    {
      "test": "incremental_observation_keys",
      "passed": true,
      "details": "10 common observations"
    },
    {
      "test": "incremental_numeric_values",
      "passed": true,
      "details": "0 differences"
    },
    {
      "test": "json_observation_count",
      "passed": true,
      "details": "4"
    },
    {
      "test": "xml_observation_count",
      "passed": true,
      "details": "4"
    },
    {
      "test": "JSON_csv_comparison",
      "passed": true,
      "details": "4 observations"
    },
    {
      "test": "XML_csv_comparison",
      "passed": true,
      "details": "4 observations"
    },
    {
      "test": "history_xml_decoding",
      "passed": true,
      "details": "10 observations"
    },
    {
      "test": "raw_and_snapshot_integrity",
      "passed": true,
      "details": "All original SHA256 hashes unchanged"
    }
  ],
  "limitations": [
    "HTTP 304 tested only for the selected query",
    "Historical revision and deletion events not guaranteed",
    "History endpoint success does not prove complete vintage coverage",
    "Official SDMX field semantics require documentation"
  ]
}
```


Source : `api_complementary_validation.csv`

| test | passed | details |
| --- | --- | --- |
| incremental_schema | True | ['ACTION'] |
| incremental_observation_keys | True | 10 common observations |
| incremental_numeric_values | True | 0 differences |
| json_observation_count | True | 4 |
| xml_observation_count | True | 4 |
| JSON_csv_comparison | True | 4 observations |
| XML_csv_comparison | True | 4 observations |
| history_xml_decoding | True | 10 observations |
| raw_and_snapshot_integrity | True | All original SHA256 hashes unchanged |


Source : `api_conditional_requests.csv`

| test_id | request_header | request_value | status_code | bytes | elapsed_seconds | response_etag | response_last_modified | same_body_sha256 | cache_confirmed | error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T12_etag | If-None-Match | "myra-dd190fd1" | 200 | 2425 | 0.96933 | "myra-dd197d61" | Wed, 9 Dec 2026 14:57:02 GMT | True | False |  |
| T13_last_modified | If-Modified-Since | Wed, 9 Dec 2026 14:57:02 GMT | 200 | 2425 | 0.015728 | "myra-dd197d61" | Wed, 9 Dec 2026 14:57:02 GMT | True | False |  |


Source : `api_cross_format_comparison.csv`

| format | currency | date | csv_value | other_value | matched | numeric_equal |
| --- | --- | --- | --- | --- | --- | --- |
| JSON | CHF | 2026-12-08 | 0.9278 | 0.9278 | True | True |
| JSON | CHF | 2026-12-09 | 0.9303 | 0.9303 | True | True |
| JSON | USD | 2026-12-08 | 1.0846 | 1.0846 | True | True |
| JSON | USD | 2026-12-09 | 1.088 | 1.088 | True | True |
| XML | CHF | 2026-12-08 | 0.9278 | 0.9278 | True | True |
| XML | CHF | 2026-12-09 | 0.9303 | 0.9303 | True | True |
| XML | USD | 2026-12-08 | 1.0846 | 1.0846 | True | True |
| XML | USD | 2026-12-09 | 1.088 | 1.088 | True | True |


Source : `api_csv_quality.csv`

| test_id | rows | columns | missing_required_columns | incremental_response | series_count | series_keys | invalid_dates | duplicate_keys | blank_values | non_numeric_or_missing | infinite_values | nonpositive_values | first_date | last_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T01_latest_eur_chf | 5 | 32 |  | False | 1 | EXR.D.CHF.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2026-12-03 | 2026-12-09 |
| T02_latest_eur_usd | 5 | 32 |  | False | 1 | EXR.D.USD.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2026-12-03 | 2026-12-09 |
| T03_latest_multicurrency | 10 | 32 |  | False | 2 | EXR.D.CHF.EUR.SP00.A;EXR.D.USD.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2026-12-03 | 2026-12-09 |
| T04_full_eur_chf | 3057 | 32 |  | False | 1 | EXR.D.CHF.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2015-01-02 | 2026-12-09 |
| T05_full_eur_usd | 3057 | 32 |  | False | 1 | EXR.D.USD.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2015-01-02 | 2026-12-09 |
| T08_incremental | 10 | 33 |  | True | 2 | EXR.D.CHF.EUR.SP00.A;EXR.D.USD.EUR.SP00.A | 0 | 0 | 0 | 0 | 0 | 0 | 2026-12-03 | 2026-12-09 |


Source : `api_history_decoded_observations.csv`

| FREQ | CURRENCY | CURRENCY_DENOM | EXR_TYPE | EXR_SUFFIX | TIME_PERIOD | OBS_VALUE | OBS_STATUS | OBS_CONF |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D | CHF | EUR | SP00 | A | 2026-12-01 | 0.9193 | A | F |
| D | CHF | EUR | SP00 | A | 2026-12-02 | 0.9223 | A | F |
| D | CHF | EUR | SP00 | A | 2026-12-03 | 0.9187 | A | F |
| D | CHF | EUR | SP00 | A | 2026-12-04 | 0.9223 | A | F |
| D | CHF | EUR | SP00 | A | 2026-12-07 | 0.9259 | A | F |
| D | USD | EUR | SP00 | A | 2026-12-01 | 1.0907 | A | F |
| D | USD | EUR | SP00 | A | 2026-12-02 | 1.0856 | A | F |
| D | USD | EUR | SP00 | A | 2026-12-03 | 1.0827 | A | F |
| D | USD | EUR | SP00 | A | 2026-12-04 | 1.0801 | A | F |
| D | USD | EUR | SP00 | A | 2026-12-07 | 1.0865 | A | F |


Source : `api_history_xml_attributes.csv`

| element | attribute | value |
| --- | --- | --- |
| GenericData | {http://www.w3.org/2001/XMLSchema-instance}schemaLocation | http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message https://data-api.ecb.europa.eu:443/vocabulary/sdmx/2_1/SDMXMessage.xsd http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common https://data-api.ecb.europa.eu:443/vocabulary/sdmx/2_1/SDMXCommon.xsd http://www.sdmx.org/resources/sdmxml/schemas/v2_1/data/generic https://data-api.ecb.europa.eu:443/vocabulary/sdmx/2_1/SDMXDataGeneric.xsd |
| Sender | id | ECB |
| Structure | structureID | ECB_EXR1 |
| Structure | dimensionAtObservation | TIME_PERIOD |
| DataSet | action | Replace |
| DataSet | validFromDate | 2026-12-09T19:51:45.298+00:00 |
| DataSet | structureRef | ECB_EXR1 |
| Value | id | FREQ |
| Value | value | D |
| Value | id | CURRENCY |
| Value | value | CHF |
| Value | id | CURRENCY_DENOM |
| Value | value | EUR |
| Value | id | EXR_TYPE |
| Value | value | SP00 |
| Value | id | EXR_SUFFIX |
| Value | value | A |
| Value | id | COLLECTION |
| Value | id | UNIT_INDEX_BASE |
| Value | value | 99Q1=100 |
| Value | id | TIME_FORMAT |
| Value | value | P1D |
| Value | id | TITLE |
| Value | value | Swiss franc/Euro ECB reference exchange rate |
| Value | id | UNIT_MULT |
| Value | value | 0 |
| Value | id | TITLE_COMPL |
| Value | value | ECB reference exchange rate, Swiss franc/Euro, 2.15 pm (C.E.T.) |
| Value | id | SOURCE_AGENCY |
| Value | value | 4F0 |
| Value | id | UNIT |
| Value | id | DECIMALS |
| Value | value | 4 |
| ObsDimension | value | 2026-12-01 |
| ObsValue | value | 0.9193 |
| Value | id | OBS_STATUS |
| Value | id | OBS_CONF |
| Value | value | F |
| ObsDimension | value | 2026-12-02 |
| ObsValue | value | 0.9223 |
| ObsDimension | value | 2026-12-03 |
| ObsValue | value | 0.9187 |
| ObsDimension | value | 2026-12-04 |
| ObsDimension | value | 2026-12-07 |
| ObsValue | value | 0.9259 |
| Value | value | USD |
| Value | value | ECB reference exchange rate, US dollar/Euro, 2.15 pm (C.E.T.) |
| Value | value | US dollar/Euro ECB reference exchange rate |
| ObsValue | value | 1.0907 |
| ObsValue | value | 1.0856 |
| ObsValue | value | 1.0827 |
| ObsValue | value | 1.0801 |
| ObsValue | value | 1.0865 |


Source : `api_incremental_extra_fields.csv`

| column | value | count |
| --- | --- | --- |
| ACTION | Replace | 10 |


Source : `api_incremental_field_comparison.csv`

| column | common_rows | different_values |
| --- | --- | --- |
| FREQ | 10 | 0 |
| CURRENCY | 10 | 0 |
| CURRENCY_DENOM | 10 | 0 |
| EXR_TYPE | 10 | 0 |
| EXR_SUFFIX | 10 | 0 |
| OBS_VALUE | 10 | 0 |
| OBS_STATUS | 10 | 0 |
| OBS_CONF | 10 | 0 |
| OBS_PRE_BREAK | 10 | 0 |
| OBS_COM | 10 | 0 |
| TIME_FORMAT | 10 | 0 |
| BREAKS | 10 | 0 |
| COLLECTION | 10 | 0 |
| COMPILING_ORG | 10 | 0 |
| DISS_ORG | 10 | 0 |
| DOM_SER_IDS | 10 | 0 |
| PUBL_ECB | 10 | 0 |
| PUBL_MU | 10 | 0 |
| PUBL_PUBLIC | 10 | 0 |
| UNIT_INDEX_BASE | 10 | 0 |
| COMPILATION | 10 | 0 |
| COVERAGE | 10 | 0 |
| DECIMALS | 10 | 0 |
| NAT_TITLE | 10 | 0 |
| SOURCE_AGENCY | 10 | 0 |
| SOURCE_PUB | 10 | 0 |
| TITLE | 10 | 0 |
| TITLE_COMPL | 10 | 0 |
| UNIT | 10 | 0 |
| UNIT_MULT | 10 | 0 |


Source : `api_incremental_schema.csv`

| column | in_standard | in_incremental |
| --- | --- | --- |
| ACTION | False | True |
| BREAKS | True | True |
| COLLECTION | True | True |
| COMPILATION | True | True |
| COMPILING_ORG | True | True |
| COVERAGE | True | True |
| CURRENCY | True | True |
| CURRENCY_DENOM | True | True |
| DECIMALS | True | True |
| DISS_ORG | True | True |
| DOM_SER_IDS | True | True |
| EXR_SUFFIX | True | True |
| EXR_TYPE | True | True |
| FREQ | True | True |
| KEY | True | True |
| NAT_TITLE | True | True |
| OBS_COM | True | True |
| OBS_CONF | True | True |
| OBS_PRE_BREAK | True | True |
| OBS_STATUS | True | True |
| OBS_VALUE | True | True |
| PUBL_ECB | True | True |
| PUBL_MU | True | True |
| PUBL_PUBLIC | True | True |
| SOURCE_AGENCY | True | True |
| SOURCE_PUB | True | True |
| TIME_FORMAT | True | True |
| TIME_PERIOD | True | True |
| TITLE | True | True |
| TITLE_COMPL | True | True |
| UNIT | True | True |
| UNIT_INDEX_BASE | True | True |
| UNIT_MULT | True | True |


Source : `api_json_decoded_observations.csv`

| FREQ | CURRENCY | CURRENCY_DENOM | EXR_TYPE | EXR_SUFFIX | TIME_PERIOD | OBS_VALUE |
| --- | --- | --- | --- | --- | --- | --- |
| D | CHF | EUR | SP00 | A | 2026-12-08 | 0.9278 |
| D | CHF | EUR | SP00 | A | 2026-12-09 | 0.9303 |
| D | USD | EUR | SP00 | A | 2026-12-08 | 1.0846 |
| D | USD | EUR | SP00 | A | 2026-12-09 | 1.088 |


Source : `api_local_comparison_summary.csv`

| series_key | local_filename | local_rows | api_rows | common_dates | identical_values | changed_values | changed_flags | api_only_dates | new_publications | historical_additions | local_only_dates | max_absolute_difference | local_last_date | api_last_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | data (2).csv | 3055 | 3057 | 3055 | 3055 | 0 | 0 | 2 | 2 | 0 | 0 | 0.0 | 2026-12-07 | 2026-12-09 |
| EXR.D.USD.EUR.SP00.A | data (3).csv | 3055 | 3057 | 3055 | 3055 | 0 | 0 | 2 | 2 | 0 | 0 | 0.0 | 2026-12-07 | 2026-12-09 |


Source : `api_local_only_observations.csv`

_Aucune observation._


Source : `api_local_revisions.csv`

_Aucune observation._


Source : `api_multicurrency_validation.csv`

| individual_rows | combined_rows | matched_rows | identical_values | different_values | individual_only | combined_only |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 10 | 10 | 10 | 0 | 0 | 0 |


Source : `api_new_observations.csv`

| KEY | TIME_PERIOD | OBS_VALUE_local | OBS_STATUS_local | OBS_CONF_local | OBS_VALUE_api | OBS_STATUS_api | OBS_CONF_api | _merge | addition_type |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 2026-12-08 |  |  |  | 0.9278 | A | F | right_only | new_publication |
| EXR.D.CHF.EUR.SP00.A | 2026-12-09 |  |  |  | 0.9303 | A | F | right_only | new_publication |
| EXR.D.USD.EUR.SP00.A | 2026-12-08 |  |  |  | 1.0846 | A | F | right_only | new_publication |
| EXR.D.USD.EUR.SP00.A | 2026-12-09 |  |  |  | 1.088 | A | F | right_only | new_publication |


Source : `api_request_inventory.csv`

| test_id | series_key | requested_at | parameters | status_code | elapsed_seconds | content_type | bytes | sha256 | last_modified | etag | http_date | url | snapshot_file | error | completed_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T01_latest_eur_chf | D.CHF.EUR.SP00.A | 2026-12-09T19:51:34.430548+00:00 | {"lastNObservations": 5, "format": "csvdata"} | 200 | 0.682044 | text/csv | 1386 | e7f72b6f54c201b336155bf3ae8cf8116dc28ee8d49a4b88955f4b5241412e2f | Wed, 9 Dec 2026 14:57:02 GMT | "myra-214dab97" | Wed, 09 Dec 2026 19:51:36 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A?lastNObservations=5&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T01_latest_eur_chf.csv |  | 2026-12-09T19:51:35.120302+00:00 |
| T02_latest_eur_usd | D.USD.EUR.SP00.A | 2026-12-09T19:51:35.120329+00:00 | {"lastNObservations": 5, "format": "csvdata"} | 200 | 1.249036 | text/csv | 1365 | 321a756c33a9fb05711b23fd974437b57a2da9e15d54e56d93aac9835d6f1f70 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-62ad4472" | Wed, 09 Dec 2026 19:51:37 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=5&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T02_latest_eur_usd.csv |  | 2026-12-09T19:51:36.371867+00:00 |
| T03_latest_multicurrency | D.CHF+USD.EUR.SP00.A | 2026-12-09T19:51:36.371894+00:00 | {"lastNObservations": 5, "format": "csvdata"} | 200 | 1.953688 | text/csv | 2425 | 2381135935abb4d9a0b7fc5acd4b26f0f18893adfacf496e7e7d161761314552 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-dd190fd1" | Wed, 09 Dec 2026 19:51:39 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=5&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T03_latest_multicurrency.csv |  | 2026-12-09T19:51:38.328440+00:00 |
| T04_full_eur_chf | D.CHF.EUR.SP00.A | 2026-12-09T19:51:38.328453+00:00 | {"startPeriod": "2015-01-01", "format": "csvdata"} | 200 | 0.673947 | text/csv | 647359 | 398b397518dcbabafd4746b7f96d5c1b80ce91fb80512a5b03d4e0bde2e81638 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-214daea9" | Wed, 09 Dec 2026 19:51:40 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF.EUR.SP00.A?startPeriod=2015-01-01&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T04_full_eur_chf.csv |  | 2026-12-09T19:51:39.010817+00:00 |
| T05_full_eur_usd | D.USD.EUR.SP00.A | 2026-12-09T19:51:39.010831+00:00 | {"startPeriod": "2015-01-01", "format": "csvdata"} | 200 | 0.701631 | text/csv | 635134 | d4093c6c390c3461c830fd1655690ccc5dce4a768e23bc61be2fbd1242fb12c8 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-62ad4785" | Wed, 09 Dec 2026 19:51:41 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?startPeriod=2015-01-01&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T05_full_eur_usd.csv |  | 2026-12-09T19:51:39.720791+00:00 |
| T06_json | D.CHF+USD.EUR.SP00.A | 2026-12-09T19:51:39.720809+00:00 | {"lastNObservations": 2, "format": "jsondata"} | 200 | 0.587839 | application/vnd.sdmx.data+json;version=1.0.0-wd | 3580 | 275241e50a23ba4168df936cdc4ebf32e3a0c6b716816667521635897f1857e6 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-dd1912e1" | Wed, 09 Dec 2026 19:51:41 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=2&format=jsondata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T06_json.json |  | 2026-12-09T19:51:40.309176+00:00 |
| T07_xml | D.CHF+USD.EUR.SP00.A | 2026-12-09T19:51:40.309194+00:00 | {"lastNObservations": 2, "format": "structurespecificdata"} | 200 | 0.82783 | application/vnd.sdmx.structurespecificdata+xml;version=2.1 | 2721 | 35d875468588b1f9cb4759ab097f6da7128277ee71a654b7465e696407e135a0 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-dd1912e2" | Wed, 09 Dec 2026 19:51:42 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?lastNObservations=2&format=structurespecificdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T07_xml.xml |  | 2026-12-09T19:51:41.137951+00:00 |
| T08_incremental | D.CHF+USD.EUR.SP00.A | 2026-12-09T19:51:41.137974+00:00 | {"updatedAfter": "2026-12-02T19:51:34+00:00", "format": "csvdata"} | 200 | 1.419229 | text/csv | 2512 | 8f26ec14bc353c18b8076e157764257093fa8dc221faa7512079e47fdf084b51 | Wed, 9 Dec 2026 14:57:02 GMT | "myra-dd1912e4" | Wed, 09 Dec 2026 19:51:44 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?updatedAfter=2026-12-02T19%3A51%3A34%2B00%3A00&format=csvdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T08_incremental.csv |  | 2026-12-09T19:51:42.559977+00:00 |
| T09_history | D.CHF+USD.EUR.SP00.A | 2026-12-09T19:51:42.559989+00:00 | {"startPeriod": "2026-12-01", "endPeriod": "2026-12-07", "includeHistory": "true", "format": "genericdata"} | 200 | 0.844728 | application/vnd.sdmx.genericdata+xml;version=2.1 | 5359 | 895f1037b21ef3425a65ea578a11156b1433db96ae80f5e046b1d1715259cdae | Wed, 9 Dec 2026 14:57:02 GMT | "myra-dd1912e5" | Wed, 09 Dec 2026 19:51:45 GMT | https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A?startPeriod=2026-12-01&endPeriod=2026-12-07&includeHistory=true&format=genericdata | reports/audit/ecb/api_snapshots/20261209T195134420637Z/T09_history.xml |  | 2026-12-09T19:51:43.405461+00:00 |


Source : `api_schema_comparison.csv`

| series_key | local_columns | api_columns | local_only_columns | api_only_columns |
| --- | --- | --- | --- | --- |
| EXR.D.CHF.EUR.SP00.A | 32 | 32 |  |  |
| EXR.D.USD.EUR.SP00.A | 32 | 32 |  |  |


Source : `api_xml_decoded_observations.csv`

| FREQ | CURRENCY | CURRENCY_DENOM | EXR_TYPE | EXR_SUFFIX | TIME_FORMAT | UNIT_MULT | COLLECTION | SOURCE_AGENCY | TITLE | TITLE_COMPL | UNIT_INDEX_BASE | UNIT | DECIMALS | TIME_PERIOD | OBS_VALUE | OBS_STATUS | OBS_CONF |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D | CHF | EUR | SP00 | A | P1D | 0 | A | 4F0 | Swiss franc/Euro ECB reference exchange rate | ECB reference exchange rate, Swiss franc/Euro, 2.15 pm (C.E.T.) | 99Q1=100 | CHF | 4 | 2026-12-08 | 0.9278 | A | F |
| D | CHF | EUR | SP00 | A | P1D | 0 | A | 4F0 | Swiss franc/Euro ECB reference exchange rate | ECB reference exchange rate, Swiss franc/Euro, 2.15 pm (C.E.T.) | 99Q1=100 | CHF | 4 | 2026-12-09 | 0.9303 | A | F |
| D | USD | EUR | SP00 | A | P1D | 0 | A | 4F0 | US dollar/Euro ECB reference exchange rate | ECB reference exchange rate, US dollar/Euro, 2.15 pm (C.E.T.) | 99Q1=100 | USD | 4 | 2026-12-08 | 1.0846 | A | F |
| D | USD | EUR | SP00 | A | P1D | 0 | A | 4F0 | US dollar/Euro ECB reference exchange rate | ECB reference exchange rate, US dollar/Euro, 2.15 pm (C.E.T.) | 99Q1=100 | USD | 4 | 2026-12-09 | 1.088 | A | F |


## 23. Concordance API et fichiers locaux

Les résultats des comparaisons entre réponses API
et fichiers locaux figurent dans les rapports
de la section 22.

Les comparaisons doivent porter sur les clés de série,
les dates, les valeurs et les attributs disponibles.

Une concordance sur une fenêtre testée ne démontre
pas l'absence de révisions sur toute la période historique.

Les fichiers bruts historiques ne sont pas écrasés.


## 24. Actualisation incrémentale et SDMX

Architecture cible pour la phase Data Engineering :

1. Interroger les séries EXR autorisées.
2. Télécharger quotidiennement les historiques complets des deux séries, idéalement via une requête multidevise. Les requêtes incrémentales restent complémentaires.
3. Vérifier le statut HTTP et le format.
4. Valider le schéma et les clés.
5. Comparer les observations avec la version précédente.
6. Identifier les nouvelles observations et les révisions.
7. Archiver les réponses et leurs métadonnées.
8. Publier atomiquement les données validées.

Les paramètres SDMX doivent être utilisés uniquement
selon les capacités documentées et testées.

Une politique de retry, timeout et backoff sera
implémentée pendant la phase 02.

L'ingestion de production n'est pas encore implémentée.


## 25. Cache HTTP et historisation

Nombre de snapshots API : 14.

Volume : 1318568 octets.

Les en-têtes HTTP et comportements observés sont
documentés dans les rapports API.

ETag et Last-Modified ne doivent être utilisés
que lorsqu'ils sont effectivement disponibles.

Une réponse HTTP 304, lorsqu'elle est obtenue,
permet de réutiliser le contenu déjà archivé.

La date de téléchargement ne doit pas être confondue
avec la date historique de première publication.

L'historisation complète des révisions reste
une exigence de la future ingestion.
| path | bytes | sha256 |
| --- | --- | --- |
| api_snapshots/20261209T195134420637Z/T01_latest_eur_chf.csv | 1386 | e7f72b6f54c201b336155bf3ae8cf8116dc28ee8d49a4b88955f4b5241412e2f |
| api_snapshots/20261209T195134420637Z/T02_latest_eur_usd.csv | 1365 | 321a756c33a9fb05711b23fd974437b57a2da9e15d54e56d93aac9835d6f1f70 |
| api_snapshots/20261209T195134420637Z/T03_latest_multicurrency.csv | 2425 | 2381135935abb4d9a0b7fc5acd4b26f0f18893adfacf496e7e7d161761314552 |
| api_snapshots/20261209T195134420637Z/T04_full_eur_chf.csv | 647359 | 398b397518dcbabafd4746b7f96d5c1b80ce91fb80512a5b03d4e0bde2e81638 |
| api_snapshots/20261209T195134420637Z/T05_full_eur_usd.csv | 635134 | d4093c6c390c3461c830fd1655690ccc5dce4a768e23bc61be2fbd1242fb12c8 |
| api_snapshots/20261209T195134420637Z/T06_json.json | 3580 | 275241e50a23ba4168df936cdc4ebf32e3a0c6b716816667521635897f1857e6 |
| api_snapshots/20261209T195134420637Z/T07_xml.xml | 2721 | 35d875468588b1f9cb4759ab097f6da7128277ee71a654b7465e696407e135a0 |
| api_snapshots/20261209T195134420637Z/T08_incremental.csv | 2512 | 8f26ec14bc353c18b8076e157764257093fa8dc221faa7512079e47fdf084b51 |
| api_snapshots/20261209T195134420637Z/T09_history.xml | 5359 | 895f1037b21ef3425a65ea578a11156b1433db96ae80f5e046b1d1715259cdae |
| api_snapshots/20261209T195134420637Z/conditional_requests/T12_etag.body | 2425 | 2381135935abb4d9a0b7fc5acd4b26f0f18893adfacf496e7e7d161761314552 |
| api_snapshots/20261209T195134420637Z/conditional_requests/T12_etag.json | 1507 | 86884bb18efbbf371b6c32d73190443e17b858389c843969de47e8fd4b88aa1e |
| api_snapshots/20261209T195134420637Z/conditional_requests/T13_last_modified.body | 2425 | 2381135935abb4d9a0b7fc5acd4b26f0f18893adfacf496e7e7d161761314552 |
| api_snapshots/20261209T195134420637Z/conditional_requests/T13_last_modified.json | 1565 | 9c208a4695d369f0da0b4dd277c0acced4d172f1613dc4d6df15ac2265096739 |
| api_snapshots/20261209T195134420637Z/run_metadata.json | 8805 | fa9bbf40deaf6adec8951905770efec2e7b72e1557639d4c0e9abfdfbb4cf882 |



### Décision issue des tests complémentaires

- Deux requêtes conditionnelles ont retourné HTTP 200.
- Aucun HTTP 304 n'a été observé lors de ces deux tests.
- Le contenu SHA-256 est resté identique malgré un ETag modifié.
- ETag ne constitue donc pas un identifiant unique de version.
- La stratégie principale retenue est le téléchargement complet quotidien.
- Heure cible proposée : 17 h Europe/Zurich.
- Comparaison SHA-256 puis réconciliation métier des observations.
- updatedAfter reste un mécanisme complémentaire.
- La seule action SDMX observée est Replace.
- Les suppressions et révisions historiques restent à tester.
- validFromDate ne représente pas nécessairement la première publication.
- Toute disparition d'observation doit être mise en quarantaine.
- Le pipeline de production reste à développer.

## 26. Architecture Data Engineering cible

Flux cible :

    ECB API
        -> Raw snapshots
        -> Validation SDMX
        -> Normalisation
        -> Contrôle des révisions
        -> Séries officielles
        -> Calcul du taux croisé
        -> Parquet / DuckDB
        -> Services analytiques

Champs cibles proposés :

- source_id
- series_id
- observation_date
- observation_value
- raw_value
- base_currency
- quote_currency
- unit
- observation_status
- confidentiality_status
- retrieved_at
- available_at
- vintage_id
- raw_file_sha256
- is_derived
- transformation_version

Clé logique : series_id et observation_date,
complétée par la version pour l'historisation.

Les valeurs historiques de available_at ne sont pas
reconstituées arbitrairement.

Cette architecture est une proposition de conception,
pas une description d'un pipeline déjà déployé.


## 27. Exploitation dans les modules métier

| Module | Usage prévu |
|---|---|
| M01 - Energy Data Management | Ingestion et qualité |
| M02 - Forecasting | Variables explicatives de change |
| M03 - Market Intelligence | Suivi des devises |
| M04 - Short-Term Operations | Conversion indicative des coûts |
| M05 - Portfolio & Risk | Risque de change et stress tests |
| M06 - Tariff Analytics | Sensibilité des coûts |
| M07 - Green Energy | Conversion éventuelle de prix en devises |
| M08 - AI Energy Copilot | Consultation via API et MCP |

Exemple de conversion énergétique :

    prix_CHF_MWh = prix_EUR_MWh * EUR_CHF

Pour un prix exprimé en USD/MMBtu :

    prix_CHF_MWh = prix_USD_MMBtu * 3.41214 * USD_CHF

Ces conversions sont indicatives.

Elles ne reproduisent pas les coûts contractuels
réels de Viteos.


## 28. Prévention du data leakage

Les taux de change ne doivent être utilisés
dans un modèle qu'après leur disponibilité effective.

Le libellé de référence 14 h 15 CET ne doit pas
être assimilé à une heure de publication.

La documentation recensée indique une publication
normalement autour de 16 h CET les jours TARGET.

Cette indication générale ne constitue pas une preuve
de disponibilité historique pour chaque observation.

Pour les modèles :

- Jointures temporelles as-of.
- Variables retardées lorsque nécessaire.
- Séparation chronologique des échantillons.
- Conservation des versions historiques.
- Interdiction d'utiliser des observations futures.
- Ajustement des transformations sur le train uniquement.
- Identification des mois et années incomplets.

Les historiques révisés téléchargés aujourd'hui
ne sont pas automatiquement des données point-in-time.

Une validation spécifique sera nécessaire
avant les backtests de production.


## 29. Licence et conditions d'utilisation

La revue documentaire a identifié cinq références
officielles et examiné vingt usages.

Décision : réutilisation conditionnelle.

La réutilisation doit respecter l'attribution,
la reproduction fidèle et la distinction entre
données officielles et transformations internes.

Le caractère privé du dépôt GitHub ne dispense pas
du respect des droits applicables.

Les droits de tiers, l'utilisation du logo BCE,
les transmissions vers des API LLM externes et
les valorisations contractuelles restent soumis
à des vérifications spécifiques.

Les références documentaires n'ont pas été archivées
localement selon le rapport de licence.

La revue ne constitue pas un avis juridique.

Source : `license_usage_matrix.csv`

| source_id | usage | status | conditions |
| --- | --- | --- | --- |
| SRC-14 | manual_download | allowed | Public official statistics |
| SRC-14 | automated_api_download | conditional | Respect access conditions and service limitations |
| SRC-14 | local_storage | conditional | Preserve original values and metadata |
| SRC-14 | historical_archiving | conditional | Preserve provenance and original versions |
| SRC-14 | original_statistics_reuse | conditional | Accurate reproduction and source attribution |
| SRC-14 | private_github_repository | conditional | Attribution and applicable redistribution conditions |
| SRC-14 | public_github_repository | conditional | Attribution and third-party rights verification |
| SRC-14 | commercial_use | conditional | Comply with ECB and ESCB reuse conditions |
| SRC-14 | derived_indicators | conditional | Clearly distinguish transformations from official data |
| SRC-14 | statistical_modelling | compatible_general_policy | Preserve source data and disclose transformations |
| SRC-14 | machine_learning | compatible_general_policy | No specific ML licence independently identified |
| SRC-14 | streamlit_dashboard | conditional | Display source and transformation disclosures |
| SRC-14 | fastapi_mcp_distribution | conditional | Expose provenance and applicable reuse conditions |
| SRC-14 | external_llm_api | review_required | Minimize data transmission and review provider terms |
| SRC-14 | paid_documents | conditional | Inform buyers of free availability at ECB website |
| SRC-14 | ecb_logo | not_validated | No logo permission established |
| SRC-14 | third_party_data | permission_check_required | General free reuse policy does not cover third-party data |
| SRC-14 | named_author_publications | restricted | Prior authorization may be required for republication |
| SRC-14 | transaction_execution | excluded_by_project | Reference rates are not executable market quotes |
| SRC-14 | official_contract_valuation | not_validated | Requires contract-specific valuation rules |

Source : `license_audit.json`

```json
{
  "source_id": "SRC-14",
  "provider": "European Central Bank",
  "dataset_id": "EXR",
  "audited_at": "2026-12-09T19:58:37.213202+00:00",
  "documentary_review_date": "2026-12-09",
  "scope": {
    "series": [
      "EXR.D.CHF.EUR.SP00.A",
      "EXR.D.USD.EUR.SP00.A"
    ],
    "derived_series": [
      "DERIVED.ECB.D.CHF.USD.CROSS"
    ]
  },
  "license": {
    "type": "ECB_ESC_B_REUSE_POLICY",
    "status": "conditional_reuse",
    "standard_open_license": null,
    "commercial_use": "allowed_with_conditions",
    "redistribution": "allowed_with_conditions",
    "attribution_required": true,
    "preserve_original_metadata": true,
    "transformation_disclosure_required": true,
    "third_party_restrictions": true,
    "paid_document_disclosure_required": true,
    "logo_permission_validated": false
  },
  "api": {
    "authentication_required": false,
    "authentication_evidence": "Successful unauthenticated SRC-14.8 tests",
    "rate_limit": null,
    "availability_guaranteed": false
  },
  "attribution": {
    "original_data": "Source: ECB statistics - European Central Bank, EXR dataset.",
    "derived_data": "Source: ECB statistics. Calculations and transformations by EnergySupply AI. Derived indicators are not official ECB statistics."
  },
  "project_policy": {
    "private_github": "conditional",
    "public_release": "review_before_release",
    "raw_data_immutable": true,
    "preserve_source_versions": true,
    "separate_official_and_derived_data": true,
    "reference_rate_transaction_execution": false,
    "external_llm_data_minimization": true,
    "claim_ecb_endorsement": false
  },
  "references": [
    {
      "reference_id": "ECB-LIC-01",
      "title": "Policy regarding the reuse of ESCB statistics",
      "url": "https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html",
      "category": "reuse_policy",
      "finding": "Free reuse of public statistics for commercial and non-commercial purposes, subject to attribution, preservation of statistics and metadata, and third-party restrictions.",
      "review_date": "2026-12-09",
      "review_method": "documentary_review",
      "local_document_archived": false
    },
    {
      "reference_id": "ECB-LIC-02",
      "title": "Disclaimer and copyright",
      "url": "https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html",
      "category": "copyright_disclaimer",
      "finding": "Accurate reproduction, source attribution and explicit disclosure of user modifications. Additional conditions apply to sold documents and named-author publications.",
      "review_date": "2026-12-09",
      "review_method": "documentary_review",
      "local_document_archived": false
    },
    {
      "reference_id": "ECB-LIC-03",
      "title": "Exchange Rates EXR - Data information",
      "url": "https://data.ecb.europa.eu/data/datasets/exr/data-information",
      "category": "dataset_metadata",
      "finding": "Official EXR dataset metadata. Underlying data sources may differ by series.",
      "review_date": "2026-12-09",
      "review_method": "documentary_review",
      "local_document_archived": false
    },
    {
      "reference_id": "ECB-LIC-04",
      "title": "Exchange rates methodology",
      "url": "https://data.ecb.europa.eu/methodology/exchange-rates",
      "category": "methodology",
      "finding": "Reference rates normally updated around 16:00 CET on TARGET working days.",
      "review_date": "2026-12-09",
      "review_method": "documentary_review",
      "local_document_archived": false
    },
    {
      "reference_id": "ECB-LIC-05",
      "title": "Framework for the euro foreign exchange reference rates",
      "url": "https://www.ecb.europa.eu/stats/pdf/exchange/Frameworkfortheeuroforeignexchangereferencerates.en.pdf",
      "category": "reference_rate_framework",
      "finding": "Reference rate determination and validation using market information.",
      "review_date": "2026-12-09",
      "review_method": "documentary_review",
      "local_document_archived": false
    }
  ],
  "limitations": [
    "Documentary review is not formal legal advice.",
    "No dedicated ML or generative AI licence identified.",
    "Third-party redistribution rights require verification.",
    "No explicit API rate limit independently established.",
    "No permission for ECB logo use established.",
    "Original document snapshots have not been archived locally.",
    "Terms should be reviewed again before public release.",
    "Reference rates must not be presented as executable quotes."
  ],
  "decision": "Retain the two official ECB reference rate series for EnergySupply AI under the documented reuse conditions. Keep original statistics and metadata unchanged. Identify all internally derived indicators explicitly."
}
```


## 30. Réserves, décisions et validation finale

### Décisions

- Conserver les deux fichiers officiels sans modification.
- Retenir la BCE comme référence quotidienne de change.
- Conserver la BNS comme source mensuelle indépendante.
- Identifier explicitement le taux USD/CHF dérivé.
- Ne pas fusionner automatiquement les sources.
- Ne pas interpoler les jours sans publication.
- Conserver les observations extrêmes.
- Documenter les révisions et la disponibilité temporelle.
- Séparer les résultats d'audit des données de production.

### Réserves

- Dictionnaire SDMX à consolider.
- Calendrier TARGET reconstruit à confirmer indépendamment.
- Horaires historiques de disponibilité non établis.
- Historique complet des révisions non établi.
- Conventions BCE/BNS non strictement équivalentes.
- Portée des changements méthodologiques BNS à confirmer.
- Taux non exécutables sur les marchés.
- Droits de réutilisation soumis aux conditions recensées.
- Absence de portefeuille réel Viteos.
- Absence de validation prédictive et de backtesting.
- Absence de pipeline d'ingestion de production.

### Inventaire des rapports

Les 86 rapports suivants constituent les preuves
techniques de l'audit.
| filename | bytes |
| --- | --- |
| annual_coverage.csv | 1348 |
| api_audit_metadata.json | 8805 |
| api_complementary_metadata.json | 2511 |
| api_complementary_validation.csv | 407 |
| api_conditional_requests.csv | 418 |
| api_cross_format_comparison.csv | 409 |
| api_csv_quality.csv | 789 |
| api_history_decoded_observations.csv | 481 |
| api_history_xml_attributes.csv | 1793 |
| api_incremental_extra_fields.csv | 37 |
| api_incremental_field_comparison.csv | 495 |
| api_incremental_schema.csv | 697 |
| api_json_decoded_observations.csv | 210 |
| api_local_comparison_summary.csv | 413 |
| api_local_only_observations.csv | 16 |
| api_local_revisions.csv | 16 |
| api_multicurrency_validation.csv | 125 |
| api_new_observations.csv | 418 |
| api_request_inventory.csv | 5088 |
| api_schema_comparison.csv | 131 |
| api_xml_decoded_observations.csv | 885 |
| column_inventory.csv | 4182 |
| confidentiality_annual_coverage.csv | 1068 |
| confidentiality_transitions.csv | 127 |
| constant_metadata_comparison.csv | 874 |
| cross_rate_lineage.json | 1057 |
| cross_rate_numerical_residuals.csv | 148823 |
| cross_rate_preliminary_statistics.csv | 672 |
| cross_rate_validation_checks.csv | 324 |
| cross_series_alignment_summary.csv | 187 |
| cross_series_date_mismatches.csv | 14 |
| cross_series_flag_mismatches.csv | 61 |
| csv_structure_inventory.csv | 346 |
| decimal_precision_distribution.csv | 276 |
| derived_series_catalogue.csv | 559 |
| derived_usd_chf_daily.csv | 542543 |
| ecb_cross_rate_aggregation_effect.csv | 12895 |
| ecb_monthly_aggregation.csv | 26764 |
| ecb_snb_annual_comparison.csv | 17032 |
| ecb_snb_break_window.csv | 11184 |
| ecb_snb_comparison_methodology.json | 1101 |
| ecb_snb_comparison_summary.csv | 1814 |
| ecb_snb_largest_differences.csv | 9140 |
| ecb_snb_methodological_periods.csv | 3279 |
| ecb_snb_monthly_comparison.csv | 130341 |
| ecb_snb_recent_comparison.csv | 10232 |
| file_inventory.csv | 254 |
| file_previews.json | 41306 |
| fx_annual_statistics.csv | 8000 |
| fx_autocorrelation.csv | 1652 |
| fx_daily_returns.csv | 586543 |
| fx_drawdown_series.csv | 378744 |
| fx_drawdown_summary.csv | 702 |
| fx_extreme_returns.csv | 5796 |
| fx_historical_risk.csv | 19963 |
| fx_level_correlation.csv | 189 |
| fx_level_statistics.csv | 829 |
| fx_log_return_correlation.csv | 209 |
| fx_log_return_covariance.csv | 286 |
| fx_monthly_statistics.csv | 63360 |
| fx_portfolio_daily_risk.csv | 391272 |
| fx_portfolio_historical_risk.csv | 1369 |
| fx_portfolio_summary.csv | 794 |
| fx_return_statistics.csv | 2335 |
| fx_risk_methodology.json | 1829 |
| fx_rolling_volatility.csv | 514804 |
| fx_rolling_volatility_summary.csv | 1286 |
| fx_simple_return_correlation.csv | 229 |
| fx_spearman_correlation.csv | 209 |
| fx_stress_testing.csv | 3703 |
| license_audit.json | 4847 |
| license_references.csv | 1570 |
| license_usage_matrix.csv | 1802 |
| metadata_consistency_checks.csv | 957 |
| missing_expected_dates.csv | 31 |
| monthly_coverage.csv | 14781 |
| observation_flags_summary.csv | 365 |
| observation_gap_distribution.csv | 290 |
| schema_comparison.csv | 874 |
| sdmx_data_dictionary.csv | 3186 |
| series_catalogue.csv | 1019 |
| series_metadata_inventory.csv | 3191 |
| target_calendar.csv | 219359 |
| temporal_numeric_anomalies.csv | 43 |
| temporal_numeric_summary.csv | 581 |
| unexpected_observation_dates.csv | 23 |

### Conclusion

La source est techniquement exploitable pour
les analyses descriptives, les conversions indicatives
et les simulations historiques de risque de change.

Son exploitation en production reste conditionnée
à la mise en oeuvre des contrôles et réserves documentés.

Statut : audit validé le 9 décembre 2026, avec réserves documentées.
