# Chapitre 4 — Marchés de l’énergie et formation des prix

## Objectifs et prérequis

Distinguer horizons de marché, mécanismes de négociation et références de prix. Expliquer pourquoi deux prix d’une même énergie peuvent diverger. Prérequis : chapitres 1 à 3.

## 4.1 Du long terme à la livraison

L’approvisionnement est une suite de décisions prises avec une information progressivement enrichie. Plusieurs mois avant livraison, la quantité future est incertaine ; la veille, une prévision récente est disponible ; pendant la journée, de nouveaux événements peuvent demander un ajustement. Chaque horizon répond à un besoin différent, et non à un classement simple entre « bon marché » et « cher ».

Le spot désigne des échanges à court terme selon les conventions du produit. Le Day-Ahead concerne principalement une livraison le lendemain ; l’Intraday permet des ajustements plus proches de la livraison. Les contrats à terme fixent aujourd’hui des conditions relatives à une période future. Un prix à terme contient des anticipations et des conditions de couverture ; ce n’est pas une prévision certaine du futur prix spot.

| Marché ou contrat | Finalité pédagogique | Question préalable |
|---|---|---|
| Day-Ahead | Programmer une partie du besoin du lendemain | Quelle zone et quelle résolution de livraison ? |
| Intraday | Corriger une position quand l’information évolue | Quel délai avant livraison et quelle liquidité ? |
| Forward | Convenir d’une livraison future bilatérale | Quelles clauses, garanties et flexibilités ? |
| Futures | Utiliser un produit standardisé à terme | Quel sous-jacent et quel règlement ? |
| Option | Acquérir un droit sous conditions | Quel prix d’exercice, prime et échéance ? |
| Énergie d’ajustement | Régler le déséquilibre constaté selon les règles du système | Quelle convention de signe et quelle version de calcul ? |

## 4.2 Enchère et négociation continue

Dans une enchère, les ordres sont regroupés puis appariés selon un mécanisme défini. Dans la négociation continue, des ordres compatibles peuvent se rencontrer au fil de l’eau. Les heures de fermeture, contraintes de bloc, règles de volume et modalités de livraison dépendent du marché. Un horaire trouvé dans une brochure historique ne doit pas être inscrit définitivement dans un processus courant.

Le 5 novembre 2026, EPEX SPOT a confirmé le passage des enchères suisses Day-Ahead et Intraday à une unité de temps de quinze minutes, effective pour les livraisons du 4 novembre 2026. La brochure horaire de 2024 n’est donc pas une description actuelle suffisante. Ce changement ne rend pas les historiques antérieurs nativement quarts-horaires [S11].

La Suisse conserve des spécificités de marché. Il ne faut pas supposer que toutes les modalités du couplage européen s’y appliquent identiquement. Pour un cas opérationnel, ouvrir les règles actuelles, relever zone, date d’effet, unité de temps et fenêtre de négociation.

## 4.3 Une lecture simple du prix marginal

Dans une illustration simplifiée, classer des offres par prix croissant puis satisfaire la demande permet d’expliquer l’ordre de mérite. Supposons trois blocs disponibles : 20 MW à 10 CHF/MWh, 30 MW à 50 CHF/MWh et 40 MW à 100 CHF/MWh. Pour une demande de 60 MW, le troisième bloc est nécessaire ; un prix marginal hypothétique de 100 CHF/MWh peut en résulter.

Cette illustration n’est pas un simulateur de bourse : ordres complexes, réseau, disponibilités et règles d’appariement réelles ajoutent des contraintes. Elle montre surtout que le coût technique moyen des centrales n’est pas nécessairement le prix de marché de l’heure. Une évolution de demande ou d’offre peut modifier le bloc nécessaire et produire une variation forte du prix.

Un prix négatif ne signifie pas une énergie sans coûts économiques. Il peut exister des contraintes techniques, des incitations ou des coûts de modification de production. Une installation ayant vendu à prix fixe peut subir ou bénéficier d’un autre mécanisme que le prix spot affiché. Supprimer les observations négatives détruirait une information pertinente.

## 4.4 Lire et comparer une cotation

L’identité d’un prix comprend au minimum énergie, lieu/hub, produit, période de livraison, devise, unité, instant d’observation et nature de la valeur. Distinguer transaction exécutée, meilleure offre, meilleur achat, prix de règlement et indice moyen. Le spread achat-vente et la profondeur du carnet comptent : un écran ne garantit pas une exécution de tout volume au prix affiché.

EEX référence notamment des Swiss Power Futures Base, avec plusieurs maturités. Il ne faut pas en déduire qu’un produit Peak est disponible pour chaque zone ou chaque échéance ; le catalogue et les spécifications font foi [S12]. Le TTF gazier appartient à un autre sous-jacent : une corrélation avec l’électricité ne transforme pas un contrat gaz en couverture électrique exacte.

Exemple fictif : prix de trois heures 40, 100 et −20 EUR/MWh ; consommations 1, 3 et 1 MWh. La moyenne arithmétique des prix est 40 ; le coût est 40 + 300 − 20 = 320 EUR ; le prix capturé par ce profil est 64 EUR/MWh. La pondération par volume change la réponse métier.

## 4.5 Risques de lecture et intégrité du marché

Un indice mensuel rétrospectif n’est pas une cotation disponible au début du mois. Une courbe de contrats continus peut changer de maturité par rollover ; ses variations mêlent alors marché et changement d’instrument. Toute comparaison de rendements doit vérifier ces ruptures.

Les obligations de transparence et d’intégrité du marché constituent un domaine professionnel distinct. L’ElCom décrit des obligations suisses et l’articulation avec REMIT ; leur application à un acteur et à un produit doit être examinée dans le cadre réglementaire courant. Une analyse statistique d’un mouvement de prix ne démontre pas une manipulation [S14].

## 4.6 Dans le projet

M03 analyse prix spot, volatilité, change, stockage et contexte météorologique. Le Baseload quotidien OFEN reste un indice public historique, pas un prix de contrat interne. Les exports Investing sont locaux, les contrats TTF homogènes ne sont pas qualifiés et MKT-02 demeure conditionnel. Les valeurs spot négatives sont conservées et ne sont pas logarithmisées [P03], [P04].

## Exercices — chapitre 4

C04.1 — Un site fictif consomme 2 MWh à 30 CHF/MWh puis 8 MWh à 90 CHF/MWh. Calculer le prix moyen simple et le prix moyen pondéré payé.

C04.2 — Pourquoi un contrat pour décembre observé en octobre n’est-il pas comparable sans précaution à une moyenne spot annuelle ?

C04.3 — Une ancienne brochure présente des prix horaires suisses. Peut-on supposer la même résolution pour des livraisons de décembre 2026 ? Quelle source consulter ?

C04.4 — Une série de prix passe de −10 à 20 EUR/MWh. Calculer la variation absolue et expliquer pourquoi un rendement logarithmique n’est pas défini sur cette transition.
