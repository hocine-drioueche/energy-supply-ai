# Chapitre 12 — Transition énergétique, mix et garanties d’origine

## Objectifs et prérequis

Distinguer flux physique, attribut d’origine et indicateur environnemental. Construire un bilan GO temporel et lire un scénario de transition sans surinterprétation. Prérequis : chapitres 1, 2 et 9.

## 12.1 Trois objets différents

La production décrit de l’énergie générée par une installation. La fourniture décrit une livraison commerciale aux clients. Une garantie d’origine associe un attribut documenté à une quantité de production selon le système concerné. Ces trois objets peuvent être échangés ou déclarés par des acteurs différents.

Une GO n’indique pas le trajet physique d’électrons jusqu’à une prise. Elle ne constitue pas automatiquement une réduction physique d’émissions ni la preuve d’une nouvelle capacité construite. Elle sert à tracer et attribuer l’origine dans le cadre du système applicable. Pronovo décrit le registre et les étapes correspondantes [S17].

Les unités de certificat doivent être relues dans le registre : le projet conserve les unités natives des fichiers suisses en kWh avant ses conversions explicites. Ne pas supposer qu’une ligne ou un identifiant équivaut partout à 1 MWh.

## 12.2 Cycle de vie d’une GO

Le schéma pédagogique suit enregistrement d’installation, mesure/validation de production, émission, transfert et annulation pour un usage déterminé. La date de production, la date d’évaluation d’un fichier, la date de transfert et la validité ne sont pas interchangeables. Un stock détenu ne signifie pas une annulation déjà effectuée pour un client.

Les corrections signées et mouvements doivent être conservés. Une transaction négative n’est pas forcément une production physiquement négative : elle peut représenter une correction. Des lignes identiques sans identifiant unique de transaction ne justifient pas une déduplication automatique.

## 12.3 Marquage et temporalité suisse

L’OFEN indique que le marquage trimestriel s’applique à partir de l’année de livraison 2027. La correspondance temporelle des GO devient donc un enjeu de couverture ; une égalité annuelle ne garantit pas une adéquation trimestrielle [S16].

Le guide officiel distingue comptabilité trimestrielle et communication annuelle : l’existence d’une règle trimestrielle n’implique pas que le marquage transmis au client devienne une publication trimestrielle. Le détail des échéances, catégories, instruments admis et exceptions doit être relu dans l’édition applicable [S18].

Dans le scénario du projet, aucune quantité excédentaire d’un trimestre n’est reportée sur un autre. Cette règle de simulation explicite ne remplace pas une revue complète de conformité du portefeuille réel.

## 12.4 Pourquoi 100 % annuel peut donner 76 %

Exemple fictif : ventes de 2 500 MWh dans chacun des quatre trimestres, soit 10 000 MWh. Les GO éligibles disponibles par trimestre sont 1 000, 1 600, 3 700 et 3 700 MWh, soit également 10 000. L’allocation est limitée trimestre par trimestre au minimum entre besoin et quantité éligible.

| Trimestre | Besoin MWh | GO disponibles MWh | Allouées MWh | Déficit MWh | Excédent MWh |
|---|---|---|---|---|---|
| T1 | 2 500 | 1 000 | 1 000 | 1 500 | 0 |
| T2 | 2 500 | 1 600 | 1 600 | 900 | 0 |
| T3 | 2 500 | 3 700 | 2 500 | 0 | 1 200 |
| T4 | 2 500 | 3 700 | 2 500 | 0 | 1 200 |
| Total | 10 000 | 10 000 | 7 600 | 2 400 | 2 400 |

Couverture = 7 600/10 000 = 76 %. Un alignement de 2 500 MWh de GO dans chaque trimestre atteint 100 %, sans changer le total annuel. Le contrôle annuel seul aurait masqué le problème. Le prototype reproduit ce type de scénario fictif [P09].

## 12.5 Mix énergétique et émissions

Distinguer mix de production d’un territoire, mix déclaré par un fournisseur et produit vendu à un client. Une moyenne nationale incluant un fournisseur n’est pas une référence statistiquement indépendante pour comparer ce même fournisseur. Les composantes absentes doivent rester absentes, pas être réparties arbitrairement.

Pour un indicateur simple d’émissions attribuées, pondérer les facteurs avec des volumes comparables : facteur moyen = somme(Eᵢ × fᵢ) / somme(Eᵢ). Si E est en MWh et f en gCO₂/kWh, les tonnes attribuées valent somme(Eᵢ × fᵢ)/1 000. Avec 600 MWh à 20 et 400 MWh à 400 gCO₂/kWh, le facteur vaut 172 et le total 172 tonnes pour 1 000 MWh.

Vérifier si les facteurs portent sur émissions directes, cycle de vie ou une méthode d’inventaire. Les approches location-based et market-based du GHG Protocol répondent à des conventions distinctes ; elles ne rendent pas automatiquement toute GO éligible à tout inventaire ni toute baisse comptable équivalente à une baisse physique [S22].

## 12.6 Scénarios de transition et limites

Un scénario peut modifier part solaire, hydraulique, efficacité ou calendrier. Vérifier bilan des MWh, facteurs, couverture GO et éventuels coûts. Une différence d’émissions attribuées entre deux mix n’est pas une démonstration d’émissions évitées : il manque un contrefactuel causal et des effets système.

M07 conserve production publiée CH non qualifiée comme réalisée, année 2026 partielle, composantes manquantes du mix et hypothèses de facteurs directs. Aucun prix réel de GO, production propre de Viteos ou conformité complète n’est inféré [P09].

## Exercices — chapitre 12

C12.1 — Recalculer allocation, déficit et couverture du tableau trimestriel. Pourquoi l’excédent annuel ne résout-il pas les déficits temporels ?

C12.2 — Un mix fictif comporte 60 % à 20 et 40 % à 400 gCO₂/kWh. Calculer facteur moyen et tonnes attribuées pour 1 000 MWh.

C12.3 — Distinguer production propre, volume fourni et GO annulées. Pourquoi aucun de ces trois indicateurs ne remplace les deux autres ?

C12.4 — Un scénario diminue l’indicateur attribué de 100 tonnes. Peut-on annoncer 100 tonnes physiquement évitées ? Quelles informations manquent ?
