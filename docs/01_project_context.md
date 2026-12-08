# 01 - Contexte métier et problématique

## 1. Présentation du projet

EnergySupply AI est un projet indépendant d'aide à la décision
appliqué à l'approvisionnement énergétique suisse.

Il combine statistiques, Data Science, Business Intelligence,
intelligence artificielle générative et MLOps.

Le projet s'inspire des enjeux métier de Viteos, sans constituer
une solution officielle de l'entreprise.

## 2. Contexte de l'entreprise

Viteos est une entreprise énergétique issue de la fusion
des services industriels de Neuchâtel, La Chaux-de-Fonds
et Le Locle.

Son actionnariat est entièrement public.

### Chiffres clés 2025

| Indicateur | Valeur |
|---|---:|
| Chiffre d'affaires consolidé | 307,291 millions CHF |
| Résultat net du groupe | 24,788 millions CHF |
| Investissements corporels | 75,493 millions CHF |
| Collaborateurs du groupe | 551 |
| Électricité distribuée | 483 GWh |
| Gaz naturel distribué | 908 GWh |
| Chauffage à distance | 190 GWh |
| Production hydroélectrique | 65 GWh |
| Production photovoltaïque | 24,5 GWh |
| Production électrique totale | 89,5 GWh |

Source : Viteos, Rapport de gestion 2025,
pages 12, 22 et 58.

## 3. Problématique métier

Comment exploiter les données énergétiques, météorologiques
et économiques pour anticiper les besoins en énergie,
optimiser les décisions d'approvisionnement et mieux
maîtriser les risques de marché ?

## 4. Enjeux métier

- Anticipation de la consommation énergétique.
- Volatilité des prix de l'électricité et du gaz.
- Gestion des écarts entre prévisions et consommation.
- Maîtrise des coûts d'approvisionnement.
- Gestion des risques de marché et de change.
- Intégration des énergies renouvelables.
- Gestion des garanties d'origine.
- Fiabilité des données et du reporting.
- Automatisation des analyses récurrentes.

## 5. Périmètre du projet

### Périmètre principal

- Électricité.
- Gaz naturel.
- Marchés énergétiques.
- Prévision de la demande.
- Portefeuille et risques.
- Tarification.
- Garanties d'origine.

### Périmètre complémentaire

- Chauffage à distance.
- Hydroélectricité.
- Photovoltaïque.
- Biogaz.
- Pompes à chaleur.
- Mobilité électrique.

L'eau potable et l'assainissement sont exclus du périmètre.

## 6. Modules fonctionnels envisagés

1. Energy Data Management.
2. Energy Forecasting.
3. Market Intelligence.
4. Short-Term Operations.
5. Portfolio & Risk Management.
6. Tariff Analytics.
7. Green Energy & Certificates.
8. AI Energy Copilot.

Le détail des exigences fonctionnelles est présenté
dans 02_business_requirements.md.

## 7. Utilisateurs cibles

- Business Analyst.
- Portfolio Manager.
- Responsable approvisionnement.
- Analyste des risques.
- Responsable énergie.

Ces utilisateurs représentent les profils cibles du prototype
et non une description vérifiée de l'organisation de Viteos.

## 8. Valeur ajoutée attendue

- Centraliser les données énergétiques.
- Améliorer la compréhension des marchés.
- Produire des prévisions reproductibles.
- Quantifier les incertitudes.
- Simuler des stratégies d'approvisionnement.
- Automatiser les analyses et le reporting.
- Faciliter l'interprétation des résultats par des agents IA.

## 9. Limites et principes de transparence

Les données internes de Viteos ne sont pas accessibles.

Les contrats d'achat, positions de portefeuille, consommations
horaires locales et coûts réels d'approvisionnement ne sont
pas connus.

Les données publiques nationales ne seront jamais présentées
comme des données internes de Viteos.

Les simulations seront explicitement identifiées.

Les chiffres annuels publiés serviront de références
contextuelles et, lorsque cela est pertinent, de calibration
des scénarios simulés.

La différence entre production et distribution ne constitue
pas une mesure vérifiée des achats réels de Viteos.

L'assistant IA ne réalisera aucune transaction énergétique.
Les décisions resteront soumises à une validation humaine.

## 10. Sources documentaires

- Viteos, Rapport de gestion 2025.
- Offre d'emploi Business Analyst - Service Approvisionnement
  (texte fourni par l'auteur et analysé à l'étape 1.2).
- Documentation publique des organismes énergétiques suisses.

L'inventaire détaillé des sources sera présenté dans
03_data_sources.md.

## 11. Statut

Version : 0.1
Date : 2026-12-08
Statut : cadrage métier initial validé.
Auteur : Hocine DRIOUECHE
