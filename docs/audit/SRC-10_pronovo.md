# SRC-10 — Pronovo

## 1. Identification de la source

- Identifiant : SRC-10
- Producteur : Pronovo AG
- Site officiel : https://pronovo.ch/
- Domaine : garanties d'origine et marquage de l'électricité
- Zone géographique : Suisse et échanges internationaux de GO
- Nature : données publiques et documentation réglementaire
- Formats : CSV, XLSX, PDF, ZIP
- Stockage : data/raw/pronovo/
- Statut : audit technique et documentaire réalisé,
  validation finale en attente
- Licence et conditions de redistribution : à confirmer

## 2. Objectifs métier

- Analyser le marché suisse des garanties d'origine.
- Étudier les émissions, annulations, importations et exportations de GO.
- Analyser le mix énergétique des fournisseurs suisses.
- Comparer Viteos aux autres fournisseurs.
- Reconstituer les indicateurs environnementaux.
- Comprendre les exigences réglementaires de marquage.
- Alimenter le futur assistant IA spécialisé en énergie.

## 3. Inventaire des données

Le périmètre comprend 12 fichiers, représentant environ 222 MiB.

| Famille | Nombre |
|---|---:|
| Transactions GO trimestrielles CSV | 4 |
| Archive ZIP | 1 |
| Historique des fournisseurs XLSX | 1 |
| Facteurs environnementaux XLSX | 1 |
| Documentation PDF | 5 |
| Total | 12 |

L'archive ZIP est conservée pour la traçabilité.
Elle ne doit pas entraîner une double ingestion.

Les fichiers bruts doivent rester inchangés.

## 4. Transactions de garanties d'origine

### 4.1. Structure

- Cohorte de production : année 2025.
- Date d'extraction indiquée : 8 juillet 2026.
- Fréquence des fichiers : trimestrielle.
- Encodage : Windows-1252.
- Séparateur : point-virgule.
- En-tête : quatrième ligne.
- Format de production : MM.YYYY.
- Format de transaction : DD.MM.YYYY HH:MM.
- Fuseau horaire : non confirmé.

| Trimestre de production | Enregistrements |
|---|---:|
| T1 | 952003 |
| T2 | 1007515 |
| T3 | 905661 |
| T4 | 996953 |
| Total | 3862132 |

Les transactions peuvent intervenir en 2025 ou en 2026.
Le trimestre de production ne doit pas être confondu
avec le trimestre de transaction.

### 4.2. Contrôles qualité

- 3862132 enregistrements analysés.
- 23172792 cellules de volumes contrôlées.
- Aucun volume non numérique identifié.
- 864 dates de transaction manquantes.
- Les 864 lignes correspondantes ont des volumes nuls.
- 870 lignes présentent uniquement des volumes nuls.
- 3861262 lignes ont exactement un type de mouvement actif.
- Aucun mouvement simultané multiple identifié.
- Aucun trimestre de production incohérent identifié.
- Aucune transaction antérieure au mois de production identifiée.
- Aucun pays manquant pour les mouvements actifs
  d'importation et d'exportation.
- 53 annulations hors domaine au T2 sans bénéficiaire renseigné.

Les lignes identiques ne doivent pas être supprimées
automatiquement en l'absence d'identifiant unique de transaction.

### 4.3. Corrections et valeurs négatives

12279 lignes comportent des mouvements négatifs.

| Mouvement | Nombre | Volume négatif GWh |
|---|---:|---:|
| Emission | 7135 | -2601.580 |
| Expiration | 5085 | -204.088 |
| Exportation | 59 | -126.547 |

Les valeurs négatives sont conservées.

Leur interprétation exacte comme corrections ou contre-passations
reste à confirmer dans la documentation transactionnelle.

Supprimer les émissions négatives surestimerait
le volume net d'émission d'environ 4.38 %.

### 4.4. Agrégats de la cohorte 2025

| Mouvement | Volume GWh |
|---|---:|
| Emissions nettes | 59464.008 |
| Annulations en Suisse | 56799.528 |
| Exportations | 5130.094 |
| Importations | 15971.214 |
| Expirations | 3717.953 |
| Solde net importateur | 10841.120 |

