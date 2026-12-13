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
