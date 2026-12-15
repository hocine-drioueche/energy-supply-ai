# Chapitre 1 — Fondamentaux physiques et unités

## Objectifs et prérequis

Distinguer puissance et énergie, passer d’une courbe de charge à un volume, reconnaître les grandeurs qui ne sont pas directement comparables et contrôler les ordres de grandeur. Prérequis : calcul de proportions et lecture d’un tableau.

## 1.1 Puissance, énergie et durée

La puissance est un débit d’énergie : elle décrit le rythme auquel une installation produit, consomme ou échange de l’énergie. L’énergie est la quantité accumulée sur une durée. Une consommation de 4 MWh ne précise pas si le site a appelé 4 MW pendant une heure ou 1 MW pendant quatre heures. Cette différence est décisive pour une capacité de réseau ou une pointe facturée.

Pour une puissance moyenne constante sur un intervalle, E = P × Δt. Si la puissance varie, sommer Pᵢ × Δtᵢ sur les intervalles. Avec P en MW et Δt en heures, E est en MWh. Un compteur cumulatif d’énergie exige d’abord une différence entre deux index ; un capteur de puissance exige une intégration temporelle. Additionner directement des MW mesurés toutes les quinze minutes ne donne pas des MWh.

| Grandeur | Unités | Conversion | Question métier |
|---|---|---|---|
| Puissance active | W, kW, MW, GW | 1 MW = 1 000 kW | Quel niveau est appelé pendant le créneau ? |
| Énergie active | Wh, kWh, MWh, GWh, TWh | 1 MWh = 1 000 kWh ; 1 GWh = 1 000 MWh | Quel volume faut-il couvrir ? |
| Durée | seconde, minute, heure | 15 minutes = 0,25 h | Combien d’heures sont réellement couvertes ? |
| Prix unitaire | CHF/MWh, EUR/MWh, ct./kWh | 1 ct./kWh = 10 CHF/MWh | À quelle unité le prix s’applique-t-il ? |
| Puissance apparente | VA, kVA, MVA | distincte de W et kW | Quelle contrainte électrique ou catégorie tarifaire ? |

Un wattheure vaut 3 600 joules. Les préfixes sont multiplicatifs : kilo vaut mille, méga un million et giga un milliard. Écrire MW/h pour désigner une quantité d’énergie est incorrect : MW/h représente une variation de puissance par unité de temps. La notation doit permettre un contrôle dimensionnel immédiat.

## 1.2 Courbe de charge et facteur de charge

Une courbe de charge décrit l’évolution de la puissance appelée ou produite. On doit connaître si chaque point est une valeur instantanée, une moyenne d’intervalle ou une énergie sur le créneau. Le pic d’une moyenne quinze minutes n’est pas nécessairement le pic instantané d’un équipement.

La puissance moyenne sur une période est E / T. Le facteur de charge est E / (Pmax × T), si le maximum et l’énergie concernent exactement la même installation et la même période. Il est sans dimension. Un facteur faible suggère un profil pointu ; il ne prouve pas à lui seul un gaspillage ou un mauvais contrat.

Exemple fictif : quatre puissances moyennes de 2, 4, 3 et 1 MW sur quatre quarts d’heure produisent 0,5 + 1 + 0,75 + 0,25 = 2,5 MWh. La moyenne sur l’heure est 2,5 MW ; le maximum d’intervalle est 4 MW ; le facteur est 2,5 / 4 = 62,5 %. Le calcul 2 + 4 + 3 + 1 = 10 MWh aurait surestimé l’énergie par quatre.

## 1.3 Calendrier physique et technologies

Une journée civile peut comporter 23, 24 ou 25 heures avec le changement d’heure. Une puissance constante de 10 MW représente alors 230, 240 ou 250 MWh. Les jours de l’année ne sont pas tous interchangeables. Une année bissextile et un produit défini sur une autre convention horaire demandent leur propre décompte.

Le photovoltaïque dépend du rayonnement et de la disponibilité de l’installation ; la puissance installée ne mesure pas l’énergie annuelle. L’hydraulique au fil de l’eau, les lacs d’accumulation et le pompage-turbinage ont des contraintes différentes. Une batterie stocke de l’énergie avec une puissance maximale, une capacité utile et un rendement ; le chauffage à distance est un service thermique, pas un synonyme de fourniture électrique.

Les pertes distinguent énergie injectée et énergie livrée. Pour livrer 100 MWh avec un rendement de chaîne hypothétique de 95 %, il faut 100 / 0,95 = 105,263 MWh à l’entrée. Le pourcentage de pertes est défini sur une base précise ; « ajouter 5 % » ne reproduit pas exactement une perte égale à 5 % de l’entrée.

## 1.4 Puissance active, réactive et apparente

Dans un cas sinusoïdal simplifié, P = S × cos φ. Avec S = 100 kVA et cos φ = 0,9, P = 90 kW. Une catégorie exprimée en kVA ne doit donc pas être convertie automatiquement en kW sans hypothèse. La puissance réactive participe au fonctionnement électrique sans se confondre avec l’énergie active achetée. L’analyse tarifaire doit identifier ce qui est réellement mesuré et facturé.

## 1.5 Dans le projet et réflexes professionnels

M01 harmonise les unités et les calendriers ; M02 travaille sur des énergies quotidiennes converties depuis une puissance moyenne ; M06 conserve les seuils de reprise exprimés en kVA. Les données publiques CH et NE restent distinctes. Les années partielles ne sont pas annualisées sans hypothèse [P01], [P03].

Avant tout calcul : relever grandeur, unité native, durée, périmètre et statut. Vérifier si une série est cumulée ou moyenne. Conserver les valeurs signées et les absences. Contrôler que la somme des créneaux reconstitue la période annoncée.

## Exercices — chapitre 1

C01.1 — Un site fictif consomme en moyenne 750 kW pendant huit heures. Calculer son énergie en kWh et MWh.

C01.2 — Quatre puissances moyennes quinze minutes valent 1, 2, 2 et 3 MW. Calculer énergie, moyenne horaire et facteur de charge.

C01.3 — Un contrat prévoit une puissance constante de 5 MW pendant une journée de 23 heures. Quel volume représente-t-il ? Pourquoi 120 MWh serait-il incorrect ?

C01.4 — Une installation de 200 kVA présente un facteur de puissance hypothétique de 0,85. Calculer sa puissance active et citer une donnée qui manque pour appliquer réellement une catégorie tarifaire.
