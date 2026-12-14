---
document_id: COPILOT_METHODS_001
rag_indexing_allowed: true
remote_usage_allowed: true
document_type: original_project_methodology
---

# Méthodes générales du copilot

## Données et qualité

Une série publique nationale décrit le territoire national ; une série cantonale décrit son canton. Elles ne mesurent pas le portefeuille réel d’un fournisseur. La qualité des données distingue un créneau absent, une cellule vide, un doublon et une valeur signée. Une absence n’est pas un zéro. Les empreintes et les références d’enregistrements permettent de retrouver les données utilisées.

## Prévisions et erreurs

La MAE mesure la moyenne des erreurs absolues, dans l’unité de la cible. La RMSE donne davantage de poids aux grandes erreurs. Le biais est la prévision moins l’observation : un biais positif indique une surestimation moyenne. Le WAPE rapporte la somme des erreurs absolues à la somme des observations en valeur absolue ; il est indéfini lorsque ce dénominateur est nul.

La couverture empirique d’un intervalle est la proportion d’observations comprises entre ses bornes. Elle doit être lue avec la largeur des intervalles et la taille de l’échantillon. Une évaluation rétrospective ne démontre ni la disponibilité historique des données ni une performance future. Un modèle non promu reste expérimental.

## Marchés et périmètres

Un prix spot, un prix à terme, un tarif de vente et un coût interne d’approvisionnement sont des concepts distincts. Chaque prix conserve son produit, sa monnaie, son unité et sa période. Un indice national de prix à la consommation ne mesure pas un prix de gros. Une pondération du panier de consommation n’est pas une exposition de portefeuille ni une part de marché.

## Court terme et couverture

La position ouverte est la demande moins le volume contractuel fixe. Une position positive représente un besoin résiduel, une position négative un excédent. Les besoins courts et excédents longs se calculent par date puis se présentent séparément ; leur compensation nette ne décrit pas les volumes bruts à gérer. La couverture pondérée rapporte le volume fixe total à la demande totale ; elle peut dépasser la demande.

## Risques et budgets

Une VaR de budget décrit un quantile de la perte simulée par rapport au budget du scénario. L’ES ou CVaR décrit la moyenne de la queue des pertes selon la convention de masse retenue. Ces mesures dépendent des hypothèses et de l’horizon ; elles ne certifient pas un risque réglementaire ou une perte maximale. Des stratégies indépendantes et des horizons différents ne s’additionnent pas.

## Tarifs et factures

Une facture simulée applique un tarif public à un profil hypothétique. Elle ne constitue pas une facture réelle ni une estimation des coûts internes d’achat du fournisseur. Les options, puissances, taxes et périodes doivent rester explicites. Un désaccord entre sources se conserve et se signale ; le copilot ne corrige pas un montant publié.

## Garanties d’origine et environnement

La couverture en garanties d’origine dépend de l’éligibilité des lots et de l’alignement temporel avec les ventes. Un total annuel suffisant peut laisser un déficit trimestriel. Un excédent de trimestre ne se reporte pas automatiquement vers un autre trimestre. Une simulation n’effectue ni achat ni annulation et ne certifie pas une conformité réglementaire.

Une production publiée n’est pas nécessairement qualifiée comme réalisée. Un mix déclaré ne mesure pas une production propre du fournisseur. Une attribution environnementale calculée avec des facteurs directs ne démontre pas des émissions physiques évitées, une rentabilité ou une causalité.

## Actions et contrôle humain

Les outils du copilot lisent des résultats et calculent des indicateurs. Toute transaction, nomination, modification de contrat, notification ou publication relève d’une décision humaine hors interface. Une demande textuelle de confirmation ne donne pas au copilot un pouvoir d’exécution.
