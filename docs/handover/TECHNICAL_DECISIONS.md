# Décisions techniques de phase 01

| Décision | Motif et conséquence |
|---|---|
| DAM prioritaire pour l’IPC | Les trois masters sont réconciliés. Les catalogues SDMX et PxWeb explorés n’offrent aucune correspondance confirmée aux cibles. Versionner éditions et bases séparément. |
| Compression sans inférence de type | L’export OFS de 231 878 161 octets contient des codes, cellules vides et décimales affichées. PyArrow 26.0.1 dans .venv, colonnes texte, Zstandard. La comparaison porte sur les champs CSV décodés et l’ordre. Le CSV original assure la restitution de sa syntaxe exacte. |
| Git pour code, documentation autorisée et petits manifestes | Conserver localement les bruts et rapports volumineux. Contrôler les chemins, tailles, licences et le contenu avant toute sélection Git. Le rapport Investing et sa fiche peuvent contenir des cotations. Leur exclusion Git est volontaire. |
| Versionnement des données | Pour les sources autorisées au transfert, prévoir stockage objet privé versionné et références DVC avec empreintes dans Git. Pour les sources restreintes, catalogue local et empreintes sans transfert des octets. Git LFS ne résout pas la question des droits et n’est pas requis pour les documents texte. Aucun stockage distant provisionné en phase 01. |
| Unités et temporalité | Préserver UTC et périodes civiles Europe/Zurich, unité, granularité, date d’émission et de publication. Les conventions historiques restent attachées à chaque série. |
| Couverture technique inchangée | Python 3.12, Pandas/NumPy, DuckDB/Parquet, modèles statistiques, scikit-learn, LightGBM, MLflow, FastAPI/FastMCP, LangGraph, OpenAI/Anthropic, Streamlit/Plotly, Pytest/Ruff, Docker, Actions et Kubernetes restent prévus selon les phases. |

## Compléments de phase 02

| Décision | Motif et conséquence |
|---|---|
| Distinguer staging et séries qualifiées | Les pages PDF et les lignes de tableaux sont interrogeables avec provenance. Aucune unité, date d’effet ou série homogène n’est inférée à partir de leur seule présence. Les tarifs structurés seront traités en phase 06. |
| Préserver les erreurs Excel | La réconciliation de la Pink Sheet récente identifie quatre `#VALUE!` rendus vides par Calamine. Les nouveaux lots complémentaires utilisent openpyxl, conservent le marqueur et le type `e`. La table World Bank porte `source_error`, une valeur numérique nulle et le texte source. Les anciens audits ne sont pas réécrits. |
| Production OFEN publiée non qualifiée | L’horodatage cible ne prouve ni le réalisé ni la disponibilité. Les six filières conservent leurs libellés, les absences restent nulles et le signalement futur utilise le repère d’audit fixé au 09.12.2026. |
| Précision et identité des GO | Décimaux (38,9) avec refus des formats ou précisions hors contrat. Identité technique par source/ligne, corrections signées et lignes identiques conservées. Pas d’identifiant de transaction individuelle inventé. |
| Reprise et conservation | Archives complémentaires par contenu et version du transformateur, reçus immuables, blocs CSV de 25 000 lignes, activation transactionnelle des vues. Une nouvelle recette écrit un nouveau dossier horodaté. |

## Compléments de phase 09

| Décision | Motif et conséquence |
|---|---|
| Service commun REST/MCP | Réutiliser les vingt tables du contrat de phase 08 et les cinq manifestes épinglés. Aucune requête SQL ou lecture de chemin arbitraire ; filtres et populations explicités avant agrégation. |
| API locale et MCP stdio | FastAPI 0.168.1 et FastMCP 4.2.9, versions directes épinglées ; HTTP lié à 127.0.0.1 et MCP au processus local. Pas d’OAuth ni d’authentification multiutilisateur revendiqués, aucun secret réutilisé. Télémétrie FastMCP et lecture automatique de .env désactivées. |
| Bornes et erreurs publiques | Pages au plus de 500 lignes, corps de 16 Kio, exports complets au plus de 10 000 lignes ; exports vides refusés. Dates civiles ISO et paramètres supplémentaires refusés ; erreurs sans entrées brutes ni chemins absolus. |
| Absences et calculs | Métriques de positions absentes si un nombre requis manque ; scores calculés sur les couples complets avec comptes explicites. Courts/longs séparés et couverture pondérée non plafonnée ; aucun report d’excédent GO entre trimestres. |
| Journal local et rejeu | Appels métier ajoutés en fin de journal, UUID/temps UTC, preuves et comptes ; aucun corps refusé, filtre brut ou secret journalisé. Appel suspendu si le journal échoue. Résultats/exports déterministes comparés hors UUID/temps ; pas de garantie d’inviolabilité système. |
| Validation des interfaces | Comparaison indépendante aux CSV canoniques, cellules d’export et calculs décimaux ; REST et MCP comparés, transport stdio et HTTP local réels testés. Aucun client LLM externe utilisé ; RAG et agents réservés à la phase 10. |

## Compléments de phase 10

