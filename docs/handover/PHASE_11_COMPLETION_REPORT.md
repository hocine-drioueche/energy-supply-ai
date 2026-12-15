# Clôture technique de phase 11 — 15 décembre 2026

La phase 11 est terminée techniquement et validée par le propriétaire avec ses [réserves](PHASE_11_REMAINING.md). Le 15 décembre 2026, son instruction « ok commit et push » autorise sa publication. La phase 10 est publiée dans `f0bea3f`. Le passage en phase 12 reste soumis à une nouvelle validation. Les huit modules, les 69 exigences et les limites métier sont préservés.

## Livraisons et preuves

| Lot | Résultat vérifié |
|---|---|
| Paquet de service | 45 fichiers sélectionnés : vingt CSV, cinq manifestes, dix-huit documents et deux configurations ; manifeste supplémentaire et identifiant SHA-256 externe. Aucun brut, Investing ou secret. |
| MLflow | SQLite local, 24 expériences et versions JSON dans dix-huit noms de registre ; paramètres courts, métriques 2025 des seules versions gelées, artefacts complets et empreintes relus par l’API MLflow. Aucun alias ni promotion. |
| DVC | Dépôt autonome sans remote, cache copie ; premier espace conservé et nouvel espace restitué depuis le cache. Paquet restauré identique. Pointeur dans `config/service_bundle.json`. |
| Surveillance | Intégrité du paquet et écriture de journal avant les appels ; sondes de vie/disponibilité distinctes, compteurs HTTP et statut de non-promotion. Signaux de phase 04 explicitement rétrospectifs. |
| Journaux | Verrou interprocessus, rotation sans suppression et synchronisation des écritures. Soixante événements concurrents sans perte ni doublon testés ; sauvegarde cohérente et restauration identique des journaux de recette. |
| Livraison | Image Python 3.12 figée par digest, UID/GID 10001, contexte fermé, paquet monté séparément en lecture seule, état distinct et racine en lecture seule. Dépendances locales figées : 211 distributions. |
| Kubernetes | Cluster local Minikube dédié, Kubernetes 1.35 et Calico ; namespace restreint, Service ClusterIP, deux PVC, ressources/probes, pas de token de ServiceAccount. Redémarrage avec journaux conservés ; client autorisé, client interdit, sortie réseau et pod privilégié contrôlés. |
| CI | Workflow GitHub Actions en lecture seule, sans secret ni livraison automatique. Simulation dans une copie sans `data`, `reports`, `models` et `.env` : 142 tests réussis, 48 tests locaux exclus. |

Le [guide d’exploitation](../15_operations.md) donne les commandes, les contrats et les limites. Le protocole initial reste dans [PHASE_11_STATE.md](PHASE_11_STATE.md).

## Recette et rejeu

La [recette finale](../../reports/phase11/20261215T173901950152Z/report.json) rapproche les **13 264 enregistrements des vingt tables** par lecture indépendante des CSV et pagination du runtime. Elle contrôle également le copilot documentaire, le scénario GO à 76 %, le refus d’une action sensible, le refus du mode distant, MLflow, DVC et les journaux. Les restaurations écrivent de nouveaux emplacements.

Le [rejeu](../../reports/phase11/20261215T174011611583Z/report.json) reproduit **trente artefacts identiques**, avec **72 empreintes source**, **122 fichiers de code/configuration** et les versions enregistrées inchangés. UUID, temps, noms des segments et stockages de contrôle SQLite ne font pas partie de cette comparaison ; les journaux restaurés sont comparés octet pour octet dans chaque recette. Aucun réentraînement, modèle exécuté, appel LLM ou stockage distant n’est nécessaire.

Identifiant du paquet : `2120995a389abe0b00144574ecd2f0341cc5d249d5ca7938a22016041fa2140a`.

La [recette Docker](../../reports/phase11/deployment/20261215T173856561103Z/report.json) vérifie HTTP réel dans un conteneur sans réseau, copilot et vingt tables, refus des écritures dans la racine et le paquet, puis redémarrage avec volume de journal conservé. Image : `sha256:ab71ca5981f575d7e84bba8d548bb4353ee82c5494e9732fc0e42558221a5135`. Le conteneur est arrêté ; son volume et une copie des journaux sont conservés.

La [recette Kubernetes](../../reports/phase11/deployment/20261215T173858995949Z/report.json) utilise exclusivement le profil `energy-phase11-20261215` et son kubeconfig local dédié. Les contrôles de réseau portent sur le Service interne, avec Calico actif ; le refus du pod privilégié vient de Pod Security. L’API et ses journaux persistent après remplacement du pod. Une archive de l’état est conservée. Le cluster est arrêté après recette, sans suppression des volumes.

La [suite complète](../../reports/phase11/validation/20261215T174114267977Z/energy-phase11-full-final.log) contient **190 tests réussis**, dont quinze nouveaux ; après correction des permissions du paquet monté, les [quinze tests ciblés](../../reports/phase11/validation/20261215T174114267977Z/energy-phase11-tests-verified.log) passent de nouveau. La [simulation CI sans données privées](../../reports/phase11/validation/20261215T173921084310Z/ci-tests.log) passe avec 142 tests et 26 sous-tests. Le seul avertissement final est une dépréciation SQLAlchemy dans MLflow. Ruff sur le périmètre modifié, `pip check` et `git diff --check` réussissent.

## Incidents corrigés et limites

Trente-trois distributions de l’environnement contenaient des métadonnées ou fichiers vides ; SciPy provoquait également un crash dans BLAS. Les versions existantes ont été restaurées, sans migration des données. Les inventaires et journaux sont conservés dans les preuves locales. L’image Bookworm déjà présente échouait à exécuter Python ; la variante officielle `python:3.12-slim` a été exécutée puis figée par digest. Le problème initial n’est pas assimilé à un échec du code applicatif.

La recette a distingué l’empreinte interne des modèles de celle des fichiers JSON, limité les paramètres MLflow courts pour éviter leur troncature et corrigé le droit de lecture du groupe propriétaire du paquet monté. Les tests dépendant d’anciens fichiers d’audit ont été explicitement exclus de la sélection CI et conservés dans la suite locale complète. Tous les essais et rapports antérieurs sont préservés.

La surveillance retrouve 1 662 fenêtres qualifiées, 61 signaux d’erreur, 679 de sous-couverture, 59 de biais et 87 signaux de dérive sur 90 comparaisons. Il s’agit de fenêtres historiques qui se chevauchent, sans flux courant ni action automatique. Les modèles et le LLM restent non promus. Aucun service cloud, endpoint public, transfert Investing, transaction ou notification externe n’a été créé.
