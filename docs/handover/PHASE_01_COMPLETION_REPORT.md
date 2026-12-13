# Rapport de clôture — phase 01

**10 décembre 2026 · Clôture validée par le propriétaire avec la réserve A44.** Le dossier couvre les huit modules et les 69 exigences. La réserve technique principale concerne le prix day-ahead suisse ENTSO-E. Le service a fourni la charge, sa prévision, la production et le flux physique testés.

## 1. Résumé exécutif

Quinze familles logiques sont documentées pour douze répertoires physiques. Les 115 fichiers bruts ont été relus et contrôlés. Les 686 fichiers d’audit antérieurs sont conservés, auxquels s’ajoutent neuf fichiers de preuve et d’archivage, soit 695 dans reports/audit. L’inventaire initial avait compté onze documents numérotés. La lecture a montré que huit étaient vides. Ils sont désormais renseignés.

## 2. Travaux réalisés

Reprise des audits existants et des six notes OFS. Reprise DAM depuis la référence Swagger découverte au dernier journal, vérification ciblée de douze réponses HTTP 200, rapprochement des masters et documentation du suivi des publications. Lecture des guides et cockpits Pronovo. Tests ENTSO-E sur deux périodes représentatives. Création des fiches manquantes, du catalogue, du dictionnaire et du dossier de reprise. Les scripts préexistants d’organisation Viteos et de téléchargement météo ont été examinés. Leurs opérations d’acquisition ne faisaient pas partie de cette clôture.

## 3. État des quinze sources

| ID | Conclusion de phase 01 |
|---|---|
| 01 | Six rapports Viteos couvrant les exercices 2020–2025 et treize documents annexes. Le nom d’un PDF portant « 2024 » masque un rapport 2023. |
| 02 | 29 tarifs publics, composantes et profils contrôlés sur la grille électrique 2026. Dates d’effet du gaz à vérifier avant simulation. |
| 03 | Audit structurel Swissgrid repris. 12 millésimes canoniques, conventions de temps distinctes et année 2026 partielle. |
| 04 | Quatre produits authentifiés exploitables sur échantillon. Prix A44 en réserve technique. |
| 05 | Statistiques OFEN, 54 feuilles annuelles et 3 mensuelles selon l’audit. Périmètres et bases énergétiques à contrôler par tableau. |
| 06 | Neuf séries/fichiers du dashboard. L’audit signale des dates futures et un écart de bilan de 35,50 GWh au 5 décembre 2026. |
| 07 | Prix suisses de référence par filière. 39 observations mensuelles et 13 trimestrielles selon la fiche. Conserver les volumes de pondération. |
| 08 | Observations de trois stations. Lacunes horaires et absences structurelles documentées. |
| 09 | Service de prévision déjà testé. Historique par exécution et disponibilité réelle à établir avant backtest. |
| 10 | Audit quantitatif repris, règles de certification, expiration des GO et marquage 2027 documentés. Les dates d’évaluation conditionnent l’interprétation des cohortes. |
| 11 | Pink Sheet mensuelle, 87 séries dans l’audit antérieur. Définitions, révisions et droits tiers par série. |
| 12 | Trois exports TTF, identité contractuelle à confirmer. Diffusion suspendue. |
| 13 | Cinq fichiers BNS, six séries prioritaires. Distinguer moyenne, fin de mois et forward. |
| 14 | Deux séries quotidiennes de référence BCE, conversion croisée possible sur dates communes. Conditions de réutilisation documentées. |
| 15 | Quatre classeurs OFS conformes aux empreintes antérieures. Recherche, historique et masters DAM confirmés pour trois références. |

Les fiches du [catalogue](../03_data_sources.md) donnent les chemins, la couverture et les rapports détaillés.

## 4. Contrôles qualité et résultats obtenus

- **Intégrité locale.** 115 fichiers non vides et 115 empreintes distinctes. Nouvelle lecture de tous les octets après les travaux, avec tailles, chemins et SHA-256 conformes au manifeste. 21 conteneurs ZIP/Office ont passé le contrôle CRC. 58 PDF ont une signature PDF et sont lisibles par pdfinfo. Ces contrôles ne certifient pas le contenu des cellules. 22 comparaisons avec des inventaires antérieurs concordent sur 14 fichiers distincts. [Manifeste](../../reports/audit/phase01/raw_manifest.csv) · [Comparaisons historiques](../../reports/audit/phase01/historical_hash_checks.csv)
- **OFS.** Les trois recherches DAM par orderNr ont retrouvé les assets attendus. Les trois masters officiels correspondent aux empreintes archivées et locales. Les champs de licence et de millésime ont été lus par asset. Les 56 contrôles métier OFS réussis proviennent de l’audit antérieur. [Métadonnées](../../reports/audit/phase01/dam_metadata.json) · [Réponses](../../reports/audit/phase01/dam.jsonl)
- **Archivage.** CSV original de 231 878 161 octets, Parquet Zstandard de 39 825 820 octets, réduction de 82,8 %. Égalité des noms et types de colonnes, des 855 034 lignes en ordre et des 24 champs décodés par ligne, y compris les chaînes vides. [Contrôle Parquet](../../reports/audit/phase01/parquet.json)
- **ENTSO-E.** Le 1er décembre de 00 à 01 UTC, les réponses de données comportent respectivement 1, 1, 6 et 1 points pour charge, prévision, production et flux France → Suisse. Les échecs de janvier et les réponses de prix ont été conservés à part. [Fiche et paramètres](../audit/SRC-04_entsoe.md)
- **Cohérence documentaire.** Les 69 identifiants fonctionnels sont uniques. Le catalogue référence quinze fiches. Les liens relatifs du dossier de reprise, du catalogue et du dictionnaire ont été contrôlés.