| Décision | Motif et conséquence |
|---|---|
| Corpus fermé et index local | Dix-huit documents épinglés, 98 segments avec lignes/empreintes et TF-IDF local. Questions d’évaluation, refus d’indexation et Investing exclus ; aucune base vectorielle ou embedding distant. |
| Spécialistes LangGraph | Sept nœuds de domaine, un spécialiste par demande, graphe acyclique borné et sans mémoire persistante. Données via client MCP et fonctions de phase 09, sans SQL ou calcul LLM. |
| Routage et périmètre | Paramètres requis sans valeur implicite ; dates/périmètres explicites reconnus localement ne peuvent pas être modifiés ou omis par le plan OpenAI. Demandes en temps réel, consommation interne Viteos, secrets et actions sensibles refusées. |
| OpenAI optionnel | SDK 3.69.0, modèle gpt-6-luna vérifié dans la documentation officielle. Deux appels au maximum, sorties structurées, pas de nouvelles tentatives automatiques. Seule sa clé est utilisée ; aucun appel Anthropic. Activation explicite par l’opérateur ou l’utilisateur local. |
| RAG vérifié et transfert limité | Seul le document original copilot_methods.md, sans chiffres de portefeuille, est autorisé à accompagner la question distante. Citations exactes de segments connus, au plus deux, de 20 à 1 200 caractères ; aucun tableau ou rapport métier transmis. Les extraits et résultats chiffrés sont composés localement. |
| Traçabilité sans question brute | UUID partagé entre étapes, horodatage UTC, mode, corpus et identifiant de l’appel MCP. Pas de stockage automatique des questions ou de télémétrie LangSmith ; échec du journal suspendant l’appel. |
| Rejeu et validation LLM séparés | Rejeu du mode local, code/sources/versions identiques ; UUID, temps et réponses LLM exclus. Essais distants concluants puis clarification conservée après renforcement final : aucune promotion du mode LLM ni succès général inféré. |

## Compléments de phase 11

| Décision | Motif et conséquence |
|---|---|
| Paquet fermé et local | Quarante-cinq fichiers sélectionnés par contrats, SHA-256 externe du manifeste, refus des ajouts et liens ; groupe propriétaire lisible explicitement dans le conteneur. Aucun brut, secret ou Investing transféré. |
| DVC sans remote | Dépôt autonome `--no-scm`, cache copie, première copie conservée et restauration réelle. Petit identifiant/pointeur dans Git, octets et caches locaux ; aucun stockage distant provisionné. |
| MLflow sans promotion | SQLite et artefacts locaux ; 24 versions JSON importées sans exécution, paramètres courts et métriques du test des seules versions gelées. Empreinte interne du modèle distincte du fichier enveloppe ; aucun alias ni réentraînement automatique. |
| Vie et disponibilité séparées | `/livez` conserve le diagnostic du processus si le paquet ou le journal de contrôle échoue ; autres appels soumis à intégrité et écriture. Journaux sous verrou interprocessus, segments bornés et archives conservées ; compteurs HTTP sans texte brut. |
| Livraison isolée | Image Python 3.12 par digest, UID 10001, contexte fermé sans données, racine et paquet en lecture seule ; état séparé. Variante officielle slim exécutée après échec de la base Bookworm préexistante. |
| Kubernetes local uniquement | Profil et kubeconfig dédiés, Calico, service ClusterIP et PVC ; paramètres explicites CIDR/hôtes internes sans Origin. Redémarrage, persistance, refus réseau et Pod Security vérifiés ; pas d’authentification multiutilisateur ou de déploiement distant revendiqué. |
| CI et recette distinctes | 142 tests dans une copie sans données privées, 48 tests locaux conservés dans la suite complète ; pas de clé, livraison ni publication automatique. Trente résultats déterministes identiques au rejeu ; SQLite, UUID, temps et couches d’image exclus. |

## Compléments de phase 12

| Décision | Motif et conséquence |
|---|---|
| Traçabilité sans surqualification | 69 identifiants reliés au code, aux tests de domaine et aux preuves. Gaz/TTF conditionnels, court terme opérationnel partiel et absence de workflow transactionnel explicités ; aucune couverture opérationnelle totale revendiquée. |
| Réutilisation des preuves | Douze recettes antérieures et 72 empreintes source de phase 11 relues, sans relancer les anciens calculs. Code antérieur modifié uniquement pour l’espacement/libellé du dashboard, Pytest et le workflow qualité. |
| Navigateur local | Chromium via Playwright, requêtes externes bloquées, huit vues et exports réels rapprochés, session mobile indépendante. Bibliothèque audio extraite localement faute de sudo ; aucune modification système. Serveurs arrêtés par la recette. |
| Archive sans données ni Git | Sélection fermée des sources autorisées, ZIP déterministe et manifeste SHA-256 ; données métier, Investing et credentials exclus. Manifeste utilisé hors checkout Git pour reconstruction identique et diagnostic `source_only`. Pas de signature d’authenticité revendiquée. |
| Collecte Pytest bornée | `testpaths = ["tests"]` évite les collisions avec les copies archivées sous reports ; aucun ancien rapport ou cache supprimé. |
| Publication finale | Livraison de phase 12 publiée dans `4e6740a`, avec CI distante réussie. Recettes et archive attachées au commit de livraison ; identifiants réservés à GitHub, sans valeur dans les journaux. |

## Présentation et version documentaire

La présentation du projet adopte une voix d’auteur et les bilans décrivent les résultats techniques, sans transcription de dialogue. Les anciens documents sont conservés dans les archives locales. La révision de six documents du corpus entraîne de nouvelles empreintes et un nouveau paquet de service, avec restauration DVC vérifiée ; les calculs, les données métier et les réserves sont conservés. Les anciennes recettes restent attachées à leur version documentaire.
