# SRC-15 — Office fédéral de la statistique

**Décision de phase 01.** DAM est la voie prioritaire pour les classeurs IPC. Les quatre classeurs locaux correspondent aux quatre empreintes historiques de l’audit métier. Pour trois d’entre eux, la lecture du master officiel a reproduit la taille et le SHA-256 de décembre 2026. Le classeur historique su-f-05.02.67 reste identifié localement, sans nouvelle réconciliation distante.

| Référence française | Asset et usage | Période décrite par DAM | Résultats de recherche / entrées d’historique |
|---|---|---|---|
| su-f-05.02.66 | 37071039, IPC détaillé LIK25B25 | déc. 1982 – nov. 2026 | 1 / 1 |
| su-f-05.02.91 | 37071054, prix moyens | sept. 1966 – nov. 2026 | 4 / 4 |
| su-f-05.02.10 | 37071050, IPC multibase | juin 1914 – nov. 2026 | 4 / 4 |

Ces bornes qualifient les publications. Chaque série possède sa propre couverture. L’audit métier antérieur consigne 56 contrôles réussis, 37 identifiants métier et une exception hiérarchique. Les 22 profils de prix actifs couvrent janvier 2015 à novembre 2026. Préserver les absences du gaz type I, les unités natives, les bases et les millésimes. La formule individuelle des contributions et l’équivalence entre certaines éditions restent ouvertes. [Synthèse antérieure](../../reports/audit/ofs/energy_business_audit_summary.json)

### Découverte et actualisation

Le dernier journal antérieur SRC-15.8.2.6.1-bis s’arrêtait à la configuration Swagger. Le groupe public consulté annonce la version 2.6.2-0-g92cea4a0b5, base /hub/api. Les quatre lectures ci-dessous ont renvoyé HTTP 200 pour chacun des trois assets. [Spécification publique](https://dam-api.bfs.admin.ch/hub/api/discovery/api-docs/public) · [Résultats locaux](../../reports/audit/phase01/dam.jsonl)

1. Interroger GET /dam/assets avec orderNr exact, Accept-Language fr et pagination skip/limit. Contrôler total, référence, langue et lifecycleGroup avant de choisir la publication courante. Une veille peut filtrer lastUpdated, puis comparer les identifiants et contenus.
2. Lire GET /dam/assets/{id}. Conserver damId, contentId, titre, période bibliographique, embargo UTC, statut provisoire et conditions par asset. Les trois métadonnées indiquent OPEN-BY, avec attribution à l’OFS. L’embargo renseigne la mise à disposition prévue. La première disponibilité effectivement observée nécessite une trace distincte.
3. Lire GET /dam/assets/{id}/content-history pour identifier les éditions visibles. Cet historique de fichiers ne garantit pas la reconstruction de chaque valeur telle que connue à une date passée.
4. Lire GET /dam/assets/{id}/master. Écrire en phase 02 une nouvelle version par contenu, vérifier SHA-256, CRC et inventaire des feuilles et associer la date de récupération. Un même identifiant dont les octets changent doit conserver les deux versions. Un changement de base déclenche une revue sémantique.

SDMX a fourni 284 versions distinctes de dataflows sans correspondance IPC cible confirmée. PxWeb corrigé a donné deux HTTP 200 et deux HTTP 400, avec cinq réserves de revue. Les deux interfaces restent complémentaires. Les six notes OFS dans docs/knowledge/ofs distinguent niveaux, indices, poids et contributions. Respecter leur champ rag_indexing_allowed et réserver les questions d’évaluation au jeu de contrôle. [Inventaire des téléchargements](../../reports/audit/ofs/updated_source_download_inventory.csv)
