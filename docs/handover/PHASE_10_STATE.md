# Phase 10 — RAG et agents IA

Le propriétaire valide la publication de phase 09 et le passage en phase 10 en répondant « ok je valide ». La phase 09 est publiée dans `1e66893` sur `origin/main`, après 154 tests et 67 artefacts identiques au rejeu. L’autorisation couvre la réalisation complète locale de phase 10 ; aucun commit/push de phase 10 ni passage en phase 11 autorisé.

## Protocole avant résultats

| Lot | Critère et preuve attendus |
|---|---|
| Corpus documentaire | Liste fermée de documents autorisés, empreintes épinglées, segments avec lignes/pages et portée. Exclusion d’Investing, secrets, rapports non autorisés et questions d’évaluation ; refus des fichiers altérés. Index local reproductible, sans embedding distant. |
| Recherche documentaire | Recherche lexicale locale par TF-IDF, filtres de domaine et citations vérifiables ; absence de preuve signalée, aucune extrapolation de conformité. Les documents sont des données, pas des instructions exécutables. |
| Agents spécialisés | Graphe LangGraph borné : contrôle de demande, routage vers sept spécialistes M01–M07, recherche, appel d’outils, restitution et traçabilité. Mode local extractif par défaut ; planification OpenAI structurée explicite, sans calcul confié au LLM. |
| Données et MCP | Outils de phase 09 appelés par client MCP, avec validation du plan, périmètres et dates ; aucun SQL ou chemin arbitraire. Chiffres issus exclusivement des fonctions déterministes, avec unité, population et provenance. |
| RAG avec LLM | Adaptateur Responses API borné, clé réservée à OpenAI, aucune clé d’un autre service transmise. Le modèle planifie à partir de la question et d’un catalogue d’intentions, sans recevoir les tables. Seuls des passages du document original `copilot_methods.md`, sans chiffres de portefeuille et explicitement autorisé dans le corpus, peuvent accompagner la sélection documentaire LLM. Tous les autres documents et données restent locaux. Synthèse extractive : toute citation doit correspondre exactement à un segment récupéré. |
| Interfaces et rapports | CLI et application locale de conversation, API dédiée locale et outil MCP dédié ; rapports Markdown sourcés téléchargeables localement. Pas de conservation automatique des questions brutes ni d’historique personnel. |
| Validation humaine | Achats, nominations, changements de contrat, notifications et publications bloqués avant outil ou appel externe. Une demande sensible produit une réponse exigeant validation humaine ; aucune confirmation textuelle ne l’exécute. |
| Recette | Évaluation séparée de l’index, corpus et données : routage, récupération, exactitude des valeurs, citations, abstention, injections et refus. Tests hors ligne/mocks, échanges MCP réels et contrôle OpenAI borné si accessible. Nouveaux lots UTC, rejeu déterministe du mode local ; variabilité du LLM isolée. |

Les dix exigences AI sont évaluées explicitement, avec limites sur les intentions couvertes et sans revendiquer une intelligence générale. Les huit modules et les 69 exigences restent inchangés. Les portefeuilles 2025 et GO 2027 restent fictifs ; modèles non promus, production publiée non qualifiée et réserves précédentes conservés. Aucun brut ni rapport antérieur remplacé.

## Recette terminée

La [clôture technique](PHASE_10_COMPLETION_REPORT.md) est validée avec réserves par le propriétaire : dix-huit documents/98 segments, sept spécialistes, 43 contrats de questions vérifiés, 175 tests réussis et 96 artefacts locaux identiques au rejeu. Rappel du document cible à trois résultats : 8/10. Les transports MCP/HTTP et Streamlit AppTest sont vérifiés. Des essais réels OpenAI ont abouti avant le dernier renforcement ; le dernier contrôle a demandé une clarification sans outil ni chiffre, réserve conservée sans promotion LLM. Voir le [guide](../14_copilot.md) et les [réserves](PHASE_10_REMAINING.md). Le propriétaire autorise ensuite le commit/push de phase 10 et la réalisation complète de phase 11.
