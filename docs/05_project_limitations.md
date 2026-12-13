# Limites et droits de réutilisation

Le prototype exploite des statistiques publiques, des tarifs affichés et des scénarios simulés. Les achats, ventes horaires, coûts de couverture et contrats de Viteos sont inconnus. L’historique cible varie par source. Une extraction contemporaine d’un historique révisé ne permet pas de reconstituer sa disponibilité passée. Appliquer les règles du [dictionnaire](04_data_dictionary.md).

| Sources | Décision concernant la diffusion |
|---|---|
| 01–02 Viteos | Référencer titre, page et édition. Droits de reproduction des PDF, logos et tableaux à établir avant partage. |
| 03 Swissgrid | Redistribution non confirmée dans la fiche. Conserver les classeurs localement. |
| 04 ENTSO-E | Vérifier le couple produit/propriétaire et les exceptions sur la liste officielle des données ouvertes avant redistribution. CC BY 4.0 s’applique aux données couvertes. [Conditions de la plateforme](https://transparencyplatform.zendesk.com/hc/en-us/articles/40921911218961-Legal-Terms-and-Conditions) |
| 05–07 OFEN | Les audits n’ont pas confirmé toutes les conditions individuelles. Conserver par jeu la notice et le fournisseur tiers, notamment pour les prix. |
| 08 MétéoSuisse | OGD sous CC BY 4.0. Citer la source et identifier les transformations, y compris pour le CSV dérivé. [Conditions MétéoSuisse](https://opendatadocs.meteoswiss.ch/general/terms-of-use) |
| 09 Open-Meteo | Données sous CC BY 4.0. L’accès gratuit au service hébergé est destiné aux usages non commerciaux soumis à quota. Vérifier les conditions du service au déploiement. [Conditions Open-Meteo](https://open-meteo.com/en/terms) |
| 10 Pronovo | Droits à confirmer par guide, classeur et export. Séparer les règles synthétisées et les documents originaux. |
| 11 World Bank | Vérifier les conditions de la Pink Sheet et les droits des fournisseurs des séries. La politique générale ne suffit pas pour autoriser le partage des classeurs. |
| 12 Investing | Aucun partage des cotations brutes, séries de rendement permettant leur reconstruction, aperçus ou exports contenant ces valeurs, y compris sur GitHub privé. Examiner également la fiche Markdown existante avant diffusion. |
| 13 BNS | Conserver les mentions et vérifier les droits des fournisseurs tiers avant toute redistribution des cours. |
| 14 BCE | Réutilisation des statistiques originales sous conditions d’attribution et d’exactitude. Vérifier les droits tiers et documenter les transformations. [Matrice BCE](../reports/audit/ecb/license_usage_matrix.csv) |
| 15 OFS | OPEN-BY vérifié sur les trois assets DAM. Citer OFS, référence, édition et date. Vérifier les notices des autres documents et du quatrième classeur séparément. |

Conserver les archives de travail localement. Un dépôt privé, Git LFS ou un stockage objet externe impliquent chacun une copie supplémentaire. Tout transfert de données exige des droits compatibles avec sa destination.
