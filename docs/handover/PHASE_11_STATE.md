# Phase 11 — MLOps, DevOps et Kubernetes

La phase 11 complète le copilot de phase 10, publié dans `f0bea3f` après 175 tests et 96 artefacts locaux identiques au rejeu. Elle couvre registre, paquet de service, surveillance et livraison locale.

## Protocole avant résultats

| Lot | Critère et preuve attendus |
|---|---|
| Expériences et registre | MLflow local sur SQLite ; versions JSON et scores canoniques de phase 04 vérifiés, provenance, paramètres et métriques tracés. Aucun réentraînement implicite, alias de production ou promotion ; motifs de non-promotion conservés. |
| Données de service | Paquet fermé et vérifié des vingt tables, cinq manifestes et dix-huit documents nécessaires au copilot ; petits identifiants de contenu reproductibles, DVC/cache local sans remote ni transfert des bruts. Investing et secrets exclus de tout contexte d’image ou archive. |
| Surveillance | Intégrité/disponibilité des données, signaux rétrospectifs de phase 04, état de non-promotion, métriques applicatives et sondes distinctes de vie/disponibilité. Absences, sous-couverture et dérives qualifiées, aucune action métier automatique. |
| Journaux et reprise | Rotation bornée sans écrasement des événements, verrouillage des écritures, archives conservées localement et restauration testée. Aucun secret, question brute ou cotation dans les journaux. |
| CI et livraison | Dépendances figées, Ruff/Pytest, fixtures publiques synthétiques pour la CI sans données privées, absence d’appel LLM ou stockage distant automatique. Workflow GitHub Actions en lecture seule ; livraison sous contrôle humain, pas de publication automatique d’image ou déploiement distant. |
| Conteneurs | Image Python non root, contexte fermé, données montées séparément en lecture seule, état distinct et système de fichiers racine en lecture seule. Construction et exécution Docker locales avec contrôle HTTP et intégrité des sources. |
| Kubernetes | Manifestes versionnés : namespace, accès interne, ressources/probes, volumes distincts, droits minimaux et politique réseau. Recette sur un cluster local isolé si l’environnement le permet, sans utiliser le contexte préexistant ; preuve des refus et limites d’application réseau. |
| Recette | Tests de bout en bout local, rapprochement indépendant des paquets et registre, nouvel emplacement UTC, rejeu déterministe des artefacts hors IDs/temps/stockages de contrôle. Journaux et anciens rapports préservés ; clôture et réserves documentées. |

Les huit modules et les 69 exigences restent inchangés. Portefeuilles, factures et GO restent simulés ; les séries publiques conservent leur périmètre. Les modèles et le LLM ne sont pas promus. Aucun service cloud, domaine public, stockage objet distant, transaction ou notification externe n’est provisionné. Aucune clé OpenAI ou Anthropic nécessaire à cette phase ; données et preuves restent locales.

## Résultat au 15 décembre 2026

Phase terminée techniquement : 190 tests réussis, quinze nouveaux ; trente artefacts identiques au rejeu, 24 versions MLflow, restauration DVC et journaux vérifiés. Docker et Kubernetes local/Calico sont testés réellement, puis arrêtés. La simulation CI dans une copie sans données privées passe avec 142 tests. La [clôture](PHASE_11_COMPLETION_REPORT.md), les [réserves](PHASE_11_REMAINING.md) et le [guide](../15_operations.md) précisent les preuves et limites. Le code de phase 11 est publié dans `a8636ac` ; les réserves restent attachées aux résultats.
