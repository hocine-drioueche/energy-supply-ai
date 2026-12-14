# API et MCP locaux — phase 09

Les interfaces partagent le même service métier déterministe et les vingt tables canoniques du [dashboard](12_dashboard.md). Elles donnent accès aux résultats existants des phases 03–07. Aucun réentraînement, LLM, RAG, transaction, nomination ou notification n’est déclenché. Les huit modules et les 69 exigences restent inchangés.

## Préparation et lancement REST

Depuis la racine du dépôt, avec les lots canoniques présents localement :

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m app.api
```

Le serveur écoute sur `127.0.0.1:8009`. Arrêter avec Ctrl+C. Le schéma OpenAPI se consulte à `http://127.0.0.1:8009/openapi.json`. Aucune interface Swagger utilisant un CDN n’est chargée. Les modèles FastAPI/Pydantic refusent les champs supplémentaires ; les erreurs ne renvoient ni les entrées brutes ni les chemins absolus.

Le clone Git ne contient pas les données et rapports locaux nécessaires. `config/dashboard_sources.json` épingle les cinq lots et leurs manifestes. Chaque lecture vérifie leurs empreintes ; une preuve absente ou altérée suspend l’appel avec HTTP 503. Restaurer les preuves depuis leurs archives, sans modifier la configuration pour contourner ce refus.

| Route | Contrat |
|---|---|
| `GET /health` | Santé du processus et du journal ; les preuves sont vérifiées lors des appels de données. |
| `GET /v1/catalog` | Vingt tables vérifiées, colonnes, unités, périmètres, filtres autorisés et empreintes. |
| `GET /v1/policy` | Limites métier, simulations et validation humaine. |
| `POST /v1/query` | `dataset`, `equals`, `start`, `end`, `offset`, `limit` ; page de 1 à 500 lignes. |
| `POST /v1/metrics/positions` | Une `strategy`, bornes facultatives ; positions fictives de 2025, courts/longs bruts séparés. |
| `POST /v1/metrics/forecast` | `target` CH/NE sous forme `ch`/`ne`, `horizon` entier 1/2/7, `recipe`, bornes facultatives ; scores rétrospectifs de 2025. |
| `POST /v1/metrics/go` | Un `scenario` fictif de 2027 ; bilan annuel et quatre trimestres sans report d’excédent. |
| `POST /v1/exports/csv` ou `/xlsx` | Toute la sélection, sans paramètres de pagination ; 10 000 lignes au maximum. |

Les réponses JSON contiennent `request_id`, `operation`, `result` et `provenance`. Les nombres des tables restent du texte pour conserver les décimales sources ; les absences restent `""`. Les métriques calculées portent leur unité, leur population et les limites de la source. Une sélection vide donne zéro ligne et des métriques absentes, sans imputation. Aucun export vide n’est produit (HTTP 422).

Les dates sont civiles ISO `YYYY-MM-DD`, bornes inclusives. Elles ne constituent pas une preuve de disponibilité opérationnelle à la date d’émission. `equals` accepte uniquement les colonnes annoncées par le catalogue et leurs valeurs source, sous forme de chaînes. Les tables annuelles sans calendrier journalier se filtrent par année, pas par `start`/`end`. Une combinaison valide mais sans observation reste vide.

Exemple REST, sans clé ni service externe :

```bash
.venv/bin/python - <<'PY'
import requests
base_url = 'http://127.0.0.1:8009'
response = requests.post(base_url + '/v1/query', json={
    'dataset': 'positions', 'equals': {'strategy': 'balanced'},
    'start': '2025-03-01', 'end': '2025-03-07', 'limit': 7
}, timeout=10)
response.raise_for_status()
payload = response.json()
print(payload['result']['total_records'])
print(payload['provenance'][0]['table_sha256'])
PY
```

Pour parcourir une sélection entière, reprendre `next_offset` jusqu’à `null`. Les enregistrements ne sont ni triés à nouveau ni agrégés par la requête ; les agrégations passent par les routes de métriques. Les horizons de risque consultables dans `risk` sont les premiers 1/31/365 jours de **2025**, sans VaR journalière roulante. Les stratégies sont des univers distincts.

Les positions ne sont pas agrégées si un nombre requis manque ; la réponse indique la population incomplète. Les scores de prévision utilisent les enregistrements où observation, prévision et bornes sont présents ensemble ; `records`, `scored_records` et `missing_numeric_records` rendent cette restriction visible. La couverture d’intervalle est un ratio, le WAPE un pourcentage. Les modèles restent non promus.

## Provenance et exports

Chaque preuve donne le lot, l’artefact, les empreintes SHA-256 de table/manifeste/configuration, les filtres validés, le périmètre, l’unité et les réserves. `__source_record` numérote les enregistrements source à partir de 1, hors en-tête ; ce n’est pas un numéro de ligne physique pour un CSV multiligne. `source_record_ranges` décrit les plages inclusives de toute la sélection, tandis que les lignes retournées portent leur propre identité de page.

Les exports CSV/Excel réutilisent les protections du dashboard. L’Excel conserve le texte exact et un contexte séparé ; convertir explicitement les colonnes avant calcul. Le CSV neutralise les textes pouvant devenir des formules. Les en-têtes HTTP `X-Request-ID`, `X-Source-SHA256` et `X-Exported-Records` accompagnent le téléchargement. Les exports contiennent toute la sélection ; un `limit` ou `offset` sur cette route est refusé pour éviter un export tronqué. Conserver les fichiers localement, droits de redistribution à confirmer.

