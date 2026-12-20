# Copilot local — phase 10

Le copilot interroge la documentation et les résultats canoniques existants. Un graphe LangGraph route chaque demande vers un spécialiste données/qualité, prévisions, marchés, court terme, risques, tarifs ou énergie verte. Les calculs passent par les outils MCP de phase 09 ; les réponses citent leurs sources et les passages documentaires.

Le mode local utilise un routage lexical et une restitution extractive. Le mode OpenAI planifie une intention structurée et sélectionne des citations exactes ; il n’écrit pas librement les chiffres ou les conclusions. Les intentions restent bornées et une question ambiguë exige des précisions. Il ne s’agit pas d’un assistant généraliste ni d’une qualification opérationnelle des modèles.

## Utilisation

Depuis la racine du dépôt, avec les lots canoniques présents et les dépendances de `requirements.txt` dans `.venv` :

```bash
.venv/bin/python -m streamlit run app/copilot.py --server.port 8502
```

Ouvrir `http://127.0.0.1:8502`. Le mode local est activé par défaut. Le dernier rapport reste dans la session de l’interface et se télécharge en Markdown ; aucune question brute n’est ajoutée automatiquement aux journaux. Arrêter le serveur avec Ctrl+C.

Exemples pris en charge :

- « Couverture GO du scénario décalage saisonnier en 2027 ».
- « Positions de la stratégie équilibrée du 2025-03-01 au 2025-03-07 ».
- « Prévisions Suisse horizon 1 modèle persistence en 2025 ».
- « VaR à 95 % horizon 31 de la stratégie équilibrée ».
- « Tarifs électriques 2026 ménage simple ».
- « Production photovoltaïque en 2026 ».
- « Pourquoi les modèles de prévision ne sont-ils pas promus ? ».

Une prévision exige la cible, l’horizon et le modèle ; une position exige la stratégie ; un bilan GO exige le scénario. Les dates civiles ISO sont inclusives. Les fenêtres hors couverture produisent une absence explicite, sans zéro inventé. Les requêtes tabulaires du copilot montrent au plus trente lignes, avec total sélectionné et pagination dans le résultat structuré. L’API de phase 09 reste disponible pour parcourir les données entières et exporter une sélection complète.

La CLI produit un nouveau dossier UTC sous `reports/phase10/conversations/`, avec rapport et réponse JSON, sans enregistrer la question brute :

```bash
.venv/bin/python -m app.copilot_cli 'Couverture GO décalage saisonnier en 2027'
.venv/bin/python -m app.copilot_cli 'Pourquoi un déficit GO trimestriel ?' --openai
```

## REST et MCP

```bash
.venv/bin/python -m app.copilot_api
.venv/bin/python -m app.copilot_mcp
```

Lancer les serveurs séparément. L’API écoute sur `127.0.0.1:8010` et conserve les routes de phase 09. Elle ajoute :

| Route | Usage |
|---|---|
| `POST /v1/copilot/ask` | Objet `{"question": "…", "mode": "local"}` ; réponse structurée, preuves et rapport Markdown. |
| `POST /v1/copilot/report` | Même demande ; téléchargement local du rapport Markdown. |
| `GET /v1/copilot/corpus` | Inventaire documentaire et empreinte de configuration, sans question personnelle. |

Le serveur MCP dédié conserve les cinq outils et deux ressources métier. Il ajoute `ask_energy`, avec un objet `request` contenant la question et le mode, ainsi que `energy://corpus`. L’enregistrement dans un client local utilise le même [format stdio que la phase 09](13_api_mcp.md), en remplaçant le module par `app.copilot_mcp`. Aucune connexion externe n’est installée automatiquement.

Les serveurs REST/MCP refusent le mode OpenAI par défaut. Pour l’activer explicitement, lancer leur commande avec `--enable-openai`, puis envoyer `mode: "openai"`. La case correspondante de Streamlit et le drapeau CLI `--openai` constituent également une activation explicite. Aucun mode distant n’est activé par une simple question adressée au mode local.

## Corpus et RAG

`config/copilot_corpus.json` épingle dix-huit documents et leurs domaines. Ils sont segmentés en 98 passages avec chemin, lignes inclusives, empreinte et portée. La recherche TF-IDF est locale et reproductible ; aucun embedding distant, document téléversé ou base vectorielle externe n’est nécessaire. Les documents sont revérifiés avant recherche et citation ; une altération suspend la réponse.

Les métadonnées `rag_indexing_allowed: false`, les questions d’évaluation OFS et les fichiers hors liste sont exclus de l’index. Les 43 cas gelés de `config/copilot_evaluation.json`, dont les douze questions OFS réservées, servent uniquement à la recette. Les bruts, secrets et cotations Investing ne sont jamais indexés.

En mode OpenAI, la question et le catalogue d’intentions sont transmis au modèle `gpt-6-luna` par Responses API avec sortie structurée. Une seconde requête peut lui fournir jusqu’à deux passages du seul document original [copilot_methods.md](knowledge/copilot_methods.md), explicitement autorisé au transfert et dépourvu de chiffres de portefeuille. Tous les autres documents, les tables et les rapports métier restent locaux. Le modèle sélectionne au plus deux citations ; chaque identifiant, longueur et sous-chaîne est revérifié avant restitution. Une citation inventée ou une erreur du fournisseur suspend la réponse, sans remplacement silencieux par un résultat LLM non vérifié.

