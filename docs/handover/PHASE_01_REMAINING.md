# Réserves suivies après la clôture de la phase 01

| Point | État au 10 décembre | Condition de levée et portée |
|---|---|---|
| Prix ENTSO-E Suisse A44 | Réserve technique ouverte, trois accusés HTTP 400 sur les essais ayant reçu une réponse XML. | Avant utilisation du prix ENTSO-E en M03–M05, obtenir des points de prix et confirmer devise, résolution, marché et propriétaire. Consigner ce test avec la fenêtre et la date. |
| Droits | Attribution OFS confirmée pour trois assets. Plusieurs jeux et publications ont des droits non établis. | Avant toute redistribution ou indexation partagée, archiver la notice du produit, examiner les tiers et les exports dérivés. Investing reste local. |
| Temps et révisions | Historiques actuels, millésimes partiels et disponibilités inconnues. | Avant backtest, prouver disponibilité et version à l’origine ou étiqueter explicitement l’analyse rétrospective. |
| Sémantique métier | Identité des contrats TTF, hiérarchie IPC, équivalence entre certaines bases et volumes d’achat Viteos non établis. | Garder les séries séparées, conserver les simulations identifiées et demander une revue métier avant tout rapprochement. |
| Passage de phase | Phase 01 validée par le propriétaire le 10 décembre 2026 avec la réserve A44. | La qualification du prix reste nécessaire avant son utilisation. La phase 02 a démarré le 10 décembre. La réserve A44 reste suivie. |

Au 11 décembre 2026, le lot SRC-07 confirme les agrégats OFEN sur 13 trimestres. La date de publication effective par édition et les droits de redistribution demeurent à établir. Le catalogue conserve les références pour analyse rétrospective locale. [Recette SRC-07](PHASE_02_STATE.md)

Au 12 décembre 2026, le Baseload OFEN (SRC-06) couvre le marché suisse au grain quotidien pour les analyses rétrospectives locales. La disponibilité historique des prix et les droits de redistribution restent à établir. La qualification des points natifs ENTSO-E A44 demeure ouverte. [Recette Baseload](../../reports/phase02/ofen_baseload_20261212.json)

Le même jour, les cinq séries de stockage gazier (SRC-06) ont été réconciliées avec le CSV audité. Les taux supérieurs à 100 % sont traçables par région et par ligne. Leur explication, la disponibilité historique et les droits de redistribution restent à établir. [Recette stockage gazier](../../reports/phase02/ofen_gas_storage_20261212.json)

Le lot ogd101 confirme la lacune du 22 novembre 2026 et deux flux signés AT → CH en septembre 2026. La cause de ces valeurs, la nature physique ou commerciale des mesures individuelles et leur disponibilité historique restent à qualifier. Les produits demeurent locaux. [Recette flux gaziers](../../reports/phase02/ofen_gas_flows_20261212.json)

Les importations nettes mensuelles de gaz ogd111 et les sommes quotidiennes ogd101 divergent sur les 47 mois communs complets. La cause précise des écarts et les révisions historiques restent à documenter. Les deux sources sont consultables séparément pour les analyses rétrospectives locales. [Rapprochement par mois](../../reports/phase02/ofen_gas_monthly_20261212.json)

Pour les échanges électriques ogd107 du 5 décembre 2026, le solde publié est supérieur de 35,50 GWh au solde des huit flux. Une autre édition datée ou une explication du fournisseur est nécessaire pour attribuer cet écart. La date de disponibilité historique et les droits de redistribution restent à qualifier. [Recette des échanges électriques](../../reports/phase02/ofen_electricity_flows_20261212.json)

La convention horaire des dates publiées dans ogd103 (consommation observée) reste ouverte. La comparaison des jours de Zurich et des jours UTC montre une sensibilité importante aux bornes d’agrégation. Les millésimes des déclarations et l’heure de première disponibilité restent également à qualifier avant un usage prédictif. [Recette consommation](../../reports/phase02/ofen_consumption_20261212.json)
