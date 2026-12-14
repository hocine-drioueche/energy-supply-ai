# Clôture technique — phase 06

**14 décembre 2026 · Tarification publique et factures simulées livrées avec réserves.** Le propriétaire a autorisé l’exécution intégrale après publication de la phase 05 (`f997ada`), puis demandé de poursuivre jusqu’à la fin de la phase. Les huit modules et les 69 exigences restent inchangés. Aucun commit, push ni passage en phase 07 effectué ; validation de clôture attendue.

## Livrables et preuves

Le [rapport visuel local](../../reports/phase06/20261214T132131283110Z/index.html) présente les comparaisons annuelles, composantes, profils et règles de reprise avec huit figures PNG/SVG. Le [classeur Excel](../../reports/phase06/20261214T132131283110Z/public_tariffs_simulated_bills.xlsx) contient dix-sept feuilles de données et une feuille d’hypothèses, avec filtres, en-têtes figés et valeurs manquantes conservées. Les dix-huit tables CSV, preuves de cellules, [hypothèses](../../reports/phase06/20261214T132131283110Z/protocol.json), [synthèse](../../reports/phase06/20261214T132131283110Z/summary.json), versions d’environnement et empreintes restent locales.

La [recette indépendante](../../reports/phase06/validation/20261214T132204543934Z/report.json) réussit avec limites documentées : 40 artefacts identiques au [rejeu](../../reports/phase06/20261214T132148013009Z/manifest.json), 151 dépendances, catalogue et PDF inchangés. Elle rapproche 402 composantes avec leurs pages/lignes et empreintes, treize cellules témoins, 1 246 lignes financières, 502 simulations, 1 826 jours civils, 45 totaux sources et 54 242 cellules Excel. Elle reconstruit les montants avec Decimal sans appeler le moteur de facturation et vérifie assiettes, périodes, puissances, GO et TVA. Les métadonnées Excel sont stables et les ressources graphiques sont locales.

Les [112 tests](../../reports/phase06/validation/20261214T132138877809Z/tests.log) passent, dont vingt tarifaires : frontières horaires et de puissance, changements d’heure et année bissextile, arrondi au centime, TVA, abonnements à consommation nulle, éditions gaz et refus d’entrées hors périmètre. Les figures de décomposition annuelle et d’éligibilité de reprise ont été inspectées visuellement.

La génération et le rejeu du code courant n’ont détecté aucune modification concurrente. Cette recette qualifie le lot courant après le point de reprise bloqué de la session précédente, sans modifier ses rapports ni ses preuves historiques. Les audits antérieurs validés ne sont pas répétés.

## Couverture des exigences M06

| Exigence | Livraison et limite |
|---|---|
| TAR-01 | Registre de 29 PDF/110 pages avec empreintes, dates, éditions et preuves ; prestations conditionnelles inventoriées, disponibilité historique non prouvée. |
| TAR-02 | Comparaisons électriques et gaz 2023–2027 à volumes fictifs constants ; gaz 2023 réparti entre les deux périodes tarifaires, mix électrique non constant. |
| TAR-03 | 402 composantes HT, TVA propre, TTC imprimé et recalculé ; 45 rapprochements, deux écarts sources conservés. |
| TAR-04 | 40 factures électriques et 30 gaz ; calcul décimal, arrondi annuel par ligne HT puis TVA ; aucune facturation réelle ou industrielle complète. |
| TAR-05 | Quatre profils électriques synthétiques, simple/double, calendrier au quart d’heure Europe/Zurich ; trois catégories gaz fournies explicitement et deux produits. |
| TAR-06 | 432 scénarios de reprise 2022–2027, renouvelable/solaire et non renouvelable ; puissance kVA, injection, livraison des GO et assujettissement TVA distincts. |

## Résultats illustratifs

Pour un ménage fictif de 4 500 kWh/an, sur le territoire qualifié et selon les hypothèses du protocole :

| Année | Simple, CHF TTC/an | Double, CHF TTC/an |
|---|---:|---:|
| 2023 | 1 721,60 | 1 581,56 |
| 2024 | 2 143,29 | 1 962,69 |
| 2025 | 1 727,06 | 1 646,62 |
| 2026 | 1 544,80 | 1 506,85 |
| 2027 | 1 438,60 | 1 406,95 |

La comparaison suppose des fusibles de 35 A et un comptage double qualifié, en ville de Neuchâtel hors Valangin et Corcelles-Cormondrèche. Le volume et la forme fictive du profil sont constants, mais le calendrier change ; le produit de base avant 2026 devient Suisse dès 2026. Aucune équivalence générale entre anciennes et nouvelles catégories ni recommandation automatique n’est déduite.

Pour 25 000 kWh/an fictifs, catégorie TGN1 fournie, le gaz naturel représente 3 196,52 CHF TTC en 2026 et 3 197,06 CHF en 2027 avec le barème PDF archivé. L’option biogaz 10 % représente respectivement 3 462,50 CHF et 3 462,99 CHF. Ces montants restent conditionnés par le désaccord de taxe gaz 2027 documenté ci-dessous.

## Réserves déterminantes

Les deux totaux TTC GC-MT 2026, page 9, diffèrent des sommes recalculées de −0,40137 ct./kWh en HP et −0,40463 en HC. Les totaux HT se rapprochent. Aucun PDF ni montant imprimé modifié ; aucune facture industrielle complète produite.

Le PDF gaz 2027 indique 2,160 ct./kWh de taxe CO₂, contre 2,158 dans l’observation de la FAQ du fournisseur datée du 13 décembre 2026. Le calcul conserve le PDF et l’observation web reste une trace manuelle sans archive brute de page. La différence n’est pas résolue. Les deux éditions gaz 2026 ont les mêmes prix et date d’effet, mais des conditions différentes ; aucun changement de prix fictif en novembre créé.

Les [réserves](PHASE_06_REMAINING.md) précisent dates conventionnelles, assiettes historiques biogaz, frontières de reprise, prestations exclues et droits. Les tarifs publics restent distincts des coûts réels d’approvisionnement et des coûts fictifs de phase 05 ; aucune marge réelle reconstituée. Tous les volumes et factures sont simulés, sans mesure client ni transfert du périmètre des données nationales ou cantonales. Les barèmes 2027 annoncés ne constituent pas une consommation réalisée.

## Reproduction locale

Depuis la racine du dépôt, avec les données et le catalogue locaux conservés :

```bash
.venv/bin/python -m scripts.tariffs.run_phase06
.venv/bin/python -m scripts.tariffs.run_phase06 --replay-from reports/phase06/20261214T132131283110Z
.venv/bin/python -m scripts.audit.check_phase06 --run reports/phase06/20261214T132131283110Z --replay reports/phase06/20261214T132148013009Z
.venv/bin/python -m unittest discover -s tests -v
```

Chaque génération et recette écrit un nouveau dossier horodaté. Le rejeu exige le même code, les mêmes entrées et les mêmes hypothèses. Les sorties sont exclues de Git. La décision de clôture et toute publication ou phase suivante restent à valider explicitement par le propriétaire.