Les annulations hors domaine représentent un agrégat
numérique de 27842000 dans les unités brutes approximatives.

L'unité exacte de cette colonne doit être confirmée
avant publication d'un indicateur métier.

Les volumes ci-dessus correspondent aux transactions
observées à la date d'extraction, et non à un bilan
définitif de l'année civile 2025.

### 4.5. Emissions par technologie

| Technologie | Volume GWh |
|---|---:|
| Hydraulique | 32402.350 |
| Nucléaire | 18399.176 |
| Photovoltaïque | 5699.466 |
| Biomasse | 1121.133 |
| Déchets non renouvelables | 842.996 |
| Déchets renouvelables | 679.171 |
| Eolien | 160.228 |
| Gaz naturel | 149.446 |
| Pétrole | 10.042 |
| Géothermie | 0 |
| Charbon | 0 |

Les émissions de GO ne représentent pas nécessairement
la totalité de la production électrique physique.

### 4.6. Limites transactionnelles

- Absence de prix des garanties d'origine.
- Absence d'identifiant unique exploitable.
- Absence de portefeuille individuel de Viteos.
- Signification précise des différents champs pays à confirmer.
- Fuseau horaire des transactions à confirmer.
- Expirations nulles aux T3 et T4 dans cet instantané.
- Effet possible de censure temporelle sur les expirations.
- Les échanges de GO sont distincts des flux électriques physiques.

## 5. Historique du mix des fournisseurs

### 5.1. Structure

- Période : 2012-2025.
- Dimensions : 8844 lignes et 40 colonnes.
- Fournisseurs distincts : 736.
- Granularité : fournisseur et année.
- Identifiant de Viteos : 77258.

Aucun doublon exact ou doublon fournisseur-année identifié.

### 5.2. Valeurs manquantes

| Variable | Nombre de valeurs manquantes |
|---|---:|
| Volume livré | 955 |
| Déchets renouvelables total | 6447 |
| Déchets renouvelables Suisse | 6447 |
| Agents énergétiques non vérifiables | 3014 |
| Emissions CO2 | 8257 |
| Déchets radioactifs | 8257 |

Les valeurs manquantes suivent principalement des
structures temporelles.

- Volumes livrés incomplets en 2012 et 2013.
- Déchets renouvelables absents de 2012 à 2021.
- Agents non vérifiables absents de 2021 à 2025.
- Indicateurs environnementaux disponibles en 2025 uniquement.

Ces absences ne doivent pas être assimilées à des zéros.

Les sommes des composantes observées sont compatibles
avec 100 %, avec une tolérance de 0.1 point de pourcentage.

Aucune part suisse supérieure à la part totale correspondante
n'a été identifiée avec une tolérance de 0.01 point.

### 5.3. Couverture 2025

- Fournisseurs : 587.
- Fournisseurs avec volume positif : 587.
- Volume total déclaré : 52880.456869 GWh.
- Couverture des volumes : 100 %.

## 6. Analyse de Viteos

### 6.1. Volumes déclarés

| Année | Volume GWh |
|---|---:|
| 2012 | NA |
| 2013 | NA |
| 2014 | 533 |
| 2015 | 534 |
| 2016 | 474.364900 |
| 2017 | 474 |
| 2018 | 498 |
| 2019 | 500 |
| 2020 | 473.732036 |
| 2021 | 476.132727 |
| 2022 | 464.985766 |
| 2023 | 432.838880 |
| 2024 | 414.624669 |
| 2025 | 469.388872 |

Evolution 2024-2025 : environ +13.21 %.

Rang 2025 selon les volumes déclarés : 26 sur 587.

Part des volumes déclarés dans le fichier : environ 0.8876 %.

Cette proportion ne constitue pas nécessairement
une part de marché commerciale.

Le volume Pronovo de 469.389 GWh est distinct des
483 GWh distribués figurant dans le rapport de gestion Viteos.

Les périmètres ne doivent pas être assimilés.

### 6.2. Evolution du mix énergétique

Toutes les valeurs sont exprimées en pourcentage.

