# Réserves finales du prototype

La phase 12 clôt la livraison technique, pas la qualification opérationnelle de toutes les exigences. Les huit modules et les 69 exigences restent conservés dans la [matrice](../16_requirements_coverage.md). Le propriétaire a ensuite autorisé explicitement « commit et push » ; la livraison `4e6740a` est publiée sur `origin/main`.

| Réserve | Situation finale et condition avant extension |
|---|---|
| Consommation gaz et futures TTF | FOR-02 et MKT-02 restent conditionnels : cible de consommation finale, contrats, maturités, unités et rollover non qualifiés. Aucune substitution par importations nettes ou contexte World Bank/Investing. |
| Prévisions et fraîcheur | Modèles CH/NE évalués rétrospectivement, historiques non prouvés disponibles à l’émission, test 2025 non totalement aveugle et intervalles sous-couvrants. Aucune promotion ni prévision opérationnelle de demain. Candidats sans évaluation future distincte. |
| Court terme | OPS-06/07/08 partiels : signaux historiques, positions quotidiennes fictives et diagnostics techniques disponibles ; pas de flux réel, rapport opérationnel quotidien automatisé ou simulation complète d’un service de piquet métier. |
| Contrôle humain | AI-10 fournit le refus et l’absence d’exécuteur ; aucun workflow transactionnel complet d’approbation. Aucun achat, nomination ou annulation GO réelle. |
| Portefeuille et tarifs | Contrats/volumes/coûts simulés ; VaR/ES de dépassement de budget. Coûts internes inconnus. Deux totaux GC-MT 2026 et désaccord PDF/site gaz 2027 conservés ; aucune facture certifiée. |
| Production, mix et GO | Production publiée CH non qualifiée comme réalisée, 2026 partielle ; composantes absentes du mix non imputées. GO fictives en 2027, sans prix réel ni report intertrimestriel ; émissions directes attribuées, aucune émission physique évitée inférée. |
| Veille et RAG | GRE-07 documentaire, sans certification de conformité. Corpus fermé : rappel documentaire 8/10 sur les cas gelés ; quatre questions quantitatives OFS non couvertes. Mode OpenAI variable et non promu ; aucun essai distant supplémentaire en phase 12. |
| Données et droits | Clone et archive ne contiennent pas les données métier. Bruts, modèles, Investing et exports restent locaux. Avant tout transfert, établir les droits par fournisseur ; aucune licence globale de données n’est inférée. |
| Déploiement | Docker/Kubernetes testés localement en phase 11, sans déploiement public/multiutilisateur ni haute disponibilité. Les corrections de phase 12 concernent l’interface et la livraison ; l’image de phase 11 n’est pas présentée comme une image reconstruite avec le code final. |
| Tests et navigateurs | Recette Chromium grand écran et viewport mobile 390×844, téléchargements réels et sources rapprochées. Ce contrôle lève l’absence de navigateur des phases 08/10 pour les parcours testés, sans certifier tous les appareils, l’accessibilité ou tous les scénarios. |
| CI et dépendances | CI distante des phases 11 et 12 réussie ; [recette GitHub du commit de livraison `4e6740a`](https://github.com/hocine-drioueche/energy-supply-ai/actions/runs/49626035430). Sélection sans données et archive autonome également testées localement. Versions figées sans verrou des distributions par empreinte ; avertissement SQLAlchemy connu dans MLflow. |
| Journaux | Verrou, rotation et restaurations locales testés ; pas de garantie d’inviolabilité ni sauvegarde hors site. Segments conservés sans purge : surveillance d’espace requise. |

Les rapports et bruts antérieurs sont préservés. Les réserves propres aux sources demeurent dans les clôtures de phases 01–11 ; aucune nouvelle collecte ou réinterprétation de ces sources n’a été faite pour donner l’apparence de lever ces réserves. Une extension vers l’exploitation exige qualification des sources, évaluation prospective, revue métier et décision explicite de promotion.
