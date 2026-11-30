# HOMI Science — Saison 1 et vidéos de lancement

Studio de production des vidéos HOMI : 5 épisodes « HOMI Science » et 3 vidéos de lancement iOS.

- `studio/` : projet Remotion modifiable. Captures réelles de l'app dans `public/real`. Scripts : `capture_homi.py`, `capture_launch.py`, `build_timeline.py`, `build_launch.py`, `render_all.sh`, `render_launch.sh`.
- `HOMI_*` : bibliothèques réutilisables (voix, sons, personnages 2D, composants d'app, gabarits).
- `FACT_CHECK.md` : vérification scientifique.
- `PRODUCTION.md` : pipeline complet.
- `LIVRAISON/` : sous-titres SRT, miniatures et textes de publication.

Les MP4 finaux ne sont pas versionnés : ils sont joints à la release brouillon « HOMI Science S1 + Lancement ».

Installation : `cd studio && npm install`, puis `npx remotion studio src/Root.tsx`.
