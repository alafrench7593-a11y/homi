/**
 * Essai HOMI de 72 h (01/12/2026) — contrat serveur ↔ app :
 *  - modèle pur (jours 1/2/3, temps restant, expiration, inéligible, horloge locale jamais source de l'accès) ;
 *  - démonstration locale : start_app_trial idempotent, has_premium / écritures protégées pendant l'essai, my_access
 *    (trial_until, trial_used, trial_started_at), crédits Aura offerts une fois, fin d'essai, jamais de second essai ;
 *  - gate pendant / après l'essai ; écran TrialStart (nombre d'outils lu dans le catalogue, aucun prix) ;
 *  - paywall de fin d'essai (annuel présélectionné, « Continuer avec HOMI Premium », prix de la boutique seulement) ;
 *  - parcours « première réussite » sans achat avant compte ; analytics du contrat, émis une fois par compte.
 */
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
jest.mock('react-native-safe-area-context', () => require('react-native-safe-area-context/jest/mock').default);
jest.mock('expo-router', () => {
  const r = { push: jest.fn(), replace: jest.fn(), back: jest.fn(), canGoBack: () => false };
  return { router: r, useRouter: () => r, useLocalSearchParams: () => ({}), usePathname: () => '/', useIsFocused: () => true };
});
jest.mock('react-native-purchases', () => ({ __esModule: true, default: { configure: jest.fn(), getOfferings: jest.fn(), purchasePackage: jest.fn(), restorePurchases: jest.fn(),
  getCustomerInfo: jest.fn(), addCustomerInfoUpdateListener: jest.fn(), checkTrialOrIntroductoryPriceEligibility: jest.fn(), INTRO_ELIGIBILITY_STATUS: {} } }));
jest.mock('@expo/vector-icons', () => ({ Feather: () => null, MaterialCommunityIcons: () => null }));

import React from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { act, create, type ReactTestInstance, type ReactTestRenderer } from 'react-test-renderer';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { backend } from '@/lib/backend';
import { createDemoBackend } from '@/lib/backend/demo';
import { AuthProvider } from '@/lib/auth';
import { ThemeProvider } from '@/theme/ThemeProvider';
import { ToastProvider } from '@/components/Overlays';
import { APP_TRIAL_MS, countdownParts, parseStartTrial, trialMilestone, trialReminderPlan, trialState } from '@/lib/premium/trial';
import { gateFor } from '@/lib/premium/access';
import type { AccessInfo } from '@/lib/premium/offers';
import { CATEGORY_TOOLS } from '@/lib/journeys/tools';
import { TrialStart } from '@/features/trial/TrialStart';
import { EXPIRED_DEFAULT_OFFER, TrialExpiredOffers } from '@/features/trial/TrialExpiredOffers';
import { defaultOfferKey, offerCards } from '@/features/firstWin/offer';
import { emptyProgress, resumeRoute } from '@/features/firstWin/model';
import { demoFamilyPlans, demoPlans } from '@/lib/premium/plans';
import { EVENT_NAMES, __analyticsReset, __readQueue, sanitize } from '@/lib/analytics/events';
import { emitTrialMilestone } from '@/lib/data/hooks-trial';

const H = 3_600_000;
const START = new Date('2026-12-01T09:00:00Z');
const access = (o: Partial<AccessInfo>): AccessInfo => ({ premium: false, ai: false, trial_until: null, tools: [], ...o });
const during = access({ premium: true, trial_until: new Date(START.getTime() + APP_TRIAL_MS).toISOString(), trial_used: true, trial_started_at: START.toISOString() });
const nb = (s: string) => s.replace(/[  ]/g, ' ');

