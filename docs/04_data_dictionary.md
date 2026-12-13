# Dictionnaire des données

## Clés et temps

Contrat proposé pour la phase 02. Garder les champs originaux et leurs marqueurs de données manquantes à côté des champs normalisés.

| Champ cible | Type et règle |
|---|---|
| source_id, series_id | Texte. Famille SRC-01 à SRC-15 et identifiant natif dans cette famille. Ajouter zone, produit, profil ou filière selon le tableau ci-dessous. |
| period_start, period_end | Bornes de livraison/observation. Pour les intervalles horodatés, début inclus, fin exclue. Conserver aussi la période civile publiée, notamment mois, trimestre ou année. |
| value_raw, unit_raw | Représentation publiée. Conserver devise, facteur multiplicateur, précision affichée et marqueur d’absence. |
| value, unit | Nombre nullable et unité explicite après conversion documentée. Ne convertir la puissance moyenne en énergie qu’avec la durée effective. |
| data_type | Observation, estimation, prévision ou simulation. Porter explicitement le périmètre géographique. |
| run_at, published_at, retrieved_at | UTC pour l’initialisation, la publication attestée et la récupération. Laisser null les dates inconnues. |
| available_at, vintage, revision | Première disponibilité démontrable, édition native, révision native. Seules les versions connues au moment de la décision sont éligibles au backtest. |
| raw_path, sha256, source_location | Preuve du contenu, de la version et de l’emplacement précis (page, feuille/cellule ou identifiant de série XML). |
| quality_flag, missing_reason | Conserver erreur, anomalie, correction, statut provisoire ou absence structurelle. Une absence reste distincte de zéro. |

## Variables prioritaires et conventions

| Source | Variable ou clé native | Unité, grain et contrôle |
|---|---|---|
| 01 | Distribution publiée par vecteur et année | GWh/an, entreprise et exercice du rapport. Production et distribution ont des périmètres différents. |
| 02 | Produit × profil × composante × tranche × date d’effet | ct./kWh pour composantes variables de l’électricité, CHF selon barème pour le fixe. Conserver base temporelle, TVA et unité de chaque ligne. |
| 03 | C1/C3 consommation finale/totale CH, C2 production, C19/C20 import/export, C35/C36 production/consommation NE | kWh par quart d’heure. Horodatage de fin jusqu’en 2024, convention de retour à l’heure d’hiver spécifique en 2015–2020, début dès 2025. |
| 04 | documentType, processType, in/out domain, PSR type, Period/resolution et position | Lire les unités et la devise du XML. Charge, production et flux en puissance, prix par énergie. Le sens sortant → entrant fait partie de la clé. |
| 05 | Agent énergétique × poste du bilan × période | TJ ou GWh selon table, 1 GWh = 3,6 TJ. Gaz importé et consommation finale exigent des séries distinctes. |
| 06 | Landesverbrauch_GWh, Endverbrauch_GWh, Produktion_GWh, Speicherstand_TWh, Baseload_EUR_MWh | Jour × zone/filière selon fichier. Stock et flux ont des unités et règles d’agrégation différentes. ogd111 est mensuel. |
| 07 | Year, Month ou Period, Days, Volume_pv_MWh, Price_pv_CHF_MWh et homologues par filière | Prix hors TVA par MWh. Agréger par volume, signaler un dénominateur nul. |
| 08 | station, timestamp, temperature_C, vent_ms, rayonnement_Wm2, precipitations_mm | Heure UTC pour la table de stations. Contrôler présence de l’heure et présence de chaque variable séparément. |
| 09 | model_name, run_at, valid_at, lead_time_hours, coordonnées | Unité renvoyée par variable. Horizon en heures. Séparer exécutions et distinguer prévisions archivées et réanalyses. |
| 10 | Cohorte de production, technologie, opération GO, date d’évaluation | Conserver unités et signes d’origine. Les cockpits agrègent notamment en TWh. Appliquer le facteur environnemental du millésime et de la filière. |
| 11 | Série Pink Sheet × mois × édition | Gaz selon référence, notamment USD/MMBtu. Les indices ont leur base propre. Vérifier fournisseur et unité avant conversion. |
| 12 | Fichier × date × champ OHLC, volume | Unité, devise et instrument à confirmer par export. Contrôler low ≤ open/close ≤ high, calendrier et maturité. Pas de raccord automatique. |
| 13 | M0_EUR1, M1_EUR1, M0_USD1, M1_USD1 | CHF par EUR ou USD, moyenne mensuelle M0 et fin de mois M1. Les forwards USD 3M/6M sont des instruments distincts. |
| 14 | EXR.D.CHF.EUR.SP00.A et EXR.D.USD.EUR.SP00.A | CHF/EUR et USD/EUR au jour de référence. CHF/USD = (CHF/EUR)/(USD/EUR) sur dates alignées. Conserver jours sans cours. |
| 15 | Édition × code position × feuille × base × période × mesure | Indice base 100, variation en %, poids selon échelle publiée, contribution en points de pourcentage. Prix moyens en CHF par unité propre au profil. |

