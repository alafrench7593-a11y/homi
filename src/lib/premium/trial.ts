/**
 * Essai HOMI de 72 h (01/12/2026) — logique PURE, testée (src/__tests__/appTrial.test.ts).
 *
 * Le SERVEUR décide de l'accès : `start_app_trial()` ouvre l'essai une seule fois par compte, `has_premium()` vaut vrai
 * pendant l'essai et `my_access()` renvoie `trial_until` (fin de l'essai) tant qu'il dure, sinon null, avec `trial_used`
 * et `trial_started_at`. L'heure de l'appareil ne sert ici QU'À l'affichage (jour 1/2/3, compte à rebours) : un essai
 * annoncé en cours par le serveur reste « en cours » même si l'horloge locale le croit fini (temps restant borné à 0),
 * et un essai que le serveur ne renvoie plus est terminé, quelle que soit l'heure locale.
 */
import type { AccessInfo } from './offers';

export const APP_TRIAL_HOURS = 72;
export const APP_TRIAL_MS = APP_TRIAL_HOURS * 3_600_000;
const DAY_MS = 86_400_000;

/** Réponse de `start_app_trial()` (contrat serveur ↔ app). */
export type StartTrialStatus = 'started' | 'existing' | 'ineligible' | 'premium';
export interface StartTrialResult { status: StartTrialStatus; started_at: string | null; ends_at: string | null }

/**
 * - `none` : aucun essai n'a encore existé (ou serveur sans essai) ;
 * - `active` : essai en cours (le serveur renvoie `trial_until`) ;
 * - `expired` : un essai a existé, il est terminé, et aucun abonnement ne donne accès ;
 * - `subscribed` : un abonnement donne accès (l'essai éventuel ne compte plus).
 */
export type TrialPhase = 'none' | 'active' | 'expired' | 'subscribed';

export interface TrialState {
  phase: TrialPhase;
  /** Jour d'essai affiché (1, 2 ou 3), seulement pendant l'essai */
  day: 1 | 2 | 3 | null;
  startedAt: Date | null;
  endsAt: Date | null;
  /** Temps restant affiché (jamais négatif), seulement pendant l'essai */
  remainingMs: number;
  /** Un essai a déjà existé pour ce compte */
  used: boolean;
}

const parse = (v: string | null | undefined): Date | null => {
  if (!v) return null;
  const n = Date.parse(v);
  return Number.isFinite(n) ? new Date(n) : null;
};

/**
 * État d'essai d'après `my_access` et `has_premium`. `premium` = réponse de has_premium (vraie AUSSI pendant l'essai) :
 * elle ne sert qu'à distinguer « abonné·e » de « essai terminé ». Inconnu (chargement) → `none`, jamais d'accès supposé.
 * `ownSubscription` : la ligne d'abonnement du compte donne accès (abonnement pris pendant l'essai).
 */
export function trialState(a: AccessInfo | null | undefined, now: Date = new Date(), o: { ownSubscription?: boolean } = {}): TrialState {
  const empty: TrialState = { phase: 'none', day: null, startedAt: null, endsAt: null, remainingMs: 0, used: false };
  if (!a) return empty;
  const endsAt = parse(a.trial_until);
  const used = a.trial_used === true || !!endsAt;
  // Abonnement pris pendant l'essai (ligne d'abonnement qui donne accès) : plus de bandeau ni de rappel d'essai
  if (o.ownSubscription) return { ...empty, phase: 'subscribed', used, startedAt: parse(a.trial_started_at) };
  if (endsAt) {
    const startedAt = parse(a.trial_started_at) ?? new Date(endsAt.getTime() - APP_TRIAL_MS);
    const elapsed = Math.max(0, now.getTime() - startedAt.getTime());
    const day = (Math.min(3, Math.floor(elapsed / DAY_MS) + 1)) as 1 | 2 | 3;
    return { phase: 'active', day, startedAt, endsAt, remainingMs: Math.max(0, endsAt.getTime() - now.getTime()), used: true };
  }
  if (a.premium) return { ...empty, phase: 'subscribed', used, startedAt: parse(a.trial_started_at) };
  if (used) return { ...empty, phase: 'expired', used, startedAt: parse(a.trial_started_at) };
  return empty;
}

/** Compte à rebours discret : « 5 h 12 min », « 42 min » (jamais négatif, minutes arrondies au supérieur). */
export function countdownParts(remainingMs: number): { hours: number; minutes: number } {
  const totalMin = Math.max(0, Math.ceil(remainingMs / 60_000));
  return { hours: Math.floor(totalMin / 60), minutes: totalMin % 60 };
}

/** Lecture tolérante de la réponse de start_app_trial (tout statut inconnu → erreur affichée, jamais d'accès supposé). */
export function parseStartTrial(v: unknown): StartTrialResult | null {
  const r = v as Partial<StartTrialResult> | null;
  if (!r || !['started', 'existing', 'ineligible', 'premium'].includes(String(r.status))) return null;
  return { status: r.status as StartTrialStatus, started_at: typeof r.started_at === 'string' ? r.started_at : null, ends_at: typeof r.ends_at === 'string' ? r.ends_at : null };
}

/** Événement d'essai à émettre UNE fois par compte pour cet état (jour 1, jour 2, fin), ou null. */
export function trialMilestone(s: TrialState): 'trial_day_1' | 'trial_day_2' | 'trial_expired' | null {
  if (s.phase === 'expired') return 'trial_expired';
  if (s.phase === 'active' && s.day === 1) return 'trial_day_1';
  if (s.phase === 'active' && s.day === 2) return 'trial_day_2';
  return null;
}

/**
 * Rappels locaux de l'essai (seulement si la permission est DÉJÀ accordée) : début du jour 3 (J+2) et 6 h avant la fin.
 * Rien dans le passé, rien si l'essai n'est pas en cours.
 */
export function trialReminderPlan(s: TrialState, now: Date = new Date()): { kind: 'day3' | 'ending'; at: Date }[] {
  if (s.phase !== 'active' || !s.startedAt || !s.endsAt) return [];
  const out = [
    { kind: 'day3' as const, at: new Date(s.startedAt.getTime() + 2 * DAY_MS) },
    { kind: 'ending' as const, at: new Date(s.endsAt.getTime() - 6 * 3_600_000) },
  ];
  return out.filter((r) => r.at.getTime() > now.getTime() + 60_000 && r.at.getTime() < s.endsAt!.getTime());
}
