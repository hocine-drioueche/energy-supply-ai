# Réserves après modélisation

Les huit modules et les 69 exigences restent inchangés. Ces limites s’ajoutent aux [réserves de phase 03](PHASE_03_REMAINING.md).

| Point | État et condition d’exploitation |
|---|---|
| Disponibilité historique | Non prouvée pour la charge et la météo utilisées. La fin physique d’une journée est une convention de recherche, pas une preuve de publication. Les scores ne démontrent pas un backtest opérationnel point-in-time. |
| Test non totalement aveugle | 2025 avait été exposé aux audits descriptifs. Aucun choix n’est modifié après ses scores, mais une future évaluation prospective reste nécessaire. |
| Intervalles | Couverture nominale 90 % seulement 76,16–87,40 % sur 2025 et environ 69,41–85,53 % sur le suivi 2026 des modèles retenus. Pas de garantie d’échangeabilité temporelle. Ne pas les utiliser comme marges de risque opérationnelles qualifiées. Les réviser sur une nouvelle période de développement, puis évaluer sur des résultats futurs distincts, sans réécrire ce test. |
| Modèles gelés | Ajustés avant juillet 2024 pour isoler calibrage/test. La dérive ultérieure et leur vieillissement sont suivis ; aucune causalité n’est attribuée aux signaux. Les fenêtres chevauchantes ne sont pas des incidents indépendants. |
| Signaux de dérive | PSI mensuel sur de petits effectifs courants, sensible aux classes et aux pseudo-comptes. Les nombreux dépassements sont des diagnostics à examiner, pas des seuils d’incident validés. Qualifier leur stabilité et les faux signaux sur une période prospective. |
| Réentraînement | Six candidats séparés et reproductibles, recettes inchangées. Aucun résultat postérieur à leur calibrage disponible ; aucune amélioration future démontrée ni promotion autorisée par leurs seuls scores de calibrage. |
| Météo future | Seule la météo passée est testée. Un effet d’une prévision météo future exige des captures/versionnements disponibles à l’émission et un historique suffisant. Les observations du jour cible restent interdites comme données connues la veille. |
| Calendrier | Jours de semaine et DST qualifiés ; pas de calendrier local de jours fériés validé. Les coefficients, gains internes des arbres et différences météo ne sont pas des effets causaux. |
| Fraîcheur | Charge locale jusqu’au 31.10.2026. Inférence refusée si les retards ou moyennes récents nécessaires ne sont pas complets ; aucune imputation de cible ou de charge pour fabriquer une prévision courante. |
| Gaz | FOR-02 reste conditionnel : cible de consommation finale non qualifiée. Les importations nettes de gaz ne constituent pas une consommation finale par changement de libellé. |
| Périmètres et marchés | Cibles NE et CH distinctes d’une consommation réelle de Viteos. Portefeuilles futurs exclusivement simulés. A44, Investing, production au statut ambigu et publications non disponibles restent exclus des prédicteurs. |
| Reproductibilité et droits | Rejeu bit à bit prouvé dans le même environnement local. Bibliothèques, données et code sont versionnés ; changer une édition ou un environnement impose un nouveau lot. Les modèles et dérivés restent locaux ; droits à qualifier avant diffusion ou déploiement. |

Le mode opérationnel de l’inférence est bloqué dans l’état livré. Une qualification des sources, une validation prospective et une décision explicite de promotion restent nécessaires. La phase 05 demeure une phase de portefeuille simulé ; elle ne doit pas transformer les intervalles sous-couvrants en limites de risque certifiées.
