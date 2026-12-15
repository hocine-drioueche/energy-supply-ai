# Chapitre 13 — Travail du Business Analyst et reporting

## Objectifs et prérequis

Transformer une demande vague en question mesurable, spécifier un indicateur et produire une restitution utilisable par un décideur. Prérequis : connaissances des chapitres précédents.

## 13.1 Partir de la question métier

« Les achats sont-ils bons ? » mélange prix, risque, qualité de service et horizon. Une question exploitable devient par exemple : « Pour la stratégie fictive équilibrée, quel volume reste exposé chaque jour de mars 2025 et quelles hypothèses expliquent le coût ? » Elle précise entité, période, métrique et population.

Le Business Analyst doit clarifier la décision, les utilisateurs, la fréquence, les règles de calcul, les seuils et les pièces de contrôle. Une information disponible ne doit pas décider du sujet à la place du besoin. Si les données internes manquent, reformuler l’étude comme simulation ou analyse de contexte.

Un cahier des charges utile sépare besoin, règle métier, critère d’acceptation et dépendance de données. Le fait qu’un écran existe n’établit pas qu’une exigence métier soit entièrement livrée. EnergySupply AI conserve 69 exigences, dont certaines restent conditionnelles ou partielles [P01].

## 13.2 Le contrat d’un indicateur

Chaque indicateur doit avoir un nom non ambigu, une formule, une unité, un périmètre, un calendrier, des sources, un traitement des absences, un responsable de lecture et des limites. Ajouter le nombre d’observations et l’état de qualification. Une moyenne sans population ni durée peut être trompeuse.

| Indicateur | Unité | Contrôle associé |
|---|---|---|
| Demande sélectionnée | MWh | Journées/créneaux complets et périmètre public ou fictif |
| Position ouverte | MWh | Convention demande moins ressources et séparation courts/longs |
| Couverture | % | Pondération par demande, surcouvertures conservées |
| Coût moyen | CHF/MWh | Même volume, devise et périmètre de coûts |
| Erreur de prévision | MWh/jour ou MWh/créneau | Horizon, disponibilité et couples complets |
| Risque de budget | CHF | Budget propre, horizon et scénario |
| Couverture GO | % | Éligibilité et correspondance temporelle |
| Intensité attribuée | gCO₂/kWh | Nature du facteur, année et composants manquants |

## 13.3 Du tableau au diagnostic

Décomposer une évolution avant d’expliquer sa cause : volume, profil, prix, change, catégorie et correction de données. Une corrélation entre froid et prix n’établit pas l’effet causal du froid sur le coût d’un portefeuille. Les interactions doivent rester visibles.

Une note de restitution peut tenir en cinq éléments : question, résultat, mécanisme de calcul, limites, décision ou investigation attendue. Par exemple : « 400 MWh supplémentaires sont nécessaires dans le scénario de froid ; l’achat simulé vaut 18 000 CHF au prix supposé ; ni prix exécutable ni disponibilité réelle n’est validé ; le gestionnaire doit examiner l’option. »

Présenter aussi les alternatives et l’incertitude quand elles changent la décision. Éviter une précision excessive si l’hypothèse dominante reste inconnue. Une réserve bloquante ne doit pas être cachée dans une note de bas de page éloignée de l’indicateur.

## 13.4 Dashboard, Excel et CSV

Un dashboard doit permettre de voir la population active, choisir des filtres cohérents et retrouver la preuve. Les huit vues du dashboard EnergySupply AI couvrent synthèse, qualité, prévisions, marchés, court terme, risques, tarifs et énergie verte. Le copilot M08 est une application distincte ; huit vues ne signifient donc pas une vue par module [P10].

Les exports doivent conserver sélection, unité, source et limites. Dans le prototype, les cellules Excel sont textuelles pour préserver les valeurs ; convertir explicitement avant calcul et contrôler décimales, dates et valeurs manquantes. Les textes CSV susceptibles d’être interprétés comme formules sont neutralisés : cela ne doit pas être confondu avec une modification du chiffre métier.

Un contrôle de téléchargement porte sur le fichier réellement obtenu, pas seulement sur la présence d’un bouton. La recette navigateur a rapproché une sélection de 365 lignes de prévision et 10 950 cellules Excel ; elle concerne cette version et ces parcours [P11].

## 13.5 Recette fonctionnelle et traçabilité

L’acceptation d’une fonction peut vérifier un calcul indépendant, un cas d’absence, une frontière de date, un changement d’heure et un refus hors contrat. Les critères doivent porter sur le résultat observable. Les tests de domaine référencés ne constituent pas une preuve de couverture de chaque ligne de code ni de conformité totale.

Conserver le lien entre exigence, implémentation, données et recette. Une exigence peut être « simulation uniquement » ou « partielle » : c’est une information utile, pas un échec à masquer. La matrice du projet distingue notamment gaz final, futures TTF, court terme opérationnel et contrôle humain transactionnel [P01].

## 13.6 Compétences transférables depuis la santé

Les habitudes de qualité, confidentialité, restitution aux métiers et analyse d’indicateurs sont transférables. La distinction entre population suivie et population de référence aide à comprendre les différences entre charge nationale, cantonale et clientèle. Les calendriers, révisions et responsabilités restent propres à l’énergie.

La continuité d’activité hospitalière peut aider à comprendre pourquoi un processus d’astreinte exige des rôles et une transmission fiable ; elle n’autorise pas à intervenir sur un réseau énergétique. La bonne posture consiste à utiliser son expérience des processus tout en apprenant les conventions spécifiques du nouveau métier.

## Exercices — chapitre 13

C13.1 — Reformuler « Le portefeuille est-il bien couvert ? » en une question mesurable avec cinq paramètres explicites.

C13.2 — Concevoir la fiche d’un taux de couverture : formule, unité, population, dates, absences et limite d’interprétation.

C13.3 — Un export affiche des valeurs numériques stockées comme texte. Quels contrôles effectuer avant une somme dans Excel ?

C13.4 — Rédiger en cinq phrases une note sur une hausse de coût de 10 % lorsque volume, prix et change ont tous évolué, sans inventer leur contribution.
