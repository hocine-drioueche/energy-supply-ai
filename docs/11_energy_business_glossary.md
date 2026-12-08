# 11 - Glossaire métier énergétique

Ce document accompagne le développement d'EnergySupply AI.
Il présente progressivement les connaissances métier
nécessaires à un Business Analyst en approvisionnement.

## Chapitre 01 - Unités et fondamentaux

### Puissance

La puissance mesure le rythme de production ou de
consommation d'énergie.

Unités : W, kW, MW, GW.

- 1 kW = 1 000 W.
- 1 MW = 1 000 kW.
- 1 GW = 1 000 MW.

### Énergie

L'énergie représente une quantité produite ou consommée.

Unités : Wh, kWh, MWh, GWh, TWh.

- 1 MWh = 1 000 kWh.
- 1 GWh = 1 000 MWh.
- 1 TWh = 1 000 GWh.

### Relation puissance et énergie

Énergie (MWh) = Puissance moyenne (MW) x Durée (h).

Exemple :
Une puissance constante de 10 MW pendant 3 heures
correspond à 30 MWh.

### Gaz naturel

Le m3 mesure le volume de gaz.
Le kWh mesure son contenu énergétique.

Un m3 de gaz naturel représente approximativement
10 à 12 kWh, selon sa composition et les conditions
de mesure.

### Prix de l'énergie

Les prix de gros sont généralement exprimés en EUR/MWh
ou en CHF/MWh.

Certains prix internationaux du gaz sont exprimés
en USD/MMBtu.

Exemple fictif :
100 MWh achetés à 85 EUR/MWh coûtent 8 500 EUR,
hors frais supplémentaires.

## Chapitre 02 - Organisation du marché énergétique

### Chaîne de valeur

Production -> Transport -> Distribution -> Consommation.

- Production : générer de l'énergie.
- Transport : acheminer l'énergie sur de longues distances.
- Distribution : acheminer l'énergie jusqu'aux consommateurs.
- Fourniture : vendre de l'énergie aux clients.
- Approvisionnement : acquérir l'énergie nécessaire aux besoins.

### Principaux acteurs

| Acteur | Rôle |
|---|---|
| Viteos | Production, fourniture et distribution |
| Swissgrid | Transport électrique national |
| ElCom | Régulation du secteur électrique suisse |
| OFEN | Politique énergétique et statistiques |
| EPEX SPOT | Marchés électriques à court terme |
| EEX | Marchés énergétiques, notamment à terme |
| ENTSO-E | Coopération européenne des gestionnaires de transport |
| Pronovo | Garanties d'origine suisses |
| MétéoSuisse | Observations et prévisions météorologiques |
| Gaznat | Approvisionnement et transport de gaz |

### Premiers termes métier

- Load : puissance appelée sur le réseau.
- Forecast : prévision des besoins futurs.
- Spot : marché de livraison à court terme.
- Forward : contrat à livraison future.
- Portfolio : ensemble des positions et contrats.
- Hedging : couverture contre les risques.
- TTF : référence européenne du marché du gaz.
- GO : garantie d'origine.
- EDM : Energy Data Management.

### Application aux chiffres de Viteos

Électricité distribuée en 2025 : 483 GWh.

Conversion :
483 GWh = 483 000 MWh.

Puissance moyenne annuelle :
483 000 / 8 760 = 55,14 MW.

Cette moyenne ne représente ni la consommation horaire
réelle ni la puissance maximale appelée.

Source : Rapport de gestion Viteos 2025, page 12.

## Chapitres suivants

Les chapitres seront ajoutés progressivement en fonction
de l'avancement du projet.

## Chapitre 03 - Production, transport et distribution

### Technologies énergétiques

- Hydroélectricité : production électrique à partir de l'eau.
- Photovoltaïque : conversion du rayonnement solaire en électricité.
- Biogaz : gaz issu de la dégradation de matières organiques.
- Biométhane : biogaz épuré répondant aux spécifications requises.
- Pompe à chaleur : transfert de chaleur grâce à un apport énergétique.
- Batterie : stockage et restitution de l'énergie électrique.
- CAD : chauffage à distance.

### Approvisionnement

Besoin résiduel = Demande prévue - Ressources disponibles.

Les ressources comprennent notamment la production propre
disponible et les achats contractualisés.

Exemple fictif :

- Demande prévue : 1 200 MWh.
- Production hydraulique : 150 MWh.
- Production photovoltaïque : 100 MWh.
- Achats contractualisés : 700 MWh.
- Besoin résiduel : 250 MWh.

À un prix hypothétique de 90 CHF/MWh,
le coût complémentaire est de 22 500 CHF.

### Vocabulaire

- Baseload : puissance constante sur toutes les heures
  d'une période de livraison.
- Peakload : livraison pendant des plages de pointe définies.
- Courbe de charge : évolution temporelle de la puissance.
- Position longue : ressources supérieures aux besoins.
- Position courte : ressources inférieures aux besoins.
- Position ouverte : volume net exposé au marché.
- Taux de couverture : ressources couvertes / besoins x 100.

## Chapitre 04 - Gestion du court terme

### Marchés et opérations

- Day-Ahead : marché pour une livraison le lendemain.
- Intraday : marché permettant des ajustements proches
  de la livraison.
- Nomination : déclaration d'un programme énergétique.
- Déséquilibre : écart entre position programmée et
  volumes effectivement réalisés.
- Équilibrage : maintien de l'équilibre entre injections
  et soutirages.
- Piquet : disponibilité opérationnelle pour intervenir
  en cas de problème.

### Prévisions et risques

- Forecast Error : écart entre observation et prévision.
- Backtesting : évaluation sur des données historiques.
- Risque de volume : incertitude sur les quantités nécessaires.
- Risque de prix : incertitude sur les prix de marché.
- Risque de change : incertitude liée aux devises.
- Hedging : couverture contre les risques financiers.

### Gestion des données énergétiques

EDM signifie Energy Data Management.

Un système EDM centralise, contrôle, historise et met
à disposition les données énergétiques.

Il peut gérer notamment les courbes de charge,
les prévisions, les mesures et les programmes énergétiques.

### Exemple opérationnel fictif

Prévision initiale de gaz : 2 500 MWh.
Nouvelle prévision après une vague de froid : 2 900 MWh.
Volume déjà acheté : 2 500 MWh.

Besoin complémentaire : 400 MWh.
Taux de couverture : 86,21 %.

À un prix hypothétique de 45 CHF/MWh,
le coût complémentaire est de 18 000 CHF.

Cet exemple illustre le lien entre météorologie,
prévision statistique et gestion de portefeuille.

Les calculs sont simplifiés et ne représentent pas
les opérations réelles de Viteos.
