# Clôture technique de phase 07 — 14 décembre 2026

La phase 07 autorisée est terminée techniquement, avec les [réserves](PHASE_07_REMAINING.md). Le propriétaire a validé sa clôture le 14 décembre 2026. Aucun commit/push ni passage en phase 08 effectué. Les huit modules et les 69 exigences restent inchangés.

## Livrables

Le [rapport visuel local](../../reports/phase07/20261214T134310621773Z/index.html) accompagne vingt tables CSV, sept figures PNG/SVG et un [classeur de vingt et une feuilles](../../reports/phase07/20261214T134310621773Z/green_energy_simulations.xlsx). Le [manifeste](../../reports/phase07/20261214T134310621773Z/manifest.json) trace douze bruts et 151 dépendances du catalogue ; aucun prix Investing utilisé. Les sorties restent locales.

| Exigences | Résultat et preuve |
|---|---|
| GRE-01–02 | 864 mois/filières et 72 années/filières ; années complètes 2015–2025, 2026 partielle. Production publiée CH photovoltaïque, hydraulique au fil de l’eau et de stockage, sans qualification du réalisé. |
| GRE-03 | Mix 2012–2025, 364 indicateurs Viteos, 728 références pondérées avec/sans Viteos et 8 844 couples fournisseur/année ; dénominateurs et absences conservés. |
| GRE-04 | 3 862 132 lignes de cohortes 2025, instantané au 08.07.2026 ; 1 260 groupes signés et six totaux d’opérations. Les 7 135 corrections négatives d’émission, 5 085 d’expiration et 59 d’export restent présentes. |
| GRE-05 | Vingt lots et vingt allocations fictifs dans cinq scénarios, avec réception, année, trimestre, origine, annulation et expiration explicites ; aucun réemploi ou report d’excédent entre trimestres. |
| GRE-06 | 164 lignes de facteurs directs avec feuille/cellules du XLSX ; douze catégories et rapprochement des déclarations 2025 de 587 fournisseurs. Écarts et hypothèses conservés. |
| GRE-07 | Cinq règles sourcées au guide OFEN de mars 2026 et deux contrôles web officiels ; veille bornée sans certification. |
| GRE-08 | Quatre mix/volumes fictifs et cinq scénarios de couverture ; bilans MWh et attribution de CO₂ direct séparés, sans effet physique ni coût inféré. |

## Résultats de simulation

| Scénario fictif | Ventes MWh | GO affectées MWh | Déficit MWh | Excédent éligible MWh | Couverture |
|---|---:|---:|---:|---:|---:|
| Décalage saisonnier | 10 000 | 7 600 | 2 400 | 2 400 | 76 % |
| Alignement trimestriel | 10 000 | 10 000 | 0 | 0 | 100 % |
| Efficacité −10 % | 9 000 | 7 200 | 1 800 | 2 800 | 80 % |
| Annulation tardive | 10 000 | 4 800 | 5 200 | 0 | 48 % |
| Objectif d’origine suisse | 10 000 | 7 000 | 3 000 | 0 | 70 % |

Ces scénarios distincts illustrent les effets des hypothèses retenues ; ils n’estiment ni probabilité ni stratégie optimale. Un total annuel de GO égal aux ventes ne garantit pas la couverture de chaque trimestre.

## Validation et reproduction

Les [127 tests](../../reports/phase07/validation/20261214T134549209984Z/tests.log) passent, dont quinze nouveaux : échéances mensuelles/trimestrielles et année bissextile, jour limite inclus, réception, annulation antérieure, origine, non-réemploi, conservation décimale, refus d’entrées invalides et facteurs directs.

Le [rejeu](../../reports/phase07/20261214T134409260971Z/manifest.json) reproduit exactement les 39 artefacts, dont le classeur. La [recette indépendante finale](../../reports/phase07/validation/20261214T134801821364Z/report.json) de `scripts/audit/check_phase07.py` rapproche les agrégats aux colonnes sources, les facteurs aux cellules natives, les populations et pondérations, les allocations aux quantités disponibles, les règles aux pages citées et les 164 974 cellules de données Excel aux CSV. Deux figures inspectées : production CH et décalage trimestriel. Catalogue, dépendances et bruts inchangés.

```bash
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.green.run_phase07
.venv/bin/python -m scripts.green.run_phase07 --replay-from reports/phase07/20261214T134310621773Z
.venv/bin/python -m scripts.audit.check_phase07 --run reports/phase07/20261214T134310621773Z --replay reports/phase07/20261214T134409260971Z
```

Le rejeu exige code, entrées et protocole identiques ; chaque exécution écrit un nouveau dossier. Le registre confirme le [périmètre trimestriel dès 2027](https://www.bfe.admin.ch/fr/marquage-courant) et la [distinction entre comptabilité et communication annuelle](https://www.bfe.admin.ch/fr/questions-et-reponses-garantie-dorigine), sans reproduire une comptabilité réglementaire exhaustive.