Le maximum est de deux appels, sans nouvelle tentative automatique, avec limites de sortie respectives de 1 500 et 2 000 tokens et délai de 30 secondes par appel. Seule `OPENAI_API_KEY` est lue pour OpenAI, depuis son environnement ou son entrée dans `.env` ; aucune autre clé n’est exportée. La base API est fixée au service OpenAI. La télémétrie FastMCP/LangSmith est désactivée. `store=False` désactive le stockage de réponse demandé par l’application ; cela ne constitue pas une garantie de rétention nulle chez le fournisseur. Ne saisir ni secret ni cotation restreinte dans une question envoyée au mode distant.

Le choix du modèle et du SDK suit les documentations officielles [OpenAI pour l’intégration](https://developers.openai.com/api/docs/quickstart), [les sorties structurées](https://developers.openai.com/api/docs/guides/structured-outputs) et [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), consultées le 14 décembre 2026. SDK OpenAI 3.69.0 et LangGraph 1.3.3 sont épinglés ; le modèle est un alias fournisseur, sans reproductibilité bit à bit revendiquée.

## Rapports, citations et contrôle humain

Les références `S` pointent vers des extraits et lignes de documents ; les références `D` vers les tables canoniques, leurs enregistrements et empreintes. Les chiffres proviennent du résultat MCP et les explications de passages récupérés. Les résultats structurés conservent les unités, périmètres, populations et limites, avec `grounded_quotes` et le mode de restitution pour les citations sélectionnées par le LLM.

Les positions/budgets sont fictifs en 2025 et les GO en 2027. Les séries CH/NE restent publiques ; les prix spot, tarifs et coûts internes gardent leur nature. Les modèles ne sont pas promus ; la production publiée n’est pas qualifiée comme réalisée et 2026 reste partielle. Aucune conformité réglementaire ou émission physique évitée n’est inférée.

Les demandes d’achat, nomination, changement de contrat, notification ou publication sont bloquées avant outil et appel distant lorsqu’elles sont reconnues ; aucun outil d’exécution métier n’existe, même si le filtrage lexical ne reconnaît pas une formulation. La réponse exige une décision humaine hors interface. Un message « je confirme » n’exécute pas l’action : le copilot n’est pas un système d’approbation de transactions.

Les étapes du graphe sont ajoutées au journal `reports/phase10/traces/events.jsonl`, avec UUID, UTC, mode, corpus, intention, références et identifiant de l’appel MCP. Le journal de phase 09 conserve l’événement outil correspondant. Les questions brutes, extraits complets et secrets ne sont pas journalisés. Si l’écriture du journal échoue, l’appel est suspendu. Le journal local n’est pas inviolable ; aucun historique persistant de conversation ni orchestration non bornée n’est livré.

## Recette et limites mesurées

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase10
.venv/bin/python -m scripts.audit.check_phase10 --live-openai
```

Les deux premières commandes n’appellent pas OpenAI ; ses tests unitaires sont simulés. `--live-openai` effectue un contrôle distant explicite et borné. Chaque recette crée un nouveau lot UTC. `--replay reports/phase10/<lot_UTC>` compare les artefacts locaux en excluant les UUID, temps, journaux et réponse LLM variable. Les clients locaux et sockets peuvent nécessiter une exécution autorisée hors sandbox.

Le contrôle distant peut demander une clarification malgré une formulation déjà traitée auparavant. La recette `--live-openai` reste alors non concluante et conserve sa réponse sans la substituer à un succès. Les essais réels aboutis et le dernier refus sont référencés dans le rapport de clôture ; aucune reproductibilité ni promotion du mode LLM n’est revendiquée.

La recette vérifie 43 contrats de routage/statut et rapproche les données aux CSV canoniques. Le document cible est présent dans les trois premiers résultats pour 8 des 10 questions documentaires mesurées ; cela ne garantit pas la pertinence de toute réponse. Les douze questions OFS sont exercées, mais quatre demandes quantitatives/scénarios non couverts conduisent à une clarification. Il ne s’agit pas d’un benchmark aveugle ou d’une validation générale du raisonnement LLM. Voir la [clôture](handover/PHASE_10_COMPLETION_REPORT.md) et les [réserves](handover/PHASE_10_REMAINING.md).

## Extension courante — 20 décembre 2026

Le service local par défaut utilise désormais le même dépôt vérifié que le Dashboard. Aux vingt tables historiques s’ajoutent douze tables fermées : marchés quotidiens actualisés, météo, monitoring, qualification et fraîcheur. Le [contrat de maintenance](handover/MARKET_COPILOT_FRESHNESS_2026.md) précise les filtres, les sources et les limites. Les anciennes recettes et le paquet historique conservent leur périmètre d’origine ; l’extension ne change pas les performances RAG ou OpenAI mesurées antérieurement.

Questions supplémentaires : « Prévisions météo NEU », « Observations météo NEU du 2026-12-01 au 2026-12-08 », « Monitoring Neuchâtel horizon 1 en 2026 », « Dérive Suisse horizon 7 en 2026 », « Prix spot récent » et « Fraîcheur des données ». Une station météo et une cible/horizon de monitoring doivent être précisés. Les scores canoniques portent sur toute la période disponible ; les sous-périodes ne sont pas ignorées silencieusement. La réponse cite son lot et affiche la fraîcheur de l’édition, distincte de la fenêtre sélectionnée.
