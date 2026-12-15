# Chapitre 11 — Tarification, factures et reprise

## Objectifs et prérequis

Décomposer une facture, comparer des barèmes à périmètre constant et reconnaître les conditions d’éligibilité. Prérequis : unités, périmètres et contrats.

## 11.1 Prix de gros et tarif de détail

Un prix de marché de gros n’est pas une facture client. Le tarif peut comprendre énergie, utilisation du réseau, mesure, redevances publiques et supplément réseau. Des parts fixes, de puissance, d’énergie ou dépendantes d’une plage temporelle peuvent coexister. Les structures et options évoluent ; la grille applicable doit être datée [S19], [S20].

Une différence entre tarif de vente et prix spot ne reconstitue pas la marge d’un fournisseur. Achats historiques, profil, couverture, coûts d’exploitation, pertes, risques et obligations peuvent intervenir. Les coûts internes de Viteos sont inconnus dans le projet : aucune marge réelle n’est déduite.

## 11.2 Une grille est un contrat de calcul

Pour chaque ligne, relever composante, unité, montant HT/TTC, date d’effet, territoire, catégorie, profil de référence, éventuelle condition et assiette de taxe. Une date dans un nom de PDF ne prouve pas sa date d’effet. Deux documents avec un même prix mais des conditions différentes sont deux éditions à conserver.

| Composante pédagogique | Formule | Point d’attention |
|---|---|---|
| Énergie | kWh × ct./kWh / 100 | Saison, produit et plage horaire |
| Réseau variable | kWh × ct./kWh / 100 | Territoire et catégorie |
| Puissance | kW ou kVA × tarif de puissance | Durée, maximum et unité exacte |
| Part fixe | abonnement par période | Année complète ou prorata qualifié |
| Mesure | montant selon la grille | Ne pas l’omettre si séparé |
| Taxes et redevances | assiette × taux ou montant | Certaines assiettes et exemptions diffèrent |
| TVA | assiette taxable × taux applicable | Ne pas l’appliquer aveuglément à toutes les lignes |

Le taux normal suisse publié par l’AFC est de 8,1 % ; son application à une ligne dépend de l’assiette et du cadre en vigueur [S29]. Une facture pédagogique doit séparer cette référence générale des hypothèses particulières du calcul.

## 11.3 Exemple complet de facture fictive

Consommation annuelle : 10 000 kWh. Prix d’énergie fictif 10 ct./kWh, réseau 8 ct./kWh, autres composantes variables supposées taxables 2 ct./kWh. Part fixe : 120 CHF ; mesure : 36 CHF. Toutes les lignes de cet exemple sont supposées soumises au taux normal, sans exemption.

Énergie : 1 000 CHF ; réseau : 800 CHF ; autres variables : 200 CHF ; fixe et mesure : 156 CHF. Total HT = 2 156 CHF. TVA = 2 156 × 0,081 = 174,636 CHF, arrondie à 174,64. Total = 2 330,64 CHF. Le coût moyen TTC est 0,233064 CHF/kWh, soit 23,3064 ct./kWh.

Le calcul ne constitue pas un tarif Viteos. Dans une facture réelle, les lignes, arrondis et exemptions peuvent modifier le total. La multiplication d’un TTC unitaire déjà arrondi peut donner un autre résultat que l’arrondi de chaque ligne annuelle : la convention doit être documentée.

## 11.4 Comparer deux années

Conserver le même profil, les mêmes volumes et les mêmes options pour isoler l’effet du barème. Puis analyser séparément changement de volume, de mix horaire et de catégorie. Si le client consomme moins et paie davantage, plusieurs facteurs peuvent se combiner ; un seul pourcentage global ne les explique pas.

Un passage de catégorie ou de produit n’est pas une simple mise à jour de prix. Vérifier puissance, consommation et conditions territoriales. Les grilles publiques Viteos doivent être lues dans leur édition applicable ; une page actuelle ne remplace pas un PDF historique [S21], [S30].

Pour le gaz, contrôler période de référence, conversion en énergie, option biogaz et assiette des composantes. Une option écologique ne signifie pas forcément une réduction de toutes les taxes. Dans EnergySupply AI, des assiettes historiques sont maintenues comme hypothèses et non certifiées [P08].

## 11.5 Reprise de l’électricité produite

Distinguer soutirage, injection et autoconsommation. Une énergie autoconsommée ne peut pas être comptée une seconde fois comme injectée. La rémunération de l’injection peut dépendre de la période, de la technologie, de la puissance et des conditions du barème. La rémunération d’une GO est un objet distinct du paiement de l’énergie.

La TVA du producteur, le statut de la livraison des GO et la catégorie d’installation doivent être explicites. Une limite en kVA ne devient pas automatiquement une limite en kW. Ne pas généraliser un barème de reprise d’une commune ou d’une édition à toutes les installations suisses.

## 11.6 Dans le projet

M06 a structuré les grilles publiques et construit des factures et reprises fictives. Deux totaux GC-MT 2026 restent non rapprochés ; le désaccord PDF/site sur une composante gazière 2027 reste visible. Aucun montant source n’est corrigé pour imposer l’égalité. Les simulations ne sont pas des factures réelles certifiées [P08].

## Exercices — chapitre 11

C11.1 — Convertir un tarif de 12,5 ct./kWh en CHF/MWh, puis calculer son coût pour 20 MWh.

C11.2 — Refaire la facture fictive : 10 000 kWh, total variable 20 ct./kWh, fixe 120 CHF, mesure 36 CHF, TVA 8,1 % sur l’ensemble.

C11.3 — Deux factures annuelles diffèrent mais les volumes et la catégorie ont changé. Quelle méthode permet d’isoler l’effet du tarif ?

C11.4 — Une installation produit 100 MWh, en autoconsomme 40 et injecte le reste. Quel volume d’injection peut être valorisé, avant les autres conditions du barème ?
