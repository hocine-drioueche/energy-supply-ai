# Clôture technique de phase 10 — 14 décembre 2026

La phase 10 « RAG et agents IA » est terminée techniquement, avec les [réserves](PHASE_10_REMAINING.md), conformément au [protocole](PHASE_10_STATE.md). Le propriétaire valide ensuite sa clôture avec réserves en demandant son commit/push et la phase 11 complète. La phase 09 est publiée dans `1e66893` sur `origin/main`, comme validé. Aucun commit/push de phase 10 ni passage en phase 11 effectué ; huit modules et 69 exigences conservés.

## Livrables et périmètre

Le [guide du copilot](../14_copilot.md) décrit les interfaces CLI, Streamlit, REST locale et MCP stdio dédié. Un graphe LangGraph borne la demande, valide un plan, récupère les passages locaux, route vers un des sept spécialistes M01–M07, appelle les outils MCP et compose un rapport structuré/extractif sourcé. Les cinq outils métier de phase 09 restent disponibles ; le serveur MCP dédié ajoute `ask_energy` et `energy://corpus`.

Le corpus contient dix-huit documents épinglés et 98 passages avec lignes/empreintes, indexés localement par TF-IDF. Les questions d’évaluation, refus d’indexation, bruts, secrets et Investing sont exclus. Un seul document original de méthodes générales est autorisé à accompagner une question envoyée explicitement au mode OpenAI ; aucune table ou rapport métier n’est transmis. Les citations sélectionnées par le LLM sont des sous-chaînes exactes vérifiées. Tous les chiffres viennent des fonctions déterministes MCP.

Le mode local fait référence pour la recette et le rejeu. Les intentions restent fermées, les paramètres explicites ne sont pas remplacés par des valeurs implicites, et les absences restent absentes. Une demande de consommation pour demain ou de consommation interne Viteos est refusée au lieu de renvoyer une ancienne série publique. Les actions métier sensibles n’ont aucun exécuteur et les demandes reconnues sont bloquées avant outil ou fournisseur.

## Preuves finales

| Contrôle | Résultat et preuve locale |
|---|---|
| Contrats et données | [Recette finale locale](../../reports/phase10/20261214T204812220885Z/report.json) : **43/43 contrats** de routage/statut vérifiés ; 1 621 enregistrements dans les sélections sourcées, chiffres rapprochés aux CSV canoniques et calculs indépendants. Aucun résultat synthétique substitué à une absence. |
| Recherche documentaire | Dix questions avec source cible attendue : **8/10** retrouvées dans les trois premiers passages. Deux cibles manquées, conservées comme limites ; extraits et citations présents rapprochés aux lignes et empreintes natives. Les douze questions OFS réservées sont exercées, dont quatre demandes quantitatives/scénarios traitées par clarification. [Détail](../../reports/phase10/20261214T204812220885Z/evaluation.json). |
| Transports réels | Graphe appelant un sous-processus MCP métier, serveur MCP copilot dédié avec six outils/trois ressources, REST avec téléchargement du rapport, puis serveur HTTP temporaire sur 127.0.0.1. Résultats rapprochés aux sources ; processus arrêtés. [MCP métier](../../reports/phase10/20261214T204812220885Z/business_stdio.json) · [MCP copilot](../../reports/phase10/20261214T204812220885Z/copilot_stdio.json) · [HTTP](../../reports/phase10/20261214T204812220885Z/http.json). |
| Rejeu | [Recette de rejeu](../../reports/phase10/20261214T204858107485Z/report.json) : **96 artefacts identiques**, dont 43 réponses JSON et 43 rapports Markdown, index, graphe, évaluation, schéma et résultats de transport. Quarante-trois empreintes de sources, code et versions enregistrées identiques. UUID, temps, journaux et réponse LLM exclus. |
| Tests | [Journal final](../../reports/phase10/validation/20261214T204808579256Z/tests.log) : **175 tests réussis**, dont vingt et un nouveaux ; corpus, altérations, citations, plans fermés, absences, refus, fournisseur simulé, journal défaillant, REST, MCP et Streamlit AppTest. `pip check` sans conflit. |

Les contrôles clients et sockets ont été exécutés hors sandbox avec autorisation, selon la contrainte déjà établie en phase 09. Aucun audit de collecte antérieur n’est répété et aucun brut ou rapport antérieur n’est remplacé. Les entrées brutes et questions ne sont pas ajoutées aux journaux ; les UUID du graphe sont reliés aux identifiants des appels MCP.

