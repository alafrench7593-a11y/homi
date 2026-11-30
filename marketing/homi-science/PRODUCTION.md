# HOMI Science — documentation de production

## Arborescence

| Dossier | Contenu |
|---|---|
| `LIVRAISON/E1…E5/` | MP4 avec et sans sous-titres, SRT, miniature, pistes audio séparées (`audio/voix.wav`, `musique.wav`, `bruitages.wav`, `mix_final.wav`), `PUBLICATION.md` |
| `studio/` | Projet modifiable Remotion. Pipeline : `build_timeline.py` puis `render_all.sh` |
| `HOMI_VOICE_LIBRARY/` | Casting (`voices.json`) et toutes les prises de voix |
| `HOMI_SOUND_LIBRARY/` | Bruitages et nappes 100 % originaux, régénérables avec `generate_sounds.py` |
| `HOMI_2D_CHARACTER_LIBRARY/` | Planches personnages, 8 décors et 4 plans animés |
| `HOMI_MOTION_LIBRARY/` | Composants d'animation réutilisables (voir ci-dessous) |
| `HOMI_APP_COMPONENTS/SPEC.md` | Spécification des vrais écrans HOMI |
| `HOMI_SCIENCE_TEMPLATES/` | Scripts (`scripts.json`) et textes de publication |
| `FACT_CHECK.md` | Vérification scientifique, épisode par épisode |

## Pipeline d'un nouvel épisode (environ 1 h et 1 à 2 $ de crédits Sume)

1. **Script.** Écrire le script dans `scripts.json` (hook, explain, demo, outro), puis le faire vérifier dans `FACT_CHECK.md`.
2. **Voix.** Une phrase par fichier, voix Sume `sonic-3.6`, identifiant dans `voices.json`. Enregistrer dans `studio/public/vo/{EP}-{clé}.mp3`. Remplir `public/durations.json`.
3. **Décors.** Générer 1 à 2 décors avec Sume `gpt-image-2.5`, en donnant comme références `famille-couleur-v1.png` et `bebe-couleur-v1.png`. Les décors font 9:16 et gardent le tiers bas vide.
4. **Plan animé (optionnel).** Générer avec Sume en mode auto, image de départ, 5 s, 0,35 $. Couper le son avec ffmpeg.
4 bis. **Captures réelles.** Exporter la version web, la servir sur `localhost:8081`, puis lancer `python3 capture_real.py`.
5. **Montage.** Ajouter l'épisode dans `Explain.tsx` (la comparaison animée), dans `Demos.tsx` (les étapes de démo, en respectant SPEC.md) et dans `SCN` (`Episode.tsx`).
6. **Rendu.** Lancer `python3 build_timeline.py`, qui produit la timeline, les SRT et le mixage normalisé à −14 LUFS. Puis `./render_all.sh`, qui produit les MP4 1080×1920 à 60 i/s et les miniatures.

## HOMI_MOTION_LIBRARY (dans `studio/src/`)

- `anim.ts` : courbe « Keynote » et fonctions `fadeIn`, `window_` et `pop`.
- `HomiUI.tsx` :
  - `Tap` : pression tactile (doigt et onde) ;
  - `Phone` : maquette de téléphone ;
  - `Toast`, `Notification` : messages de l'app ;
  - `BarChart` : graphique en barres animé ;
  - `RelayStrip` : frise du relais, avec le bâton qui glisse ;
  - `AnswerCard` : carte de réponse de l'Assistant des articles ;
  - `InputBar` : saisie de texte animée.
- `Demos.tsx`, composant `Swap` : transition glissement et fondu entre écrans.
- `Explain.tsx` :
  - `Track` : frise comparative ;
  - `Panel` : panneau en verre ;
  - frises de nuit et calendriers.
- `Episode.tsx` :
  - accroche mot à mot ;
  - Ken Burns ;
  - écran partagé ;
  - sous-titres ;
  - signature.

## Choix techniques et raisons

| Sujet | Choix | Raison |
|---|---|---|
| Voix | Sume Sonic 3.6, voix « Maëlle B » | Prise retenue par toi lors du test. ElevenLabs exclu à ta demande (y compris les modèles `eleven-*` vendus par Sume). |
| Pas de benchmark complet des moteurs libres | — | La machine n'a pas de GPU. Seuls Sonic et MiniMax ont été comparés. |
| Animation | Remotion 4 | Gratuit pour un particulier ou une entreprise de 3 personnes maximum, licence payante au-delà. À vérifier pour HOMI. |
| Démos | Vraies captures de l'app (`capture_real.py`) | À la demande : « utilise les vraies photos de l'app ». |
| Aura | Orbe NACRE et voix « Jade » | La saisie en une phrase existe vraiment, l'IA en ligne non. |
| Pas de synchro labiale | — | La narration est en voix off, aucun personnage ne parle à l'écran. Rhubarb et WhisperX n'étaient donc pas nécessaires. |
| Personnages | Couleur, dessin animé 2D | Changement de direction artistique décidé par toi. Le trait doré d'origine n'est pas conservé. |
