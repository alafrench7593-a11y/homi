/** Liens ambassadeur (30/11/2026) : page d'atterrissage web, liens universels (AASA, entitlements, Vercel), domaine www. */
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
import { appStoreUrl, isAppleMobile, PUBLIC_SITE } from '@/lib/appLinks';

declare const __dirname: string;
// eslint-disable-next-line @typescript-eslint/no-require-imports
const fs = require('fs') as { readFileSync(p: string, e: 'utf8'): string };
const ROOT = __dirname + '/../..';

describe('page d’atterrissage', () => {
  it('reconnaît iPhone, iPad (y compris en mode Mac tactile), pas un ordinateur ni Android', () => {
    expect(isAppleMobile('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)')).toBe(true);
    expect(isAppleMobile('Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X)')).toBe(true);
    expect(isAppleMobile('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 5)).toBe(true);
    expect(isAppleMobile('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)', 0)).toBe(false);
    expect(isAppleMobile('Mozilla/5.0 (Linux; Android 14; Pixel 8)')).toBe(false);
  });
  it('pointe vers la fiche App Store de HOMI', () => {
    expect(appStoreUrl('6834794892')).toBe('https://apps.apple.com/app/id6834794892');
  });
});

describe('liens universels', () => {
  it('fichier apple-app-site-association : bonne app, seulement /r/*', () => {
    const aasa = JSON.parse(fs.readFileSync(`${ROOT}/public/.well-known/apple-app-site-association`, 'utf8'));
    const d = aasa.applinks.details[0];
    expect(d.appIDs).toEqual(['L5HM8RN2QD.app.homi.family']);
    expect(d.paths).toEqual(['/r/*']);
    expect(d.components).toEqual([expect.objectContaining({ '/': '/r/*' })]);
    const eas = JSON.parse(fs.readFileSync(`${ROOT}/eas.json`, 'utf8'));
    const brand = JSON.parse(fs.readFileSync(`${ROOT}/src/config/brand.json`, 'utf8'));
    expect(d.appIDs[0]).toBe(`${eas.submit.production.ios.appleTeamId}.${brand.bundleId}`);
  });
  it('app.config déclare les domaines, www en premier', () => {
    const cfg = fs.readFileSync(`${ROOT}/app.config.ts`, 'utf8');
    expect(cfg).toContain("associatedDomains: ['applinks:www.homifamille.com', 'applinks:homifamille.com']");
  });
  it('Vercel sert le fichier tel quel, en JSON, sans le réécrire vers l’app', () => {
    const v = JSON.parse(fs.readFileSync(`${ROOT}/vercel.json`, 'utf8'));
    const catchAll = v.rewrites.find((r: { source: string; destination: string }) => r.destination === '/app' && r.source.startsWith('/((?!'));
    expect(new RegExp(`^${catchAll.source}$`).test('/.well-known/apple-app-site-association')).toBe(false);
    expect(new RegExp(`^${catchAll.source}$`).test('/r/LEA20')).toBe(true);
    const h = v.headers.find((x: { source: string }) => x.source === '/.well-known/apple-app-site-association');
    expect(h.headers).toContainEqual({ key: 'Content-Type', value: 'application/json' });
  });
  it('les liens partagés utilisent www (le domaine nu redirige : iOS n’ouvrirait pas l’app)', () => {
    expect(PUBLIC_SITE).toBe('https://www.homifamille.com');
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const { affiliateLink } = require('@/lib/data/hooks-ambassadors') as typeof import('@/lib/data/hooks-ambassadors');
    const prev = process.env.EXPO_PUBLIC_SITE_URL;
    delete process.env.EXPO_PUBLIC_SITE_URL;
    expect(affiliateLink('LEA20', 'insta')).toBe('https://www.homifamille.com/r/LEA20?c=insta');
    if (prev !== undefined) process.env.EXPO_PUBLIC_SITE_URL = prev;
  });
});
