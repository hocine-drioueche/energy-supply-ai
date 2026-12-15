# Annexe C — Formulaire de calcul et contrôles

Les formules sont pédagogiques. Leurs hypothèses doivent être relues avant toute application. Aucune valeur manquante n’est remplacée implicitement par zéro.

| Calcul | Formule | Condition ou unité |
|---|---|---|
| Énergie d’intervalle | Eᵢ = Pᵢ × Δtᵢ | MW × h = MWh ; puissance moyenne d’intervalle |
| Énergie de période | E = somme(Eᵢ) | Intervalles complets et sans double compte |
| Puissance moyenne | Pmoy = E / T | MWh / h = MW ; durée réelle |
| Facteur de charge | E / (Pmax × T) | Maximum et énergie du même périmètre |
| Conversion de prix | ct./kWh × 10 = CHF/MWh | Devise et centimes explicités |
| Gaz en énergie | E = Vm × z × H | Conditions de volume et pouvoir calorifique compatibles |
| Prix capturé | somme(Eᵢ × prixᵢ) / somme(Eᵢ) | Même produit et volume ; dénominateur non nul |
| Coût FX | Coût CHF = coût EUR × X | X = CHF par EUR |
| Paiement FX pédagogique | N × (X − Kfx) | Reçu par l’acheteur exposé à l’euro dans cet exemple |
| Résiduel ouvert | R = demande − ressources | Positif = court dans le projet |
| Court brut | max(R, 0) | Ne pas compenser les créneaux avant prix |
| Long brut | max(−R, 0) | Excédent conservé, y compris prix négatif |
| Couverture volumique | somme(ressources) / somme(besoins) | Non plafonnée ; ne pas moyenner les taux simples |
| Coût moyen | coût total / volume comparable | Périmètre des coûts et devise explicites |
| Erreur de prévision | e = prévu − réalisé | Convention du manuel et du projet |
| Biais | somme(e) / n | Couples complets et horizon identique |
| MAE | somme(|e|) / n | Même unité que la cible |
| RMSE | racine(somme(e²)/n) | Sensible aux grandes erreurs |
| WAPE | somme(|e|) / somme(|réalisé|) | Multiplier par 100 pour un pourcentage |
| Couverture d’intervalle | nombre de réalisations dans les bornes / n | Niveau nominal et échantillon à préciser |
| Déséquilibre pédagogique | I = réalisé − programme | Convention distincte de l’erreur de prévision |
| Coût d’écart pédagogique | somme(Iᵢ × prixᵢ) | Pas une formule réglementaire universelle |
| Perte de budget | L = coût scénario − budget propre | CHF dans les simulations du projet |
| VaR empirique | valeur au rang plafond(α × N) | Définition discrète et tri croissant |
| ES par masse de queue | somme pondérée de queue / ((1 − α) × N) | Fraction au quantile et ex æquo explicites |
| Allocation GO trimestrielle | min(besoin, GO éligibles) | Pas de report entre trimestres dans le scénario |
| Déficit GO | max(besoin − GO éligibles, 0) | Éligibilité vérifiée avant le calcul |
| Couverture GO | somme(alloué) / somme(besoin) | Ne pas remplacer alloué par stock annuel |
| Facteur moyen | somme(Eᵢ × fᵢ) / somme(Eᵢ) | Facteurs de même méthode et périmètre |
| Tonnes attribuées | somme(E MWh × f gCO₂/kWh) / 1 000 | Ne prouve pas une émission physiquement évitée |
| TVA | assiette taxable × taux | Arrondi et exemptions selon ligne applicable |

## Dix contrôles à refaire avant de présenter un résultat

1. La question et la population correspondent-elles aux données ?
2. Les unités natives, les conversions et la devise sont-elles connues ?
3. Les bornes temporelles, le fuseau et les durées sont-ils cohérents ?
4. La version utilisée était-elle disponible à l’émission de la décision ?
5. Les créneaux absents et les cellules vides sont-ils distingués ?
6. Les signes longs/courts, erreurs et règlements sont-ils explicités ?
7. Les agrégations et pondérations respectent-elles le bilan ?
8. Les comparaisons utilisent-elles le même profil, contrat et horizon ?
9. Le résultat cite-t-il ses preuves, hypothèses et points non qualifiés ?
10. La conclusion reste-t-elle dans le périmètre réellement démontré ?

# Annexe D — Autoévaluation et restitution orale

Pour chaque chapitre, attribuer 0 si le concept ne peut pas être expliqué, 1 si la définition est restituée sans calcul, 2 si le calcul est refait avec unités et 3 si la limite et la décision sont argumentées. Une grille de quinze chapitres totalise au maximum 45 points ; ce score est un outil personnel de progression, pas une certification professionnelle.

Une présentation de synthèse peut suivre cinq diapositives : périmètre et sources ; volumes et calendrier ; portefeuille et coûts ; risque et incertitude ; décision proposée et réserves. Les chiffres de domaines distincts ne sont pas fusionnés pour obtenir un récit plus séduisant.

Questions de restitution : expliquer MW/MWh en une minute ; reconstruire une couverture pondérée ; interpréter un prix négatif ; distinguer erreur et déséquilibre ; décrire le dernier instant d’information ; expliquer une ES ; rapprocher une facture ; montrer pourquoi une couverture GO annuelle peut être insuffisante ; refuser une conclusion IA hors périmètre.

Le passage à une utilisation professionnelle réelle demande apprentissage des procédures de l’entreprise, qualification des données, revue contractuelle/réglementaire et contrôle des habilitations. Le manuel construit une base métier ; il ne remplace ni ces procédures ni une expérience opérationnelle encadrée.
