# HOMI Animation Studio

Bibliothèque réutilisable pour les épisodes animés HOMI. Tout est dessiné par code (Python, Pillow, NumPy, FFmpeg).

- `animation_engine/engine.py` — trait encré `ink()` (Catmull-Rom, pression, pointes effilées, tremblé), `Pen` (dessin suréchantillonné ×2 et transformations affines), textures, `Camera` (parallaxe), `Layer`, `treat()` (finition celluloïd), sous-titres.
- `rigs/characters.py` — Léa, Thomas, Noé : 15 expressions, visèmes, mains, bras articulés, poses assises, debout et couchées.
- `environments/sets.py` — chambre de nuit, cuisine (soir et matin), salon, accessoires (valise, réveil, berceau, biberons, iPhone…).
- `episodes/EP01/ep01.py` — calage des voix, 39 plans, rendu de chaque plan en MP4.
- `audio/mix_ep01.py` — pistes et mix. `scripts/finalize_ep01.py` — assemblage, SRT, storyboard, planches QA.

Commandes, depuis `episodes/EP01` :

```bash
python3 ep01.py check
```

```bash
python3 ep01.py frames 05_yeux 0.5
```

```bash
python3 ep01.py render
```

```bash
python3 ../../audio/mix_ep01.py && python3 ../../scripts/finalize_ep01.py
```

Les dossiers `characters/`, `expressions/`, `rigs/`, `hands/`, `mouths/`, `environments/`, `props/`, `palettes/`, `camera/`, `captions/` et `storyboards/` sont réservés aux épisodes suivants : les éléments actuels vivent dans le code, réutilisable tel quel.
