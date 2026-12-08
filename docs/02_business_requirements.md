# 02 - Cahier des charges fonctionnel

## 1. Objectif

Développer un prototype indépendant d'aide à la décision
pour un service d'approvisionnement énergétique.

Le projet s'appuie sur les missions de l'offre Business
Analyst (100%) du service Approvisionnement de Viteos.

## 2. Correspondance avec l'offre d'emploi

| Mission Viteos | Réponse du projet |
|---|---|
| Développement et maintenance des prévisions | M02 et MLOps |
| Collecte, traitement et analyse des données | M01, M02, M03 |
| Production de rapports | Reporting transversal |
| Gestion du court terme | M04 |
| Suppléance des gestionnaires de portefeuilles | M04, M05 |
| Assistance à la gestion des EDM | M01 |
| Support analytique et technique | M02, M03, M05 |
| Pilotage et suivi de projets | GitHub, roadmap, CI/CD |
| Mandats du responsable du service | Reporting, M08 |
| Service de piquet | Alertes et incidents simulés |
| Agents IA et gestion par API | M08 |
| Marchés énergétiques et certificats verts | M03, M07 |
| Maîtrise d'Excel | Exports et rapports Excel |

## 3. Exigences fonctionnelles

### M01 - Energy Data Management (EDM)

Objectif : disposer de données fiables et exploitables.
Priorité : essentielle.

| ID | Exigence |
|---|---|
| EDM-01 | Collecter les données historiques |
| EDM-02 | Automatiser la récupération par API |
| EDM-03 | Harmoniser les unités de mesure |
| EDM-04 | Harmoniser les dates et fuseaux horaires |
| EDM-05 | Détecter les valeurs manquantes |
| EDM-06 | Détecter les anomalies et doublons |
| EDM-07 | Historiser les données |
| EDM-08 | Produire des rapports de qualité |
| EDM-09 | Assurer la traçabilité des sources |

### M02 - Energy Forecasting

Objectif : anticiper les besoins énergétiques.
Priorité : essentielle.

| ID | Exigence |
|---|---|
| FOR-01 | Prévision de consommation électrique |
| FOR-02 | Prévision du gaz selon les données disponibles |
| FOR-03 | Prévisions à différents horizons |
| FOR-04 | Intégration des variables météorologiques |
| FOR-05 | Analyse de la saisonnalité |
| FOR-06 | Comparaison des modèles statistiques et ML |
| FOR-07 | Intervalles de prévision |
| FOR-08 | Backtesting temporel |
| FOR-09 | Surveillance des performances |
| FOR-10 | Réentraînement contrôlé des modèles |

Les modèles seront évalués sur les séries réellement
disponibles. Une série nationale ou simulée ne sera
jamais présentée comme une consommation réelle de Viteos.

### M03 - Market Intelligence

Objectif : comprendre les marchés énergétiques.
Priorité : essentielle.

| ID | Exigence |
|---|---|
| MKT-01 | Analyse des prix spot électriques disponibles |
| MKT-02 | Analyse des contrats futures TTF |
| MKT-03 | Analyse de la volatilité |
| MKT-04 | Analyse des taux de change |
| MKT-05 | Analyse des importations et exportations |
| MKT-06 | Suivi du stockage européen du gaz |
| MKT-07 | Analyse des facteurs météorologiques |
| MKT-08 | Détection des variations inhabituelles |

Les historiques incomplets seront explicitement signalés.
Les prix spot et futures ne seront pas confondus.

### M04 - Short-Term Operations

Objectif : simuler la gestion opérationnelle du court terme.
Priorité : essentielle.

| ID | Exigence |
|---|---|
| OPS-01 | Prévision de la demande du lendemain |
| OPS-02 | Comparaison des prévisions et observations |
| OPS-03 | Calcul du besoin résiduel d'achat |
| OPS-04 | Identification des positions longues et courtes |
| OPS-05 | Simulation des ajustements d'approvisionnement |
| OPS-06 | Alertes sur les écarts de consommation |
| OPS-07 | Rapport opérationnel quotidien |
| OPS-08 | Simulation d'incidents et procédures de diagnostic |

Aucune transaction ni nomination réelle ne sera exécutée.
Les alertes ne remplacent pas le service de piquet humain.

### M05 - Portfolio & Risk Management

Objectif : analyser les stratégies d'approvisionnement.
Priorité : essentielle.

| ID | Exigence |
|---|---|
| RSK-01 | Construction d'un portefeuille fictif |
| RSK-02 | Calcul du coût moyen pondéré |
| RSK-03 | Calcul du taux de couverture |
| RSK-04 | Calcul des positions ouvertes |
| RSK-05 | Analyse du risque de prix |
| RSK-06 | Analyse du risque de volume |
| RSK-07 | Analyse du risque de change |
| RSK-08 | Calcul de la VaR et de la CVaR |
| RSK-09 | Simulations Monte-Carlo |
| RSK-10 | Stress tests et stratégies de couverture |

Les contrats, positions et coûts internes de Viteos
ne sont pas accessibles. Les portefeuilles seront simulés.

### M06 - Tariff Analytics

Objectif : comprendre la tarification énergétique.
Priorité : complémentaire.

