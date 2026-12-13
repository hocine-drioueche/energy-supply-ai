# Phase 02 — Data Engineering

## Premiers lots exécutés le 10 décembre 2026

Le catalogue local se trouve dans `data/processed/energy_supply.duckdb`. Ses vues sélectionnent des chemins Parquet précis. Interroger le catalogue évite de cumuler des éditions successives du même produit.

| Produit | Couverture et résultat | Conditions d’utilisation |
|---|---|---|
| Swissgrid, feuille Zeitreihen0h15 | 12 classeurs canoniques, janvier 2015 à octobre 2026 inclus. 414 912 intervalles de 15 minutes et 64 mesures par intervalle. Continuité et unicité UTC vérifiées sur l’ensemble. | Usage local. Conserver les volumes en kWh et les prix en Euro/MWh selon le dictionnaire du millésime. C35/C36 concernent le canton de Neuchâtel. |
| OFS, prix moyens mensuels | 23 séries nationales, janvier 2015 à novembre 2026, 3 289 cellules réconciliées individuellement avec l’audit. 3 146 valeurs numériques et 143 cellules vides pour le gaz de type I. | Mesures de niveau. Unité originale par série et conversion CHF/MWh uniquement depuis CHF/kWh. OPEN-BY, attribution OFS. |
| DAM/OFS | Trois publications courantes retrouvées par référence, métadonnées et master archivés sous data/raw/ofs/dam_versions. | Chaque version conserve le master, les métadonnées et un reçu UTC. Une modification du contenu ou des métadonnées crée une version distincte. |

Les 115 fichiers bruts du manifeste initial ont été relus après les transformations. Toutes leurs empreintes concordent. Les trois masters ajoutés sont des instantanés de phase 02. [Résultats SQL vérifiés](../../reports/phase02/initial_batches.json)

## Reproduction depuis la racine

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m scripts.ingestion.build_catalog
.venv/bin/python -m unittest discover -s tests -v
```

La commande de construction fonctionne hors ligne avec les bruts et rapports locaux. Elle contrôle les empreintes des entrées Swissgrid et du classeur OFS. Les transformations intermédiaires sont écrites dans des répertoires temporaires. DuckDB met à jour les vues dans une transaction. Une relance vérifie les sorties déjà présentes. Après déplacement du projet, relancer la construction pour actualiser les chemins des vues locales.

Pour mettre à jour les archives publiques DAM, exécuter `.venv/bin/python scripts/ingestion/snapshot_ofs_dam.py`. Le téléchargement est borné aux trois références IPC. La transformation des prix accepte le dossier d’une version avec `build_ofs_prices.py --snapshot CHEMIN`. L’édition analytique actuellement activée est l’asset 37071054. Une nouvelle édition peut être archivée immédiatement. Avant son activation, réconcilier couverture, profils, unités, notes et changements de valeur.

### Interroger le catalogue

```python
import duckdb

with duckdb.connect("data/processed/energy_supply.duckdb", read_only=True) as db:
    print(db.execute("""
        SELECT s.period_start, s.period_end, s.C1 AS final_consumption_ch_kwh,
               p.raw_path, s.excel_row
        FROM swissgrid_quarter_hour s JOIN swissgrid_provenance p USING (filename)
        ORDER BY s.period_start LIMIT 4
    """).fetchall())
    print(db.execute("""
        SELECT period_start, business_id, value, unit, source_location, vintage
        FROM ofs_monthly_energy_prices
        WHERE business_id = 'electricity_h4'
        ORDER BY period_start DESC LIMIT 1
    """).fetchall())
