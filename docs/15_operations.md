# Exploitation locale, MLOps et livraison

La phase 11 conserve les huit modules et les 69 exigences. Les données de portefeuille, factures et GO sont simulées ; les séries publiques CH/NE restent dans leur périmètre. Aucun modèle, intervalle ou mode LLM n’est promu. Le registre et la surveillance documentent les résultats rétrospectifs de phase 04 ; ils ne constituent pas une prévision opérationnelle.

## Données et registre

`scripts.operations.bundle` sélectionne exclusivement les vingt CSV du contrat de restitution, leurs cinq manifestes, les dix-huit documents du corpus et deux configurations : 45 fichiers, plus le manifeste du paquet. Chaque octet est vérifié par SHA-256, ainsi que l’identifiant externe du manifeste. Tout ajout, absence, modification ou lien symbolique est refusé. L’identifiant approuvé est dans `config/service_bundle.json`. Les fichiers Investing, les bruts, `.env`, les rapports complets et les modèles exécutables sont absents du paquet de service et du contexte d’image.

```bash
.venv/bin/python -m scripts.operations.bundle --destination reports/phase11/bundles
```

Le paquet reste **strictement local** : les droits de redistribution ne sont pas établis. La recette crée un dépôt DVC autonome avec `--no-scm`, un cache en mode copie et aucun remote. Elle préserve le premier espace de travail, puis restaure un nouvel espace depuis le cache. Le pointeur DVC et les SHA-256 sont conservés ; aucune commande de push ou stockage distant n’est configurée.

L’import MLflow utilise un SQLite et un répertoire d’artefacts propres à chaque recette. Les 18 versions gelées et six candidats de réentraînement de phase 04 deviennent 24 expériences et 24 versions, réparties entre 18 noms. Les scores du test 2025 concernent exclusivement les versions gelées ; aucun score futur n’est attribué aux candidats. Paramètres courts, sélection, limites et empreintes sont enregistrés ; les descripteurs JSON complets restent des artefacts, sans désérialisation ni entraînement. L’empreinte interne du modèle et celle du fichier enveloppe sont distinctes et rapprochées. Il n’existe aucun alias de production ni action automatique de promotion.

## Runtime et surveillance

```bash
.venv/bin/python -m scripts.operations.runtime \
  --bundle reports/phase11/bundles/53759d6eaab6bf76d3c3f1c231537de738848ef481f806d300eee9c221498c42 \
  --bundle-id 53759d6eaab6bf76d3c3f1c231537de738848ef481f806d300eee9c221498c42 \
  --state reports/runtime/phase11-service
```

Le service écoute par défaut sur `127.0.0.1:8011`, sans journal HTTP des entrées et sans mode OpenAI activable. REST et copilot utilisent les mêmes contrats qu’en phases 09–10. `GET /livez` vérifie la vie du processus ; `GET /readyz` exige l’intégrité du paquet et l’écriture du journal de contrôle. Toute autre requête exige également ce contrôle. Un refus métier d’écriture du journal suspend l’appel. Les erreurs ne restituent ni entrée brute ni secret.

`GET /metrics` expose les compteurs HTTP par statut et `energy_model_promoted 0`, sans texte de question ni filtre. Les compteurs repartent à zéro au redémarrage ; les journaux persistent séparément. Chaque journal utilise un verrou interprocessus stable, des segments d’au plus 1 Mio, des écritures synchronisées et des archives conservées. Aucune rétention par suppression n’est appliquée : il faut surveiller l’espace disque. L’archive cohérente se fait sous verrou ; sa restauration exige un nouvel emplacement et des empreintes intactes. Il ne s’agit pas d’une garantie d’inviolabilité système.

La surveillance historique couvre janvier–octobre 2026 : 1 824 fenêtres, dont 1 662 qualifiées ; 61 signaux d’erreur, 679 de sous-couverture, 59 de biais et 87 signaux de dérive sur 90 comparaisons de caractéristiques. Les fenêtres se chevauchent ; ces comptes ne sont ni des incidents indépendants ni un test séquentiel avec contrôle des fausses alertes. Aucun flux courant, SLA de fraîcheur, notification ou réentraînement automatique n’est créé.

## Conteneur et Kubernetes

