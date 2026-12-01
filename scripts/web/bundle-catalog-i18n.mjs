/**
 * Catalogue des outils dans chaque langue de l'application (en, de, es, it) → web/site/.build/catalog-<langue>.json,
 * lu par build-site.mjs pour les pages /en, /de, /es, /it. À relancer quand le catalogue ou ses traductions changent :
 *   node scripts/web/bundle-catalog-i18n.mjs
 */
import { build } from 'esbuild';
import { mkdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '../..');
const out = path.join(root, 'web/site/.build');
mkdirSync(out, { recursive: true });
const file = path.join(out, 'catalog-i18n.cjs');
await build({
  entryPoints: [path.join(root, 'web/site/catalog-i18n-entry.ts')], bundle: true, platform: 'node', format: 'cjs', outfile: file,
  alias: { '@': path.join(root, 'src'), 'expo-localization': path.join(root, 'web/site/stubs/expo-localization.js') },
  external: ['react-native', 'expo-*', '@react-native-async-storage/*'], logLevel: 'warning',
});
const { catalog } = createRequire(import.meta.url)(file);
for (const l of ['en', 'de', 'es', 'it']) {
  const tools = catalog(l);
  writeFileSync(path.join(out, `catalog-${l}.json`), JSON.stringify(tools));
  console.log(`${l} : ${tools.length} outils`);
}
