# Chapitre 15 — Cas de synthèse : du besoin au rapport

## Objectifs et prérequis

Réunir données, prévision, position, coût, déséquilibre et restitution dans un dossier contrôlable. Prérequis : chapitres 1 à 14. L’ensemble du cas est fictif et ne représente ni portefeuille ni facture d’une entreprise réelle.

## 15.1 Périmètres du dossier

Le volet court terme porte sur quatre créneaux d’une heure d’une journée fictive ordinaire. Le volet tarifaire reprend un client annuel de 10 000 kWh, distinct. Le volet GO porte sur des ventes annuelles fictives de 10 000 MWh, également distinctes. Ces univers servent à apprendre des mécanismes : on ne doit pas les joindre ou les sommer comme s’ils décrivaient un même client.

La devise du volet court terme est CHF ; aucune conversion FX n’y est requise. Les prix de règlement sont pédagogiques. Le contrat est physique et coûte 70 CHF/MWh pour 9 MWh à chaque créneau. Aucun financement, frais de transaction ou service réseau n’est inclus.

## 15.2 Données du court terme

| Créneau d’une heure | Demande prévue MWh | Ressource fixe MWh | Prix spot fictif CHF/MWh | Réalisé MWh | Prix pédagogique d’écart CHF/MWh |
|---|---|---|---|---|---|
| H1 | 10 | 9 | 100 | 11 | 200 |
| H2 | 12 | 9 | 120 | 11 | 50 |
| H3 | 8 | 9 | 60 | 8 | 80 |
| H4 | 14 | 9 | 80 | 15 | 150 |
| Total | 44 | 36 | sans moyenne non pondérée de coût | 45 | non sommable |

Contrôles préalables : les créneaux sont complets, durent chacun une heure, concernent le même périmètre et sont dans la même devise. Les données de réalisation sont réservées à l’évaluation après livraison. On suppose que la prévision et le prix de l’étape simulée étaient disponibles à la décision ; il s’agit d’une hypothèse du cas.

## 15.3 Construire la position et le coût

R = prévu − fixe donne +1, +3, −1 et +5 MWh. Les courts bruts totalisent 9 ; le long brut vaut 1 ; le net est 8. La couverture fixe agrégée est 36/44 = 81,818 %. La position longue du troisième créneau n’est pas reportée physiquement sur le quatrième.

Le coût fixe est 36 × 70 = 2 520 CHF. Le coût net spot est 1 × 100 + 3 × 120 − 1 × 60 + 5 × 80 = 800 CHF. Le coût d’approvisionnement du programme prévisionnel est donc 3 320 CHF pour 44 MWh, soit 75,455 CHF/MWh. Le crédit de revente de 60 CHF est conservé.

Le calcul suppose un ajustement parfait sur les volumes prévus à chaque créneau. Il ne prouve pas qu’un tel prix serait exécutable ni que le volume serait disponible dans un carnet réel. Une version industrielle ajouterait les contraintes et responsabilités applicables.

## 15.4 Après livraison : erreur et déséquilibre

Les réalisations sont 11, 11, 8 et 15 MWh, soit 45 MWh. Les erreurs prévu − réalisé sont −1, +1, 0 et −1 ; MAE = 0,75 MWh par créneau, RMSE = racine(3/4) = 0,866, biais = −0,25 et WAPE = 3/45 = 6,667 %. La différence de total n’est que −1 MWh, mais les erreurs absolues totalisent 3 MWh.

Le programme ajusté suit la prévision. Avec I = réalisé − programme, les écarts sont +1, −1, 0 et +1 MWh. Selon le règlement pédagogique signé I × prix, le coût d’écart est 200 − 50 + 0 + 150 = 300 CHF. Le coût final simplifié vaut 3 620 CHF pour 45 MWh, soit 80,444 CHF/MWh. Il ne s’agit pas du calcul réglementaire suisse d’énergie d’ajustement.

## 15.5 Autres volets : tarif et GO

Le client annuel distinct de 10 000 kWh est traité selon le chapitre 11 : 2 156 CHF HT, 174,64 CHF de TVA et 2 330,64 CHF TTC sous les hypothèses indiquées. Le résultat ne mesure ni coût interne d’approvisionnement ni marge.

Le scénario annuel GO distinct conserve 2 500 MWh de ventes par trimestre et 1 000, 1 600, 3 700, 3 700 MWh de GO éligibles. L’allocation est de 7 600 MWh et la couverture de 76 %. Les déficits de T1/T2 et excédents de T3/T4 restent séparés. Une égalité annuelle de quantités ne suffit pas.

## 15.6 Restitution attendue

Une synthèse de quinze minutes doit présenter : population et données ; conventions ; positions brutes et nettes ; coût du programme et règlement d’écart ; qualité de prévision ; réserves ; investigations complémentaires. Les volets tarif et GO sont annoncés comme univers distincts pour éviter une fausse consolidation.

Exemple de formulation : « Sur quatre heures fictives, le besoin prévu de 44 MWh est couvert à 81,8 % par le contrat fixe. L’ajustement pédagogique conduit à 3 320 CHF, puis à 3 620 CHF après l’écart illustratif au réalisé. Ces montants excluent frais, réseau et contraintes réelles ; aucun ordre n’est exécuté. »

Le dossier transmis doit permettre de refaire les calculs. Une capture de graphique seule est insuffisante : joindre tableau d’entrée, unités, hypothèses, versions, contrôles et définition de chaque indicateur.

## Exercices — chapitre 15

C15.1 — Reconstituer positions courtes/longues, couverture fixe, coût fixe et coût spot du cas sans utiliser les totaux intermédiaires.

C15.2 — Calculer erreurs de prévision et coût d’écart avec les conventions du cas. Expliquer pourquoi les deux signes diffèrent.

C15.3 — Le prix du créneau H4 augmente de 80 à 100 CHF/MWh, les volumes restant inchangés. Quel est l’effet sur le coût du programme et le coût final simplifié ?

C15.4 — Rédiger une synthèse séparant les trois univers du cas et citer au moins cinq éléments à qualifier avant un usage opérationnel réel.