## 5. Fichiers créés et modifiés

| Emplacement | Modifications |
|---|---|
| Racine | AGENTS.md créé, README.md actualisé, .gitignore complété pour les artefacts locaux et Investing. |
| docs/ | Documents 03 à 10 renseignés. Les documents 01, 02 et 11 servent de références existantes. |
| docs/audit/ | Création des fiches 01, 02, 04 et 15. Complément documentaire de la fiche 10. |
| docs/knowledge/ | Création de guide_sources.md. Les six notes OFS restent les références spécialisées. |
| docs/handover/ | PROJECT_CONTEXT, PROJECT_STATE, TECHNICAL_DECISIONS, PHASE_01_REMAINING, QUALITY_STANDARDS, AUTONOMOUS_WORKFLOW et présent rapport, tous au format Markdown. |
| scripts/audit/ | check_entsoe.py et verify_ofs_parquet.py. |
| reports/audit/phase01/ | raw_manifest.csv, historical_hash_checks.csv, dam.jsonl, dam_metadata.json, entsoe.jsonl, entsoe_retry.jsonl, entsoe_price.jsonl, parquet.json et inflation_all_comparisons.parquet. |
| .venv/ | PyArrow 26.0.1 installé dans l’environnement Python 3.12.3 du projet pour le contrôle d’archivage. |

## 6. Décisions et justifications

DAM devient la voie de découverte et de récupération des classeurs IPC. Les examens SDMX/PxWeb ont été arrêtés au stade documenté. Le Parquet d’archive utilise des champs texte afin de conserver les représentations décimales et les marqueurs. Le manifeste identifie les fichiers par contenu. Le doublon logique Swissgrid 2015 illustre qu’une différence binaire reste compatible avec des valeurs identiques. [Décisions techniques](TECHNICAL_DECISIONS.md)

## 7. Anomalies et réserves

A44 a renvoyé un accusé XML avec code 999, puis des erreurs du service sur deux fenêtres avec filtre de contrat. La devise, la résolution et les données de prix réellement livrées restent non vérifiées. L’écart limite les usages de cette série par M03–M05. Le baseload OFEN quotidien est disponible pour des analyses à ce grain. Les données Investing restent séparées par export. L’agrégation des contributions IPC demeure conditionnée à la hiérarchie. [Registre des réserves](PHASE_01_REMAINING.md)

## 8. Risques résiduels

Les calendriers et révisions peuvent provoquer une fuite temporelle. La distinction entre agrégats territoriaux et portefeuille réel doit figurer dans chaque restitution. L’authentification réussie d’une API sur un échantillon ne mesure ni sa disponibilité historique ni sa fiabilité opérationnelle. Prévoir des contrôles de disponibilité, d’unités et de schéma pour chaque nouveau millésime.

## 9. Restrictions de licence

Les trois assets OFS sont OPEN-BY. Les conditions varient pour les autres familles et selon le fournisseur primaire. Les originaux Viteos, les fichiers de cotations Investing et leurs exports restent locaux en l’absence de droits établis. La matrice indique les obligations d’attribution et les points nécessitant une vérification par produit. [Droits des quinze familles](../05_project_limitations.md)

## 10. État Git et stratégie de stockage

Branche main, alignée sur la référence locale origin/main. Index vide. À l’arrivée, .env.example était déjà modifié et les audits, notes OFS et scripts préexistants étaient non suivis. Les livrables sont dans l’arbre de travail, sans commit ni push. Les bruts sont exclus de Git. Les règles d’exclusion ont été vérifiées pour les rapports Investing, leur fiche, le grand CSV OFS et le Parquet. Examiner également les autres documents pour repérer toute reprise de cotations avant publication.

Conserver code, notices autorisées et petits manifestes dans Git après approbation. Prévoir un stockage externe versionné uniquement pour les contenus transférables, éventuellement suivi par DVC. Conserver les originaux restreints en stockage local à accès contrôlé. Le Parquet reste un artefact d’audit.

## 11. Critères de validation

Les quinze familles disposent d’une fiche et d’une évaluation. Catalogue, dictionnaire, règles d’ingestion et de qualité, limitations, droits et stratégie de stockage sont documentés. La préservation du brut est vérifiée. Le critère de qualification du flux de prix A44 est ouvert au niveau de ce produit. Le propriétaire a accepté cette réserve pour la clôture documentaire le 10 décembre 2026. La qualification du flux reste requise avant son utilisation en M03–M05.

## 12. Recommandations pour la phase 02

Après validation, commencer par un lot vertical reproductible sur une source dont les unités, droits et versions sont établis. Tester le rejeu, les changements d’heure, la gestion d’une publication révisée et la récupération après interruption. Prioriser les millésimes Swissgrid et les snapshots OFS pour leurs preuves de référence. Isoler A44 et les séries TTF non identifiées des dépendances critiques. Archiver les prévisions météo dès leur diffusion avec le modèle, le run et la première disponibilité observée.