| Technologie | 2024 | 2025 |
|---|---:|---:|
| Hydraulique | 71.76 | 56.08 |
| Solaire | 0.98 | 19.22 |
| Eolien | 4.01 | 2.90 |
| Biomasse | 0 | 0 |
| Déchets renouvelables | 4.61 | 4.16 |
| RPC | 6.60 | 6.00 |
| Gaz naturel | 5.00 | 7.20 |
| Déchets non renouvelables | 7.04 | 4.44 |
| Nucléaire | 0 | 0 |
| Renouvelable hors RPC | 81.36 | 82.36 |
| Renouvelable avec RPC | 87.96 | 88.36 |
| Renouvelable suisse hors RPC | 75.44 | 58.49 |

La classification de la RPC doit être explicitement
documentée dans les futurs indicateurs.

La hausse du solaire dans le mix déclaré ne démontre
pas une hausse équivalente de la production propre de Viteos.

### 6.3. Benchmark national 2025

Les moyennes nationales sont pondérées par les volumes livrés.
Viteos est inclus dans la population de référence.

| Indicateur | Viteos | Suisse |
|---|---:|---:|
| Renouvelable hors RPC (%) | 82.36 | 73.0153 |
| Renouvelable avec RPC (%) | 88.36 | 79.0153 |
| Renouvelable suisse hors RPC (%) | 58.49 | 57.1650 |
| Origine suisse identifiée hors RPC (%) | 70.13 | 77.5447 |
| Hydraulique (%) | 56.08 | 63.1850 |
| Solaire (%) | 19.22 | 5.3777 |
| Solaire suisse (%) | 0.79 | 4.3071 |
| Eolien (%) | 2.90 | 2.9603 |
| Nucléaire (%) | 0 | 19.8438 |
| Gaz naturel (%) | 7.20 | 0.3142 |
| CO2 direct (g/kWh) | 26 | 3.0086 |
| Déchets radioactifs (mg/kWh) | 0 | 0.5359 |

La couverture du calcul renouvelable avec RPC
est de 587 fournisseurs sur 587.

L'écart Viteos-Suisse pour cet indicateur est
de +9.3447 points de pourcentage.

Une tolérance numérique de 1e-9 a été utilisée pour
corriger les écarts de représentation en virgule flottante,
sans modifier les données sources.

### 6.4. Interprétation métier

- Mix déclaré fortement renouvelable.
- Part solaire supérieure à la moyenne nationale.
- Absence de nucléaire dans le mix déclaré 2025.
- Part de gaz naturel supérieure à la moyenne nationale.
- Emissions directes de CO2 supérieures à la moyenne nationale.
- Diminution de la part renouvelable suisse hors RPC.
- Augmentation du volume déclaré entre 2024 et 2025.

Ces résultats ne renseignent pas directement sur les contrats,
les coûts d'approvisionnement ou les positions de marché.

## 7. Facteurs environnementaux

### 7.1. Structure

Deux feuilles de 164 enregistrements utiles chacune :

- Marquage de l'électricité.
- Autres valeurs.

Les facteurs de marquage sont distincts des indicateurs
d'analyse environnementale et de cycle de vie.

Les différentes unités et méthodologies ne doivent
pas être mélangées.

### 7.2. Facteurs directs de CO2

| Catégorie | gCO2/kWh |
|---|---:|
| Hydraulique | 0 |
| Solaire | 0 |
| Eolien | 0 |
| Biomasse | 0 |
| Géothermie | 0 |
| Déchets renouvelables | 0 |
| Nucléaire | 0 |
| Gaz naturel | 201.958384 |
| Pétrole | 362.877097 |
| Charbon | 402.836777 |
| Déchets non renouvelables | 264.957880 |

Un facteur direct nul ne signifie pas une absence
d'émissions sur l'ensemble du cycle de vie.

Facteur de déchets radioactifs du nucléaire :
2.7 mg/kWh.

### 7.3. Anomalies du référentiel

- Clé technologique composite non unique pour le code 215.
- Divergences de classification entre feuilles pour les
  codes 170 et 334.
- Valeur AIB manquante pour le code 285.
- Espaces et variations de libellés nécessitant une normalisation.

La normalisation Unicode NFKC et des espaces est utilisée
pour les rapprochements.

Les libellés originaux sont conservés.

Les jointures plusieurs-à-plusieurs non contrôlées sont interdites.

### 7.4. Reconstruction environnementale

