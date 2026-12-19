# Maintenance des vues et du suivi 2026

Date : 19 décembre 2026. Auteur : Hocine Drioueche.

Je conserve les huit modules et les 69 exigences. Les neuf vues du Dashboard comprennent désormais une page météo transversale. Ce lot ne promeut aucun modèle et ne change pas les séries publiques en données de portefeuille.

| Priorité | Correction | Résultat et limite |
|---|---|---|
| P1 | Afficher les données 2026 | Vue d’ensemble et qualité : 304 jours CH/NE jusqu’au 31 octobre 2026, sélection récente par défaut, sans annualisation. |
| P1 | Monitoring 2026 | 5 472 prévisions archivées, scores canoniques et filtrés, MAE/RMSE/WAPE/biais/couverture, fenêtres glissantes et PSI des modèles retenus. Le test 2025 reste séparé. |
| P1 | Page météo | Observations horaires MétéoSuisse 2026 jusqu’au 8 décembre à 11:00 UTC ; captures Open-Meteo par station et modèle, dates de capture/validité et exports locaux. |
| P2 | Actualisation | Collecte Open-Meteo réelle réussie le 19 décembre ; minuteur utilisateur actif toutes les six heures. Commandes optionnelles BNS/BCE/ENTSO-E en capture seule. Les autres sources restent à intégrer. |
| P2 | Apport Open-Meteo | Variables journalières disponibles à la décision intégrées au protocole d’ablation. Historique apparié insuffisant : aucun gain prédictif démontré. |
| P2 | J+1/J+2/J+7 | Six diagnostics CH/NE : qualification opérationnelle bloquée par l’absence de charge récente, disponibilité historique non prouvée et modèles non promus. |

Les prévisions GFS Global capturées le 19 décembre couvrent jusqu’au 28 décembre 2026 à 23:00 UTC. Les anciennes captures ICON EU sur trois jours restent conservées. Les points de grille ne sont pas assimilés aux stations. `available_at` correspond à la récupération effective ; `run_at` et le délai depuis initialisation restent inconnus. La documentation [Open-Meteo](https://open-meteo.com/en/docs) décrit les paramètres et la portée des modèles ; aucune disponibilité historique n’est déduite d’une date cible.

Le protocole d’apport aux modèles utilise la température prévue à NEU, comparée à un candidat Ridge sans cette variable sur les mêmes jours. Il exige 180 jours appariés par modèle météo, cible et horizon. Le découpage chronologique 60/20/20 sépare entraînement, calibrage et test, avec purge selon l’horizon ; le calibrage d’intervalle à 90 % reste empirique. Les résultats futurs éventuels sont des mesures de recherche ; ils ne changent pas les versions gelées. La couverture station/grille et la représentativité de NEU pour CH restent à qualifier. Les observations du jour cible ne sont jamais injectées comme prédicteurs disponibles à la décision.

Le complément est indépendant du contrat REST/MCP historique. Ses entrées, son code, ses tables et son manifeste sont empreintés ; les CSV sont relus avant activation atomique du pointeur. Les lots antérieurs sont conservés sous `reports/maintenance/`, exclus de Git. Aucun brut ni ancien rapport n’est remplacé. Les erreurs des collecteurs sont journalisées par type, sans texte d’exception ni secret. Les sources sans automatisation restent explicitement documentées dans le [guide Dashboard](../12_dashboard.md).

La recette ciblée vérifie la navigation, les exports, les 304 jours disponibles, les diagnostics, la sélection de capture avant décision, les journées DST, le refus des heures/valeurs manquantes et la conservation du pointeur en cas d’échec de collecte. Les contrôles complets et leurs résultats sont consignés dans PROJECT_STATE.md ; aucun ancien audit n’est réécrit.
