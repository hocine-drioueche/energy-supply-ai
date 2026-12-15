# Support de formation métier EnergySupply AI

Auteur : Hocine Drioueche. Édition pédagogique du 15 décembre 2026.

Le livrable principal est `Manuel_formation_metier_EnergySupply_AI.docx`, modifiable dans Microsoft Word. Le PDF accompagne la lecture et l’impression. Les deux fichiers utilisent le même manuscrit ; leur pagination peut différer, car le PDF bénéficie d’une composition indépendante.

Le parcours comprend quinze chapitres, soixante exercices corrigés, un glossaire français–anglais, un formulaire, une étude de cas complète, six figures originales et une correspondance avec les huit modules et les 69 exigences du prototype. Les références datées et les réserves sont conservées dans le texte. Les montants, contrats et profils d’exercices sont fictifs. Aucune cotation Investing n’est reproduite.

Les fichiers Markdown numérotés constituent le manuscrit de référence. `sources.json` décrit les sources externes. Le manifeste enregistre les empreintes des fichiers utilisés et les versions des bibliothèques. Les figures PNG et SVG proviennent de schémas ou de données synthétiques ; aucune donnée de portefeuille réelle n’est chargée. Ce support reste distinct du corpus documentaire actif du copilot.

Depuis la racine du dépôt, après installation des dépendances de formation dans un environnement adapté :

```bash
.venv/bin/python -m pip install -r scripts/training/requirements.txt
.venv/bin/python scripts/training/build_manual.py
.venv/bin/python scripts/training/verify_manual.py --report-dir reports/training/20261215T202145132242Z
```

La vérification s’appuie sur l’empreinte initiale du README conservée localement dans ce répertoire de rapport. Pour une nouvelle édition, créer un nouveau répertoire de preuve avec sa propre référence initiale ; conserver les rapports antérieurs. Le rendu Word est contrôlé structurellement ; la recette visuelle concerne le PDF, aucun moteur de rendu Word n’étant utilisé pour cette édition.