CO2 fournisseur = somme des parts énergétiques
multipliées par leurs facteurs directs respectifs.

Déchets radioactifs = part nucléaire x 2.7 mg/kWh.

Les parts sont exprimées sous forme de proportions.

La reconstruction testée suppose une contribution directe
nulle de la RPC et des catégories non nucléaires
pour les déchets radioactifs.

Ces hypothèses doivent rester explicites.

### 7.5. Validation empirique

| Métrique | CO2 g/kWh | Déchets mg/kWh |
|---|---:|---:|
| Fournisseurs | 587 | 587 |
| Couverture des volumes | 100 % | 100 % |
| MAE | 0.016843 | 0.001167 |
| RMSE | 0.073895 | 0.001968 |
| Erreur absolue maximale | 0.476852 | 0.005000 |
| Tolérance de validation | 0.5 | 0.005 |
| Proportion dans la tolérance | 100 % | 100 % |

Les tolérances correspondent à des hypothèses
de précision et d'arrondi utilisées pour l'audit.

Elles ne constituent pas une certification réglementaire.

### 7.6. Validation Viteos

| Indicateur | Déclaré | Reconstruit |
|---|---:|---:|
| CO2 direct (g/kWh) | 26 | 26.305 |
| Déchets radioactifs (mg/kWh) | 0 | 0 |

La reconstruction est compatible avec la précision
des indicateurs déclarés.

## 8. Documentation nationale

### 8.1. Cockpit du marquage 2025

- Volume livré : environ 52.9 TWh.
- Renouvelable : 79.03 %.
- Renouvelable suisse : 63.18 %.
- Hydraulique : 63.19 %.
- Nucléaire : 19.84 %.
- CO2 direct : 2.97 g/kWh.
- Déchets radioactifs : 0.54 mg/kWh.

### 8.2. Cockpit du marquage 2024

- Volume livré : environ 53.2 TWh.
- Renouvelable : 79.77 %.
- Renouvelable suisse : 71.38 %.

### 8.3. Réconciliation

Les agrégats reconstruits à partir des fournisseurs
sont proches des indicateurs des cockpits nationaux.

Ils ne sont toutefois pas strictement identiques.

Les différences de périmètre, de précision,
d'arrondi ou de méthode restent à confirmer.

Les valeurs publiées et reconstruites doivent être
stockées séparément.

## 9. Documentation réglementaire

### 9.1. Documents recensés

| Document | Pages |
|---|---:|
| Cockpit marquage 2024 | 3 |
| Guide de certification 2025 | 33 |
| Cockpit marquage 2025 | 3 |
| Cockpit GO T4 2024 italien | 4 |
| Guide OFEN marquage 2026 | 27 |
| Total | 70 |

### 9.2. Guide OFEN de marquage 2026

Le guide constitue une référence pour le marquage
de l'électricité livrée aux consommateurs finaux.

Points structurants pour le projet :

- Passage au marquage trimestriel à partir de 2027.
- Prise en compte des exigences relatives à l'électricité
  renouvelable indigène à partir de 2028.
- Distinction entre origine déclarée et flux physique.
- Utilisation des garanties d'origine pour le marquage.

Les seuils, exceptions et dispositions transitoires
doivent être vérifiés avant automatisation.

### 9.3. Guide Pronovo de certification

Edition du 1er juillet 2025.

Références principales :

- Chapitre 3 : certification des installations.
- Chapitre 4 : certification des données de production.
- Chapitre 5 : réglementations spéciales.
- Chapitre 6 : glossaire.

Principes identifiés :

- Enregistrement obligatoire au-dessus de 30 kVA AC,
  sous réserve des exceptions réglementaires.
- Enregistrement volontaire des petites installations,
  sauf obligations liées notamment aux aides.
- Seuil minimal de 2 kW pour le photovoltaïque.
- Seuil minimal de 2 kVA pour les autres technologies.
- Indépendance juridique de l'organisme de certification.
- Certification PV inférieure à 100 kW possible par
  certains gestionnaires de réseau ou organismes habilités.
- Ré-audit quinquennal pour les installations concernées.
- Utilisation des Smartmeters et des échanges EDM/SDAT.
- Contrôles de plausibilité, intégralité et traçabilité.