```

Pour Swissgrid, `swissgrid_dictionary` associe millésime, C0–C64, libellé et unité. La table de provenance résout le chemin du brut, son empreinte et la feuille. La ligne Excel est conservée dans chaque observation. La date de disponibilité historique reste inconnue. Les six libellés de fin d’intervalle particuliers au retour à l’heure d’hiver sont identifiés par ligne dans le manifeste du lot. Les autres heures ont été vérifiées contre la grille, y compris les quatre quarts d’heure répétés à l’automne. Chaque variable a été relue après écriture et confrontée aux minimum, maximum, somme et nombres de zéros et de valeurs négatives de l’audit.

## Lot météo vérifié le 11 décembre 2026

| Produit DuckDB | Grain, couverture et contrôles |
|---|---|
| `meteosuisse_hourly` | 313 821 couples station/heure UTC, dix variables, janvier 2015 au 8 décembre 2026. Les 63 heures absentes de NEU correspondent exactement à la liste auditée. Les 69 178 cellules sans durée d’ensoleillement de BRL sont conservées. Deux signalements historiques sur le point de rosée sont identifiables via `audit_dewpoint_flag`. |
| `meteosuisse_nbcn_daily` | 45 656 dates civiles consécutives pour La Chaux-de-Fonds, 1901–2025. Les six variables conservent leurs codes. Les unités et définitions NBCN restent à qualifier avant agrégation ou comparaison. |
| `open_meteo_hourly` | Deux captures complètes du modèle DWD ICON Europe pour les trois sites, les 10 et 11 décembre. Chaque capture comprend 216 lignes et douze variables. Les deux versions partagent 144 couples site/heure de validité. |
| `forecast_as_of(instant)` | Renvoie, pour chaque site, modèle et heure strictement future, la dernière prévision reçue au plus tard à l’instant indiqué. Le 10 décembre à 21 h 40 UTC, zéro ligne était éligible. À 21 h 43, il y en avait 150. Le 11 décembre à 08 h 10, il y en avait 189. |

Les captures portent sur trois jours calendaires UTC. Les points déjà passés à la réception sont archivés et exclus par la requête opérationnelle. `available_at` est l’heure locale de réception du contenu, enregistrée en UTC. `run_at` et `lead_time_hours` restent nuls parce que la réponse ne fournit pas l’initialisation du modèle. Les coordonnées de la station demandée et du point retourné sont conservées séparément. La durée d’ensoleillement Open-Meteo reste en secondes, celle de MétéoSuisse en minutes. Citer Open-Meteo et DWD pour les prévisions et MétéoSuisse pour les observations. [Documentation DWD ICON](https://open-meteo.com/en/docs/dwd-api)

Pour ajouter une capture, lancer `.venv/bin/python -m scripts.ingestion.open_meteo`, puis reconstruire le catalogue avec `.venv/bin/python -m scripts.ingestion.build_catalog`. Une capture est publiée une fois les trois réponses contrôlées. Le catalogue se reconstruit ensuite hors ligne. Le rejeu a reproduit les quatre empreintes Parquet météo et les 115 fichiers du manifeste initial ont été revérifiés. [Preuves de recette](../../reports/phase02/weather_20261211.json)

```sql
SELECT station, model_name, available_at, valid_at, temperature_2m
FROM forecast_as_of(TIMESTAMPTZ '2026-12-10 21:43:00+00')
WHERE station = 'NEU'
ORDER BY valid_at;
```

La qualification de ce lot porte sur les historiques locaux de MétéoSuisse et la capture prospective Open-Meteo. L’actualisation incrémentale STAC et la qualification des anciens runs de prévision restent ouvertes. La charge électrique suisse et sa prévision J−1 sont traitées dans le lot ENTSO-E ci-dessous.

## Charge suisse ENTSO-E — collecte du 11 décembre 2026

Les séries concernent la zone suisse `10YCH-SWISSGRIDZ`. Le produit A65/A16 décrit la charge réalisée et A65/A01 la prévision day-ahead. Les deux portent sur une **puissance en MW**. Pour obtenir une énergie en MWh, multiplier par la durée de l’intervalle en heures. Les données cantonales de Swissgrid et le portefeuille simulé ont d’autres périmètres.

La collecte borne les fenêtres à minuit Europe/Zurich et envoie les bornes en UTC. Les reçus locaux conservent les paramètres métier, l’empreinte du XML et la date de réception. Le token sert uniquement à la requête HTTPS vers le service officiel. Chaque livraison dispose d’un répertoire privé immuable sous `data/raw/entsoe/load/`. Les versions Parquet restent sous `data/processed/entsoe/load/`. Les droits de transfert doivent être qualifiés avant diffusion.

| Objet DuckDB | Utilisation |
|---|---|
| `entsoe_load_versions` | Toutes les captures avec mRID du document et de la série, numéro de révision du document, date de création, fenêtre, résolution, position et valeur XML, empreinte et heure de réception. |
| `entsoe_actual_load`, `entsoe_day_ahead_load` | Dernière capture locale de chaque fenêtre de livraison. Une collecte plus récente prévaut dans sa fenêtre, y compris si des valeurs en sont absentes. |
| `entsoe_load_as_of(instant)` | Versions accessibles au collecteur à la date indiquée, pour une analyse rétrospective. |
| `entsoe_day_ahead_as_of(instant)` | Prévisions déjà reçues à cet instant et dont la livraison n’a pas commencé avant cet instant. Une extraction historique effectuée aujourd’hui ne constitue pas un historique point-in-time. |

Pour une courbe A03, le point de changement détermine la valeur du bloc jusqu’au point suivant ou à la fin de la période XML. La table conserve la position native et la position de chaque créneau. La reconstruction s’arrête aux limites du bloc et de la période. Les trous entre périodes et les positions absentes d’une courbe A01 restent absents. Une série nouvellement reçue dont l’unité, le produit ou la zone diffère est refusée par la transformation. [Courbes ENTSO-E](https://transparencyplatform.zendesk.com/hc/en-us/articles/30262342482961-CurveType-A01-vs-CurveType-A03)

### Résultats du lot

Les 30 requêtes historiques ont abouti. Avec deux captures distinctes d’octobre 2026 et une capture de prévision pour le 11 décembre, 33 documents XML sont archivés. Le rejeu de la collecte historique a retrouvé toutes ses fenêtres sans appel réseau. Les vues courantes comptent les intervalles communs à deux captures une seule fois.

| Série | Période civile suisse, bornes incluses | Heures présentes | Heures absentes |
|---|---|---:|---:|
| Charge réalisée | 1er janvier 2015 – 10 décembre 2026 | 104 688 | 0 |
| Prévision day-ahead | 1er janvier 2015 – 11 décembre 2026 | 104 688 | 24 |

Les deux totaux coïncident car la prévision couvre une journée supplémentaire et présente une lacune sur toute la journée suisse du 31 août 2015. Les valeurs sont horaires sur le lot reçu, toutes finies, sans doublon dans la vue courante. Le passage à l’heure d’hiver du 25 octobre 2026 comporte 25 intervalles appariés. Trente créneaux réalisés et onze prévus reprennent la valeur de leur bloc XML A03.

Les historiques ont été récupérés le 11 décembre 2026. Pour la prévision du jour reçue à 08:07:30 UTC, 14 créneaux de livraison avaient encore leur début dans le futur. La requête de disponibilité ne renvoie aucune prévision avant la première réception locale. [Résultats vérifiés](../../reports/phase02/entsoe_load_20261211.json)

### Reprise et vérification

Depuis la racine, la première commande reprend les fenêtres historiques absentes. Pour revisiter un intervalle précis, la deuxième crée une nouvelle capture. Les deux dernières commandes fonctionnent hors ligne.

```bash
.venv/bin/python -m scripts.ingestion.backfill_entsoe_load --start 2015-01-01 --end 2026-12-11
.venv/bin/python -m scripts.ingestion.capture_entsoe_load --product day_ahead --start 2026-12-11 --end 2026-12-12
.venv/bin/python -m scripts.ingestion.build_catalog
.venv/bin/python -m scripts.audit.check_entsoe_load_catalog
```

## Change BNS et BCE — collecte du 11 décembre 2026

| Produit DuckDB | Couverture et convention |
|---|---|
| `snb_fx` | 858 observations mensuelles de janvier 2015 à novembre 2026. Pour l’EUR et l’USD, M0 est la moyenne mensuelle et M1 la fin de mois, exprimées en CHF pour une unité de devise. Deux autres séries donnent les cours à terme USD à trois et six mois en moyenne mensuelle. La date au premier du mois identifie le mois de référence. |
| `snb_fx_dictionary` | Les 54 séries du cube devkum figurent au dictionnaire. Six alimentent la table analytique. Le CSV complet est l’export canonique. Le champ `edition_label` conserve le libellé de publication BNS sans lui attribuer un fuseau non vérifié. |
| `ecb_fx` | Deux cours de référence quotidiens EXR, CHF par EUR et USD par EUR, du 2 janvier 2015 au 10 décembre 2026. Les décimales sources, les indicateurs de statut et de confidentialité et la provenance sont conservés. |
| `ecb_chf_per_usd` | 3 058 taux dérivés. Numérateur CHF/EUR et dénominateur USD/EUR appartiennent à la même date et à la même édition. Les empreintes des parents et leurs indicateurs restent disponibles. |
| `fx_monthly_comparison` | 572 couples BCE/BNS sur 143 mois complets du calendrier audité (janvier 2015 à novembre 2026). Pour l’USD, calculer le taux croisé **chaque jour** avant la moyenne mensuelle. Pour les fins de mois BCE, prendre la dernière publication du mois. La colonne de différence suit la convention BCE moins BNS. |

Les API publiques ont reproduit les 858 valeurs BNS et les 6 110 valeurs BCE communes aux exports, sans changement des statuts et indicateurs de confidentialité BCE. La BCE a ajouté trois jours par devise. Les 3 055 cours croisés déjà audités concordent avec le calcul quotidien. L’écart maximal avec le recalcul mensuel BCE de phase 01 est inférieur à 0,000000000001. Ces tests vérifient la reproduction des calculs. Les niveaux BNS et BCE peuvent différer car les heures de référence et les conventions mensuelles diffèrent. Le repère d’avril 2018 sert à identifier les périodes méthodologiques étudiées. Sa portée doit être vérifiée pour chaque série. [Rapport et empreintes](../../reports/phase02/fx_20261211.json)

Les vues `snb_fx_versions` et `ecb_fx_versions` conservent les exports locaux et les captures API. Les vues courantes utilisent la dernière capture pour sa fenêtre. Les macros `snb_fx_as_of(t)` et `ecb_fx_as_of(t)` utilisent uniquement les captures de ce pipeline reçues au plus tard à l’instant UTC spécifié. La première réception par ce pipeline date du 11 décembre 2026. La date d’observation et l’heure du fixing ne prouvent pas la disponibilité historique. Les fichiers, Parquet et données dérivées restent locaux selon les règles par fournisseur de la [matrice de réutilisation](../05_project_limitations.md).

Depuis la racine, la collecte prend la date UTC du jour comme borne de fin par défaut. La recette du 11 décembre a utilisé les commandes suivantes.

```bash
.venv/bin/python -m scripts.ingestion.capture_fx --end 2026-12-11
.venv/bin/python -m scripts.ingestion.build_catalog
.venv/bin/python -m scripts.audit.check_fx_catalog
```

Le rejeu hors ligne a conservé les quatre Parquet de change à l’identique. Un nouveau mois de comparaison dépend de l’extension du calendrier de publication qualifié.

## Prix de marché de référence OFEN — édition locale couvrant le T3 2026

La vue `ofen_reference_prices` fournit les prix hors TVA en CHF/MWh et les volumes d’injection en MWh pour le photovoltaïque (`pv`), l’hydroélectricité (`wasserkraft`), l’éolien (`windenergie`) et la biomasse (`biomasse`). La clé comprend la fréquence, le début de période civile suisse et la filière. La fin de période est exclusive. Pour agréger les volumes, sélectionner une seule fréquence afin d’éviter de compter deux fois la même injection.

Les 208 couples prix–volume des CSV ont été vérifiés individuellement. Les 156 observations mensuelles couvrent juillet 2023 à septembre 2026 et les 52 observations trimestrielles couvrent le T3 2023 au T3 2026 inclus. Les 48 couples également publiés aux pages 2 à 5 du rapport OFEN du 13 octobre 2026 concordent. Chaque observation conserve le chemin, l’empreinte et le numéro de ligne du CSV. Le libellé de la colonne d’origine se retrouve en insérant le code de filière dans `Price_<filière>_CHF_MWh` ou `Volume_<filière>_MWh`.

La vue `ofen_reference_quarterly_check` rapproche chaque trimestre publié de ses trois mois. Elle calcule le prix mensuel moyen pondéré par le volume, avec un résultat nul au sens SQL si le volume total vaut zéro. Les différences suivent le sens « publié moins recalculé ». Pour 18 couples sur 52, le volume diffère de 1 MWh en valeur absolue. L’écart absolu maximal de prix est de 0,00823 CHF/MWh. Ces écarts sont compatibles avec la précision des données publiées (volumes entiers et prix au centime). Les valeurs trimestrielles officielles sont conservées.

Le rapport décrit une publication trimestrielle, y compris pour les mois. L’heure de disponibilité de chaque édition historique reste inconnue. La colonne `available_at` reste donc vide pour cet historique destiné aux analyses rétrospectives. Les prix et volumes concernent le marché suisse et les installations mesurées de chaque filière. Les produits restent locaux dans l’attente de la qualification des droits de redistribution.

Le catalogue se reconstruit hors ligne avec `.venv/bin/python -m scripts.ingestion.build_catalog`. Pour reproduire le rapprochement des CSV, du PDF et du Parquet, exécuter `.venv/bin/python -m scripts.audit.check_ofen_reference_catalog` avec `pdftotext` (Poppler) disponible. Le rejeu a reproduit la même empreinte Parquet et les 115 bruts du manifeste initial ont été revérifiés. [Rapport de recette](../../reports/phase02/ofen_reference_20261211.json)

## Prix Baseload quotidiens OFEN — 12 décembre 2026

La vue `ofen_baseload_daily` expose le prix spot journalier du produit Base pour le marché suisse de l’électricité, en EUR/MWh. L’OFEN décrit un prix moyen pour une livraison le lendemain. Dans le CSV, `Datum` désigne la date de référence publiée. La clé de cette édition est le couple `geography` (CH) et `period_start`. La fin de période est la date civile suivante, exclusive. Le CSV fournit une seule observation par jour, y compris lors des changements d’heure. [Définition OFEN](https://energiedashboard.admin.ch/preise/strom)

Le rapprochement ligne par ligne avec `ogd106_preise_strom_boerse.csv` confirme 3 627 dates consécutives du 1er janvier 2017 au 6 décembre 2026 inclus, sans doublon ni prix absent. Les six prix négatifs gardent leur signe. L’ancien rapport `temporal_quality.csv` indiquait une fin au 11 décembre et cinq intervalles de deux jours. La lecture ISO stricte de `Datum` reproduit les bornes du contrôle `date_validation.csv` et confirme la continuité sur le brut. Les deux rapports historiques sont conservés.

Chaque ligne conserve le texte du prix, son entier en EUR/MWh, la ligne source, le chemin du CSV et son empreinte. L’heure de première publication des observations historiques reste inconnue (`available_at` nul). Le lot permet une analyse rétrospective locale, au grain journalier. Les droits de redistribution restent à qualifier. La réserve ENTSO-E A44 reste ouverte.

Depuis la racine, reconstruire avec `.venv/bin/python -m scripts.ingestion.build_catalog` puis vérifier avec `.venv/bin/python -m scripts.audit.check_ofen_baseload_catalog`. Le rejeu a reproduit le Parquet à l’identique et les 115 bruts du manifeste initial ont été revérifiés. [Rapport de recette](../../reports/phase02/ofen_baseload_20261212.json)

## Stockage gazier européen OFEN — 12 décembre 2026

La vue `ofen_gas_storage_daily` alimente MKT-06. La clé associe la date de référence publiée (`observation_date`) et la région (`geography`). L’OFEN reprend les stocks déclarés à GIE AGSI, exprimés en TWh sur la base du pouvoir calorifique supérieur et en pourcentage de remplissage. Pour suivre l’UE, sélectionner `geography = 'EU'`. Cet agrégat inclut les pays membres. Les quatre séries nationales permettent de suivre l’Autriche, l’Allemagne, la France et l’Italie individuellement. La part disponible pour la Suisse est inconnue. [Définition OFEN et provenance GIE AGSI](https://energiedashboard.admin.ch/gas/eu-gasspeicher)

Les 29 090 lignes du catalogue ont été rapprochées du CSV, y compris les deux mesures, leurs textes sources, la région et la provenance. Les cinq séries comportent chacune 5 818 jours consécutifs du 1er janvier 2011 au 5 décembre 2026 inclus, sans doublon ni mesure absente. La lecture ISO stricte confirme la date de fin de `date_validation.csv`. Les six sauts apparents du premier rapport `temporal_quality.csv` disparaissent à la lecture des dates ISO du brut.

Le champ `above_100_percent` identifie les 68 taux de remplissage publiés au-dessus de 100 %. L’Autriche en compte 16, l’Allemagne 17, la France 11 et l’Italie 24. Aucun ne concerne l’agrégat UE. Le maximum publié atteint 101,4 % en France. La cause de ces dépassements reste à qualifier. Les stocks décrivent un niveau à une date donnée. Leur somme sur plusieurs jours compterait plusieurs fois le gaz en stock.

Le fichier conserve l’état d’une seule édition. L’heure de première publication de chaque observation historique reste inconnue (`available_at` nul). Le lot est destiné à l’analyse rétrospective locale. Pour le reproduire, exécuter `.venv/bin/python -m scripts.ingestion.build_catalog` puis `.venv/bin/python -m scripts.audit.check_ofen_gas_storage_catalog`. Le rejeu a reproduit la même empreinte Parquet et les 115 fichiers du manifeste initial ont été revérifiés. [Rapport par région](../../reports/phase02/ofen_gas_storage_20261212.json)

## Flux gaziers aux frontières suisses — 12 décembre 2026

La vue `ofen_gas_border_flows_daily` expose huit séries journalières en GWh. La clé associe `observation_date`, `from_country` et `to_country`. Un flux entrant a pour destination CH. La vue `ofen_gas_balance_daily` contient une ligne par date suisse publiée. Le champ `calculated_net_gwh` vaut la somme des entrées moins la somme des sorties et `difference_gwh` vaut le solde publié moins le solde recalculé. Un composant absent rend nul le total qui en dépend. Les valeurs d’origine sont traçables par ligne et colonne du CSV.

Les 11 712 mesures et les 1 464 soldes ont été rapprochés du brut du 1er décembre 2022 au 4 décembre 2026 inclus. Les dates ISO confirment une seule journée absente, le 22 novembre 2026. Aucune valeur n’a été imputée. Sur 813 jours les deux soldes concordent exactement. Sur les 651 autres jours, les écarts atteignent 0,1 ou 0,2 GWh en valeur absolue, compatibles avec la précision au dixième des quantités publiées. Deux flux AT → CH sont négatifs, −0,2 GWh le 15 septembre 2026 et −0,3 GWh le lendemain. Leur cause reste à qualifier. Les soldes suisses négatifs des 28 et 29 juillet 2026 correspondent à des sorties supérieures aux entrées.

L’OFEN précise que les sources quotidiennes peuvent porter sur des flux physiques ou commerciaux et que le tableau de bord les diffuse avec trois jours de décalage. Ce délai indicatif ne date pas la première disponibilité historique de chaque valeur. Le champ `available_at` reste nul. Le solde décrit les échanges nationaux et sert à l’analyse rétrospective locale. L’estimation de la consommation finale exige notamment d’autres informations sur les pertes et les usages du secteur gazier. [Définition et limites OFEN](https://energiedashboard.admin.ch/gas/import)

Depuis la racine, reconstruire avec `.venv/bin/python -m scripts.ingestion.build_catalog` puis vérifier avec `.venv/bin/python -m scripts.audit.check_ofen_gas_flows_catalog`. Le rejeu a reproduit les deux empreintes Parquet. Les 115 bruts du manifeste initial ont été revérifiés. [Rapport de recette](../../reports/phase02/ofen_gas_flows_20261212.json)

## Importations nettes mensuelles de gaz — 12 décembre 2026

La vue `ofen_gas_net_import_monthly` expose les 322 mois de janvier 2000 à octobre 2026 inclus, sans trou, doublon ni valeur absente. La colonne source `Importierte_Energie_GWh` représente l’énergie nette importée par la Suisse pendant le mois civil, en GWh. Chaque valeur conserve le texte du CSV, le numéro de ligne et l’empreinte de l’édition. Le mois commence à `period_start` et se termine à `period_end`, borne exclusive. L’OFEN attribue ses données mensuelles provisoires à l’Association suisse de l’industrie gazière (ASIG/VSG). Le CSV ne précise ni le statut de révision de chaque mois ni son heure de publication. [Notice du tableau de bord OFEN](https://energiedashboard.admin.ch/gas/import)

La vue `ofen_gas_monthly_comparison` additionne les **soldes quotidiens publiés** de `ogd101` pour chaque mois de `ogd111` où tous les jours civils ont exactement un solde renseigné. La colonne `difference_gwh` vaut le chiffre mensuel ASIG moins la somme des soldes quotidiens. Les deux CSV donnent 47 mois comparables, de décembre 2022 à octobre 2026 inclus. La lacune quotidienne du 22 novembre 2026 se situe après la dernière observation mensuelle du lot.

| Mois | Mensuel ASIG (GWh) | Somme quotidienne (GWh) | Écart (GWh) |
|---|---:|---:|---:|
| Février 2023 | 4 001,344 | 3 665,9 | +335,444 |
| Juillet 2025 | 893,336 | 1 278,3 | −384,964 |

Ces deux mois donnent les écarts extrêmes. L’OFEN signale que les sources quotidiennes peuvent mêler flux physiques et commerciaux. La contribution de cette différence de méthode à chaque écart reste inconnue. Les séries gardent leurs valeurs publiées et leur périmètre national. L’heure de disponibilité historique demeure inconnue et l’analyse est rétrospective locale. [Limites décrites par l’OFEN](https://energiedashboard.admin.ch/gas/import)

Pour reproduire le lot, exécuter `.venv/bin/python -m scripts.ingestion.build_catalog` puis `.venv/bin/python -m scripts.audit.check_ofen_gas_monthly_catalog`. Le contrôle compare les 322 observations et les 47 rapprochements aux CSV bruts. Le rejeu a reproduit la même empreinte Parquet et les 115 bruts du manifeste initial ont été revérifiés. [Rapport par mois](../../reports/phase02/ofen_gas_monthly_20261212.json)

## Échanges électriques aux frontières suisses — 12 décembre 2026

La vue `ofen_electricity_border_flows_daily` contient huit séries en GWh par jour. La clé associe `observation_date`, `from_country` et `to_country`. Dans le tableau de bord, les flux physiques horaires d’ENTSO-E sont cumulés par jour et par sens entre la zone de réglage suisse et l’Autriche, l’Allemagne, la France et l’Italie. Le contour de cette zone compte pour les rapprochements avec la production et la consommation territoriales. [Périmètre et source OFEN](https://energiedashboard.admin.ch/strom/import-export)

Les 29 008 flux et 3 626 soldes publiés ont été rapprochés ligne par ligne du brut `ogd107`. Toutes les dates du 1er janvier 2017 au 5 décembre 2026 inclus sont présentes. Chaque mesure conserve la ligne, la colonne, le texte du CSV et l’empreinte de l’édition. Les 23 cellules de flux libellées `-0.00` gardent leur représentation source et valent zéro dans les calculs.

Dans `ofen_electricity_balance_daily`, `calculated_net_gwh` représente les entrées moins les sorties et `difference_gwh` le solde publié moins le solde recalculé. Sur 3 625 jours, l’écart absolu atteint au plus 0,03 GWh. Le **5 décembre 2026**, les entrées atteignent **112,80 GWh** et les sorties **93,57 GWh**, soit **19,23 GWh** nets. La colonne `Nettoimport` de la ligne 3 627 publie **54,73 GWh**, soit un écart de **+35,50 GWh**. L’audit initial utilisait la convention de signe inverse pour son résidu. Avec huit composantes et un solde arrondis au centième le plus proche, l’écart imputable à cet arrondi serait au plus 0,045 GWh. La cause de l’écart reste ouverte. Les deux soldes sont interrogeables pour cette date.

La première disponibilité historique reste inconnue (`available_at` nul). Les résultats sont destinés aux analyses rétrospectives locales. Reconstruire le catalogue avec `.venv/bin/python -m scripts.ingestion.build_catalog`, puis contrôler avec `.venv/bin/python -m scripts.audit.check_ofen_electricity_flows_catalog`. Le rejeu a reproduit les deux empreintes Parquet électriques ainsi que les deux empreintes gazières après mutualisation de la lecture des flux. Les 115 bruts du manifeste initial ont été revérifiés. [Rapport de recette](../../reports/phase02/ofen_electricity_flows_20261212.json)

## Consommation électrique déclarée à Swissgrid — 12 décembre 2026

La vue `ofen_electricity_consumption_daily` contient les 7 182 valeurs entières publiées dans le CSV ogd103 des observations. Chacune des deux séries couvre 3 591 dates consécutives du 1er janvier 2017 au 31 octobre 2026. La consommation nationale publiée inclut le pompage et les pertes de réseau. La consommation finale porte sur l’énergie consommée par les utilisateurs finaux. L’OFEN décrit ces données comme des déclarations à Swissgrid susceptibles de corrections ultérieures. Le CSV fournit une date de référence, un libellé et une valeur en GWh. La vue conserve le texte, la ligne, la colonne et l’empreinte du brut. La première disponibilité historique reste inconnue. [Définitions OFEN](https://energiedashboard.admin.ch/strom)

La vue `ofen_consumption_swissgrid_comparison` rapproche la consommation nationale de C3 (énergie totale consommée dans le bloc de réglage suisse) et la consommation finale de C1 (énergie des utilisateurs finaux du même bloc). Elle somme les énergies en kWh des quarts d’heure entre deux minuits de Zurich, selon le début normalisé de chaque intervalle, puis divise par un million pour obtenir des GWh. Elle exige une seule mesure finie par créneau pour la série comparée. Les 3 591 journées sont complètes, dont 10 journées de 92 quarts d’heure et 10 de 100. Les écarts suivent le sens OFEN moins Swissgrid.

| Série | Jours à ±0,5 GWh sur 3 591 | Plus grand écart absolu, le 31 octobre 2026 |
|---|---:|---|
| Nationale, C3 | 1 810 | 153 GWh OFEN et 161,037 GWh Swissgrid, soit −8,037 GWh |
| Finale, C1 | 2 433 | 136 GWh OFEN et 143,533 GWh Swissgrid, soit −7,533 GWh |

Le CSV ne précise pas le fuseau d’agrégation de ses dates. Le contrôle a aussi additionné les quarts d’heure entre deux minuits UTC sur les **3 590 dates complètes dans les deux fuseaux**. Avec le jour UTC, 3 533 totaux nationaux et 3 539 totaux finaux se trouvent à ±0,5 GWh des valeurs OFEN. Avec le jour suisse, ces nombres sont respectivement de 1 810 et 2 433 sur les mêmes dates. La dernière journée UTC déborde du millésime Swissgrid disponible et est exclue de ce diagnostic. Le meilleur accord en UTC justifie de vérifier la convention auprès du producteur. La vue opérationnelle de comparaison garde le jour civil suisse explicite pour les analyses rétrospectives.

Reproduire le lot avec `.venv/bin/python -m scripts.ingestion.build_catalog`, puis `.venv/bin/python -m scripts.audit.check_ofen_consumption_catalog`. Le contrôle relit le CSV et recalcule indépendamment les totaux depuis les Parquet Swissgrid qualifiés. Le rejeu a reproduit la même empreinte Parquet OFEN et les 115 bruts du manifeste initial ont été revérifiés. [Rapport de comparaison](../../reports/phase02/ofen_consumption_20261212.json)

## Estimations et prévisions de demande OFEN — 13 décembre 2026

Deux vues locales distinctes préservent les périmètres : `ofen_national_consumption_estimated` contient 97 estimations nationales du 1er décembre 2026 au 7 mars 2027 ; `ofen_final_consumption_forecast` contient 4 689 valeurs (Min, Mittel, Max) pour 1 563 dates du 1er septembre 2022 au 11 décembre 2026. Les dates cibles sont consécutives, les valeurs entières non négatives et les bornes ordonnées. Chaque cellule garde son texte, sa ligne et sa colonne, le chemin et l’empreinte du brut.

`target_date` désigne la date cible publiée sans lui attribuer une heure ou un fuseau non documenté. `issued_at` et `available_at` restent nuls. Les colonnes Min/Max sont des bornes publiées dont la méthode et le niveau de confiance restent à qualifier. Aucune couverture probabiliste ni performance opérationnelle historique n’est déduite de ce lot. L’estimation nationale ne constitue pas une observation de consommation finale.

Reproduire uniquement ce lot avec `.venv/bin/python -m scripts.audit.check_ofen_demand_outlook`. La commande réconcilie toutes les cellules avec les deux bruts audités, vérifie les empreintes et le rejeu, puis active uniquement les deux nouvelles vues en transaction. La construction globale les inclut aussi. Sept tests ciblés réussis (nouveau lot, consommation observée et ingestion de phase 02). [Rapport](../../reports/phase02/ofen_demand_outlook_20261213.json)

## Derniers lots — 13 décembre 2026

La production électrique publiée OFEN est intégrée dans `ofen_electricity_production_published` : 26 208 lignes, six filières et 4 368 dates chacune, du 01.01.2015 au 16.12.2026. Les 11 valeurs absentes de `Speicherkraft` restent nulles. Les 42 lignes postérieures au repère d’audit du 09.12.2026 sont signalées ; ce repère est fixé et reproductible. La nature observée/estimée des valeurs n’est pas présumée, même pour les dates passées. La disponibilité historique demeure inconnue.

Les deux éditions World Bank restent séparées : 68 904 cellules mensuelles pour 1960–2025 et 69 861 cellules jusqu’à novembre 2026, soit 87 séries par édition. La seconde est activée dans `world_bank_monthly`. Les unités sources restent attachées aux séries et aucune conversion en prix TTF homogène n’est inférée. La réconciliation a identifié quatre erreurs `#VALUE!` sur la série « Rice, Thai 25% », aux cellules AH350, AH360, AH372 et AH584 de l’édition récente. Ces cellules sont nulles au sens numérique avec `source_error=true` et le texte d’erreur conservé. Elles ne concernent pas les onze séries énergétiques candidates. La lecture initiale avec Calamine ne les distinguait pas des cellules vides ; les nouveaux lots Excel utilisent openpyxl pour conserver ces marqueurs et leurs types.

