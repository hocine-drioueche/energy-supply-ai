# Phase 09 — API et MCP

Le 14 décembre 2026, le propriétaire demande le commit/push de phase 08, puis la phase suivante « jusqu’au bout ». La phase 08 est publiée sur `origin/main` dans `3ca17e4`. L’autorisation couvre toute la réalisation locale de phase 09, ses tests et sa recette. Aucun commit/push de phase 09 ni passage en phase 10 n’est autorisé par cette instruction.

## Protocole avant résultats

| Lot | Critère et preuve attendus |
|---|---|
| Service métier | Réutilisation du contrat fermé de phase 08 : vingt tables, cinq lots des phases 03–07, empreintes vérifiées, absences et identités source conservées. Aucune lecture de secrets ni d’Investing. |
| API | FastAPI locale, schéma OpenAPI, catalogue, requêtes typées avec filtres autorisés, dates inclusives et pagination bornée ; export CSV/Excel borné de toute la sélection. Aucun SQL, chemin ou commande arbitraire. |
| Calculs | Résumés déterministes des positions fictives 2025, prévisions rétrospectives 2025 et couvertures GO fictives 2027, avec unités, périodes, hypothèses et citations ; sélection d’un seul univers avant agrégation. |
| MCP | FastMCP via stdio local : découverte, outils de catalogue/requête/résumés, ressources fixes de politique/catalogue ; mêmes fonctions et limites que l’API, annotations de lecture seule. Pas de connexion automatique à un service externe. |
| Traçabilité et contrôle | Identifiant par appel, horodatage UTC, opération, résultat et provenance dans un journal local append-only ; aucune valeur sensible, corps refusé ou en-tête d’authentification enregistré. Les écritures métier, achats, nominations et notifications sont absents des interfaces. |
| Exposition locale | API liée à 127.0.0.1, hôtes et origines contrôlés, corps et pages bornés, erreurs sans chemins absolus ni entrées brutes ; MCP limité au processus local. Aucun déploiement public ni réutilisation de secret d’un autre service. |
| Recette | Tests des filtres, limites, refus, données absentes, agrégats, provenance et journal ; client FastAPI et client MCP, y compris transport stdio réel ; contrôle HTTP si autorisé par l’environnement. Rapprochement indépendant et nouveau lot UTC, rejeu déterministe hors identifiants/temps du journal. |

AI-04 et AI-05 sont livrés comme interfaces locales ; AI-08, AI-09 et AI-10 sont étayés par les citations, la traçabilité et l’absence d’actions métier sensibles. Aucun LLM, RAG, agent autonome, nouveau modèle promu ou certification de conformité. Les huit modules et les 69 exigences restent inchangés. Les réserves des phases 04–08 restent applicables. Tous les bruts et rapports antérieurs sont conservés ; les preuves de phase 09 restent locales et exclues de Git.

## Recette terminée

La [clôture technique](PHASE_09_COMPLETION_REPORT.md) est validée avec réserves par le propriétaire : vingt tables, 108 pages vérifiées sur chaque interface, quarante exports, 67 artefacts identiques au rejeu et 154 tests réussis. Les cinq outils et deux ressources sont également vérifiés par stdio réel ; le serveur HTTP local a été contrôlé puis arrêté. Le [guide](../13_api_mcp.md) et les [réserves](PHASE_09_REMAINING.md) décrivent l’exploitation locale et les limites conservées. Le propriétaire autorise ensuite le commit/push de phase 09 et le passage en phase 10.
