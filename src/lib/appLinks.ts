/** Liens vers l'app iPhone (page d'atterrissage des liens ambassadeur, 30/11/2026). */

/** Adresse App Store de HOMI (identifiant de la fiche, brand.json). */
export const appStoreUrl = (id: string) => `https://apps.apple.com/app/id${encodeURIComponent(id)}`;

/** iPhone, iPad ou iPod d'après le navigateur (l'iPad récent se présente comme un Mac tactile). */
export function isAppleMobile(ua: string, touchPoints = 0): boolean {
  return /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/i.test(ua) && touchPoints > 1);
}

/** Domaine public des liens partagés : www (le domaine nu redirige, et iOS ne suit pas de redirection pour un lien universel). */
export const PUBLIC_SITE = 'https://www.homifamille.com';
