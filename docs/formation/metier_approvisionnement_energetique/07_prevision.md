# Chapitre 7 — Prévision de consommation et évaluation

## Objectifs et prérequis

Relier horizon de décision, données disponibles et évaluation. Calculer les erreurs, lire un intervalle et différencier une expérience statistique d’une prévision exploitable. Prérequis : chapitre 6 ; notions de statistique.

## 7.1 Commencer par la décision

Une prévision doit préciser cible, unité, zone, granularité, horizon, instant d’émission et usage. « Prévoir la consommation » peut désigner l’énergie quotidienne CH à sept jours, une puissance locale quinze minutes à deux heures ou un profil client annuel. Ces tâches ne sont pas interchangeables et n’ont pas les mêmes variables disponibles.

Le besoin métier peut porter sur le volume central, une pointe, un quantile élevé ou un coût d’erreur asymétrique. Réduire une MAE moyenne ne garantit pas de réduire les écarts pendant les heures coûteuses. Avant de choisir un algorithme, définir le résultat attendu et le critère de décision, tout en conservant une évaluation statistique indépendante.

## 7.2 Saisonnalité, météo et variables explicatives

Les consommations peuvent présenter tendances et cycles annuels, hebdomadaires et intrajournaliers. Les jours fériés, changements d’activité, températures et équipements peuvent modifier ces relations. Une température de station est un proxy, pas nécessairement la température ressentie par toute une clientèle.

Les degrés-jours de chauffage peuvent être définis, dans un exemple, par DJ = max(Tbase − Tmoyenne, 0). Le seuil, la station et la convention de moyenne doivent être explicités. Avec Tbase = 18 °C et Tmoyenne = 10 °C, le résultat est 8 degrés-jours. Cette construction n’établit pas à elle seule une causalité ni un rendement de chauffage.

Pour prévoir demain, utiliser une prévision météo émise avant la décision ou des observations passées disponibles. Une température effectivement observée demain est une information future. Même si elle améliore fortement les scores, son utilisation transformerait la tâche et créerait une fuite temporelle.

## 7.3 Références, modèles et protocole temporel

Comparer d’abord une persistance et une référence saisonnière. Une référence hebdomadaire doit elle-même être disponible : pour un horizon de sept jours, la valeur J−7 n’est pas nécessairement connue à l’émission. Un modèle simple correctement aligné est plus pertinent qu’un modèle complexe utilisant le futur.

Les familles possibles comprennent régression régularisée, modèles de séries temporelles et arbres de gradient boosting. Elles doivent être choisies selon la cible et l’information disponible, sans attribuer un effet causal à un coefficient ou à une importance de variable.

Séparer apprentissage, sélection, calibrage d’intervalle et test. Une validation à origine glissante respecte la succession des décisions ; un partage aléatoire classique peut exposer le modèle aux régimes et observations futurs. Le test doit rester hors choix de paramètres ; un historique déjà exploré ne devient pas totalement aveugle par changement de nom [S15].

## 7.4 Mesurer les erreurs

Dans ce manuel, l’erreur ponctuelle e = prévu − réalisé. Le biais positif indique une surestimation moyenne. Le déséquilibre d’un bilan sera défini séparément au chapitre 8, pour éviter de transporter un signe d’un calcul à l’autre.

| Indicateur | Formule | Interprétation et limite |
|---|---|---|
| Biais | moyenne(e) | Les erreurs positives et négatives se compensent |
| MAE | moyenne(|e|) | Erreur absolue moyenne dans l’unité de la cible |
| RMSE | racine(moyenne(e²)) | Sensibilité accrue aux grosses erreurs |
| WAPE | somme(|e|) / somme(|réalisé|) | Ratio agrégé ; indéfini si le dénominateur est nul |
| Couverture | fraction des réalisations dans l’intervalle | À lire avec niveau nominal, taille et période |
| Largeur moyenne | moyenne(borne haute − borne basse) | Une grande largeur peut obtenir une couverture peu utile |

Exemple fictif : réalisations 100, 120 et 80 MWh ; prévisions 110, 110 et 90. Les erreurs sont +10, −10 et +10. MAE = 10 MWh ; RMSE = 10 MWh ; biais = +3,333 MWh ; WAPE = 30/300 = 10 %. Un biais relativement faible ne prouve donc pas une faible erreur absolue.

## 7.5 Intervalles et décision sous incertitude

Un intervalle nominal à 90 % exprime un objectif probabiliste sous les hypothèses du modèle ; il ne signifie pas que 90 % du volume est acheté ni qu’un événement extrême est impossible. Évaluer couverture et largeur par horizon, saison et régime de consommation. Une couverture mesurée sur quelques observations ne qualifie pas une fréquence future précise.

Un calibrage simple peut utiliser les résidus absolus d’un ensemble distinct. Pour n résidus et un niveau p, une règle utilisée dans le projet retient le rang plafond((n + 1) × p), si ce rang est disponible. La dépendance temporelle, la dérive et le choix de fenêtre restent des limites. Ne pas élargir l’intervalle après lecture du test puis annoncer que ce même test est indépendant.

Si la prévision porte d’abord sur une puissance, convertir l’intervalle en énergie avec la durée du jour cible. Une largeur fixe de 1 MW ne devient pas une largeur fixe de 24 MWh les jours de 23 ou 25 heures.

## 7.6 Surveillance et réentraînement

Surveiller erreurs, biais, couverture, absences et évolution des caractéristiques. Un PSI ou un seuil de MAE est un signal descriptif qui demande analyse ; il n’identifie pas automatiquement la cause et ne garantit pas un taux de fausses alertes. Les fenêtres qui se chevauchent ne sont pas des incidents indépendants.

Un réentraînement contrôlé produit un candidat séparé, conserve la recette et exige une évaluation distincte avant remplacement. Disponibilité des données, performance statistique et décision de promotion constituent trois conditions différentes.

## 7.7 Dans le projet

M02 évalue des cibles publiques CH/NE aux horizons 1/2/7 jours. L’instant de décision retenu est minuit Europe/Zurich ; le dernier jour complet utilisé est J−H−1. Les modèles et intervalles restent gelés pendant le test 2025 et le suivi 2026. La disponibilité historique n’est pas prouvée, les intervalles sous-couvrent et les modèles ne sont pas promus. Les six candidats ne prouvent pas une amélioration future [P03], [P06].

## Exercices — chapitre 7

C07.1 — Pour réalisations 100, 120, 80 et prévisions 110, 110, 90 MWh, recalculer biais, MAE, RMSE et WAPE.

C07.2 — Pourquoi un mélange aléatoire des jours d’hiver et d’été peut-il produire une évaluation trompeuse pour une décision à date ?

C07.3 — Trois intervalles [95;105], [100;115], [75;85] accompagnent les réalisations 100, 120, 80. Calculer couverture et largeur moyenne.

C07.4 — Une version météo est publiée à 08 h et la décision simulée a lieu à 07 h. Peut-on l’utiliser ? Quelle version faudrait-il rechercher ?