describe('modèle d’essai (pur)', () => {
  it('jours 1, 2, 3 et temps restant depuis les horodatages du serveur', () => {
    expect(trialState(during, new Date(START.getTime() + 2 * H))).toMatchObject({ phase: 'active', day: 1, remainingMs: 70 * H, used: true });
    expect(trialState(during, new Date(START.getTime() + 30 * H)).day).toBe(2);
    expect(trialState(during, new Date(START.getTime() + 50 * H)).day).toBe(3);
    // début absent : déduit de la fin (72 h)
    expect(trialState({ ...during, trial_started_at: null }, new Date(START.getTime() + 30 * H)).day).toBe(2);
  });
  it('le serveur décide : essai renvoyé = en cours même si l’horloge locale le croit fini ; plus renvoyé = terminé', () => {
    const skew = trialState(during, new Date(START.getTime() + 80 * H));
    expect(skew).toMatchObject({ phase: 'active', day: 3, remainingMs: 0 });
    const over = access({ premium: false, trial_until: null, trial_used: true, trial_started_at: START.toISOString() });
    expect(trialState(over, START).phase).toBe('expired'); // l'heure locale « pendant l'essai » ne rouvre rien
  });
  it('aucun essai, inconnu, abonné·e (y compris abonnement pris pendant l’essai)', () => {
    expect(trialState(null).phase).toBe('none');
    expect(trialState(access({})).phase).toBe('none');
    expect(trialState(access({ premium: true })).phase).toBe('subscribed');
    expect(trialState(access({ premium: true, trial_used: true })).phase).toBe('subscribed');
    expect(trialState(during, START, { ownSubscription: true }).phase).toBe('subscribed');
  });
  it('compte à rebours, réponse du serveur, événements, rappels (J+2, 6 h avant la fin)', () => {
    expect(countdownParts(5 * H + 11 * 60_000 + 1)).toEqual({ hours: 5, minutes: 12 });
    expect(countdownParts(-5)).toEqual({ hours: 0, minutes: 0 });
    expect(parseStartTrial({ status: 'ineligible', started_at: null, ends_at: null })?.status).toBe('ineligible');
    expect(parseStartTrial({ status: 'free_forever' })).toBeNull();
    expect(trialMilestone(trialState(during, START))).toBe('trial_day_1');
    expect(trialMilestone(trialState(during, new Date(START.getTime() + 25 * H)))).toBe('trial_day_2');
    expect(trialMilestone(trialState(during, new Date(START.getTime() + 49 * H)))).toBeNull();
    expect(trialMilestone(trialState(access({ trial_used: true })))).toBe('trial_expired');
    const plan = trialReminderPlan(trialState(during, START), START);
    expect(plan.map((p) => [p.kind, p.at.toISOString()])).toEqual([['day3', '2026-12-03T09:00:00.000Z'], ['ending', '2026-12-04T03:00:00.000Z']]);
    expect(trialReminderPlan(trialState(during, new Date(START.getTime() + 60 * H)), new Date(START.getTime() + 60 * H)).map((p) => p.kind)).toEqual(['ending']);
    expect(trialReminderPlan(trialState(access({ trial_used: true })))).toEqual([]);
  });
});

describe('gate pendant et après l’essai', () => {
  it('pendant : has_premium vrai → tout est ouvert ; après : écrans réservés fermés, routes libres ouvertes', () => {
    expect(gateFor('/sleep/abc', true, during)).toBe('open');
    const after = access({ trial_used: true });
    expect(gateFor('/sleep/abc', false, after)).toBe('locked');
    expect(trialState(after).phase).toBe('expired'); // PremiumGate affiche alors le paywall de fin d'essai
    for (const free of ['/settings/account', '/settings/privacy', '/settings/subscription', '/emergency', '/legal/privacy', '/settings']) {
      expect(gateFor(free, false, after)).toBe('open');
    }
  });
});