OFS fournit aussi 3 861 indices (27 séries × 143 mois), 260 poids et 899 contributions. Les éditions, bases et grains restent distincts. Chaque cellule est relue depuis son classeur ; les poids absents et les contributions futures non renseignées ne sont pas remplacés par zéro.

Le staging complémentaire couvre 75 fichiers : 17 tableaux et 58 PDF. Il conserve 3 894 233 lignes tabulaires et 604 pages, dont les 110 pages des 29 grilles tarifaires. Valeurs, types Excel, feuilles, lignes et empreintes sont conservés. Une ligne Excel comporte toutes les colonnes déclarées, y compris les zones de mise en forme ; elle ne représente pas nécessairement une observation métier. Les pages sont consultables localement, sans date d’effet inférée. Les formules et la mise en page originale restent dans les bruts.

Les vues Pronovo exposent les 3 862 132 enregistrements des quatre cohortes GO sans dédoublonnage par contenu, les 8 844 couples fournisseur–année (2012–2025) et leurs indicateurs. Les quantités sont des décimaux exacts ; les signes des corrections restent présents. La date d’évaluation est lue dans chaque export. Les heures de transaction n’ont pas de fuseau qualifié. Les référentiels environnementaux ambigus restent séparés en staging. Les trois exports Investing sont consultables dans une vue locale dédiée et ne sont pas promus en prix applicatifs.