Références : pages 5-12 et 25-29.

Le seuil de ré-audit présente une divergence rédactionnelle
entre 300 kW et 300 kVA à la page 11.

Ne pas automatiser ce seuil sans clarification.

### 9.4. Production brute, nette et excédentaire

Production nette = production brute - besoins propres.

Dans le cas simple sans stockage :

Excédent = production nette - autoconsommation.

Pour certaines installations de puissance supérieure
à 30 kVA, les GO sont établies sur la production nette.

Les GO correspondant à l'autoconsommation sont annulées.

Les GO restantes correspondent à l'excédent disponible.

Pour certaines petites installations, seule la mesure
de l'excédent sert à établir les GO.

Références : pages 11-16.

### 9.5. Délais de transmission

| Périodicité | Date limite |
|---|---|
| Mensuelle avec Smartmeter ou courbe de charge | 5e jour ouvrable du mois suivant |
| Mensuelle standard | Fin du mois suivant |
| Trimestrielle T1 | Fin avril |
| Trimestrielle T2 | Fin juillet |
| Trimestrielle T3 | Fin octobre |
| Trimestrielle T4 | Fin janvier suivant |
| Annuelle | Fin février suivant |

L'éligibilité à chaque périodicité dépend des
caractéristiques et du régime de l'installation.

Référence : page 27.

Les délais de transmission réglementaires ne sont pas
des dates de disponibilité des données publiques.

### 9.6. Contrôles EDM

- Complétude des périodes.
- Plausibilité des mesures.
- Validité des points de mesure.
- Vérification de l'activation des installations.
- Traçabilité des corrections.
- Respect des délais.
- Réconciliation des quantités énergétiques.

Les zéros précédant une mise en service sont autorisés
dans le cas documenté à la page 28.

Cette règle ne justifie pas une imputation générale
des valeurs manquantes.

## 10. Proposition de modèle de données

A valider pendant la phase Data Engineering.

### Tables de faits

- fact_go_transactions
- fact_supplier_annual_mix
- fact_supplier_environmental_indicators
- fact_national_labeling_indicators

### Dimensions

- dim_supplier
- dim_energy_source
- dim_country
- dim_go_transaction_type
- dim_production_period
- dim_environmental_factor
- dim_source_document

### Métadonnées temporelles

- production_period
- transaction_at
- published_at
- available_at
- snapshot_at
- ingested_at

Les dates inconnues restent nulles.

Ne pas substituer une date de production ou de transaction
à une date de publication inconnue.

## 11. Contrôles Data Engineering recommandés

- Validation explicite des schémas.
- Lecture des CSV avec encodage et séparateur contrôlés.
- Gestion explicite des valeurs manquantes.
- Préservation des codes pays potentiellement interprétés
  comme valeurs manquantes par pandas.
- Normalisation des libellés avec conservation des originaux.
- Contrôle de cardinalité des jointures.
- Conservation des mouvements négatifs.
- Vérification des unités.
- Contrôle des sommes des parts énergétiques.
- Contrôle de cohérence entre parts suisses et totales.
- Historisation des instantanés et des révisions.
- Calculs déterministes et reproductibles.
- Prévention des fuites temporelles dans les modèles.

Utiliser des types numériques adaptés à la précision
des volumes et des facteurs environnementaux.

## 12. Exploitation dans EnergySupply AI

| Module | Utilisation |
|---|---|
| M01 - EDM | Qualité, ingestion, réconciliation |
| M02 - Forecasting | Disponibilité temporelle et prévention du leakage |
| M03 - Market Intelligence | Analyse des volumes et du marché des GO |
| M04 - Short-Term Operations | Contrôles et suivi des anomalies |
| M05 - Portfolio & Risk | Simulation d'un portefeuille de certificats |
| M06 - Tariff Analytics | Contexte du mix et des produits énergétiques |
| M07 - Green Energy & Certificates | Source centrale |
| M08 - AI Energy Copilot | RAG réglementaire et interrogation des données |

Les modules ne doivent pas présenter les simulations
comme des positions réelles de Viteos.

## 13. Indicateurs candidats