describe('démonstration locale : start_app_trial et my_access', () => {
  const db = createDemoBackend({ strictPremium: true });
  let household = '';
  it('ouverture, idempotence, accès complet, crédits Aura offerts une fois', async () => {
    await db.auth.signUp('essai@exemple.test', 'MotDePasse!2026');
    household = (await db.rpc<{ household_id: string }>('ensure_my_account')).household_id;
    expect(await db.rpc('has_premium')).toBe(false);
    await expect(db.insert('notes', { household_id: household, body: 'x' })).rejects.toMatchObject({ hint: 'premium_required' });
    const a = await db.rpc<{ status: string; started_at: string; ends_at: string }>('start_app_trial');
    expect(a.status).toBe('started');
    expect(Date.parse(a.ends_at) - Date.parse(a.started_at)).toBe(APP_TRIAL_MS);
    const b = await db.rpc<{ status: string; started_at: string }>('start_app_trial');
    expect(b).toMatchObject({ status: 'existing', started_at: a.started_at });
    expect(await db.rpc('has_premium')).toBe(true);
    const acc = await db.rpc<AccessInfo>('my_access');
    expect(acc).toMatchObject({ trial_until: a.ends_at, trial_used: true, trial_started_at: a.started_at });
    expect(trialState(acc).phase).toBe('active');
    await db.insert('notes', { household_id: household, body: 'pendant l’essai' });
    const st = await db.rpc<{ monthly_remaining: number }>('credits_status');
    expect(st.monthly_remaining).toBe(150);
    await db.rpc('start_app_trial');
    expect((await db.rpc<{ monthly_remaining: number }>('credits_status')).monthly_remaining).toBe(150);
  });
  it('fin d’essai : accès fermé, données gardées, jamais de second essai', async () => {
    await db.rpc('set_demo_grant', { end_trial: true });
    expect(await db.rpc('has_premium')).toBe(false);
    const acc = await db.rpc<AccessInfo>('my_access');
    expect(acc.trial_until).toBeNull();
    expect(acc.trial_used).toBe(true);
    expect(trialState(acc).phase).toBe('expired');
    await expect(db.insert('notes', { household_id: household, body: 'après' })).rejects.toMatchObject({ hint: 'premium_required' });
    expect((await db.rpc<{ status: string }>('start_app_trial')).status).toBe('ineligible');
  });
  it('abonnement actif → « premium » ; abonnement déjà eu → « ineligible »', async () => {
    const d2 = createDemoBackend({ strictPremium: true });
    await d2.auth.signUp('abonne@exemple.test', 'MotDePasse!2026');
    await d2.rpc('set_demo_subscription', { state: 'active', period: 'annual' });
    expect((await d2.rpc<{ status: string }>('start_app_trial')).status).toBe('premium');
    await d2.rpc('set_demo_subscription', { state: 'expired', expires_in_days: -1 });
    expect((await d2.rpc<{ status: string }>('start_app_trial')).status).toBe('ineligible');
  });
});

// ================================================================ rendus
function texts(node: ReactTestInstance | string): string[] {
  if (typeof node === 'string') return [node];
  return node.children.flatMap((c) => texts(c as ReactTestInstance | string));
}
const allText = (r: ReactTestRenderer) => nb(texts(r.root).join('\n'));
const flush = async (ms = 30) => { await act(async () => { await new Promise((res) => setTimeout(res, ms)); }); };
async function render(el: React.ReactElement) {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: Infinity } } });
  let r!: ReactTestRenderer;
  await act(async () => {
    r = create(<QueryClientProvider client={qc}><AuthProvider><ThemeProvider><ToastProvider>{el}</ToastProvider></ThemeProvider></AuthProvider></QueryClientProvider>);
  });
  await flush(80);
  return r;
}

describe('écran TrialStart', () => {
  it('textes du contrat, nombre d’outils lu dans le catalogue, aucun prix ni formule', async () => {
    const r = await render(<TrialStart />);
    const txt = allText(r);
    expect(CATEGORY_TOOLS.length).toBe(127);
    expect(txt).toContain(`${CATEGORY_TOOLS.length} outils pour toute la famille`);
    for (const s of ['Ta famille mérite un quotidien plus léger. 🤍', 'Pendant 3 jours, découvre tout ce que HOMI peut faire pour toi et ta famille.',
      'Aura, ton assistante', 'Suivi bébé, grossesse et parentalité', 'Organisation du foyer et du couple', 'Synchronisation familiale',
      "3 jours d'accès complet offerts. Sans paiement. Sans carte bancaire. Sans engagement."]) expect(txt).toContain(s);
    expect(txt).not.toMatch(/€|\$|£|\/ ?mois|par an/);
    r.unmount();
  });
  it('essai déjà utilisé : écran honnête', async () => {
    const r = await render(<TrialStart state="ineligible" />);
    expect(allText(r)).toContain('Ton essai gratuit a déjà été utilisé');
    r.unmount();
  });
});

