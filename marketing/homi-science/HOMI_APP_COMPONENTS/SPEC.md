# HOMI_APP_COMPONENTS — source de vérité

## Quelle branche ?

**L'application HOMI se trouve sur la branche `homi/fondations`** du dépôt `alafrench7593-a11y/homi` (dernier commit le 27/11/2026), avec la même base que `homi/main-sync`.

La branche `main` contient l'ancienne application « Au fil de nous ». Elle a un autre logo et une autre interface : **ne pas l'utiliser**.

## Identité HOMI (d'après le code)

- **Nom et slogan** : « HOMI », « Your Family, One Home » (`src/config/brand.json`).
- **Logos** : SVG dans `assets/brand/`. Les vidéos utilisent `homi-logo-encre.svg`.
- **Interface** : claire et neutre.
  - Fonds `#ECECEF` à `#F7F7F9`.
  - Boutons principaux noirs, texte à l'encre `#1F1B1A`.
  - Le soir, l'app passe d'elle-même en thème nuit.
- **Onglets** : Aujourd'hui, Moi, [+], Enfant, Famille.
- **Aura**
  - Nom et sous-titre : « Aura », « Ton assistante HOMI ».
  - Robot : `src/features/aura/AuraBot.tsx`, 6 états (Repos, Coucou, Écoute, Réflexion, Réponse, Inquiétude).
  - Écran : `/ask`.

## Comment les captures sont faites

Le script `studio/capture_homi.py` produit les captures dans les conditions suivantes :
- version web de `homi/fondations`, servie sur `localhost:8081` ;
- démonstration lancée par `/start/sample`, avec des données fictives (Camille, Sam) ;
- bébé « Lina » renommé « Léo » (4 mois) et 14 jours de sommeil fictifs ajoutés ;
- un abonnement Premium de démo pour les membres du foyer ;
- horloge contrôlée ;
- le bandeau « Démo · Quitter la démo » reste visible : ce sont de vrais écrans du mode démo.

## Ce que montrent les vidéos (tout est réel)

| Épisode | Écrans |
|---|---|
| 1 | Sommeil : « Mon enfant s'endort », « Léo : sieste notée depuis 13 h 05. », 33 min plus tard « se réveille », Tendances |
| 2 | Tendances 7 et 14 jours, puis la liste « Pour aller plus loin » (articles sur le sommeil) |
| 3 | Nuit : « Réveil pendant la nuit », puis la page Repères pour l'âge (couchage sur le dos, gigoteuse, pièce non surchauffée) |
| 4 | Relais de nuit sur deux comptes : maman enregistre le planning, Sam (coparent) confirme, maman voit « confirmée » |
| 5 | Journée de sommeil avec estimations, puis Tendances |
| Aura (tous) | « Léo a bu 120 ml à 14 h 10 » → « Biberon enregistré — 120 ml », avec Voir, Modifier et Annuler |

## Vigilance

- **Réponses d'Aura en démo.** Elles viennent d'un modèle simulé par règles (`docs/HOMI_AURA.md`). Le badge « En ligne » est celui de l'app.
- **Réponses d'Aura que les vidéos n'utilisent pas** :
  - « Comment coucher Léo en sécurité ? » donnait « Ouvrir Couches » ;
  - après plusieurs questions, la démo affichait « Tu n'as plus de crédits ».
- **Style des illustrations.** L'app utilise des illustrations familiales en **3D** (écran d'accueil). Les décors des vidéos sont en **dessin animé 2D**, comme tu l'as demandé. Les deux styles cohabitent dans la vidéo.
