# Décisions techniques de phase 01

| Décision | Motif et conséquence |
|---|---|
| DAM prioritaire pour l’IPC | Les trois masters sont réconciliés. Les catalogues SDMX et PxWeb explorés n’offrent aucune correspondance confirmée aux cibles. Versionner éditions et bases séparément. |
| Compression sans inférence de type | L’export OFS de 231 878 161 octets contient des codes, cellules vides et décimales affichées. PyArrow 26.0.1 dans .venv, colonnes texte, Zstandard. La comparaison porte sur les champs CSV décodés et l’ordre. Le CSV original assure la restitution de sa syntaxe exacte. |
| Git pour code, documentation autorisée et petits manifestes | Conserver localement les bruts et rapports volumineux. Contrôler les chemins, tailles, licences et le contenu avant toute sélection Git. Le rapport Investing et sa fiche peuvent contenir des cotations. Leur exclusion Git est volontaire. |
| Versionnement des données | Pour les sources autorisées au transfert, prévoir stockage objet privé versionné et références DVC avec empreintes dans Git. Pour les sources restreintes, catalogue local et empreintes sans transfert des octets. Git LFS ne résout pas la question des droits et n’est pas requis pour les documents texte. Aucun stockage distant provisionné en phase 01. |
| Unités et temporalité | Préserver UTC et périodes civiles Europe/Zurich, unité, granularité, date d’émission et de publication. Les conventions historiques restent attachées à chaque série. |
| Couverture technique inchangée | Python 3.12, Pandas/NumPy, DuckDB/Parquet, modèles statistiques, scikit-learn, LightGBM, MLflow, FastAPI/FastMCP, LangGraph, OpenAI/Anthropic, Streamlit/Plotly, Pytest/Ruff, Docker, Actions et Kubernetes restent prévus selon les phases. |

## Compléments de phase 02

| Décision | Motif et conséquence |
|---|---|
| Distinguer staging et séries qualifiées | Les pages PDF et les lignes de tableaux sont interrogeables avec provenance. Aucune unité, date d’effet ou série homogène n’est inférée à partir de leur seule présence. Les tarifs structurés seront traités en phase 06. |
| Préserver les erreurs Excel | La réconciliation de la Pink Sheet récente identifie quatre `#VALUE!` rendus vides par Calamine. Les nouveaux lots complémentaires utilisent openpyxl, conservent le marqueur et le type `e`. La table World Bank porte `source_error`, une valeur numérique nulle et le texte source. Les anciens audits ne sont pas réécrits. |
| Production OFEN publiée non qualifiée | L’horodatage cible ne prouve ni le réalisé ni la disponibilité. Les six filières conservent leurs libellés, les absences restent nulles et le signalement futur utilise le repère d’audit fixé au 09.12.2026. |
| Précision et identité des GO | Décimaux (38,9) avec refus des formats ou précisions hors contrat. Identité technique par source/ligne, corrections signées et lignes identiques conservées. Pas d’identifiant de transaction individuelle inventé. |
| Reprise et conservation | Archives complémentaires par contenu et version du transformateur, reçus immuables, blocs CSV de 25 000 lignes, activation transactionnelle des vues. Une nouvelle recette écrit un nouveau dossier horodaté. |
