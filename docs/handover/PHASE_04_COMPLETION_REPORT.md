# Clôture technique — phase 04

**13 décembre 2026 · Modélisation rétrospective livrée avec réserves.** Le propriétaire a autorisé l’exécution intégrale de cette phase. Les huit modules et les 69 exigences restent le périmètre de référence. La phase 05 n’est pas engagée ; aucun portefeuille réel, ordre ou nomination n’est exécuté.

## Livrables et preuves

Le [rapport visuel local](../../reports/phase04/20261213T171851501627Z/index.html) présente les comparaisons, couvertures, diagnostics et huit figures PNG/SVG. Le [rapport textuel](../../reports/phase04/20261213T171851501627Z/report.md), les 17 tables, le [registre des versions](../../reports/phase04/20261213T171851501627Z/registry.json), le [protocole gelé](../../reports/phase04/20261213T171851501627Z/protocol.json) et les modèles restent locaux.

La [recette indépendante](../../reports/phase04/validation/20261213T172324345128Z/report.json) passe avec réserves : 66 artefacts identiques au [rejeu](../../reports/phase04/20261213T172014006544Z/manifest.json), catalogue et 151 fichiers de dépendance inchangés. Les énergies sont rapprochées de SQL ; les scores, références et quantiles sont recalculés indépendamment. Les dates d’apprentissage, de sélection, de calibrage et de décision sont contrôlées. Les prédictions des modèles rechargés concordent et les refus d’usage sont vérifiés.

Les [72 tests](../../reports/phase04/validation/20261213T172324345128Z/tests.log) passent, dont 19 nouveaux tests sur les retards, changements d’heure, fuites temporelles, imputation, métriques, intervalles, sérialisation, surveillance et inférence. `pip check` ne signale aucune incompatibilité. L’[environnement](../../reports/phase04/20261213T171851501627Z/environment.json) est versionné dans le lot. Deux figures ont été inspectées visuellement.

## Expériences réalisées

Les cibles sont l’énergie quotidienne du canton NE (Swissgrid C36) et la consommation finale du bloc suisse (C1), en MWh. Elles sont distinctes d’une consommation réelle de Viteos. Chaque cible est évaluée à H=1, 2 et 7 jours civils. Une puissance moyenne prédite est multipliée par les 23/24/25 heures du jour cible.

La décision simulée est minuit Europe/Zurich, H jours avant la livraison. Le dernier jour complet est donc J−H−1 : à H=1, J−2. Pour H=7, la référence hebdomadaire utilise J−14, car J−7 n’est pas terminé à l’émission. Cette convention de journées terminées ne démontre pas la disponibilité réelle des publications.

Sept recettes sont fixées avant les scores : persistance, référence hebdomadaire, Ridge avec/sans météo passée, LightGBM avec/sans météo et une variante LightGBM plus régularisée. Les caractéristiques comprennent calendrier, saisonnalité harmonique, tendance, retards et moyennes glissantes de charge, puis températures passées de trois stations. Les absences météo sont remplacées par une médiane d’entraînement avec indicateurs ; les cibles et retards de charge manquants ne sont pas imputés.

La sélection utilise six origines trimestrielles croissantes de 2023 à juin 2024, sur les mêmes dates pour toutes les recettes. Elle s’arrête avant `2024-07-01 − H jours`. Le modèle choisi est ajusté à cette frontière, puis gelé pendant le calibrage et les évaluations 2025/2026. Le calibrage juillet–décembre 2024 s’arrête avant `2025-01-01 − H jours`, soit 183, 182 et 177 résidus pour H=1, 2 et 7. Aucun résultat de 2025 ou 2026 ne modifie les choix, paramètres ou intervalles gelés.

## Résultats du test rétrospectif 2025

Chaque ligne porte sur 365 journées. Les signes de biais suivent « prévu moins réalisé ». Le gain compare la MAE à la référence hebdomadaire éligible au même horizon.

| Cible | H | Recette retenue | MAE (MWh/jour) | WAPE | Gain MAE vs hebdomadaire | Couverture de l’intervalle nominal 90 % |
|---|---:|---|---:|---:|---:|---:|
| NE | 1 | LightGBM sans météo | 62,76 | 3,97 % | +38,11 % | 86,58 % |
| NE | 2 | LightGBM avec météo passée | 63,41 | 4,01 % | +37,46 % | 87,40 % |
| NE | 7 | LightGBM sans météo | 67,11 | 4,24 % | +50,71 % | 79,18 % |
| CH | 1 | Ridge avec météo passée | 5 173,13 | 3,53 % | +35,35 % | 82,19 % |
| CH | 2 | Ridge sans météo | 5 764,68 | 3,93 % | +27,96 % | 83,01 % |
| CH | 7 | LightGBM régularisé, météo passée | 6 083,02 | 4,15 % | +34,89 % | 76,16 % |

