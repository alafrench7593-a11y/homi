/**
 * Catalogue des outils traduit (pages publiques en/de/es/it) : même catalogue que l'application, textes des
 * dictionnaires de l'application. Exécuté au build par scripts/web/bundle-catalog-i18n.mjs (Node), jamais servi.
 */
import { setLocale } from '@/i18n';
import { toolCatalog, categoryTitle } from '@/lib/domain/toolCatalog';
import type { Scope } from '@/lib/journeys/tools';

const ctx = (scope: Scope) => ({ scope, childId: 'demo-child', babyId: scope === 'baby' || scope === 'postpartum' ? 'demo-child' : null, pregnancyId: 'demo-pregnancy' });
const SCOPES: Scope[] = ['ttc', 'pregnancy', 'postpartum', 'baby', 'child', 'family'];

export function catalog(locale: string) {
  setLocale(locale);
  const map = new Map<string, { id: string; label: string; sub: string; categoryTitle: string; stages: string[] }>();
  for (const s of SCOPES) {
    for (const t of toolCatalog(ctx(s))) {
      const id = t.parent ?? t.id;
      const cur = map.get(id) ?? { id, label: t.label, sub: t.sub ?? '', categoryTitle: categoryTitle(t.category), stages: [] as string[] };
      if (!cur.stages.includes(s)) cur.stages.push(s);
      map.set(id, cur);
    }
  }
  return [...map.values()];
}