```bash
.venv/bin/python -m scripts.operations.delivery --destination build/phase11/context
docker build --pull=false -t energy-phase11:local build/phase11/context
.venv/bin/python -m scripts.audit.check_phase11_deployment docker
```

Le contexte contient uniquement du code Python sélectionné, le Dockerfile et les dépendances figées. Il ne faut pas construire l’image depuis une archive du dépôt complet. L’image Python 3.12 est épinglée par digest ; elle utilise l’UID/GID 10001. Le paquet créé possède un répertoire racine en mode 0750 ; la recette Docker ajoute explicitement son groupe propriétaire pour permettre la lecture du montage, sans écriture. Les dépendances directes et transitives sont figées dans `requirements.lock`. Les octets des distributions et la construction des paquets source ne sont pas verrouillés par empreintes : aucune identité binaire entre deux constructions n’est revendiquée.

La recette Docker n’utilise aucun réseau ni port publié. Elle interroge HTTP dans le conteneur, vérifie les refus d’écriture dans la racine et le paquet, puis un redémarrage avec volume d’état conservé. Le conteneur est arrêté et son volume local est gardé avec les preuves. Une étape temporaire sous UID 0 ne fait qu’attribuer ce volume neuf à l’UID 10001 ; le service fonctionne sans privilèges.

`deployment/kubernetes.yaml` décrit un namespace soumis au niveau Pod Security `restricted`, un Deployment à une réplique, un Service ClusterIP, deux PVC distincts, un volume temporaire borné, des ressources et sondes, des capacités supprimées, aucun token de ServiceAccount et aucun accès réseau sortant pour l’API. Un seul rôle de pod client est autorisé en entrée. Le paquet est chargé séparément puis monté en lecture seule. La stratégie Recreate convient aux PVC ReadWriteOnce de ce prototype.

Le manifeste contient un identifiant à remplacer et le CIDR de pods du cluster de recette. Le runtime conserve sa garde locale ; l’accès interne exige une activation explicite de CIDR et d’hôtes exacts, sans en-tête Origin. Ces paramètres ne constituent pas une authentification multiutilisateur. Aucun Ingress, LoadBalancer ou endpoint public n’est configuré. L’application effective des NetworkPolicy dépend du CNI, comme le précise la [documentation Kubernetes](https://kubernetes.io/docs/concepts/services-networking/network-policies/).

La recette utilise exclusivement le profil Minikube `energy-phase11-20261215`, Calico et `reports/runtime/phase11-kubeconfig` ; elle ne lit pas le contexte courant. Elle charge l’image locale, peuple le PVC à l’aide d’un pod temporaire restreint, contrôle le service, un redémarrage, l’accès autorisé, les refus réseau et le refus d’un pod privilégié. Les preuves et une archive des journaux restent dans un nouveau dossier. Le cluster doit être arrêté après la recette ; ses volumes et certificats restent locaux et exclus de Git.

## Vérification et reprise

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m scripts.audit.check_phase11
.venv/bin/python -m scripts.audit.check_phase11 --replay reports/phase11/ID_RECETTE
```

Les recettes écrivent un nouvel emplacement UTC. Le rejeu compare les sources, code, versions et résultats déterministes ; les UUID, temps, fichiers SQLite, noms des segments et couches Docker en sont exclus. Les vingt tables servies sont rapprochées intégralement des CSV canoniques par lecture indépendante. Les journaux sont restaurés et comparés octet pour octet dans chaque recette.

Le workflow GitHub Actions possède uniquement `contents: read`, désactive les télémétries et n’utilise aucune clé. La sélection `not local_data` utilise des fixtures synthétiques et la documentation versionnée ; les tests exigeant les rapports locaux sont exécutés dans la suite complète locale. Ruff contrôle le périmètre de phase 11 et les deux API modifiées. La CI ne publie aucune image et ne déploie rien. Les exécutions GitHub sont référencées dans la clôture finale avec leur commit de livraison.

Références : [MLflow, stockage local SQLite](https://mlflow.org/docs/latest/self-hosting/), [API du registre](https://mlflow.org/docs/latest/api_reference/python_api/mlflow.client.html), [DVC autonome](https://doc.dvc.org/command-reference/init), [configuration du cache](https://doc.dvc.org/command-reference/config).
