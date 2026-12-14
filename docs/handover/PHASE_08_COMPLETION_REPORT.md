# Clôture technique de phase 08 — 14 décembre 2026

Le dashboard local et sa recette sont terminés techniquement, avec les [réserves](PHASE_08_REMAINING.md). Le propriétaire valide cette livraison le 14 décembre 2026 en demandant son commit/push et la réalisation complète de la phase 09 API/MCP. Les huit modules et les 69 exigences restent inchangés.

## Livrables

L’application `app/dashboard.py` propose huit vues Streamlit/Plotly en français : synthèse, EDM/qualité, prévisions, marchés, court terme fictif, portefeuille/risques, tarifs et énergie verte. Le [guide d’utilisation](../12_dashboard.md) décrit le lancement local, les filtres et les exports. M08 reste prévu en phases 09–10.

Le contrat fermé lit vingt tables des cinq lots canoniques des phases 03–07, avec manifestes épinglés et empreintes vérifiées à chaque lecture. Les filtres conservent les enregistrements source et les périodes inclusives. Les téléchargements CSV/Excel portent sur toute la sélection, avec provenance, unités et limites ; l’aperçu reste borné à 300 lignes. Les textes dangereux pour un tableur sont neutralisés, les décimales et les absences conservées.

Le rapprochement des calendriers a corrigé les libellés initiaux du portefeuille : ses données fictives sont en **2025**, tandis que les GO fictives sont en **2027**. Les horizons de risque sont les premiers 1, 31 ou 365 jours de 2025. Les stress tests, scores canoniques et écarts tarifaires disposent également de leurs exports. Les sources et résultats des phases antérieures n’ont pas été modifiés.

## Preuves

| Contrôle | Résultat et preuve locale |
|---|---|
| Tables et cellules | [Recette finale](../../reports/phase08/20261214T191942366639Z/report.json) : vingt tables, 13 264 enregistrements, 314 015 cellules vérifiées dans chaque format contre les textes source, ordre et identités conservés ; quarante exports. |
| Calculs | Sommes et couverture de quatre stratégies rapprochées par calcul décimal ; MAE, biais et couverture de dix-huit groupes de prévision recalculés ; couvertures GO témoins de 76 % et 100 %, absence de total 2026 vérifiée. |
| Rejeu | [Recette de rejeu](../../reports/phase08/20261214T192459914556Z/report.json) : les quarante empreintes d’export, les vingt-cinq empreintes de preuves, la configuration et le code sont identiques. |
| Tests | [Journal final](../../reports/phase08/validation/20261214T191943138804Z/tests.log) : **138 tests réussis**, dont onze nouveaux ; refus d’accès/intégrité, nombres absents, filtres, positions longues/courtes séparées, prévention des formules, navigation, options et préparation Excel. |
| Service local | [Contrôle HTTP](../../reports/phase08/validation/20261214T192448907480Z/server.json) : santé `ok`, page HTTP 200 sur `127.0.0.1:8508`, serveur arrêté après contrôle. Le script de vérification est conservé dans le même dossier. |

Le contrôle HTTP a nécessité une autorisation d’ouverture de socket local hors sandbox. Aucun navigateur n’étant installé, aucune inspection visuelle ni vérification du téléchargement par navigateur n’est revendiquée. Les premiers essais et leurs journaux sont conservés ; seules les preuves finales ci-dessus font référence après correction des libellés et du test de période incomplète.

Les sorties détaillées restent locales sous `reports/phase08/`, exclues de Git. Aucune cotation Investing utilisée, aucune transaction, notification externe ou modification des systèmes réels. Les validations des sources en phases antérieures restent applicables sans répétition de leurs audits.

## Reproduction

```bash
.venv/bin/python -m streamlit run app/dashboard.py
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m scripts.audit.check_phase08
.venv/bin/python -m scripts.audit.check_phase08 --replay reports/phase08/20261214T191942366639Z
```

Chaque recette produit un nouveau lot UTC. Le propriétaire a validé cette livraison avec ses réserves et autorisé sa publication, puis la phase 09 API/MCP. La publication de phase 09 et le passage en phase 10 restent soumis à une nouvelle validation explicite.