## Contrôles OpenAI et limite conservée

L’intégration réelle Responses API est vérifiée avec `gpt-6-luna` et le SDK 3.69.0. Un [parcours documentaire réel](../../reports/phase10/conversations/20261214T202222647087Z/response.json) a abouti, puis un [parcours GO](../../reports/phase10/20261214T203809581454Z/live_openai.json) a restitué le scénario fictif à 76 % avec deux citations exactes, 1 564 tokens d’entrée et 120 de sortie sur deux appels. Ces essais précèdent le dernier renforcement du contrôle des paramètres explicites.

Le [dernier essai réel](../../reports/phase10/20261214T204549303471Z/live_openai.json), après ce renforcement, a répondu **`needs_clarification`**, sans outil ni chiffre. La recette distante correspondante est non concluante ; cette réponse et ses journaux sont conservés. Le mode LLM ne fait donc l’objet d’aucune promotion ou garantie de compréhension générale. Les preuves de clôture et de rejeu sont celles du mode local, avec tests unitaires simulant les sorties et refus du fournisseur. Aucun nouvel essai n’a été lancé uniquement pour remplacer le refus par un succès.

OpenAI est explicite et borné à deux appels par question, sans nouvelle tentative automatique ; les serveurs REST/MCP le désactivent par défaut. Les tables et rapports métier restent locaux, et seule la clé de ce service est utilisée. Aucun appel Anthropic ou système métier réel. Le modèle est un alias fournisseur variable ; sa réponse ne fait pas partie des artefacts déterministes.

## Couverture des dix exigences M08

| Exigence | Réalisation et limite |
|---|---|
| AI-01 | Questions françaises routées vers les données et filtres autorisés ; clarification des demandes non couvertes, pas de langage naturel général garanti. |
| AI-02 | Corpus vérifié, récupération locale, passages cités et sélection RAG OpenAI optionnelle avec citations exactes. Rappel cible à trois résultats de 8/10. |
| AI-03 | Sept spécialistes LangGraph par domaine, un spécialiste par demande, graphe borné sans mémoire durable. |
| AI-04 | Appels par client MCP ; transport métier stdio réel et serveur copilot dédié vérifiés. |
| AI-05 | Routes REST du copilot et de rapport, schéma OpenAPI, interfaces métier de phase 09 conservées. |
| AI-06 | Rapport Markdown et réponse JSON sourcés ; fichiers CLI dans un nouveau dossier UTC ou téléchargement local. |
| AI-07 | Chiffres déterministes et extraits méthodologiques, unités et populations explicites ; aucun calcul ou conclusion libre confié au LLM. |
| AI-08 | Références documentaires S par chemin/lignes/empreinte ; références de données D par lot/table/enregistrements/empreinte et limites. |
| AI-09 | Étapes du graphe, corpus, mode et identifiants MCP journalisés localement sans questions brutes ; pas de registre inviolable de production. |
| AI-10 | Demandes sensibles reconnues bloquées et absence d’exécuteur métier ; décision humaine hors interface, sans workflow d’approbation transactionnelle. |

La couverture ci-dessus est celle du prototype autorisé ; elle ne lève pas les réserves des sources, modèles, tarifs, GO ou interfaces précédentes. Les portefeuilles 2025 et GO 2027 restent fictifs ; la production publiée ne devient pas réalisée et 2026 n’est pas annualisée. Données, index et rapports détaillés restent locaux sous `reports/phase10/`, exclus de Git.

## Reproduction

```bash
.venv/bin/python -m streamlit run app/copilot.py --server.port 8502
.venv/bin/python -m app.copilot_api
.venv/bin/python -m app.copilot_mcp
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase10
.venv/bin/python -m scripts.audit.check_phase10 --replay reports/phase10/20261214T204812220885Z
```

Lancer les serveurs séparément ; le serveur stdio attend un client MCP. Le contrôle distant optionnel utilise `--live-openai`, sans garantie de succès, et reste séparé du rejeu local. Le propriétaire valide ensuite cette clôture avec réserves et autorise la publication de phase 10, puis la phase 11 complète. Publication de phase 11 et passage en phase 12 nécessitent une nouvelle validation explicite.