| ID | Exigence |
|---|---|
| TAR-01 | Historisation des tarifs publics Viteos |
| TAR-02 | Comparaison des tarifs annuels |
| TAR-03 | Décomposition des composantes tarifaires |
| TAR-04 | Simulation de factures |
| TAR-05 | Analyse par profil de consommateur |
| TAR-06 | Analyse des tarifs de reprise d'électricité |

Les tarifs de vente ne seront pas assimilés aux coûts
réels d'approvisionnement.

### M07 - Green Energy & Certificates

Objectif : analyser les renouvelables et certificats verts.
Priorité : importante.

| ID | Exigence |
|---|---|
| GRE-01 | Analyse de la production photovoltaïque |
| GRE-02 | Analyse de la production hydroélectrique |
| GRE-03 | Analyse du mix énergétique |
| GRE-04 | Analyse des données Pronovo |
| GRE-05 | Simulation de couverture en garanties d'origine |
| GRE-06 | Indicateurs environnementaux |
| GRE-07 | Suivi des exigences réglementaires |
| GRE-08 | Scénarios de transition énergétique |

Les prix réels de transaction des garanties d'origine
ne sont pas disponibles dans les données collectées.

### M08 - AI Energy Copilot

Objectif : assister les utilisateurs avec des agents IA.
Priorité : différenciante.

| ID | Exigence |
|---|---|
| AI-01 | Interrogation des données en langage naturel |
| AI-02 | RAG sur la documentation énergétique |
| AI-03 | Agents spécialisés par domaine |
| AI-04 | Connexion aux outils via MCP |
| AI-05 | Exposition des fonctionnalités via API |
| AI-06 | Génération de rapports analytiques |
| AI-07 | Explication des résultats statistiques |
| AI-08 | Citation des sources |
| AI-09 | Traçabilité des appels aux outils |
| AI-10 | Validation humaine des actions sensibles |

Les calculs seront effectués par des fonctions déterministes
ou des modèles statistiques validés, et non par le LLM seul.

## 4. Indicateurs métier

| Indicateur | Unité |
|---|---|
| Consommation électrique | MWh |
| Consommation de gaz | MWh |
| Puissance maximale | MW |
| Prix moyen d'achat | CHF/MWh |
| Coût total d'approvisionnement | CHF |
| MAE | Unité de la variable prédite |
| RMSE | Unité de la variable prédite |
| WAPE | % |
| Biais de prévision | Unité de la variable prédite |
| Taux de couverture | % |
| Position ouverte | MWh |
| Exposition financière | CHF |
| Value at Risk | CHF |
| Conditional Value at Risk | CHF |
| Part renouvelable | % |
| Intensité carbone | gCO2/kWh |
| Déficit de garanties d'origine | MWh |

Les formules, conventions de signe, horizons et périmètres
seront définis dans la documentation méthodologique.

## 5. Exigences transversales

- Tableaux de bord interactifs.
- Exports Excel et CSV.
- Rapports opérationnels et analytiques.
- Reproductibilité des analyses.
- Contrôles de qualité des données.
- Traçabilité des sources et des calculs.
- Respect des licences des données.
- Séparation des observations et simulations.
- Validation statistique des modèles.
- Sécurisation des clés API.
- Tests automatisés.
- CI/CD.
- Monitoring des données et des modèles.
- Documentation technique et fonctionnelle.
- Validation humaine des décisions.

## 6. Priorisation

### Lot 1 - Fondations métier

- M01 : Energy Data Management.
- M02 : Energy Forecasting.
- M03 : Market Intelligence.

### Lot 2 - Aide à la décision

- M04 : Short-Term Operations.
- M05 : Portfolio & Risk Management.

### Lot 3 - Enrichissement métier

- M06 : Tariff Analytics.
- M07 : Green Energy & Certificates.

### Lot 4 - Intelligence artificielle

- M08 : AI Energy Copilot.

Les pratiques MLOps et DevOps seront introduites
progressivement dès les premiers lots.

## 7. Critères d'acceptation

- Sources et transformations documentées.
- Données contrôlées avant exploitation.
- Modèles comparés à des références simples.
- Validation temporelle sans fuite de données.
- Simulations reproductibles.
- Calculs financiers vérifiables.
- Exports Excel exploitables.
- Agents IA capables d'utiliser les outils métier.
- Réponses IA accompagnées de sources.
- Tests automatisés exécutés avec succès.
- Application documentée et déployable.

Les seuils de performance seront définis après
l'audit des données et les premières expérimentations.

## 8. Hors périmètre

- Transactions énergétiques réelles.
- Accès aux systèmes EDM internes de Viteos.
- Reproduction du portefeuille réel de Viteos.
- Recommandations commerciales non validées.
- Gestion de l'eau potable et de l'assainissement.
- Remplacement du service de piquet humain.

## 9. Sources

- Offre Business Analyst (100%), Viteos,
  Service Approvisionnement, texte fourni par l'auteur.
- Viteos, Rapport de gestion 2025.
- Documentation tarifaire publique de Viteos.

## 10. Statut

Version : 0.1
Date : 2026-12-08
Nombre de modules : 8
Nombre d'exigences fonctionnelles identifiées : 69
Statut : cahier des charges fonctionnel initial validé.
Auteur : Hocine DRIOUECHE
