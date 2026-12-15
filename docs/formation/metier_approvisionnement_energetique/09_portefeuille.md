# Chapitre 9 — Gestion de portefeuille et couverture

## Objectifs et prérequis

Construire un bilan de volumes, lire les positions longues/courtes et calculer un coût moyen pondéré. Comprendre ce qu’une couverture réduit et ce qu’elle laisse ouvert. Prérequis : chapitres 4, 5 et 8.

## 9.1 Définir le portefeuille

Le portefeuille réunit besoins de vente, ressources de production et contrats d’achat/vente, dans un périmètre de décision. Un inventaire de contrats isolé n’est pas encore une position : il faut associer dates, profils et demande. La consommation prévue change, certains moyens deviennent indisponibles et les contrats peuvent être corrigés.

Un tableau de positions doit permettre de reconstruire chaque ligne. Les clés minimales comprennent stratégie ou entité, créneau, produit, énergie et devise. Le bilan de volume précède la valorisation. Les coûts sont calculés sur les bonnes dates avant agrégation.

## 9.2 Long, court et ouvert

Convention du projet : position ouverte = demande − livraison contractuelle. Une valeur positive est courte ; une valeur négative est longue. On définit besoin d’achat brut = max(position, 0) et excédent brut = max(−position, 0). Cette convention est explicitée car certains systèmes utilisent l’inverse.

Pour une demande de 100 MWh et une ressource de 120, la position est −20 MWh et la couverture 120 %. Ne pas plafonner à 100 % : la surcouverture expose à une revente et à un risque de prix. Elle n’est pas automatiquement une erreur ; elle peut être voulue, mais doit être visible.

Exemple : deux jours ont des positions +30 et −30 MWh. Le net est zéro, mais les achats bruts sont 30 et les excédents bruts 30. Si l’achat vaut 150 CHF/MWh et la revente 50, le coût résiduel est 4 500 − 1 500 = 3 000 CHF. La compensation avant valorisation aurait masqué ce coût.

## 9.3 Couverture de volume et couverture de prix

Le taux volumique est somme des ressources couvertes / somme des besoins, si les éléments sont comparables. La moyenne simple de pourcentages journaliers est généralement incorrecte. Un jour de 10 MWh couvert à 100 % et un jour de 100 MWh couvert à 50 % donnent 60/110 = 54,545 %, et non 75 %.

Une quantité couverte n’est pas toujours un prix fixé. Un contrat physique indexé peut couvrir la livraison et laisser le prix variable. Un instrument financier peut fixer une référence de prix sans couvrir le volume physique final. Le tableau de pilotage doit donc préciser ce que signifie « couvert » : quantité, prix, change, profil ou certificat.

La couverture réduit une exposition choisie ; elle ne supprime pas tous les risques. Le volume restant, l’écart de zone, le profil, les tolérances, la contrepartie et la liquidité peuvent encore produire des pertes.

## 9.4 Coût moyen et coût marginal

Deux achats fictifs de 60 MWh à 70 CHF/MWh et 40 MWh à 100 CHF/MWh coûtent 4 200 + 4 000 = 8 200 CHF. Le coût moyen pondéré est 82 CHF/MWh. Un achat complémentaire de 10 MWh à 120 porte le total à 9 400 CHF pour 110 MWh, soit 85,455 CHF/MWh.

Le coût marginal du complément, 120 CHF/MWh, n’est pas le nouveau coût moyen. Cette distinction permet d’expliquer une décision sans attribuer à tout le portefeuille le prix de la dernière transaction. Il faut aussi préciser si frais, change et certificats sont inclus.

## 9.5 Construire une stratégie de couverture

Définir l’objectif : stabilité de budget, réduction d’un risque extrême, sécurisation d’un volume ou autre critère explicite. Définir ensuite horizon, produits admis, limites, échéancier et contrôle humain. Une politique peut acheter par tranches, mais le pourcentage et le calendrier ne sont pas universels.

Comparer les stratégies sur les mêmes scénarios pour comprendre leurs différences. Une stratégie plus couverte peut présenter un coût absolu élevé mais une volatilité faible ; une autre peut avoir une faible perte par rapport à son propre budget tout en restant plus chère. Aucun classement unique ne remplace la préférence de risque et les contraintes de l’entreprise.

## 9.6 Dans le projet

M05 construit quatre stratégies indépendantes et cinq contrats fictifs. Les volumes, prix fixes et hypothèses de change ne sont pas des conditions négociées de Viteos. Les taux de couverture ne sont pas plafonnés, les courts et longs sont séparés et les mêmes scénarios sont partagés entre stratégies. Le risque porte sur le dépassement du budget propre à chaque stratégie [P05].

Les vues de court terme montrent un exemple de suppléance analytique : reconstruire la position et expliquer les écarts. Elles ne donnent pas accès à un portefeuille réel ni à une exécution de marché. Un Business Analyst doit pouvoir transmettre une synthèse claire et ses pièces de contrôle sans se substituer au gestionnaire habilité.

## Exercices — chapitre 9

C09.1 — Deux journées présentent demandes 10 et 100 MWh, couvertures 10 et 50 MWh. Calculer les taux quotidiens et le taux agrégé pondéré.

C09.2 — Demande 80 MWh, contrats 100 MWh. Donner position ouverte, volume long brut et taux de couverture.

C09.3 — Acheter 50 MWh à 60 et 150 MWh à 100 CHF/MWh. Calculer coût total et coût moyen pondéré.

C09.4 — Pourquoi une stratégie présentant une faible VaR de dépassement de son budget ne peut-elle pas être déclarée automatiquement la moins chère ?
