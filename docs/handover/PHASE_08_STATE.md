# Phase 08 — Business Intelligence et dashboard

Le 14 décembre 2026, le propriétaire demande d’abord le commit/push des phases précédentes, puis la phase 08 selon la feuille de route. Les phases 06–07 sont publiées sur `origin/main` dans `e3258ce`, après 127 tests réussis. L’autorisation couvre toute la réalisation locale de phase 08 ; aucun commit/push de phase 08 ni passage en phase 09 autorisé.

## Protocole avant résultats

| Lot | Critère et preuve attendus |
|---|---|
| Contrat de restitution | Lots canoniques des phases 03–07 épinglés par manifeste et empreinte ; liste fermée de tables, lecture seule et refus des fichiers altérés. Aucun accès aux secrets, à Investing ou aux systèmes réels. |
| Dashboard | Application locale Streamlit/Plotly en français : synthèse, qualité/EDM, prévisions, marchés, court terme fictif, portefeuille/risques, tarifs et énergie verte. M08 reste prévu en phases 09–10 ; huit modules et 69 exigences conservés. |
| Filtres et calculs | Périmètres CH/NE, unités, périodes, modèles/horizons, stratégies et scénarios explicites. Pas d’addition d’unités hétérogènes, pas de compensation de positions longues/courtes ni de trimestres GO. Les absences restent absentes et aucune qualification opérationnelle nouvelle. |
| Court terme | Consultation des positions journalières déjà simulées en phase 05 ; demande, couverture, besoin résiduel, position longue/courte. Aucun achat, nomination, alerte externe ou prévision opérationnelle produite. |
| Exports | CSV et Excel locaux portant filtres, périmètre, limites, empreintes et lignes d’origine ; prévention des formules injectées. Export de la sélection entière, aperçu borné à l’écran. Aucun transfert automatique ni lien de téléchargement arbitraire. |
| Recette | Tests des refus, filtres, absences et exports ; navigation et interactions AppTest, puis navigateur si disponible. Contrôle indépendant des lignes et chiffres contre les tables canoniques ; nouvelle sortie horodatée et rejeu identique. Bruts, anciens rapports et catalogue conservés. |

Les séries publiques et résultats rétrospectifs restent dans leur périmètre. Les intervalles de phase 04 restent sous-couvrants et les modèles non promus. Les coûts et volumes du portefeuille, factures et GO restent simulés. Les désaccords tarifaires et limites de production publiée/environnement restent visibles. Les exports de cette phase demeurent locaux sous `reports/phase08/`, exclus de Git. Aucun déploiement public, API/MCP, RAG, nouvel appel LLM ni notification externe.

## Recette terminée

La [clôture technique](PHASE_08_COMPLETION_REPORT.md) est validée avec réserves le 14 décembre 2026 : huit vues, vingt tables, quarante exports identiques au rejeu et 138 tests réussis. Le portefeuille fictif est bien daté de 2025 ; les GO fictives de 2027. Le service local répond en HTTP. L’inspection visuelle dans un navigateur reste à effectuer, aucun navigateur n’étant installé dans cet environnement. Voir le [guide](../12_dashboard.md) et les [réserves](PHASE_08_REMAINING.md). Le propriétaire autorise ensuite le commit/push de phase 08 et la réalisation complète de phase 09.