- Volume de GO émises.
- Volume de GO annulées.
- Volume de GO importées et exportées.
- Solde net des échanges de GO.
- Volume de GO expirées.
- Répartition des émissions par technologie.
- Part renouvelable du mix.
- Part renouvelable suisse.
- Part solaire et hydraulique.
- Emissions directes de CO2.
- Déchets radioactifs.
- Benchmark pondéré des fournisseurs.
- Evolution annuelle du mix de Viteos.
- Ecart entre indicateurs déclarés et reconstruits.

Les indicateurs définitifs seront validés pendant
la conception fonctionnelle et technique des modules.

## 14. Limites et risques

- Données publiques et non données internes de Viteos.
- Absence de prix des GO.
- Absence de contrats et de positions individuelles.
- Historique transactionnel limité à la cohorte disponible.
- Instantané non définitif des transactions 2025.
- Absence d'identifiant unique des transactions.
- Fuseau horaire non confirmé.
- Certaines unités transactionnelles à confirmer.
- Ruptures temporelles dans les variables fournisseurs.
- Divergences entre certains référentiels environnementaux.
- Distinction nécessaire entre CO2 direct et cycle de vie.
- Conditions de redistribution non confirmées.
- Validité réglementaire à vérifier avant mise en production.

Aucune donnée manquante ne doit être imputée
sans justification méthodologique.

## 15. Traçabilité

Répertoire des rapports :

reports/audit/pronovo/

Rapports environnementaux principaux :

- environmental_category_factors.csv
- environmental_label_mapping.csv
- environmental_validation_metrics_2025.csv
- supplier_environmental_validation_2025.csv

Les autres rapports d'inventaire, de qualité,
de transactions et de benchmark sont conservés
dans le même répertoire.

Un incident de copie de fichiers CSV vides a été détecté
et corrigé lors de la préparation des données.

Les futures ingestions devront utiliser des écritures
atomiques et des contrôles d'intégrité.

## 16. Conclusion

Pronovo constitue une source stratégique pour
EnergySupply AI, notamment pour l'analyse du mix,
les garanties d'origine, les indicateurs environnementaux
et la documentation réglementaire suisse.

Les données sont exploitables pour un prototype analytique,
sous réserve des limites et contrôles documentés.

Les résultats ne constituent pas une certification
de conformité réglementaire.

Statut technique : audit réalisé.

Statut documentaire : fiche consolidée à valider.

Statut de production : ingestion industrialisée non réalisée.

Statut juridique : conditions de redistribution à confirmer.

## Complément documentaire du 10 décembre 2026

Le guide de certification, édition du 1er juillet 2025, §3.1, exige une certification par un auditeur accrédité pour les installations non photovoltaïques. Pour le photovoltaïque de moins de 100 kW, le guide prévoit également le gestionnaire de réseau ou une personne autorisée, sous conditions d’indépendance. Conserver puissance, unité, technologie et édition de la règle. Le seuil en kW de compétence du certificateur et le seuil en kVA d’obligation de saisie répondent à deux questions différentes.

Le guide OFEN de mars 2026, §2.1 et §3.7, prévoit une comptabilité par trimestre de production dès l’année de livraison 2027, avec communication annuelle du marquage. La règle générale d’expiration est de douze mois après la période de production. Pour janvier à avril ou le premier trimestre entier, l’échéance est la fin mai de l’année suivante. Vérifier la période exacte du certificat avant de calculer une échéance. [Guide officiel, pages 15 et 21](https://pubdb.bfe.admin.ch/fr/publication/download/933)

Les cockpits de marquage 2024 et 2025, page 2, décrivent les livraisons annuelles du périmètre déclaré (53,2 puis 52,9 TWh). Le cockpit GO T4 2024, page 2, arrête ses données au 6 janvier 2025, avant la fin des notifications de décembre. Une même cohorte peut évoluer entre deux extractions. Conserver séparément cohorte, date d’évaluation, import/export de certificats et corrections signées. Une transaction individuelle et son prix sont inconnus dans ces agrégats.

Pour M07, tout rapprochement avec des ventes simulées doit garder le millésime réglementaire et l’indication de simulation. Le mix national ou le cockpit ne permet pas de déduire le volume de certificats détenu par Viteos. Les cinq PDF de référence sont identifiés par chemin et empreinte dans le manifeste global.
