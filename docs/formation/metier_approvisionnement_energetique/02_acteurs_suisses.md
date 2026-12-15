# Chapitre 2 — Organisation du secteur énergétique suisse

## Objectifs et prérequis

Identifier qui produit, transporte, distribue, vend, achète, mesure, équilibre et régule. Comprendre pourquoi une même facture peut regrouper plusieurs prestations et pourquoi les périmètres des acteurs ne sont pas interchangeables. Prérequis : chapitre 1.

## 2.1 Deux chaînes à distinguer

La chaîne physique suit la production, le transport, la distribution et l’usage final. La chaîne commerciale suit les contrats, les achats, les ventes, les programmes et les règlements. Un fournisseur peut acheter une énergie produite par une autre entreprise ; un gestionnaire de réseau peut transporter l’énergie d’un fournisseur distinct. Les chemins contractuels ne décrivent pas le trajet individuel des électrons.

La séparation des fonctions évite une erreur fréquente : attribuer à un distributeur l’intégralité de la production correspondant aux volumes qu’il distribue. Un volume distribué mesure une activité de réseau, pas nécessairement la vente propre, la production propre ou le besoin résiduel d’achat de l’entreprise.

## 2.2 Carte des acteurs

| Acteur | Fonction à connaître | Ce qu’il ne faut pas en déduire |
|---|---|---|
| Producteur | Transforme une ressource en énergie et exploite des installations | Sa capacité installée n’est pas sa production disponible |
| Gestionnaire de transport | Exploite le réseau de transport et contribue à sa sûreté | Il n’est pas le vendeur de tous les clients finaux |
| Gestionnaire de distribution | Exploite le réseau local et ses interfaces de mesure | Les volumes distribués ne sont pas un portefeuille commercial complet |
| Fournisseur | Vend une offre et facture l’énergie aux clients | Son mix contractuel ne prouve pas une production propre |
| Responsable de groupe-bilan | Porte la responsabilité d’un bilan commercial agrégé | Tout fournisseur n’exploite pas lui-même un groupe-bilan |
| Négociant | Accède aux marchés et prend ou couvre des positions | Son prix observé ne révèle pas les coûts internes d’un fournisseur |
| Client final | Consomme selon un profil et un contrat | Son énergie annuelle seule ne décrit pas ses pointes |

Swissgrid assure la fonction de gestionnaire national du réseau de transport électrique. Les groupes-bilan agrègent des productions, consommations et échanges dans un cadre contractuel avec Swissgrid [S03]. La fréquence de référence du réseau interconnecté est de 50 Hz ; la stabilité ne relève pas d’un simple équilibre de factures annuelles [S04].

L’ElCom est l’autorité indépendante de régulation de l’électricité ; l’OFEN publie des statistiques et porte des missions de politique énergétique. Pronovo intervient dans les garanties d’origine et leur système d’enregistrement. ENTSO-E rassemble les gestionnaires européens de transport électrique et exploite une plateforme de transparence [S01], [S05], [S06].

Gaznat exerce des activités d’approvisionnement et de réseau gazier en Suisse occidentale. Son rôle ne se confond ni avec celui de Swissgrid ni avec celui d’un fournisseur local d’électricité [S07]. Viteos fournit le cas d’usage régional du projet ; aucune donnée interne de ses clients ou de ses achats n’est disponible dans EnergySupply AI [P02].

## 2.3 Approvisionnement de base et accès au marché

Le marché électrique suisse conserve une distinction entre approvisionnement de base et marché libre. Le seuil de 100 MWh annuels par site est un repère essentiel pour analyser l’accès au marché ; le droit concret, la définition du site, les démarches et la version de la règle doivent être contrôlés. Il ne faut pas extrapoler une règle française ou européenne à une situation suisse [S01], [S02].

Pour un Business Analyst, l’éligibilité n’est pas qu’une étiquette : elle conditionne l’univers de contrats comparables. Avant de comparer deux offres, vérifier la zone de réseau, le groupe tarifaire, la période, le produit énergétique et les taxes. Un tarif de vente réglementé et une cotation de gros n’ont pas la même fonction.

## 2.4 Réseau, zone de prix et échanges transfrontaliers

Une frontière administrative, une zone de marché et un périmètre de comptage ne coïncident pas automatiquement. Un flux physique mesuré à une interconnexion n’est pas nécessairement égal au programme commercial d’un contrat. Les contraintes de réseau et les pertes interviennent dans la réalisation physique des échanges.

Une entreprise peut réduire son exposition à un prix de référence sans supprimer son risque d’écart entre zones. C’est le début de la notion de risque de base : acheter un instrument lié à une autre zone ne garantit pas une couverture exacte du prix réellement payé.

## 2.5 Responsabilités et questionnement BA

Devant une anomalie, identifier le responsable du fichier, le propriétaire économique du risque et le décideur métier. Une erreur de mesure relève d’abord du processus de mesure et de réconciliation ; un volume insuffisamment couvert relève du portefeuille ; un problème de stabilité du réseau relève de la conduite et des acteurs habilités.

Dans le secteur hospitalier, la distinction entre établissement, territoire et population rappelle l’importance des périmètres. Cette analogie aide à lire un indicateur ; elle ne remplace pas les règles physiques et contractuelles de l’énergie. Le manuel ne transpose aucune donnée de patient ou d’établissement réel.

## 2.6 Dans le projet

Les modules séparent données publiques nationales/cantonales, profils fictifs et publications fournisseurs. La qualité d’un modèle sur la charge suisse ne démontre pas une qualité sur la clientèle d’une entreprise. L’assistant doit citer la population utilisée avant toute conclusion [P01], [P02].

## Exercices — chapitre 2

C02.1 — Une entreprise annonce 500 GWh distribués. Peut-on déduire qu’elle a produit 500 GWh ? Donner deux explications possibles.

C02.2 — Un client consomme 80 MWh par an et souhaite comparer une offre de gros à sa facture. Quelles vérifications sont nécessaires avant la comparaison ?

C02.3 — Classer les actions suivantes : publier une statistique nationale, équilibrer le réseau, tenir un registre GO, calculer une position fictive. Associer un acteur ou le projet à chacune.

C02.4 — Une série CH sert à prévoir une consommation interne de fournisseur. Expliquer pourquoi le périmètre est insuffisant, même si le modèle présente une faible MAE.
