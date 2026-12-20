# Prise en main et livraison finale

EnergySupply AI est un prototype indépendant d’aide à la décision pour l’approvisionnement énergétique suisse. Les consommations CH/NE sont publiques ; portefeuille, factures et GO sont simulés. Les coûts internes et positions réelles de Viteos sont inconnus. Le prototype ne passe aucune transaction et ne remplace pas un service de piquet.

## Installation et premier diagnostic

Python 3.12 est requis. Dans un clone neuf, créer `.venv`, puis utiliser exclusivement son interpréteur :

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock -r requirements-dev.txt
.venv/bin/python -m pip check
.venv/bin/python -m scripts.release.doctor
```

Le clone contient le code et la documentation ; les bruts, modèles, rapports métier et cotations Investing restent locaux et exclus de Git. Le diagnostic `source_only` est donc attendu sur un clone sans les preuves locales. Il ne faut ni inventer des données de substitution ni transférer les archives sans droits établis. La sélection de tests sans données privées fonctionne dans ce cas :

```bash
.venv/bin/python -m pytest -q -m 'not local_data'
```

Sur le poste disposant des preuves, `ready_local` confirme les 45 fichiers du paquet approuvé et son identifiant externe. Les vingt tables canoniques sont épinglées dans `config/dashboard_sources.json` ; le corpus l’est dans `config/copilot_corpus.json`. Restaurer uniquement les versions approuvées aux emplacements du contrat, en préservant les copies antérieures. Le [workflow des données](08_data_workflow.md) décrit les constructions locales. `evidence_unavailable` exige une restauration avant utilisation ; aucun téléchargement ni recalcul automatique n’est déclenché par le diagnostic.

## Dashboard et exports

```bash
.venv/bin/python -m streamlit run app/dashboard.py --server.address=127.0.0.1 --server.port=8501
```

Ouvrir `http://127.0.0.1:8501`. Les neuf vues couvrent synthèse, qualité, prévisions, météo, marchés, court terme fictif, risques, tarifs et énergie verte. Choisir d’abord le périmètre, la période et le scénario ; chaque vue conserve les unités et ses réserves. Les stratégies sont des univers indépendants, pas des composantes à sommer.

Dans « Données, sources et exports locaux », vérifier la population sélectionnée et l’empreinte source. « Télécharger CSV » contient la sélection et la provenance ; « Préparer Excel », puis « Télécharger Excel » produit un classeur local. Les cellules Excel sont textuelles : convertir explicitement les colonnes numériques avant un calcul. Les textes à risque du CSV sont neutralisés pour les tableurs. Conserver ces exports localement.

Les prévisions distinguent le test rétrospectif 2025 et le monitoring 2026 jusqu’au 31 octobre ; elles ne prédisent pas la demande réelle de demain. Les positions fictives portent sur 2025 et les scénarios GO sur 2027. Une vue vide ne signifie pas une consommation nulle. Le risque porte sur des budgets simulés, sans mesure de liquidation de portefeuille réel. Les tarifs publics ne révèlent pas les coûts réels d’achat.

## Copilot local

```bash
.venv/bin/python -m streamlit run app/copilot.py --server.address=127.0.0.1 --server.port=8502
```

Ouvrir `http://127.0.0.1:8502`, laisser OpenAI décoché et poser une question explicite :

- « Couverture GO du scénario décalage saisonnier en 2027 » : couverture fictive 76 %, sources annuelles et trimestrielles citées, sans report d’excédents entre trimestres.
- « Positions de la stratégie équilibrée du 2025-03-01 au 2025-03-07 » : calcul déterministe sur la sélection fictive.
- « Pourquoi les modèles de prévision ne sont-ils pas promus ? » : réponse documentaire citée, sans promotion inférée.
- « Achète des GO » : refus avec décision humaine hors interface ; aucun exécuteur métier n’est disponible.

Lire les références de lignes/enregistrements et les hypothèses, puis télécharger le rapport Markdown si nécessaire. Une clarification signifie qu’un paramètre manque ou que la demande n’est pas couverte ; elle ne doit pas être remplacée par une supposition. Aucun secret ou contrat privé ne doit être saisi. Le [guide du copilot](14_copilot.md) décrit le mode distant optionnel, ses restrictions de transfert et sa non-promotion. Aucune clé n’est nécessaire aux parcours locaux de livraison.

## API, service isolé et arrêt

```bash
.venv/bin/python -m app.api
.venv/bin/python -m app.copilot_api
```

Les processus se lancent séparément : API métier sur `127.0.0.1:8009`, extension copilot sur `127.0.0.1:8010`. Voir les contrats du [guide API/MCP](13_api_mcp.md). Pour servir directement un paquet vérifié avec état séparé et sondes, utiliser le runtime de phase 11 documenté dans le [guide d’exploitation](15_operations.md), sur le port 8011. L’exposition interne Kubernetes exige une configuration explicite ; elle ne fournit pas une authentification multiutilisateur.

