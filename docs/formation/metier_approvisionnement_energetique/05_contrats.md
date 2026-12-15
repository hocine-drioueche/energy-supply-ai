# Chapitre 5 — Produits, contrats, règlement et change

## Objectifs et prérequis

Lire une fiche de contrat, calculer son volume livré, distinguer couverture physique et financière et comprendre l’effet du change. Prérequis : chapitres 1 et 4.

## 5.1 La fiche d’identité d’un contrat

Un contrat décrit un objet précis. Relever parties, énergie, point de livraison, période, calendrier, profil de quantité, devise, prix, indexation, tolérances, paiement, garanties, responsabilités et conditions de défaut. La simple association d’un nom de produit et d’un prix ne suffit pas à reconstruire un coût ou une position.

Dans une fiche pédagogique, distinguer les champs indispensables au calcul, les conditions commerciales et les clauses juridiques à expertiser. Un analyste peut contrôler la cohérence des unités sans conclure qu’un contrat est juridiquement exécutable. Les identifiants doivent permettre de retrouver la version signée et les avenants.

| Champ | Exemple fictif | Conséquence analytique |
|---|---|---|
| Livraison | Zone CH, janvier d’une année donnée | Ne pas mélanger zones et maturités |
| Profil | 2 MW toutes les heures prévues au contrat | Convertir en MWh avec les vraies durées |
| Prix | 80 EUR/MWh fixe | Calculer obligation en EUR avant conversion |
| Référence FX | CHF par EUR, valeur de 0,95 | Multiplier l’obligation EUR par le taux |
| Tolérance | Aucune dans le cas pédagogique | Tout écart reste ouvert selon l’hypothèse |
| Règlement | Livraison physique dans cet exemple | Éviter de compter un second achat spot du même volume |

## 5.2 Base, pointe et profil

Un produit Base correspond à une puissance sur toutes les heures contractuelles de la période. Un produit Peak suit des heures et jours définis par ses spécifications ; ne pas supposer une plage universelle. Un contrat profilé peut suivre une courbe de consommation ou de production particulière.

Une quantité fixe de 2 MW sur un mois hypothétique de 31 jours de 24 heures représente 1 488 MWh. Si la période contient un changement d’heure, utiliser la durée effective du produit. Une livraison journalière constante en MWh n’est pas identique à une puissance constante en MW sur les journées courtes et longues.

Pour le contrat ICE Endex TTF étudié, les spécifications distinguent unité de négociation, durée de livraison et quantité physique ; elles mentionnent aussi les journées de 23/24/25 heures. Cet exemple prouve l’importance de la fiche du produit et non l’existence d’une convention valable pour tout contrat gazier [S09].

## 5.3 Physique, financier et double comptage

Un achat physique apporte un volume contractuel au bilan commercial. Une couverture financière verse ou reçoit un montant lié à une référence, sans nécessairement livrer la quantité finale au site. Les deux peuvent réduire une exposition de prix, mais ne se comptabilisent pas de la même façon.

Exemple pédagogique : demande de 100 MWh, prix spot S et prix fixe K = 70 CHF/MWh. Avec un contrat physique de 100 MWh à K, le coût d’énergie simplifié est 7 000 CHF. Avec achat spot des 100 MWh et couverture financière payant 100 × (S − K), le coût net est 100S − 100(S − K) = 7 000 CHF. Ajouter simultanément 7 000 CHF de fourniture physique et l’achat spot complet compterait deux fois le volume.

Ce résultat suppose quantité, période et référence parfaitement alignées. Un profil de consommation différent, une autre zone, une tolérance ou un défaut de contrepartie fait réapparaître des risques. Le paiement d’une couverture n’efface pas un besoin physique de livraison.

## 5.4 Clearing, marges et liquidité

La compensation centralisée organise les garanties et le règlement de produits admis. Une marge initiale mobilise des ressources pour couvrir le risque ; la marge de variation suit l’évolution de valeur selon les règles applicables. Une couverture économiquement utile peut donc créer un besoin de trésorerie à court terme. Garantie déposée et coût final de l’énergie ne sont pas interchangeables [S13].

Dans une relation bilatérale, les garanties et conditions de crédit peuvent différer. Le Business Analyst doit savoir où s’arrête son modèle : une simulation de coût qui ignore financement et appels de marge ne constitue pas un budget complet de trésorerie.

## 5.5 Devise, fixing et couverture FX

Définir explicitement X = CHF par EUR. Une obligation de 10 000 EUR vaut 9 500 CHF à X = 0,95 et 10 200 CHF à X = 1,02. La hausse de CHF par EUR renchérit cet achat en CHF. Avec une cotation inverse EUR par CHF, le calcul demanderait une division : le libellé est indispensable.

Dans une représentation pédagogique, une couverture de change de nominal N EUR au taux Kfx verse N × (X − Kfx) CHF à l’acheteur exposé à l’euro. Si le coût à convertir est exactement N × X, le coût net devient N × Kfx. Si le coût EUR varie avec le prix spot ou le volume, un nominal fixe ne couvre pas toute l’obligation.

Une moyenne mensuelle de change n’était pas connue au début du mois. Pour une reconstruction à date, retenir un fixing connu à l’instant de décision et conserver son âge. Le choix d’un fixing contractuel doit rester distinct d’un taux de contexte statistique [P03].

## 5.6 Dans le projet

M05 utilise cinq contrats fictifs, des flux en EUR/CHF et une couverture de change hypothétique. Les paiements fixes sont conservés dans le stress de défaut de livraison selon une hypothèse explicite. Le projet ne modélise pas tous les financements, garanties, spreads et clauses d’une contrepartie réelle [P05].

## Exercices — chapitre 5

C05.1 — Calculer le volume d’un produit de 3 MW pendant trente journées de 24 heures et son coût à 60 EUR/MWh.

C05.2 — Convertir une obligation de 25 000 EUR en CHF avec X = 0,96. Quel serait le coût à X = 1,01 ?

C05.3 — Une couverture financière de 100 MWh paie S − 70 par MWh. À S = 90, calculer achat spot, paiement reçu et coût net. Préciser le sens du paiement.

C05.4 — Un budget d’énergie est stabilisé par un futures, mais des marges doivent être versées avant livraison. Pourquoi le budget de coût ne suffit-il pas à mesurer le besoin de trésorerie ?
