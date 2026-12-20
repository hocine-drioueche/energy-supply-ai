# Dashboard local — phase 08

Depuis la racine du dépôt, avec les dépendances de `requirements.txt` installées dans `.venv` :

```bash
.venv/bin/python -m streamlit run app/dashboard.py
```

Ouvrir `http://127.0.0.1:8501`. Arrêter le serveur avec Ctrl+C. L’application écoute sur l’interface locale ; la télémétrie Streamlit est désactivée. Aucun service externe ni secret n’est nécessaire. Les fichiers de données et les lots canoniques restent nécessaires sur la machine : un clone du code seul ne contient pas les rapports locaux.

## Lecture

| Vue | Usage et filtres |
|---|---|
| Vue d’ensemble | Huit modules, périmètres et demande publique CH jusqu’au 31 octobre 2026, année récente par défaut. |
| Données & qualité | CH/NE, période inclusive, jours complets et valeurs absentes, éligibilité des sources. |
| Prévisions | Cible CH/NE, horizon 1/2/7 jours, modèle et monitoring 2026 par défaut ou test 2025 ; scores, dérive et surveillance glissante. |
| Météo | Observations horaires 2026, captures Open-Meteo datées et évaluation par horizon. |
| Marchés | Spot CH, stockage gaz européen ou EUR/CHF ; période et unité propres à chaque indicateur. |
| Court terme simulé | Stratégie et période 2025 ; demande, couverture pondérée, besoins courts et excédents longs séparés. |
| Portefeuille & risques | Premiers 1/31/365 jours de 2025, niveau de risque et choc fictif ; aucun cumul entre stratégies ou horizons. |
| Tarifs | Profil fictif et mode électrique, catégorie/option gaz, ou conditions de reprise ; comparaison annuelle et écarts source. |
| Énergie verte | Filière publiée CH, scénario GO 2027, indicateur du mix déclaré ou transition fictive. |

Les graphiques permettent le survol, le zoom et la sélection des séries par la légende. Les absences restent absentes. Une saisie de période incomplète suspend le calcul jusqu’à sélection des deux bornes. La vue M08 rappelle les travaux prévus en phases 09–10 ; aucun copilot n’est activé dans cette phase.

## Sources et exports

Chaque section « Données, sources et exports locaux » donne le périmètre, l’unité, la limite, le chemin du lot et son empreinte. L’aperçu est limité à 300 lignes ; le CSV et le classeur Excel contiennent la sélection entière. Cliquer sur « Préparer Excel », puis « Télécharger Excel ». Les filtres sont attachés à l’export ; conserver le fichier localement.

`__source_record` numérote les enregistrements à partir de 1, hors en-tête, dans la table canonique. Les métadonnées CSV accompagnent chaque ligne ; la feuille `Contexte` du classeur conserve les empreintes, filtres, limites et nombre de lignes. Les cellules Excel sont du texte pour préserver les décimales et neutraliser les formules ; convertir explicitement les colonnes utiles avant calcul. Le CSV préfixe d’une apostrophe les textes susceptibles d’être exécutés par un tableur.

Les vingt tables autorisées sont définies dans `scripts/dashboard/catalog.py`. Les cinq lots et leurs manifestes sont épinglés dans `config/dashboard_sources.json`. Un fichier absent ou une empreinte divergente suspend la vue ; restaurer la preuve locale depuis son archive, sans modifier la configuration pour contourner le refus. Aucun chemin arbitraire ni accès Investing n’est proposé.

Les données de portefeuille 2025, factures et GO 2027 sont simulées. Les séries CH/NE, indices publics et déclarations fournisseurs gardent leur portée. Les modèles ne sont pas promus ; la production publiée n’est pas qualifiée comme réalisée et 2026 n’est pas annualisée. Consulter les [réserves de phase 08](handover/PHASE_08_REMAINING.md) avant interprétation.

## Recette reproductible

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase08
.venv/bin/python -m scripts.audit.check_phase08 --replay reports/phase08/20261214T191942366639Z
```

Chaque recette écrit un nouveau dossier UTC sous `reports/phase08/`, exclu de Git. Le rejeu exige code, configuration et preuves identiques. Les tests de navigation utilisent Streamlit AppTest ; ils requièrent les lots locaux et ne remplacent pas une inspection visuelle dans un navigateur. Les preuves de livraison sont référencées dans le [rapport de clôture technique](handover/PHASE_08_COMPLETION_REPORT.md).

## Maintenance du 19 décembre 2026

Le [lot de maintenance](handover/MAINTENANCE_2026.md) expose les compléments 2026 dans neuf vues, pour huit modules et 69 exigences. Le contrat historique des vingt tables REST/MCP conserve ses sources. Le Dashboard ajoute les tables fermées de `scripts/dashboard/current.py` ; `config/dashboard_current.json` épingle un lot local immuable. Un clone sans données privées doit reconstruire ce complément.

```bash
.venv/bin/python -m scripts.dashboard.build_current --activate
.venv/bin/python -m scripts.ingestion.refresh_sources
```

La première commande reconstruit les preuves locales sans réseau. La seconde capture Open-Meteo pour trois points, modèle GFS Global sur dix jours, puis active un nouveau complément seulement après réussite des contrôles. Les erreurs conservent le pointeur précédent. Les heures de capture et de validité sont distinctes ; les captures périmées sont signalées. Les dates horaires de la page météo sont en UTC, les horizons des modèles en jours civils Europe/Zurich.

Le minuteur utilisateur `energysupply-refresh.timer` est actif toutes les six heures (00:15, 06:15, 12:15 et 18:15 UTC, avec au plus deux minutes de dispersion). Il dépend du gestionnaire systemd utilisateur et de la disponibilité de la machine ; aucune exécution permanente hors session n’est garantie. Les fichiers sont dans `deploy/systemd/`. Contrôle : `systemctl --user list-timers energysupply-refresh.timer`. Arrêt : `systemctl --user disable --now energysupply-refresh.timer`.

Les options `--sources snb ecb entsoe --capture-only` archivent les API correspondantes sans modifier les séries canoniques ni le Dashboard historique. ENTSO-E utilise exclusivement son secret. Swissgrid, les observations MétéoSuisse, OFS, OFEN, Pronovo et les tarifs ne sont pas actualisés par ce minuteur. Investing reste local et hors collecte automatique.

## Marchés et fraîcheur communs au Copilot

La [maintenance du 20 décembre](handover/MARKET_COPILOT_FRESHNESS_2026.md) expose le spot CH quotidien OFEN jusqu’au 19 décembre, le stockage UE et le change de référence BCE jusqu’au 18 décembre, selon les éditions récupérées. Ces dates ne sont pas déduites de la date de construction. Les anciennes vues mensuelles restent accessibles ; le contexte BNS n’est pas raccordé artificiellement à la BCE. Les deux applications partagent l’inventaire de fraîcheur ; le Copilot peut interroger les compléments météo et monitoring avec leurs citations.
