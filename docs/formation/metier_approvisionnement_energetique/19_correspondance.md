# Annexe E — Correspondance avec le projet

Cette grille relie les connaissances du manuel aux huit modules et aux 69 exigences. Elle reprend la qualification du registre existant ; rédiger une explication métier ne change pas le statut technique d’une fonction. « Avec limites » correspond à implemented_with_limits ; « Partiel » à partial. Les autres qualifications distinguent simulation, analyse rétrospective, fonctionnement conditionnel, documentation et garde d’exécution sans action sensible. Les limites détaillées ci-dessous restent applicables.

## Les 69 exigences

| Exigence | Objectif métier | Chapitres | Qualification et limites |
|---|---|---|---|
| EDM-01 | Collecter les données historiques | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-02 | Automatiser la récupération par API | 6, 13, 14 | Avec limites — Collectes API explicites et réceptions archivées ; pas d’ordonnanceur de production ni accès aux systèmes internes. |
| EDM-03 | Harmoniser les unités de mesure | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-04 | Harmoniser les dates et fuseaux horaires | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-05 | Détecter les valeurs manquantes | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-06 | Détecter les anomalies et doublons | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-07 | Historiser les données | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-08 | Produire des rapports de qualité | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| EDM-09 | Assurer la traçabilité des sources | 6, 13, 14 | Avec limites — Données publiques versionnées ; actualisations explicites, sans accès EDM interne ni ordonnanceur distant. |
| FOR-01 | Prévision de consommation électrique | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-02 | Prévision du gaz selon les données disponibles | 3, 6, 7 | Conditionnel — Consommation finale de gaz non qualifiée ; les importations nettes ne sont pas rebaptisées consommation. |
| FOR-03 | Prévisions à différents horizons | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-04 | Intégration des variables météorologiques | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-05 | Analyse de la saisonnalité | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-06 | Comparaison des modèles statistiques et ML | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-07 | Intervalles de prévision | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-08 | Backtesting temporel | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-09 | Surveillance des performances | 3, 6, 7 | Rétrospectif uniquement — Recherche rétrospective CH/NE ; disponibilité historique non prouvée, intervalles sous-couvrants, modèles non promus. |
| FOR-10 | Réentraînement contrôlé des modèles | 3, 6, 7 | Avec limites — Six candidats reproductibles avec recette gelée ; sans évaluation future, remplacement automatique ou promotion. |
| MKT-01 | Analyse des prix spot électriques disponibles | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-02 | Analyse des contrats futures TTF | 3, 4, 5, 10 | Conditionnel — Contrats futures TTF, maturités, unités et rollover non qualifiés. Investing en staging local ; aucun prix futures homogène promu. |
| MKT-03 | Analyse de la volatilité | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-04 | Analyse des taux de change | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-05 | Analyse des importations et exportations | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-06 | Suivi du stockage européen du gaz | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-07 | Analyse des facteurs météorologiques | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| MKT-08 | Détection des variations inhabituelles | 3, 4, 5, 10 | Avec limites — Historiques publics rétrospectifs ; calendriers, unités, disponibilité et droits conservés. |
| OPS-01 | Prévision de la demande du lendemain | 8, 9, 15 | Rétrospectif uniquement — Horizon un jour testé rétrospectivement ; demande de demain refusée en exploitation, fraîcheur et disponibilité non qualifiées. |
| OPS-02 | Comparaison des prévisions et observations | 8, 9, 15 | Rétrospectif uniquement — Comparaisons historiques prévisions/observations ; aucune performance opérationnelle point-in-time démontrée. |
| OPS-03 | Calcul du besoin résiduel d'achat | 8, 9, 15 | Simulé — Portefeuille fictif 2025 ; aucune transaction ni service de piquet. |
| OPS-04 | Identification des positions longues et courtes | 8, 9, 15 | Simulé — Portefeuille fictif 2025 ; aucune transaction ni service de piquet. |
| OPS-05 | Simulation des ajustements d'approvisionnement | 8, 9, 15 | Simulé — Portefeuille fictif 2025 ; aucune transaction ni service de piquet. |
| OPS-06 | Alertes sur les écarts de consommation | 8, 9, 15 | Partiel — Signaux historiques disponibles ; pas de flux de consommation courant ni d’alerte opérationnelle qualifiée. |
| OPS-07 | Rapport opérationnel quotidien | 8, 9, 15 | Partiel — Positions quotidiennes fictives et exports disponibles ; pas de rapport opérationnel quotidien automatisé sur demande réelle. |
| OPS-08 | Simulation d'incidents et procédures de diagnostic | 8, 9, 15 | Partiel — Diagnostics de preuves, journaux et reprise testés ; guide d’incident local, sans simulation complète d’un service de piquet métier. |
| RSK-01 | Construction d'un portefeuille fictif | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-02 | Calcul du coût moyen pondéré | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-03 | Calcul du taux de couverture | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-04 | Calcul des positions ouvertes | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-05 | Analyse du risque de prix | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-06 | Analyse du risque de volume | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-07 | Analyse du risque de change | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-08 | Calcul de la VaR et de la CVaR | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-09 | Simulations Monte-Carlo | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| RSK-10 | Stress tests et stratégies de couverture | 5, 9, 10 | Simulé — Contrats et volumes simulés ; VaR/ES de dépassement de budget, sans recommandation automatique. |
| TAR-01 | Historisation des tarifs publics Viteos | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| TAR-02 | Comparaison des tarifs annuels | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| TAR-03 | Décomposition des composantes tarifaires | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| TAR-04 | Simulation de factures | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| TAR-05 | Analyse par profil de consommateur | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| TAR-06 | Analyse des tarifs de reprise d'électricité | 11, 13 | Avec limites — Tarifs publics et factures fictives ; anomalies GC-MT 2026 et désaccord gaz 2027 conservés. |
| GRE-01 | Analyse de la production photovoltaïque | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-02 | Analyse de la production hydroélectrique | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-03 | Analyse du mix énergétique | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-04 | Analyse des données Pronovo | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-05 | Simulation de couverture en garanties d'origine | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-06 | Indicateurs environnementaux | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| GRE-07 | Suivi des exigences réglementaires | 12, 15 | Documentaire uniquement — Veille étayée par documents datés ; aucune certification de conformité ou actualisation juridique automatique. |
| GRE-08 | Scénarios de transition énergétique | 12, 15 | Avec limites — Production publiée CH non qualifiée comme réalisée ; GO simulées, aucune annulation réelle ni conformité certifiée. |
| AI-01 | Interrogation des données en langage naturel | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-02 | RAG sur la documentation énergétique | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-03 | Agents spécialisés par domaine | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-04 | Connexion aux outils via MCP | 13, 14 | Avec limites — MCP métier et copilot testés en stdio/local ; aucun client externe enregistré automatiquement. |
| AI-05 | Exposition des fonctionnalités via API | 13, 14 | Avec limites — REST local et runtime interne contrôlé ; aucune API publique ni authentification multiutilisateur. |
| AI-06 | Génération de rapports analytiques | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-07 | Explication des résultats statistiques | 13, 14 | Avec limites — Explications extractives et méthodes sourcées ; aucune interprétation causale autonome des résultats. |
| AI-08 | Citation des sources | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-09 | Traçabilité des appels aux outils | 13, 14 | Avec limites — Corpus fermé, routage lexical local et outils déterministes ; OpenAI optionnel non promu. |
| AI-10 | Validation humaine des actions sensibles | 13, 14 | Garde d’exécution uniquement — Actions sensibles refusées avant outil ; aucun exécuteur métier ni workflow d’approbation transactionnelle complet. |