describe('paywall de fin d’essai', () => {
  it('cartes : annuel présélectionné ; équivalent mensuel et économie seulement depuis des prix réels', () => {
    const cards = offerCards(demoPlans('fr-FR'), demoFamilyPlans('fr-FR'), 'fr-FR');
    expect(cards.map((c) => c.key)).toEqual(['premium:monthly', 'premium:annual', 'premium:six_months', 'family:monthly']);
    expect(defaultOfferKey(cards, EXPIRED_DEFAULT_OFFER)).toBe('premium:annual');
    // sans mensuel réel dans la boutique : aucune économie affichée (jamais de base inventée)
    const noMonthly = offerCards(demoPlans('fr-FR').filter((p) => p.period !== 'monthly'), [], 'fr-FR');
    expect(noMonthly.every((c) => c.saving === null && c.savingShort === null)).toBe(true);
    expect(defaultOfferKey(noMonthly, EXPIRED_DEFAULT_OFFER)).toBe('premium:annual');
  });
  it('rendu (démonstration) : titres, bouton « Continuer avec HOMI Premium », prix de la grille, liens du compte', async () => {
    await backend.auth.signUp('fin.essai@exemple.test', 'MotDePasse!2026');
    const r = await render(<TrialExpiredOffers now={START} />);
    await flush(200);
    const txt = allText(r);
    expect(txt).toContain('Continue à prendre soin de ceux que tu aimes.');
    expect(txt).toContain('Tes 3 jours offerts sont terminés. Retrouve tous tes outils et continue ton aventure avec HOMI.');
    expect(txt).toContain('119,99 €');
    const cta = r.root.findAll((n) => n.props.testID === 'fw-pw-cta' && typeof n.props.label === 'string')[0];
    expect(cta.props.label).toBe('Continuer avec HOMI Premium');
    // montant et renouvellement sous le bouton, pour la formule annuelle présélectionnée
    const terms = nb(texts(r.root.findAll((n) => n.props.testID === 'fw-pw-terms-line')[0]).join(''));
    expect(terms).toContain('119,99 €');
    for (const id of ['fw-pw-restore', 'fw-pw-terms', 'fw-pw-privacy', 'fw-pw-manage', 'fw-pw-signout', 'fw-pw-delete', 'fw-pw-data', 'fw-pw-emergency']) {
      expect(r.root.findAll((n) => n.props.testID === id).length).toBeGreaterThan(0);
    }
    expect(r.root.findAll((n) => n.props.testID === 'fw-pw-aura').length).toBe(0);
    r.unmount();
  });
});

describe('parcours « première réussite » : plus d’achat avant compte', () => {
  it('aucune reprise automatique du paywall après l’inscription', () => {
    const p = { ...emptyProgress(), plan: { tier: 'premium' as const, period: 'annual' as const }, awaitingAccount: true };
    expect(resumeRoute(p, { signedIn: true, premium: false })).toBeNull();
  });
  it('le bouton du résultat mène à l’inscription (plus à /start/offers)', () => {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const src = require('fs').readFileSync(require('path').resolve('src/features/firstWin/FirstWinFlow.tsx'), 'utf8') as string;
    expect(src).not.toMatch(/router\.push\('\/start\/offers'\)/);
    expect(src).toMatch(/router\.push\('\/auth\/sign-up'\)/);
  });
});

describe('analytics de l’essai', () => {
  beforeEach(async () => { __analyticsReset(); await AsyncStorage.clear(); });
  it('événements du contrat dans la liste blanche, aucune propriété sensible', () => {
    for (const e of ['onboarding_completed', 'trial_started', 'trial_day_1', 'trial_day_2', 'trial_expired', 'subscription_selected',
      'purchase_completed', 'purchase_failed', 'purchase_restored', 'paywall_viewed', 'purchase_started']) expect(EVENT_NAMES).toContain(e);
    expect(sanitize({ source: 'trial_expired', email: 'a@b.c', child: 'Lina' } as Record<string, unknown>)).toEqual({ source: 'trial_expired' });
  });
  it('jour 1 / jour 2 / fin : une seule fois par compte', async () => {
    const s1 = trialState(during, START);
    expect(await emitTrialMilestone('u1', s1)).toBe('trial_day_1');
    expect(await emitTrialMilestone('u1', s1)).toBeNull();
    expect(await emitTrialMilestone('u2', s1)).toBe('trial_day_1');
    expect(await emitTrialMilestone('u1', trialState(access({ trial_used: true })))).toBe('trial_expired');
    expect((await __readQueue()).map((e) => e.name)).toEqual(['trial_day_1', 'trial_day_1', 'trial_expired']);
  });
});