**Les prévisions ponctuelles améliorent la référence sur ce test, mais les intervalles nominaux à 90 % sous-couvrent.** Ils ne sont pas qualifiés pour une utilisation opérationnelle. La dépendance temporelle, l’évolution des distributions et la couverture saisonnière du calibrage limitent l’interprétation ; aucun diagnostic ne prouve ici une cause unique. Les résultats restent inchangés : pas de recalibrage ou de nouvelle sélection sur le test. La comparaison météo est une ablation sur sélection, sans prétention de gain lié à une prévision météorologique future.

2025 était réservé à l’évaluation de modèles mais avait déjà été décrit dans les audits antérieurs. Il n’est donc pas entièrement aveugle. Les observations passées de 2025 deviennent des retards aux émissions ultérieures ; elles ne servent pas à réajuster les paramètres.

## Surveillance et réentraînement

Le suivi gelé couvre janvier–octobre 2026, soit 304 journées par cible/horizon/recette. Sur les fenêtres de 28 jours : 61 signaux de MAE relative, 679 de couverture et 59 de biais, sur 1 662 fenêtres qualifiées. Ces fenêtres se chevauchent ; ce ne sont pas autant d’incidents indépendants. Les diagnostics de caractéristiques signalent aussi 87 dépassements du seuil PSI descriptif, avec une référence d’entraînement du même mois civil. Les seuils ont été définis avant les résultats. Aucune action automatique n’est déclenchée.

Six candidats de réentraînement utilisent les recettes déjà sélectionnées, un ajustement antérieur à mai 2026 et un calibrage mai–octobre 2026. Ils sont séparés des modèles évalués et non promus. Il manque des observations après leur calibrage pour mesurer leur performance future. La [commande autonome de réentraînement](../../reports/phase04/retraining/20261213T172320475381Z/manifest.json) reproduit les six modèles candidats à l’octet près ; leur rechargement est [vérifié](../../reports/phase04/validation/20261213T172324345128Z/retraining_checks.json).

Le registre conserve six recettes retenues, les références calibrées et les candidats séparés, sans version de production. Les 276 entrées du journal de provenance incluent les origines de sélection, les références sans paramètres appris et les versions finales ; elles ne représentent pas 276 modèles ML distincts en production.

## Exigences et réserves

| Exigences M02 | Livraison de phase 04 |
|---|---|
| FOR-01, FOR-03, FOR-05, FOR-06, FOR-08 | Modèles électriques séparés, trois horizons, saisonnalité, comparaison statistique/ML et évaluation chronologique purgée. Résultats rétrospectifs. |
| FOR-02 | Conditionnel et non levé : aucune cible de consommation finale gazière qualifiée. Les importations nettes ne sont pas renommées en consommation. |
| FOR-04 | Météo observée retardée intégrée ; historique de runs insuffisant pour tester la météo future reçue avant décision. |
| FOR-07 | Intervalles 80/90/95 % calculés et mesurés ; sous-couverture empêchant une qualification opérationnelle. |
| FOR-09, FOR-10 | Diagnostics de suivi rétrospectif, versionnement et commande de réentraînement contrôlé ; aucune surveillance en service ni promotion automatique. |

L’inférence opérationnelle refuse les modèles non promus et les disponibilités non prouvées. Le mode rétrospectif doit être demandé explicitement ; une demande nécessitant des observations récentes absentes est refusée aussi. Les charges disponibles s’arrêtent au 31.10.2026 : une demande courante de décembre ne devient pas une prévision valide par remplissage des jours manquants.

Les [réserves détaillées](PHASE_04_REMAINING.md) conditionnent les suites. Les [commandes de reproduction](../08_data_workflow.md) permettent construction, rejeu, recette, inférence et réentraînement. Aucun brut ni rapport antérieur n’est remplacé. Les sorties, modèles et données restent locaux et exclus de Git. Aucun commit ni push de phase 04 ; phase 05 non engagée.