Les schémas détaillés et exceptions par millésime sont dans les fiches du [catalogue](03_data_sources.md). Voir aussi les [séries BNS](../reports/audit/snb/selected_series_catalogue.csv), le [dictionnaire SDMX BCE](../reports/audit/ecb/sdmx_data_dictionary.csv) et le [catalogue des prix OFS](../reports/audit/ofs/energy_prices_ter_series_catalogue.csv).

## Produits complémentaires de phase 02

| Vue | Clé et contrat |
|---|---|
| `ofen_electricity_production_published` | Date cible × libellé de filière. GWh. `missing_value` conserve les 11 absences. `after_audit_reference` se rapporte au 09.12.2026, jamais à la date d’exécution. `data_type=published_unqualified` ne présume pas du réalisé. |
| `world_bank_monthly_versions` | Empreinte d’édition × feuille × nom de série × mois. `unit_raw` reste propre à chaque série. `source_error` distingue les erreurs Excel des autres absences ; texte source dans `value_raw`. |
| `world_bank_monthly` | Édition locale de décembre 2026 explicitement activée ; aucun comblement depuis l’autre édition. |
| `ofs_energy_indices` | Édition × `business_id` × mois ; 27 séries et 143 mois. Base 2025-12=100. Valeurs manquantes conservées. |
| `ofs_energy_weights`, `ofs_energy_contributions` | Édition × `business_id` × année/mois. Poids en %, contributions en points de pourcentage. Ne pas additionner parents et enfants de la hiérarchie. |
| `pronovo_go_transactions` | Empreinte/chemin × ligne du CSV. Une ligne représente un enregistrement source et n’est pas assimilée à une transaction individuelle unique. Six quantités en décimal exact (38,9), dont une à unité non qualifiée ; corrections signées conservées. |
| `pronovo_supplier_annual_mix` | Fournisseur × année déclarée dans cette édition. Volume livré en kWh, distinct du volume distribué publié par Viteos. |
| `pronovo_supplier_indicators` | Fournisseur × année × colonne native. Parts en %, CO2 en g/kWh, déchets radioactifs en mg/kWh ; libellé original conservé. |
| `source_table_rows` | Empreinte/chemin × feuille × ligne. `values_json` contient les valeurs typées en ordre ; `first_column` est la première colonne, base 1. `cell_types_json` contient les types Excel (`e` pour erreur) des classeurs, les types Python des champs CSV. Préambules, en-têtes, codes et corrections ne sont pas supprimés. |
| `source_document_pages`, `viteos_tariff_pages` | Empreinte/chemin × page, base 1. Texte extrait avec mise en page, `empty_text` signale l’absence de texte. Date d’effet inconnue (`effective_from` nul) ; pas d’OCR ni de certification de la structure des tableaux. |

Les chemins et empreintes des fichiers bruts restent l’autorité pour la syntaxe CSV, les formules Excel, la mise en page et les notices. Le staging n’infère aucune unité ou date d’effet. Le détail des usages autorisés et différés est dans les [réserves de phase 02](handover/PHASE_02_REMAINING.md).
