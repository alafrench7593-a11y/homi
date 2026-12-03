/**
 * Veille de l'essai HOMI (monté une fois dans src/app/_layout.tsx, ne dessine rien) :
 *  - événements jour 1, jour 2 et fin d'essai, une seule fois par compte (mémoire locale) ;
 *  - rappels locaux (J+2, 6 h avant la fin) seulement si la permission est déjà accordée ; annulés dès que l'essai n'est
 *    plus en cours (abonnement pris, essai terminé) ;
 *  - filet de sécurité (03/12/2026) : un compte qui a fini l'onboarding sans jamais avoir eu d'essai ni d'abonnement
 *    (comptes d'avant l'essai, paywall fermé après « Payer maintenant ») reçoit ses 3 jours à l'ouverture suivante.
 *    Le serveur décide (une fois par compte et par appareil) ; jamais pendant l'ouverture où « Payer » a été choisi.
 */
import { useEffect, useRef } from 'react';
import { useAuth } from '@/lib/auth';
import { isDemo } from '@/lib/backend';
import { useProfile } from '@/lib/data/hooks';
import { useAppTrial, useStartAppTrial, useTrialMilestones } from '@/lib/data/hooks-trial';
import { payChosenNow } from '@/features/firstWin/model';
import { syncAppTrialReminders } from './reminders';

export function TrialWatcher() {
  const { session } = useAuth();
  const s = useAppTrial();
  useTrialMilestones(s);
  const key = `${s.phase}:${s.startedAt?.toISOString() ?? ''}:${s.endsAt?.toISOString() ?? ''}`;
  useEffect(() => {
    if (!session || s.loading) return;
    void syncAppTrialReminders(s);
  }, [session?.userId, key, s.loading]); // eslint-disable-line react-hooks/exhaustive-deps
  const profile = useProfile().data;
  const start = useStartAppTrial();
  const tried = useRef<string | null>(null);
  useEffect(() => {
    const uid = session?.userId;
    if (!uid || s.loading || isDemo || !profile?.onboarding_completed) return;
    if (!shouldGrantTrial(s.phase, payChosenNow()) || tried.current === uid) return;
    tried.current = uid;
    void start().catch(() => { tried.current = null; });
  }, [session?.userId, s.loading, s.phase, profile?.onboarding_completed]); // eslint-disable-line react-hooks/exhaustive-deps
  return null;
}

/** Essai offert d'office seulement à qui n'en a jamais eu et n'a pas d'abonnement (le serveur revérifie tout). */
export function shouldGrantTrial(phase: string, payChosen: boolean): boolean {
  return phase === 'none' && !payChosen;
}
