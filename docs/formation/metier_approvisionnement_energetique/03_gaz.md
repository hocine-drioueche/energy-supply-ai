# Chapitre 3 — Gaz : volumes, énergie, transport et stockage

## Objectifs et prérequis

Convertir un volume avec ses conditions de référence, distinguer PCI et PCS, comprendre le rôle des infrastructures et interpréter correctement importations et stockage. Prérequis : chapitres 1 et 2.

## 3.1 La mesure volumique ne suffit pas

Un compteur de gaz mesure un volume dans des conditions de température et de pression. Le volume de référence peut différer du volume mesuré. Le contenu énergétique dépend aussi de la composition du gaz. Une conversion doit donc identifier le volume de référence et le pouvoir calorifique, ou un coefficient global explicitement fourni.

Une écriture pédagogique est E = Vm × z × H, avec Vm en m³ mesurés, z le coefficient sans dimension de conversion aux conditions de référence et H en kWh par m³ de référence. Dans une facture réelle, les conventions et la méthode du fournisseur font foi. Si le coefficient global intègre déjà z, on ne l’applique pas une seconde fois [S08].

Exemple fictif : Vm = 12 000 m³, z = 0,98 et H = 11,2 kWh/m³ de référence. Le volume corrigé est 11 760 m³ ; l’énergie est 131 712 kWh, soit 131,712 MWh. À 40 EUR/MWh, le coût de la seule énergie serait 5 268,48 EUR. Ni le coefficient ni le prix de cet exemple ne doivent être repris comme barème réel.

## 3.2 Pouvoir calorifique et conventions

Le PCS, pouvoir calorifique supérieur, et le PCI, pouvoir calorifique inférieur, diffèrent notamment par le traitement de la chaleur de condensation de l’eau. Mélanger une quantité PCS et un prix ou rendement PCI peut fausser une comparaison. Une conversion fixe entre les deux ne doit pas être imposée sans composition et convention connues.

Le normo-mètre cube suppose des conditions de référence. Écrire seulement « Nm³ » sans préciser la convention du contrat laisse une ambiguïté. Les prix internationaux peuvent être publiés en USD/MMBtu ; ils ne sont pas directement comparables à des EUR/MWh. Il faut convertir l’unité énergétique, la devise et la période de référence. Dans un calcul pédagogique avec 1 MMBtu ≈ 0,293071 MWh, 3 USD/MMBtu correspondent à environ 10,236 USD/MWh avant change et ajustements de produit.

## 3.3 Production, importation et livraison

Le gaz peut être acheminé par gazoduc ou après liquéfaction, transport maritime et regazéification. Les capacités, points d’entrée, maintenances et contraintes de transport influencent la disponibilité. Une référence de prix à un hub n’inclut pas automatiquement l’ensemble des coûts d’acheminement jusqu’au client final.

Le TTF est un point virtuel de négociation aux Pays-Bas, pas une qualité universelle de gaz ni un compteur suisse. Le contrat ICE Endex examiné prévoit un transfert physique de droits au TTF, une cotation en EUR/MWh et une unité contractuelle fondée sur une puissance et une durée de livraison [S09]. Des produits utilisant une référence TTF peuvent avoir des modalités différentes : le nom seul ne suffit pas.

Le système gazier dispose de mécanismes de flexibilité : stockage, portefeuille de contrats, adaptation des entrées/sorties et flexibilité liée au gaz présent dans le réseau. Cette flexibilité ne signifie pas que tout écart commercial est gratuit ni que le réseau remplace un contrat de stockage. Les processus européens de bilan gazier constituent une référence documentaire, pas une règle suisse automatiquement applicable [S10].

## 3.4 Lire un indicateur de stockage

Distinguer stock énergétique en TWh, capacité de référence, taux de remplissage en %, débit d’injection et débit de soutirage. Le taux de remplissage n’indique pas combien de jours de consommation seront garantis : la demande et les débits disponibles varient. Un stockage européen ne constitue pas un stock détenu par une entreprise suisse.

Si un fichier affiche 102 % de remplissage, ne pas plafonner automatiquement la valeur à 100 %. Vérifier changement de capacité, définition, révision, périmètre et date de publication. Dans le projet, les taux supérieurs à 100 % sont signalés et conservés ; leur explication n’est pas inventée [P04].

## 3.5 Importations nettes et consommation finale

Un solde d’échanges ne mesure pas directement une consommation finale : stockage, variations du gaz dans les conduites, périmètres, transit et conventions peuvent intervenir. Un rapprochement comptable n’est possible qu’après définition de toutes les composantes. La divergence entre deux séries ne prouve donc pas à elle seule une erreur de l’une.

EnergySupply AI conserve les importations gazières et les agrégats mensuels dans leurs définitions natives. FOR-02 reste conditionnel faute de cible de consommation finale qualifiée. Le manuel explique comment une prévision gazière pourrait être construite, sans prétendre qu’elle est opérationnellement disponible [P01], [P04].

## 3.6 Questions à poser avant toute analyse gazière

Quel est le hub, le point de livraison, le fuseau et la journée gazière ? La quantité est-elle en volume ou en énergie, en PCI ou PCS ? Le prix concerne-t-il du spot, un mois futur ou une moyenne historique ? La série comprend-elle stockage et transit ? Quelle édition était connue au moment de la décision ? Une seule réponse manquante peut empêcher une agrégation fiable.

## Exercices — chapitre 3

C03.1 — Convertir 5 000 m³ avec z = 1,02 et H = 10,8 kWh/m³ de référence. Donner l’énergie en MWh.

C03.2 — Un taux de remplissage passe de 60 % à 66 %. Donner la variation en points et la variation relative. Peut-on en déduire un volume injecté sans capacité connue ?

C03.3 — Pourquoi une moyenne World Bank du gaz européen ne suffit-elle pas à valoriser un contrat futures TTF pour un mois précis ?

C03.4 — Un coefficient global de 11 kWh/m³ intègre déjà la correction de volume. Un analyste multiplie encore par z = 0,98. Identifier l’erreur et son effet.
