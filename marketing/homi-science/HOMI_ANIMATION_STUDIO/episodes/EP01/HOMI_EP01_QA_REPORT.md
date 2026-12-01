# HOMI EP01 — Rapport de contrôle qualité

Épisode : « Elle a préparé sa valise pendant qu'il dormait. »

## Mesures sur les fichiers encodés (ffprobe / ebur128)

| Élément | Valeur |
|---|---|
| Durée | 91,0 s (39 plans, 2 729 images) |
| Image | 1080 × 1920, 30 i/s, H.264 (libx264, CRF 17), yuv420p |
| Son | AAC 256 kb/s, 48 kHz ; mix −14 LUFS intégré, crête vraie −1,5 dBTP |
| Fichiers | `HOMI_EP01_FINAL.mp4` (sous-titres incrustés) et `HOMI_EP01_CLEAN.mp4` (sans sous-titres) : environ 720 Mo chacun. `HOMI_EP01_FINAL_WEB.mp4` (CRF 24) : environ 35 Mo, pour la publication. |
| Pistes séparées | `renders/EP01/audio/` : voix, musique, bruitages, mix_final |
| Plans | un MP4 par plan dans `renders/EP01/shots/`, concaténés sans réencodage (concat demuxer + copie de flux) |

## Méthode de contrôle

- Images extraites des MP4 encodés au début, au milieu et à la fin de chaque plan : `quality_control/EP01/NN_plan_{0,1,2}.png`, avec une planche par plan (`*_sheet.jpg`).
- Contrôle visuel de ces planches, en plus des images de test d'avant le rendu.
- Le rendu a été vérifié image par image sur des échantillons, pas en lecture continue ; un visionnage humain complet reste à faire.

## Défauts corrigés pendant la production

- Cou absent et mains trop petites.
- Ombre du visage trop rectiligne ; barbe qui faisait sale.
- Bras du portage croisés en « camisole » : Noé est désormais dessiné devant les avant-bras (plans 10, 11, 26, 28, 30 et 38, refaits).
- Valise de premier plan qui apparaissait dans les gros plans.
- Icônes de pensées qui passaient devant le visage (plan 17).
- Chiffres du réveil mal centrés.
- Musique trop basse (−24 dBFS de crête).

## Défauts restants (honnêtes)

1. **Niveau de dessin.** C'est une animation en papier découpé (cut-out), pas un dessin animé traditionnel. Les silhouettes restent raides, et les articulations (épaules, coudes) se voient comme des pièces de pantin.
2. **Mains.** Elles sont lisibles mais génériques, presque des moufles. La main tremblante du plan 03 est la plus faible.
3. **Synchronisation labiale.** Elle est approximative : énergie de la voix et lettres du texte, sans Whisper disponible. La bouche s'ouvre au bon moment, mais les phonèmes ne sont pas exacts.
4. **Cuisine en gros plan.** La suspension floue forme une grosse tache orange derrière les têtes (plans 20, 21, 23 et 24).
5. **Pas de marche.** Aucun personnage ne marche réellement : Thomas « glisse » en entrant au plan 19, son buste masqué par le plan de travail.
6. **Plan 36.** Thomas est en partie coupé au bord droit pendant qu'il prépare le sac.
7. **Pleurs de Noé.** Le son est synthétisé : c'est crédible à faible volume, artificiel si on l'isole.
8. **Écrans HOMI (plan 33).** Ce sont les vraies captures web de démo, collées nettes après le traitement de l'image. Elles peuvent contenir le bandeau « Démo » et le prénom de démo « Lina ».
9. **Essai de 3 jours** [Probable]. La durée vient de la grille de démo du code (`DEMO_GRID`, `trialDays: 3`) et du script déjà validé. La vraie valeur dépend d'App Store Connect et n'a pas été vérifiée.

## Comparaison avec l'image de référence (estimation subjective, pas une mesure)

**Ressemblance estimée : environ 25 %.**

Ce qui est repris :
- l'encre brun-noir à épaisseur variable et pointes effilées ;
- les aplats avec une seule ombre cel à bord net ;
- les joues saumon ;
- le fond flou derrière les gros plans ;
- le grain, la chaleur, les noirs relevés et la vignette.

Ce qui manque :
- la construction anatomique et les visages anguleux très expressifs de la référence ;
- les textures de tissu riches ;
- les mains détaillées ;
- la qualité de pose d'un animateur humain.

La référence est un dessin d'animateur ; ici, tout est généré par des formes géométriques paramétrées.

## Conformité

- Aucun générateur d'images ou de vidéos IA ; aucune image de stock ni asset copié. Personnages et décors sont dessinés par code (`HOMI_ANIMATION_STUDIO/`).
- Voix : synthèse vocale Sume (Sonic 3.6) avec des voix de catalogue, sans imitation de personne réelle. Coût : 0,20 $.
- Musique et bruitages : bibliothèque HOMI générée maison et synthèse numpy, sans problème de droits.
- Le texte ne présente HOMI ni comme une thérapie ni comme une garantie de résultat.