## Les quinze familles de sources
| Famille | Usage pédagogique | Limite de périmètre à conserver |
|---|---|---|
| SRC-01 — Rapports Viteos | Comprendre l’entreprise et ses métiers | Publications institutionnelles, sans données internes de portefeuille |
| SRC-02 — Tarifs Viteos | Lire une grille et simuler une facture | Prix de détail publics, pas coûts réels d’achat |
| SRC-03 — Swissgrid | Lire les données de charge et du système | Périmètres CH et NE distincts de la clientèle d’un fournisseur |
| SRC-04 — ENTSO-E | Qualifier une série et sa publication | Prix A44 non intégrés ; disponibilité historique des éditions à démontrer pour un usage décisionnel |
| SRC-05 — Statistiques OFEN | Lire les bilans et harmoniser les unités | Staging de classeurs ; aucune déduction automatique de consommation interne |
| SRC-06 — Dashboard énergie OFEN | Distinguer statut et millésime | Certaines séries sont provisoires ou partielles |
| SRC-07 — Prix de référence OFEN | Lire volumes par filière et prix de référence pondérés | Références par filière distinctes des transactions d’un fournisseur ; publication décalée |
| SRC-08 — MétéoSuisse | Relier météo et demande | Stations, unités, lacunes et disponibilités à contrôler |
| SRC-09 — Open-Meteo | Construire une disponibilité prospective | Capture datée ; ne pas réinjecter une météo future dans le passé |
| SRC-10 — Pronovo | Comprendre certificats et mouvements | Signes, corrections et cohortes ; pas de consommation physique locale |
| SRC-11 — Banque mondiale | Contextualiser les marchés | Indicateurs internationaux, pas des prix exécutables ni des futures |
| SRC-12 — Investing | Identifier un instrument et ses limites | Cotations et exports exclusivement locaux ; identité non qualifiée, aucune redistribution |
| SRC-13 — BNS | Qualifier une conversion monétaire | Sens de cotation, date et méthode nécessaires |
| SRC-14 — BCE | Construire un taux croisé | Calendriers et conventions à rapprocher ; pas un taux bancaire garanti |
| SRC-15 — OFS | Lire les indices de prix | Indices statistiques, pas coûts effectifs d’approvisionnement |

## Lecture des applications
L’interface Streamlit réunit huit vues analytiques. L’application de copilot donne accès au RAG et à sept spécialistes. Ces deux interfaces visuelles utilisent un même projet métier ; leur nombre ne change pas celui des huit modules. Les accès REST, MCP et CLI sont des interfaces de service. Le mode local du copilot est la référence ; OpenAI est un mode distant optionnel testé avec limites. Aucun fonctionnement Anthropic n’est démontré par la présence d’une clé.
