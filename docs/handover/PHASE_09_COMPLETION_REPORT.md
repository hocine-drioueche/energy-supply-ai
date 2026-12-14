# Clôture technique de phase 09 — 14 décembre 2026

La phase 09 « API et MCP » est terminée techniquement, avec les [réserves](PHASE_09_REMAINING.md), conformément au [protocole](PHASE_09_STATE.md). Le propriétaire valide la clôture avec réserves en répondant « ok je valide » à la demande de publication et de passage en phase 10. La phase 08 a été publiée sur `origin/main` dans `3ca17e4`, comme demandé. Aucun commit/push de phase 09 ni passage en phase 10 effectué ; huit modules et 69 exigences conservés.

## Livrables

Le [guide API/MCP](../13_api_mcp.md) décrit le lancement, les contrats et la reproduction. L’API FastAPI expose huit chemins OpenAPI : santé, catalogue, politique, requête paginée, trois résumés métier et export CSV/Excel. Le serveur FastMCP expose cinq outils et deux ressources JSON fixes par stdio. Les deux interfaces utilisent un service commun de lecture/calcul et le contrat de preuves épinglées du dashboard.

Les filtres sont fermés, les périodes civiles inclusives, les pages limitées à 500 lignes et les corps à 16 Kio. Les exports contiennent toute la sélection, au plus 10 000 lignes ; les exports vides et paramètres de pagination sur l’export sont refusés. Les réponses et exports conservent les unités, périmètres, limites, empreintes et enregistrements source. Les absences restent absentes et les textes dangereux pour un tableur sont neutralisés.

Les résumés séparent les positions longues/courtes fictives de 2025, calculent les scores rétrospectifs CH/NE 2025 d’un seul modèle/horizon et restituent les GO fictives 2027 sans report d’excédent trimestriel. Les comptes des populations incomplètes sont explicites. Aucun SQL arbitraire, chemin utilisateur, transaction, nomination, écriture métier ou notification n’est exposé.

Chaque appel métier possède un identifiant relié à un événement local : UTC, transport, opération, statut, preuves et comptes. Les entrées brutes, filtres bruts, en-têtes et secrets ne sont pas journalisés. Si le journal échoue, l’appel est suspendu. API sur 127.0.0.1, contrôles d’hôte/origine et MCP stdio ; aucune exposition publique ou authentification multiutilisateur revendiquée. Le serveur MCP ne charge pas `.env` et sa télémétrie est désactivée.

## Preuves finales

| Contrôle | Résultat et preuve locale |
|---|---|
| Sources et pagination | [Recette finale](../../reports/phase09/20261214T200453894743Z/report.json) : vingt tables, cinq lots, vingt-cinq empreintes de preuves ; 13 264 enregistrements comparés aux CSV natifs par 108 pages sur chacune des interfaces REST et MCP. Ordre, textes et identités conservés. |
| Exports | Quarante exports complets obtenus par REST ; 314 015 cellules vérifiées dans chaque format contre les textes source, contexte Excel et empreinte CSV contrôlés. |
| Calculs indépendants | Huit fenêtres de positions de quatre stratégies ; dix-huit groupes de prévision, MAE/RMSE/biais/WAPE/couverture recalculés ; cinq scénarios GO et sommes trimestrielles rapprochés. Résultats REST/MCP identiques. |
| Transport réel | Les cinq outils et deux ressources sont appelés par un sous-processus MCP stdio ; santé et bilan GO vérifiés sur un serveur HTTP temporaire lié à 127.0.0.1. Neuf appels reliés à leurs traces ; processus arrêtés après contrôle. [Résultats stdio](../../reports/phase09/20261214T200453894743Z/stdio_results.json) · [Résultats HTTP](../../reports/phase09/20261214T200453894743Z/http_results.json). |
| Rejeu | [Recette de rejeu](../../reports/phase09/20261214T200707539786Z/report.json) : **67 artefacts identiques**, dont quarante exports, vingt sélections JSON, schéma OpenAPI, descriptions MCP et résultats canoniques. Sources, code, versions enregistrées et comptes identiques. UUID, temps et journaux techniques exclus de cette comparaison. |
| Tests | [Journal final](../../reports/phase09/validation/20261214T200654200085Z/tests.log) : **154 tests réussis**, dont seize nouveaux. Refus d’accès/intégrité, limites et dates, filtres, absences, export vide/volumineux, journal défaillant/concurrent, erreurs sans entrées brutes, découverte/outils/ressources MCP. Dépendances contrôlées avec `pip check`, sans conflit. |

Les 320 appels nominaux de la recette en mémoire sont journalisés dans son dossier ; les neuf événements des transports réels y sont copiés depuis le journal partagé. Les premières recettes restent conservées : la preuve finale ci-dessus inclut aussi le refus d’export vide pour éviter un CSV sans contexte. Les communications entre threads de TestClient se bloquent dans le sandbox, même sur une application FastAPI vide ; les contrôles REST/MCP et socket ont donc été exécutés hors sandbox avec autorisation. Aucun appel à un service LLM ni système métier réel.

## Couverture M08 à ce stade

| Exigence | Réalisation de phase 09 |
|---|---|
| AI-04 | Outils et ressources MCP découverts et appelés en mémoire et par stdio réel ; aucune connexion externe installée automatiquement. |
| AI-05 | Fonctions de lecture/calcul et exports accessibles via API REST typée et documentée par OpenAPI. |
| AI-08 | Citations structurées des résultats d’outils : lots, tables, filtres, plages d’enregistrements, empreintes, unités et limites. Pas encore de réponse rédigée par un agent. |
| AI-09 | Identifiants d’appels, statuts et preuves journalisés localement ; pas encore de traçage de conversations ou d’orchestration d’agents. |
| AI-10 | Actions métier sensibles absentes des interfaces ; le contrôle humain reste requis hors interface, sans workflow d’approbation de production livré. |

Les autres exigences AI restent destinées à la phase 10 ; aucun LLM, RAG ou agent n’est livré ici. Aucun modèle n’est promu, aucun brut ni rapport antérieur n’est remplacé. Les données et exports restent locaux sous `reports/phase09/`, exclus de Git. Aucune cotation Investing utilisée.

## Reproduction

```bash
.venv/bin/python -m app.api
.venv/bin/python -m app.mcp_server
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase09
.venv/bin/python -m scripts.audit.check_phase09 --replay reports/phase09/20261214T200453894743Z
```

Lancer les serveurs séparément ; le serveur stdio attend un client MCP, comme décrit dans le guide. Chaque recette crée un nouveau dossier UTC. Le propriétaire autorise ensuite la publication de phase 09 et la réalisation de phase 10. La publication de phase 10 et le passage en phase 11 restent soumis à une nouvelle validation explicite.
