# Réserves de phase 11

La [clôture technique](PHASE_11_COMPLETION_REPORT.md) est validée avec ces réserves. Le propriétaire autorise le commit et le push le 15 décembre 2026 (« ok commit et push »). Le passage en phase 12 reste soumis à une nouvelle validation.

| Réserve | Portée et suite |
|---|---|
| Usage local | Paquet et caches contiennent des dérivés dont les droits de redistribution ne sont pas établis. Aucun remote DVC, registre d’image distant ou stockage cloud configuré. Investing reste exclu. |
| Modèles non promus | Disponibilité historique non prouvée, intervalles sous-couvrants et absence d’évaluation future des candidats inchangés. Le registre ne crée pas une qualification opérationnelle et ne réentraîne rien automatiquement. |
| Surveillance historique | Signaux sur janvier–octobre 2026, fenêtres chevauchantes ; aucun flux courant ni SLA de fraîcheur. Pas de notification ou d’action métier automatique. |
| Dépendances et image | Versions Python figées et image de base épinglée ; pas de verrou des distributions par empreinte, ni garantie de reconstruction binaire identique. Le registre MLflow produit un avertissement de dépréciation SQLAlchemy ; tests réussis. |
| CI distante | Simulation sans données privées réussie : 142 tests, 48 exclus conservés dans la suite locale complète. Le workflow n’a pas encore été exécuté sur GitHub : cela requiert une publication explicitement autorisée. |
| Kubernetes local | Recette sur Minikube 1.35/Calico uniquement ; pas de validation multi-nœuds, haute disponibilité, TLS public ou authentification multiutilisateur. CIDR/hôtes et identifiant du paquet exigent une configuration explicite. Aucun déploiement distant autorisé. |
| Journaux et stockage | Rotation bornant les segments, sans suppression des archives ; surveiller l’espace disque. Sauvegardes/restaurations locales testées ; pas de sauvegarde hors site ni garantie d’inviolabilité système. Compteurs HTTP remis à zéro au redémarrage. |
| Services arrêtés | Conteneur Docker et cluster isolé arrêtés après contrôle. Volumes, images, certificats et preuves restent locaux ; aucune purge destructive effectuée. |
| Réserves antérieures | Limites métier et statistiques des phases 04–10, inspection visuelle du dashboard et recherche documentaire à 8/10 restent applicables. Aucune réserve de phase antérieure levée par l’infrastructure. |

La réalisation de phase 11 est achevée et sa publication est autorisée. Décision encore attendue : autorisation explicite du passage en phase 12.
