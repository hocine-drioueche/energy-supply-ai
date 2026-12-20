# Marchés, Copilot et fraîcheur commune

20 décembre 2026 · Hocine Drioueche.

## Résultat

J’expose les éditions publiques de marché récupérées le 20 décembre 2026 dans le Dashboard et le Copilot, sans remplacer les séries des phases antérieures. Les huit modules et les 69 exigences restent conservés. Les portefeuilles, contrats et scénarios GO demeurent simulés ; aucun modèle n’est promu.

| Série actualisée | Périmètre et unité | Enregistrements | Dernière date disponible dans l’édition récupérée |
|---|---|---:|---|
| Spot électrique | OFEN, Day Ahead Base Suisse, EUR/MWh | 3 640 | 19 décembre 2026 |
| Stockage gazier | OFEN / GIE AGSI, agrégat UE, % | 5 831 | 18 décembre 2026 |
| Change | BCE, référence quotidienne CHF pour un EUR | 3 064 | 18 décembre 2026 |

Les données sont contrôlées par schéma, clés, calendrier et empreinte. Les prix négatifs et cellules absentes restent conservés. L’agrégat UE n’est jamais additionné aux pays membres. Les taux quotidiens BCE ne prolongent pas artificiellement la série mensuelle BNS : les deux références restent distinctes. Les jours non publiés ne sont pas imputés. Les anciennes vues mensuelles restent accessibles dans le sélecteur Marchés.

