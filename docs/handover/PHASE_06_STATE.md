# Phase 06 — Tarification publique et factures simulées

Le propriétaire autorise toute la phase 06 après publication de la phase 05 (`f997ada`). Aucun commit/push de phase 06 ni passage en phase 07 sans nouvelle validation.

**Clôture technique au 14 décembre 2026 :** les lots ci-dessous sont livrés et la recette du code courant passe. Consulter le [rapport de clôture](PHASE_06_COMPLETION_REPORT.md) et les [réserves](PHASE_06_REMAINING.md). Validation du propriétaire attendue.

## Protocole avant résultats

| Lot | Critère et preuve |
|---|---|
| TAR-01 | Registre des 29 PDF locaux, SHA-256, pages, dates et versions conservées ; chaque cellule normalisée renvoie à la page et aux lignes sources. Dates explicites ou convention calendaire signalée pour les couvertures annuelles électriques 2026–2027 ; fin des fenêtres annuelles analytique, pas garantie de stabilité. |
| TAR-02 | Comparaisons annuelles 2023–2027 à consommation et profil fictifs constants, changements de structure et TVA explicites. Gaz 2023 réparti entre janvier–septembre et octobre–décembre. |
| TAR-03 | Composantes HT, TVA propre à la composante, TTC imprimé et TTC recalculé séparés ; écarts conservés, aucune correction du PDF. |
| TAR-04 | Factures annuelles simulées basse tension petits consommateurs et gaz, calcul décimal et arrondi au centime par ligne annuelle. Aucun raccordement, déménagement, rabais CEL ou frais exceptionnel ajouté sans condition. |
| TAR-05 | Quatre profils électriques fictifs, simple/double, calendrier au quart d’heure Europe/Zurich ; trois catégories gaz explicitement fournies, deux produits. Aucune attribution automatique de catégorie au-delà des conditions sources. |
| TAR-06 | Reprise 2022–2027, renouvelable et non renouvelable, puissance en kVA, garanties d’origine réellement livrées ou absentes, assujettissement TVA explicite. Injection et soutirage distincts. |
| Recette | Tests des frontières calendaires et de puissance, TVA et unités, changements d’édition, rapprochements indépendants, classeur et rejeu identique. Bruts et 151 dépendances inchangés. |

Les profils sont synthétiques, sans mesure client ni disponibilité historique prouvée. Le moteur est une simulation exploratoire de barèmes publics, pas un service de facturation certifié. La comparaison B1 vers PC/PCS/PCD concerne un cas fictif satisfaisant les deux conditions d’éligibilité, sans équivalence générale des catégories. Les tarifs industriels historiques saisonniers et les prestations conditionnelles sont historisés mais ne donnent pas lieu à une facture complète automatique. Les marges et coûts réels d’approvisionnement demeurent inconnus.

Les prix et règles sont tirés des PDF archivés ; les pages officielles [électricité](https://www.viteos.ch/tarifs-electriques/) et [gaz](https://www.viteos.ch/tarifs-gaz-naturel-biogaz/) servent de contrôle de périmètre. Le JSON courant du fournisseur ne remplace pas les éditions PDF historiques. Les sorties détaillées demeurent locales sous `reports/phase06/`.
