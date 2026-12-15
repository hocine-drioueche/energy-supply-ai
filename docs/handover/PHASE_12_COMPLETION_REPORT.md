# Livraison finale — phase 12

Le propriétaire autorise le 15 décembre 2026 la phase suivante jusqu’à sa publication, puis précise à nouveau « jusqu'a commit ». La réalisation technique et le commit de phase 12 sont couverts ; conformément au dernier périmètre annoncé, le push est différé. La phase 11 est publiée dans `a8636ac`.

## Résultat livré

Le prototype conserve **huit modules et 69 exigences**, avec une [matrice explicite](../16_requirements_coverage.md) et un [guide de prise en main](../17_user_guide.md). La matrice ne prétend pas livrer 69 fonctions opérationnelles : 39 exigences réalisées sous limites, treize simulations, dix résultats rétrospectifs, deux conditions non qualifiées, trois exigences partielles, une veille documentaire et un refus d’exécution sans workflow transactionnel complet. Les [réserves finales](PHASE_12_REMAINING.md) conditionnent les usages ultérieurs.

La livraison ajoute un diagnostic de clone/paquet, une archive autonome des sources sans données métier, la vérification des preuves antérieures et les tests associés. L’archive fonctionne aussi hors Git : reconstruction identique et diagnostic `source_only` sans inventer des données manquantes. La sélection des fichiers et les SHA-256 sont explicites ; aucun brut, modèle, export métier, secret ou fichier Investing n’y entre.

## Parcours navigateur

La [recette Chromium](../../reports/phase12/browser/20261215T185645152731Z/report.json) vérifie les huit vues du dashboard sur grand écran, un changement effectif de cible, les téléchargements CSV et Excel et leur rapprochement aux données canoniques : **365 lignes et 10 950 cellules Excel**. Le rapport du copilot est réellement téléchargé, avec scénario GO fictif à 76 % et citations D1/D2 ; une action sensible est refusée. Aucun appel OpenAI, erreur JavaScript ou requête vers un site externe n’est observé. Les deux serveurs sont arrêtés dans tous les cas.

Le viewport mobile 390×844 utilise une session indépendante et ne présente pas de débordement horizontal de page. Onze captures locales sont conservées ; les captures grand écran et mobile ont été inspectées. L’espacement supérieur du dashboard a été corrigé pour laisser sa légende lisible sous l’en-tête ; le libellé de consultation ne montre plus un numéro de phase interne. Ces preuves lèvent la réserve d’absence de navigateur pour ces parcours précis, sans qualification universelle des appareils ou de l’accessibilité.

Chromium 160.0.8195.19 est installé localement via Playwright. La bibliothèque audio manquante a été téléchargée et extraite dans `reports/runtime/browser-libs`, faute de sudo disponible ; aucune bibliothèque système modifiée. Les données affichées, captures et exports restent locaux et exclus de Git.

## Qualité et reprise

La [suite complète](../../reports/phase12/validation/20261215T190723419467Z/full-tests.log) compte **209 tests réussis**, dont dix-neuf nouveaux de phase 12, et 26 sous-tests ; son code de sortie zéro est [enregistré](../../reports/phase12/validation/20261215T190723419467Z/full-tests.json). La [simulation CI dans l’archive](../../reports/phase12/validation/20261215T190511133515Z/ci-tests.log) réussit avec **161 tests**, 48 tests locaux exclus et 26 sous-tests, sans `data`, `reports`, `models`, `.env` ou `.git`. Ruff contrôle tous les nouveaux modules, les deux API, les opérations et l’interface modifiée ; `pip check` et `git diff --check` réussissent. L’avertissement de dépréciation SQLAlchemy dans MLflow est conservé.

Les tests vérifient notamment l’exhaustivité des identifiants, les refus d’une promotion non étayée ou d’un chemin hors contrat, l’intégrité des preuves, les exclusions des fichiers et l’identité des archives reconstruites. La collecte Pytest est limitée à `tests` : les copies archivées de tests sont préservées, sans provoquer de collisions d’import. Le cas de l’archive sans Git a été corrigé et testé. Aucun ancien audit complet n’a été répété.

La CI GitHub du commit de phase 11 est [verte](https://github.com/hocine-drioueche/energy-supply-ai/actions/runs/49606842298), y compris installation, dépendances, Ruff et tests synthétiques. Cette observation est archivée localement sous `reports/phase12/ci/20261215T175111720894Z`. Les credentials Git restent réservés à GitHub, en mémoire, sans valeur dans les sorties ou rapports. La CI distante de phase 12 dépendra de son futur push ; aucune réussite distante du commit final n’est revendiquée.

## Recette consolidée et rejeu

La [recette finale](../../reports/phase12/20261215T190749878432Z/report.json) et son [rejeu](../../reports/phase12/20261215T190750878432Z/report.json) vérifient la matrice, les douze recettes historiques épinglées, les **72 empreintes source de phase 11 inchangées**, le paquet approuvé de 45 fichiers et la preuve navigateur. Ils produisent dix artefacts déterministes, dont `energy_supply_ai_source.zip`, à comparer bit pour bit dans le même environnement.

Les modifications intentionnelles de code antérieur concernent uniquement l’interface Streamlit, la collecte Pytest et l’extension du workflow qualité. Les versions et l’inventaire complet des sources livrées sont enregistrés. Les rapports historiques et la preuve navigateur ne sont pas recalculés ; leurs empreintes sont vérifiées. Horodatages des recettes et journaux de contrôle ne font pas partie du rejeu déterministe.

Tous les bruts, modèles, anciennes recettes et cotations Investing sont préservés localement. Les modèles et le LLM restent non promus, les séries publiques gardent leur périmètre, les portefeuilles/factures/GO restent simulés. Aucune transaction, notification externe, exposition publique ou infrastructure cloud n’a été créée. Aucun push de phase 12 n’est effectué dans le dernier périmètre annoncé au propriétaire.

## Publication ultérieure

Sur nouvelle instruction explicite « commit et push », le commit de livraison `4e6740a` est publié sur `origin/main`. Les résultats de recette et l’archive ci-dessus correspondent à ce commit, avant la présente note documentaire de publication. Les réserves métier restent applicables.

La [CI GitHub de `4e6740a`](https://github.com/hocine-drioueche/energy-supply-ai/actions/runs/49626035430) est réussie : installation, dépendances, Ruff et tests synthétiques. Observation conservée localement dans `reports/phase12/ci/20261215T192228995925Z/report.json`.
