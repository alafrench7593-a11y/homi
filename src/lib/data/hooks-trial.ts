/**
 * Essai HOMI de 72 h — lecture (my_access + has_premium, serveur qui fait foi) et ouverture (start_app_trial).
 * L'heure de l'appareil ne sert qu'à l'affichage (jour, compte à rebours) : voir src/lib/premium/trial.ts.
 */
import { useEffect, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { useQueryClient } from '@tanstack/react-query';
import { backend } from '../backend';
import { useAuth } from '../auth';
import { track } from '../analytics/events';
import { grants, type SubRow } from '../premium/entitlement';
import { parseStartTrial, trialMilestone, trialState, type StartTrialResult, type TrialState } from '../premium/trial';
import { useAccess } from './hooks-access';
import { useSubscription } from './hooks';

/** Horloge d'affichage (une minute) : compte à rebours et passage d'un jour à l'autre. */
function useMinuteClock(): Date {
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 60_000);
    return () => clearInterval(id);
  }, []);
  return now;
}

/** État d'essai du compte connecté ; `loading` tant que my_access n'a pas répondu. */
export function useAppTrial(): TrialState & { loading: boolean } {
  const access = useAccess();
  const sub = useSubscription();
  const now = useMinuteClock();
  const s = trialState(access.data ?? null, now, { ownSubscription: grants(sub as SubRow | null, now) });
  return { ...s, loading: access.isLoading };
}

/** Ouvre l'essai (idempotent côté serveur), puis relit les droits (has_premium, my_access, crédits). */
export function useStartAppTrial() {
  const qc = useQueryClient();
  return async (): Promise<StartTrialResult> => {
    const out = parseStartTrial(await backend.rpc<unknown>('start_app_trial'));
    if (!out) throw new Error('start_app_trial: unexpected response');
    await qc.invalidateQueries({ predicate: (q) => ['access', 'subscriptions', 'premium', 'credits'].some((k) => q.queryKey.includes(k)) });
    if (out.status === 'started') void track('trial_started');
    return out;
  };
}

export const MILESTONES_KEY = 'homi.trial-milestones.v1';

/** Jour 1, jour 2 et fin d'essai : chaque événement une seule fois par compte (mémoire locale de l'appareil). */
export async function emitTrialMilestone(userId: string, s: TrialState): Promise<string | null> {
  const ev = trialMilestone(s);
  if (!ev) return null;
  const key = `${MILESTONES_KEY}:${userId}`;
  let seen: string[] = [];
  try { seen = JSON.parse((await AsyncStorage.getItem(key)) ?? '[]') as string[]; } catch { seen = []; }
  if (seen.includes(ev)) return null;
  try { await AsyncStorage.setItem(key, JSON.stringify([...seen, ev])); } catch { /* meilleur effort */ }
  await track(ev);
  return ev;
}

export function useTrialMilestones(s: TrialState) {
  const { session } = useAuth();
  const userId = session?.userId;
  const ev = trialMilestone(s);
  useEffect(() => { if (userId && ev) void emitTrialMilestone(userId, s); }, [userId, ev]); // eslint-disable-line react-hooks/exhaustive-deps
}
