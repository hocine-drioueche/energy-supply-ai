# Flux de données

Identifier le lot source et sa licence → archiver les octets et métadonnées → vérifier empreinte et structure → contrôler le grain, les unités et les dates → documenter les exceptions → publier la version analytique autorisée. Un lot déjà reçu avec la même empreinte est référençable sans nouvelle transformation. Un contenu différent conserve sa propre version. Une livraison partielle reste hors des tables consommées.

Les premiers lots et leur procédure de rejeu sont décrits dans [l’état de phase 02](handover/PHASE_02_STATE.md).

Les règles détaillées se trouvent dans le [dictionnaire](04_data_dictionary.md), les [fiches sources](03_data_sources.md) et le [registre des décisions](handover/TECHNICAL_DECISIONS.md).

## Reconstruction et recette de phase 02

Depuis la racine du dépôt, avec les archives locales et Poppler (`pdftotext`, `pdfinfo`) disponibles :

```bash
.venv/bin/python -m scripts.ingestion.build_catalog
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase02_completion
```

La construction ne télécharge rien. Elle réutilise les archives complémentaires dont l’identité et les empreintes concordent. Les CSV volumineux sont écrits par blocs et seuls les fichiers complets sont publiés. Les autres transformateurs vérifient ou reproduisent leurs Parquet. DuckDB active les vues après la construction de tous les produits, dans une transaction. Une erreur laisse l’activation antérieure disponible ; les nouveaux fichiers complets restent archivés pour la reprise.

La recette relit les nouveaux tableaux et leurs cellules sources, confronte les PDF à leurs pages, force les conversions décimales et temporelles des GO, vérifie les clés et effectifs du catalogue, les quinze familles, les huit modules et les 69 exigences. Elle contrôle le rejeu des nouveaux lots et les 115 empreintes du manifeste initial. Les preuves des anciens lots sont référencées par empreinte, sans répétition des audits validés.

Chaque recette réussie crée un nouveau dossier horodaté sous `reports/phase02/completion/`. Les erreurs détaillées restent dans les journaux locaux de l’exécution ; un échec ne produit pas de rapport de réussite. Les cotations et exports Investing restent dans les répertoires exclus de Git. La recette ne publie que leurs effectifs et empreintes.

Pour explorer le staging, rechercher d’abord la source, la feuille ou le document, puis limiter la requête. Éviter les extractions intégrales de `source_table_rows` et de `pronovo_go_transactions`. Une page extraite n’est pas une grille tarifaire structurée ; une ligne de statistique n’est pas une série dont les unités sont déjà qualifiées. [Réserves et conditions d’exploitation](handover/PHASE_02_REMAINING.md)

## Analyse exploratoire de phase 03

```bash
.venv/bin/python -m scripts.analysis.phase03
.venv/bin/python -m scripts.analysis.phase03 --replay-from reports/phase03/20261213T165031751961Z
.venv/bin/python -m scripts.audit.check_phase03 --run reports/phase03/20261213T165031751961Z --replay reports/phase03/20261213T165251982048Z
.venv/bin/python -m unittest discover -s tests -v
```

La première commande crée un nouveau dossier horodaté sans téléchargement, avec un catalogue ouvert en lecture seule. La seconde compare les dépendances et toutes les empreintes des sorties au lot indiqué ; adapter les chemins au lot à reproduire. La troisième confronte les nouveaux calculs à SQL/NumPy et conserve un reçu dans `reports/phase03/validation/`. Une dépendance ou un code différent impose une nouvelle analyse, sans écrasement de l’ancienne. La reproductibilité bit à bit est vérifiée dans le même environnement local, dont les versions sont conservées dans le dossier de validation.

Les rapports HTML, CSV et figures PNG/SVG restent locaux et exclus de Git. Les tableaux détaillés sont destinés à une interrogation bornée ; préférer le [rapport visuel](../reports/phase03/20261213T165031751961Z/index.html), le [rapport de clôture](handover/PHASE_03_COMPLETION_REPORT.md) et les [réserves](handover/PHASE_03_REMAINING.md) pour reprendre les travaux.