## Serveur MCP stdio

Le serveur se lance par un client MCP local avec les arguments suivants, depuis le dépôt :

```json
{
  "command": "/chemin/energy-supply-ai/.venv/bin/python",
  "args": ["-m", "app.mcp_server"],
  "cwd": "/chemin/energy-supply-ai"
}
```

Adapter seulement le chemin local. La syntaxe d’enregistrement dépend du client MCP ; aucune connexion à un assistant externe n’est installée automatiquement. L’exécution manuelle `.venv/bin/python -m app.mcp_server` attend des messages MCP sur stdin ; stdout est réservé au protocole. La télémétrie FastMCP et le chargement automatique de `.env` sont désactivés.

| Outil ou ressource | Usage |
|---|---|
| `list_datasets` | Catalogue vérifié identique à REST. |
| `query_data` | Objet `request` conforme au contrat de `/v1/query`. |
| `position_summary` | Objet `request` conforme aux positions REST. |
| `forecast_summary` | Objet `request` conforme aux scores REST. |
| `go_summary` | Objet `request` conforme au bilan GO REST. |
| `energy://catalog` | Ressource JSON fixe du catalogue. |
| `energy://policy` | Ressource JSON fixe des limites et du contrôle humain. |

Les outils sont annotés en lecture seule, sans action destructive ni accès ouvert à des ressources externes. Le journal est leur seul effet d’écriture local. Les paramètres et fonctions métier sont communs aux deux interfaces. Aucun outil SQL, shell, chemin arbitraire, téléchargement distant ou écriture métier n’est enregistré. Les exports binaires passent par REST ; MCP donne accès aux données et citations JSON.

Exemple de client local sans appel à un LLM :

```bash
.venv/bin/python - <<'PY'
import asyncio
from pathlib import Path
from app.mcp_server import create_server  # configure FastMCP sans .env ni télémétrie
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

async def main():
    root = Path.cwd()
    transport = StdioTransport(command=str(root / '.venv/bin/python'),
        args=['-m', 'app.mcp_server'], cwd=str(root),
        env={'FASTMCP_ENV_FILE': '/dev/null', 'FASTMCP_TELEMETRY_MODE': 'off'})
    async with Client(transport) as client:
        result = await client.call_tool('go_summary', {
            'request': {'scenario': 'seasonal_mismatch'}
        })
        print(result.data['result']['annual'][0]['coverage_pct'])

asyncio.run(main())
PY
```

## Journal et périmètre d’exploitation

Les appels métier et refus passent dans `reports/phase09/traces/events.jsonl`, exclu de Git. Chaque événement comprend un UUID, l’horodatage UTC, le transport, l’opération, le statut, les comptes et les preuves source. Les filtres bruts, lignes de données, chemins demandés, URL, en-têtes et secrets ne sont pas enregistrés. Les paramètres refusés sont remplacés par un code générique. Les appels métier dont le journal ne peut pas être écrit sont suspendus. Les messages techniques d’initialisation/découverte du protocole MCP ne sont pas des appels métier journalisés.

Le journal est ajouté en fin de fichier par l’application, avec permissions locales restrictives. Il ne constitue pas un registre système inviolable ; rotation, rétention, supervision et stockage distant relèvent des phases ultérieures. Les UUID et temps de ce journal sont variables et ne font pas partie des artefacts déterministes de rejeu.

L’API contrôle l’adresse du pair, l’hôte et l’origine ; le corps est limité à 16 Kio. La commande fournie lie le serveur à l’interface locale, désactive les en-têtes de proxy et les journaux d’accès HTTP. Aucune authentification multiutilisateur ni exposition publique n’est livrée. Le service suppose un compte et un poste locaux de confiance ; une mise en réseau nécessitera une conception et une validation supplémentaires. Aucun secret d’un autre service n’est lu ou utilisé.

Les interfaces n’exposent aucune action métier sensible : ni achat, nomination, modification de contrat, notification ou publication. Le contrôle humain de ces actions reste applicable hors interface. L’absence de ces routes ne certifie pas un système complet d’approbation ou d’autorisation de production.

## Recette et références techniques

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase09
```

Chaque recette écrit un nouveau lot UTC sous `reports/phase09/`. Elle compare les pages REST/MCP aux textes source, recalcule les métriques indépendamment, vérifie les cellules exportées, puis démarre un sous-processus MCP stdio et un serveur HTTP local temporaire, arrêtés après contrôle. Les requêtes d’exemple et résultats détaillés restent locaux. L’option `--replay reports/phase09/<lot_UTC>` exige les mêmes sources, code et versions d’exécution ; les résultats canoniques excluent les UUID. Le sandbox de travail peut bloquer les communications entre threads de TestClient et l’ouverture de socket ; ces contrôles requièrent alors une exécution autorisée hors sandbox.

Le [rapport de clôture](handover/PHASE_09_COMPLETION_REPORT.md) référence les preuves finales et les [réserves](handover/PHASE_09_REMAINING.md). Les contrats suivent les documentations officielles de [FastAPI pour les tests](https://fastapi.tiangolo.com/tutorial/testing/), [FastAPI pour les erreurs](https://fastapi.tiangolo.com/tutorial/handling-errors/), [FastMCP pour les outils](https://gofastmcp.com/docs/servers/tools), [le transport local](https://gofastmcp.com/docs/deployment/running-server) et [son client](https://gofastmcp.com/docs/clients/client), consultées le 14 décembre 2026.