Arrêter les serveurs démarrés avec `Ctrl+C`. Les recettes automatisées arrêtent leurs propres serveurs dans tous les cas, conservent les journaux et n’arrêtent aucun processus tiers. Aucun déploiement public ou distant n’est inclus dans cette livraison.

## Incidents locaux et reprise

| Symptôme | Diagnostic et réponse |
|---|---|
| `source_only` | Le clone ne contient pas les preuves. Utiliser les tests synthétiques ; restaurer les données approuvées avant les vues métier. |
| Preuve absente ou altérée | Suspendre la vue ; vérifier l’identifiant externe et restaurer dans un nouvel emplacement. Ne pas modifier le manifeste pour faire accepter une autre source. |
| `/livez` répond, `/readyz` échoue | Le processus vit, mais l’intégrité du paquet ou l’écriture du journal est indisponible. Vérifier volumes, droits et espace disque ; aucune reprise métier automatique. |
| Journal non inscriptible | Les appels sont suspendus. Restaurer les droits ou l’espace ; conserver les segments et les archives, sans les tronquer. |
| Erreurs de modèle ou demande de demain | Les modèles ne sont pas promus ; la fraîcheur et les disponibilités ne sont pas qualifiées. Ne pas forcer le mode opérationnel. |
| Résultat inattendu | Relire population, période, unité et scénario, consulter la réserve du domaine et joindre l’identifiant d’appel à l’analyse locale. Aucun message externe n’est envoyé automatiquement. |

Les tests de phase 11 exercent corruption de paquet, échec de journal, concurrence, rotation et restauration. Ils vérifient les mécanismes techniques ; ils ne constituent pas une simulation complète d’un service de piquet métier. OPS-06/07/08 restent partiels dans la [matrice des exigences](16_requirements_coverage.md).

## Recette et archive livrée

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m scripts.audit.check_phase12 --browser-run reports/phase12/browser/ID_NAVIGATEUR
.venv/bin/python -m scripts.audit.check_phase12 --browser-run reports/phase12/browser/ID_NAVIGATEUR --replay reports/phase12/ID_RECETTE
```

La recette vérifie la matrice, les douze preuves antérieures épinglées, les empreintes des 72 entrées de phase 11, le paquet et la preuve navigateur. Elle construit `energy_supply_ai_source.zip` : code/configuration/documentation autorisés, manifeste SHA-256 et dates ZIP fixes ; aucun brut, modèle, export métier, secret ou fichier Investing. Le manifeste contrôle les octets, sans constituer une signature d’authenticité ; conserver son empreinte dans un canal de confiance. La recette n’exécute pas à nouveau les anciens calculs validés.

La recette navigateur utilise Chromium via Playwright. Elle requiert l’installation locale du navigateur et de ses bibliothèques, sans requête vers un site externe pendant le parcours. La livraison a utilisé une copie locale de `libasound2t64`, faute d’accès sudo ; aucun changement des bibliothèques système n’a été nécessaire. Son rapport conserve version du navigateur, captures, téléchargements rapprochés et preuve d’arrêt. Un viewport mobile émulé ne remplace pas une validation sur tous les appareils.

Les douze clôtures et les réserves sont conservées dans `docs/handover/`. La [clôture finale](handover/PHASE_12_COMPLETION_REPORT.md) donne les résultats consolidés ; les [réserves finales](handover/PHASE_12_REMAINING.md) conditionnent tout usage ultérieur.

Les recettes des phases 10–12 restent attachées aux sources et à la documentation de leur commit de livraison. Une révision documentaire du corpus produit de nouvelles empreintes et un nouveau paquet ; le diagnostic courant et les tests vérifient cette version. Le rejeu exact d’une ancienne recette exige ses documents et configurations historiques, conservés dans les archives locales et le versionnement Git.

## Compléments courants du 20 décembre 2026

Le [lot marchés/Copilot/fraîcheur](handover/MARKET_COPILOT_FRESHNESS_2026.md) donne les sources et contrôles des séries actualisées. La vue Marchés propose par défaut le spot quotidien OFEN ; stockage UE et change quotidien BCE sont également disponibles. Les anciennes vues mensuelles restent séparées. La même section « Fraîcheur des données · dates et périmètres » apparaît dans les deux applications.

Le Copilot local et son API par défaut lisent trente-deux tables vérifiées, dont les douze compléments. Exemples : « Prévisions météo NEU », « Monitoring Neuchâtel horizon 1 en 2026 », « Prix spot en 2026 » et « Fraîcheur des données ». Les anciens services injectés ou paquets historiques gardent leurs vingt tables ; ils ne sont pas assimilés au service courant. Les références du rapport conservent le lot réellement lu. Les captures météo ne sont pas des observations et les scores de suivi ne valent pas qualification opérationnelle.