Le [catalogue officiel du spot OFEN](https://opendata.swiss/de/dataset/energiedashboard-ch-strompreis-spotmarkt-day-ahead-base/resource/da7627bd-c0e0-4735-b9a6-47b6c974c03e) référence le [CSV de prix](https://www.bfe-ogd.ch/ogd106_preise_strom_boerse.csv). Le [CSV de stockage](https://www.bfe-ogd.ch/ogd102_fuellstand_gasspeicher.csv) conserve son origine OFEN/GIE. Le [service BCE](https://data-api.ecb.europa.eu/service/data/EXR/D.CHF+USD.EUR.SP00.A) fournit les taux de référence, sans en faire des taux exécutés. Les réponses et leurs reçus restent locaux dans `data/raw/market_versions/` ; les droits de redistribution restent à qualifier. Investing n’est ni interrogé ni transféré.

## Contrats de lecture

Le service historique REST/MCP reste attaché à ses vingt tables. L’extension du Copilot utilise `CurrentEnergyService` et le même `DashboardRepository` que le Dashboard. Elle ajoute douze tables autorisées : trois marchés, quatre suivis de modèle, trois météo, les diagnostics de qualification et la fraîcheur. Le catalogue courant compte donc trente-deux tables, sans nouveau module métier. Les autres tables intermédiaires du Dashboard ne sont pas exposées par défaut.

Les nouveaux filtres sont fermés, les périodes ISO sont inclusives et les pages restent bornées à 500 lignes. Pour les observations et prévisions horaires, les bornes de date sélectionnent les journées UTC entières. Les prédictions de charge gardent leurs jours civils Europe/Zurich. Les références aux enregistrements et les empreintes accompagnent les réponses. Les exports restent locaux et soumis à la borne de 10 000 lignes.

La météo prévisionnelle du Copilot sélectionne le dernier lot complet capturé, avec ses stations, son modèle et ses dates ; les anciennes captures restent archivées. Les heures de validité déjà passées à la capture gardent leur indicateur. Une prévision ne devient jamais une observation par changement de date.

## Questions prises en charge

- « Prévisions météo NEU » : dernière capture complète, station NEU ; la réponse n’est pas assimilée à du temps réel.
- « Observations météo NEU du 2026-12-01 au 2026-12-08 » : observations MétéoSuisse de la fenêtre UTC inclusive.
- « Évaluation météo CDF horizon 2 » : diagnostics d’appariement et scores éventuels ; une absence de couples reste explicite.
- « Monitoring Neuchâtel horizon 1 en 2026 » : scores canoniques des recettes disponibles sur tout le suivi 2026, arrêté au 31 octobre ; pas de sous-période implicite.
- « Dérive Suisse horizon 7 en 2026 » et « Surveillance glissante Suisse horizon 2 en 2026 » : diagnostics des modèles retenus, avec leurs limites.
- « Prix spot en 2026 », « Stockage gaz récent » et « Change EUR/CHF récent » : éditions de marché actualisées. Sans période, les trente derniers relevés publiés sont sélectionnés et cette règle est attachée à la provenance ; avec une période, la pagination porte sur toute la sélection.
- « Fraîcheur des données » : même inventaire daté que dans le Dashboard.

Les requêtes historiques, par exemple « Prix spot en 2024 », conservent leur ancienne table. Une cible ou un horizon de suivi absent, une station manquante ou multiple et une sous-période demandée sur des scores canoniques agrégés conduisent à une clarification. Les paramètres et intentions explicites des compléments ne peuvent pas être remplacés par un plan OpenAI. Aucun appel OpenAI réel n’est nécessaire à la validation de ce lot.

## Fraîcheur

Les deux interfaces utilisent un composant commun « Fraîcheur des données · dates et périmètres ». Sept séries sont couvertes : charge CH/NE, observations météo, dernière capture météo, monitoring, spot, gaz et change. Une date civile source est affichée sans inventer une heure UTC ; un instant météo conserve UTC. La récupération UTC, la publication lorsqu’elle est connue, la construction du lot et la fin de validité d’une prévision sont distinctes.

Les dates de publication inconnues restent vides dans l’inventaire et inconnues dans les légendes. Les anciennes observations météo et la disponibilité historique de la charge ne sont pas requalifiées par la date de reconstruction. Le statut de validité et l’âge calendaire sont recalculés à la lecture ; les dates et tables sources restent inchangées. Ce calcul de présentation est déclaré dans la provenance des requêtes de fraîcheur. L’âge affiché est descriptif, sans seuil d’alerte opérationnel validé.

La fraîcheur jointe à une réponse chiffrée concerne son édition source ; une fenêtre filtrée ne devient pas une nouvelle collecte. Une réponse déjà produite dans la session reste attachée à son lot et à ses citations, même si une actualisation ultérieure change le pointeur.

## Actualisation et conservation

```bash
.venv/bin/python -m scripts.ingestion.capture_market
.venv/bin/python -m scripts.dashboard.build_current --activate
```

La première commande récupère et conserve trois nouvelles éditions après validation. La seconde construit un nouveau lot local immuable et active son pointeur après relecture. Une série sans nouvelle publication peut conserver la même date finale avec une nouvelle récupération ; ces deux dates restent séparées. Une perte de clés historiques suspend la nouvelle capture. Le manifeste contrôle les entrées, les fichiers de code et les tables ; aucun ancien brut ni rapport n’est remplacé.

L’orchestrateur accepte également :

```bash
.venv/bin/python -m scripts.ingestion.refresh_sources --sources market_spot market_gas market_fx
```

Le minuteur existant reste configuré pour Open-Meteo toutes les six heures ; la nouvelle collecte de marché est à la demande. Les commandes historiques BNS/BCE en capture seule restent disponibles. La charge Swissgrid et les observations MétéoSuisse ne sont pas actualisées par ce lot. L’inférence opérationnelle J+1/J+2/J+7 demeure bloquée, faute de charge récente, disponibilité historique prouvée et promotion des modèles.

Le paquet d’exploitation historique, son archive et ses preuves antérieures ne sont pas réécrits pour revendiquer l’extension. Le runtime qui injecte le service historique conserve ce contrat ; l’application Copilot locale et son API par défaut utilisent le service courant.

## Validation

La recette vérifie les valeurs signées et manquantes, le calendrier des marchés, la séparation UE/pays, l’inclusion de la dernière journée horaire, les clarifications, le catalogue fermé, les citations MCP, l’accès aux nouvelles tables, la limite de validité d’une prévision et l’égalité de l’inventaire affiché dans les deux applications. Les résultats finaux et le nouveau lot sont référencés dans PROJECT_STATE.md. Les anciennes recettes restent attachées à leurs versions d’origine.

La publication du code conserve les bruts, les captures et les rapports détaillés localement ; aucun transfert des octets source n’est inclus.
