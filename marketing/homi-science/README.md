# HOMI Science — Saison 1 et vidéos de lancement

Studio de production des vidéos HOMI : 5 épisodes « HOMI Science » et 3 vidéos de lancement iOS.

- `studio/` : projet Remotion modifiable. Captures réelles de l'app dans `public/real`. Scripts : `capture_homi.py`, `capture_launch.py`, `build_timeline.py`, `build_launch.py`, `render_all.sh`, `render_launch.sh`.
- `HOMI_*` : bibliothèques réutilisables (voix, sons, personnages 2D, composants d'app, gabarits).
- `FACT_CHECK.md` : vérification scientifique.
- `PRODUCTION.md` : pipeline complet.
- `LIVRAISON/` : sous-titres SRT, miniatures et textes de publication.

Les MP4 finaux sont dans `LIVRAISON/` (épisodes E1 à E5, avec et sans sous-titres) et `LIVRAISON/LANCEMENT/` (vidéos de lancement L1 à L3).

Installation : `cd studio && npm install`, puis `npx remotion studio src/Root.tsx`.