## Modélisation de phase 04

```bash
.venv/bin/python -m scripts.forecasting.run_phase04
.venv/bin/python -m scripts.forecasting.run_phase04 --replay-from reports/phase04/20261213T171851501627Z
.venv/bin/python -m scripts.audit.check_phase04 --run reports/phase04/20261213T171851501627Z --replay reports/phase04/20261213T172014006544Z
.venv/bin/python -m unittest discover -s tests -v
```

Chaque construction crée un nouveau dossier horodaté sous `reports/phase04/`, sans téléchargement ni activation de vue. Le verrou de sélection est écrit avant calibrage/test. Les modèles et prétraitements sont sauvegardés en JSON et texte natif LightGBM, sans pickle. Le registre conserve références, modèles choisis et candidats de réentraînement séparés, avec empreintes et absence de promotion. Le rejeu contrôle code, entrées et totalité des sorties ; la recette compare notamment scores, dates et modèles rechargés. Les anciens audits ne sont pas répétés.

L’inférence de recherche doit être demandée explicitement :

```bash
.venv/bin/python -m scripts.forecasting.predict --run reports/phase04/20261213T171851501627Z --target ne --horizon 1 --delivery-date 2025-03-30 --mode retrospective
.venv/bin/python -m scripts.forecasting.predict --run reports/phase04/20261213T171851501627Z --target ne --horizon 1 --delivery-date 2025-03-30
```

La seconde commande utilise le mode opérationnel par défaut et retourne un statut de refus, sans prévision chiffrée, lorsque les disponibilités ne sont pas prouvées ou le modèle non promu. Un historique récent incomplet ou un calibrage postérieur à la décision provoquent également un refus. Le statut JSON doit être vérifié avant tout usage du résultat.

Le réentraînement autonome conserve la recette du verrou de sélection :

```bash
.venv/bin/python -m scripts.forecasting.retrain --source-run reports/phase04/20261213T171851501627Z --calibration-start 2026-05-01 --calibration-end-exclusive 2026-11-01
.venv/bin/python -m scripts.forecasting.predict --run reports/phase04/retraining/20261213T172320475381Z --target ne --horizon 1 --delivery-date 2026-11-02 --family retraining_candidate --mode retrospective
```

Adapter les chemins au lot à utiliser. Le candidat nécessite une évaluation future distincte ; il ne remplace aucun modèle évalué. Les sorties et modèles restent locaux et exclus de Git. [Clôture](handover/PHASE_04_COMPLETION_REPORT.md) · [Réserves](handover/PHASE_04_REMAINING.md)

## Portefeuille et risques simulés de phase 05

```bash
.venv/bin/python -m scripts.portfolio.run_phase05
.venv/bin/python -m scripts.portfolio.run_phase05 --replay-from reports/phase05/20261213T174948681145Z
.venv/bin/python -m scripts.audit.check_phase05 --run reports/phase05/20261213T174948681145Z --replay reports/phase05/20261213T175225810050Z
.venv/bin/python -m unittest discover -s tests -v
```

Le catalogue reste en lecture seule. La construction conserve un nouveau dossier horodaté sous `reports/phase05/` : hypothèses, contrats et positions fictifs, traces de blocs, distributions de coût, VaR/ES, stress, figures et classeur. Les prix fixes et volumes simulés sont distingués des indices publics historiques. Aucune transaction ou nomination. Adapter les chemins au lot à reproduire.

Le rejeu compare toutes les empreintes, y compris le classeur Excel : métadonnées ZIP et propriétés temporelles Excel normalisées, date réelle du lot dans le manifeste. La recette vérifie séparément comptabilité, quantiles par masse de queue, contributions des facteurs et cellules des onze feuilles de données. Les tests incluent réconciliation Decimal, signes, devises, surcouverture et jours DST. Les résultats restent locaux et exclus de Git.

[Rapport visuel](../reports/phase05/20261213T174948681145Z/index.html) · [Classeur local](../reports/phase05/20261213T174948681145Z/simulated_portfolio_risk.xlsx) · [Clôture et réserves](handover/PHASE_05_COMPLETION_REPORT.md)