## Critères et périmètre de livraison

| Lot | Critère de livraison |
|---|---|
| Demande et météo (03, 04, 08, 09) | Conserver observations et prévisions séparément, vérifier unité et couverture par station ou zone, archiver les exécutions météo et leurs disponibilités. Swissgrid et les produits météo ci-dessus sont disponibles. Les vues ENTSO-E distinguent réalisé, prévision et état connu à une date donnée. |
| Marchés et change (05–07, 11–14) | Le change BNS/BCE, les références OFEN par filière, le Baseload suisse, le stockage gazier européen, les flux gaziers frontaliers, les importations nettes mensuelles de gaz et les échanges électriques quotidiens sont livrés. L’écart de bilan électrique du 5 décembre 2026 est documenté. Les cours A44 restent sous réserve et les exports Investing confinés au stockage local. |
| Documentation, tarifs et certificats (01, 02, 10) | Pages et cellules traçables, dates d’effet inconnues laissées nulles, millésimes et signes conservés. Les vues Pronovo et les archives documentaires sont disponibles localement. |
| Statistiques OFS (15) | Prix, indices, poids et contributions disponibles avec leurs propres clés et éditions. Les autres cellules sont archivées ; une nouvelle édition exige une qualification avant promotion. |
| Recette transversale | Pour chaque produit retenu, prouver intégrité du brut, rejeu, unicité, unités, traitement des absences et règle de disponibilité. Documenter les sources différées et les impacts métier avant validation globale. |

Les 40 tests couvrent notamment les changements d’heure, interruptions, écritures concurrentes, révisions, archives altérées, coordonnées Excel, erreurs de cellules, codes pays et corrections signées. La recette transversale et le [rapport global](PHASE_02_COMPLETION_REPORT.md) précisent la clôture technique. Les [réserves d’exploitation](PHASE_02_REMAINING.md) conditionnent les travaux suivants. Aucun démarrage de phase 03, commit ou push.
