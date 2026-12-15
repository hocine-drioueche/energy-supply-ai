# Chapitre 8 — Gestion opérationnelle à court terme

## Objectifs et prérequis

Comprendre programme, nomination, ajustement et déséquilibre ; structurer une journée de contrôle et un diagnostic d’incident. Prérequis : données, marchés et prévisions.

## 8.1 Du besoin prévu au programme

La prévision estime une demande ; un programme décrit des volumes organisés pour une livraison. Une nomination est une déclaration selon un processus contractuel et technique. Elle ne constitue pas un synonyme de calcul statistique ni nécessairement une transaction d’achat.

Le fournisseur peut participer à un groupe-bilan géré par une autre entité. Le responsable de groupe-bilan agrège les programmes et assume les responsabilités définies par son contrat. Les rôles, formats et délais doivent être lus dans les documents applicables, et non déduits d’un schéma simplifié [S03], [S24].

Le rôle du Business Analyst est de préparer des données fiables, d’expliquer les écarts et de produire une restitution contrôlable. L’habilitation à modifier un programme ou négocier un volume relève du processus de l’entreprise. Dans le prototype, aucun exécuteur réel n’est disponible.

## 8.2 Une journée type de suivi

| Étape pédagogique | Contrôle | Livrable |
|---|---|---|
| Préparation | Données reçues, fuseaux, versions et horizon | État de disponibilité |
| Prévision | Référence, modèle, intervalle et réserves | Besoin prévu par créneau |
| Position | Achats, production disponible, ventes et périmètre | Résiduel court/long |
| Simulation d’ajustement | Quantité, prix hypothétique, risque et contraintes | Proposition chiffrée, sans exécution |
| Suivi | Nouveaux événements et nouvelles prévisions | Écart expliqué et version de décision |
| Réconciliation | Réalisé, programme, corrections et prix | Bilan rétrospectif et trace d’incident |

Les délais réels de marché ou de nomination ne sont pas fixés dans ce tableau. Une procédure de production doit reprendre les versions actuelles des contrats et systèmes concernés.

## 8.3 Positions et déséquilibres : conventions

Définissons un résiduel prévisionnel R = demande prévue − ressources programmées. R positif signifie un besoin d’achat ; R négatif, un excédent. Après livraison, définissons pour l’exemple pédagogique I = consommation réalisée − programme de consommation couvert. I positif représente un manque relatif au programme ; I négatif représente un excédent. Il faut relire les conventions du décompte réel avant de transposer ces signes.

La fréquence de 50 Hz est une grandeur de fonctionnement du système ; l’énergie d’ajustement règle les écarts commerciaux suivant une méthode de prix. Swissgrid publie les informations correspondantes. Le coût d’un écart ne peut pas être remplacé par le prix spot sans justification [S23]. L’activation de réserves pour stabiliser le réseau ne se confond pas avec l’achat Intraday d’un fournisseur [S04].

## 8.4 Exemple d’ajustement

Une prévision initiale fictive de 2 500 MWh est couverte par 2 500 MWh. Une nouvelle information porte le besoin prévu à 2 900 MWh : le résiduel devient 400 MWh et la couverture 2 500/2 900 = 86,207 %. À un prix d’ajustement commercial hypothétique de 45 CHF/MWh, l’achat simulé coûte 18 000 CHF, hors autres coûts.

Si le réalisé est finalement 2 950 MWh, les 400 MWh ajustés ne suppriment pas tout l’écart : le manque par rapport au nouveau programme de 2 900 est encore 50 MWh. Dans une tarification pédagogique à 100 CHF/MWh pour ce manque, le règlement supplémentaire serait de 5 000 CHF. Ce dernier calcul illustre une convention, pas la formule suisse réelle de facturation des déséquilibres.

Une erreur compensée sur la journée peut rester coûteuse créneau par créneau. Des écarts +10 et −10 MWh à des prix de 200 et 50 CHF/MWh représentent 2 000 − 500 = 1 500 CHF selon cette convention illustrative, malgré un volume net nul.

## 8.5 Alertes, incidents et piquet

Une alerte doit désigner objet, période, seuil, gravité, preuve, destinataire de rôle et action attendue. Un seuil fictif de 15 % d’écart n’est pas une limite opérationnelle validée. Distinguer une source absente, une correction de mesure, une dérive de prévision, une rupture de contrat et un problème de réseau.

Une procédure locale peut suivre : constater, qualifier le périmètre, vérifier les sources, figer les preuves, estimer l’impact, escalader au rôle habilité et consigner la clôture. Les procédures d’urgence ou de conduite d’installation relèvent des exploitants compétents. Ce manuel ne donne pas de manœuvre électrique ou gazière à effectuer sur une installation réelle.

Le piquet est une organisation d’astreinte avec responsabilités, remplaçants, canaux et délais. Il ne se résume pas à un tableau de bord allumé. Le suivi doit assurer continuité et transmission d’un état fiable ; une alerte automatisée sans traitement défini peut augmenter le bruit opérationnel.

## 8.6 Dans le projet

M04 fournit positions et ajustements fictifs. Les contrôles techniques du paquet et des journaux sont testés, mais OPS-06/07/08 restent partiels : pas de flux réel, rapport quotidien opérationnel automatisé ni simulation complète d’un service de piquet métier. La demande réelle de demain reste refusée. Le guide de diagnostic n’est pas une habilitation à intervenir [P01], [P07].

## Exercices — chapitre 8

C08.1 — Prévision initiale 1 000 MWh, couverture 900 MWh, nouvelle prévision 1 100 MWh. Calculer résiduel et couverture avant nouvel achat.

C08.2 — Deux créneaux affichent I = +10 et −10 MWh, à des prix pédagogiques de 200 et 50 CHF/MWh. Calculer coût net et expliquer pourquoi le volume net ne suffit pas.

C08.3 — Quelle différence entre une nomination, une transaction Intraday et une activation de réserve réseau ?

C08.4 — Un journal technique ne peut plus être écrit alors que les données sont intactes. Quelle réponse est cohérente avec le prototype, et que faut-il conserver ?
