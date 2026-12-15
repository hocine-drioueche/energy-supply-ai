# Chapitre 6 — Energy Data Management et qualité

## Objectifs et prérequis

Définir le contrat d’une donnée, qualifier ses dates et produire des contrôles utiles au métier. Prérequis : unités et acteurs ; expérience de la donnée recommandée.

## 6.1 Ce que fait un EDM

Un système Energy Data Management collecte, contrôle, historise, rapproche et diffuse des séries utiles à l’énergie : comptages, courbes de charge, prévisions, programmes, contrats et règlements. Il doit permettre de retrouver pourquoi un chiffre a été calculé avec telle version. Stocker un CSV ne suffit pas à assurer cette traçabilité.

L’unité d’analyse doit être choisie : point de livraison, compteur, zone, client, portefeuille ou installation. Une série agrégée peut perdre des caractéristiques nécessaires à une décision locale. Un total national propre ne garantit pas qu’une donnée client soit disponible ni que les pertes et échanges soient réconciliés.

## 6.2 Contrat de données minimal

| Champ ou règle | Utilité métier |
|---|---|
| Source et licence | Comprendre l’autorité, les droits et les restrictions de transfert |
| Série, produit et périmètre | Ne pas confondre charge, injection, prix ou production |
| Unité native et convertie | Rendre le calcul auditable |
| Début/fin d’intervalle et fuseau | Associer la mesure au bon créneau |
| Date d’émission et de publication | Déterminer ce qui pouvait être connu |
| Date de réception et édition | Prouver la capture locale et les révisions |
| Clé métier et règles de doublon | Identifier les collisions légitimes ou erronées |
| Statut réalisé/estimé/prévu | Empêcher une confusion d’usage |
| Valeur brute, valeur interprétée et motif de rejet | Préserver les absences et erreurs sources |
| Empreinte du fichier et version du code | Reproduire une transformation |

Une plateforme de transparence peut fournir charge, production, échanges et équilibrage ; la disponibilité d’un thème ne garantit pas la couverture de chaque pays, produit et période. ENTSO-E décrit ces familles de données, qui doivent ensuite être qualifiées série par série [S06].

## 6.3 Trois temps et deux sortes d’absence

Le temps de validité décrit le phénomène : énergie livrée entre 10 h et 10 h 15. Le temps de publication décrit la mise à disposition ; le temps de réception décrit l’arrivée dans le système local. Une correction publiée à J+10 ne peut pas être utilisée comme connaissance à J−1 dans un backtest opérationnel.

Distinguer absence d’un créneau attendu et créneau présent avec valeur vide. Sur une journée ordinaire en quinze minutes, 96 intervalles sont généralement attendus dans le calendrier civil considéré ; les changements d’heure demandent 92 ou 100 créneaux. Le compte doit être construit à partir des bornes temporelles, pas d’une constante copiée dans tout le code.

Exemple : 95 créneaux présents, dont un vide, sur un calendrier attendu de 96. La présence est 95/96 = 98,958 %, mais seulement 94 valeurs sont renseignées, soit 97,917 %. La journée n’est complète selon aucune de ces deux définitions. Une somme partielle ne doit pas être renommée total journalier complet.

## 6.4 Réconciliation et agrégation

Réconcilier consiste à expliquer un écart à périmètre, durée et convention identiques. Une identité simplifiée peut relier injection, soutirage, pertes et échanges, mais ses composantes doivent être définies. Une différence due au fuseau ou à une frontière de mesure n’est pas une simple erreur d’arrondi.

Une moyenne de prix doit préciser sa pondération. La somme de puissances nécessite des durées communes ; une consommation et une production nette ne peuvent être additionnées sans schéma de bilan. Pour le comptage cumulatif, traiter explicitement remise à zéro, remplacement du compteur et corrections.

Une valeur extrême peut être vraie. Conserver les prix négatifs, corrections signées et taux de stockage hors repère en les signalant. Une détection statistique décrit un écart à une référence ; elle ne justifie pas automatiquement une exclusion. Toute imputation doit identifier variable, méthode et usage ; ne pas fabriquer une cible de consommation pour satisfaire un modèle.

## 6.5 Données connues à date et révisions

Une sélection « as of » choisit une édition disponible avant un instant donné. Elle exige une preuve de disponibilité. La date inscrite dans le nom du fichier, la date d’observation et une mention « mise à jour » ne garantissent pas la première publication historique.

Si seules des archives révisées sont disponibles, qualifier l’analyse de rétrospective. On peut alors étudier relations et erreurs, mais pas revendiquer une performance de décision avec information réellement disponible à l’époque. Cette distinction est centrale dans EnergySupply AI, dont plusieurs sources n’ont pas une disponibilité historique prouvée [P03], [P04].

## 6.6 Reporting de qualité et exploitation

Un rapport utile décrit lignes attendues/reçues, doublons, trous, cellules absentes, valeurs non finies, ruptures de schéma et réconciliation. Il précise ce qui bloque et ce qui est seulement signalé. Un taux global de qualité peut masquer la perte des seuls créneaux coûteux ou des pointes de consommation.

La rétention des bruts permet de revenir à l’observation source. Les empreintes détectent un changement d’octets, mais ne prouvent pas à elles seules la justesse économique. Sauvegarde, contrôle d’intégrité et validation métier sont complémentaires.

## 6.7 Dans le projet

M01 structure quinze familles de sources, des archives immuables et un catalogue DuckDB. Les erreurs Excel sont conservées ; les fichiers GO signés ne sont pas dédupliqués en inventant une identité de transaction. Les données non qualifiées restent en staging. Les actualisations API sont explicites, sans ordonnanceur de production [P04].

## Exercices — chapitre 6

C06.1 — Sur une journée de 96 créneaux, 94 lignes existent et deux valeurs sont vides. Calculer présence et complétude en valeurs.

C06.2 — Une révision publiée le 10 février corrige une consommation du 15 janvier. Peut-elle être utilisée dans une décision simulée du 14 janvier ? Justifier.

C06.3 — Deux fichiers présentent le même jour civil mais des sommes différentes. Citer quatre contrôles avant d’affirmer qu’un fichier est faux.

C06.4 — Une valeur de prix négative est automatiquement remplacée par zéro. Expliquer l’effet possible sur coût, volatilité et risque.
