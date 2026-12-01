/**
 * Veille de l'essai HOMI (monté une fois dans src/app/_layout.tsx, ne dessine rien) :
 *  - événements jour 1, jour 2 et fin d'essai, une seule fois par compte (mémoire locale) ;
 *  - rappels locaux (J+2, 6 h avant la fin) seulement si la permission est déjà accordée ; annulés dès que l'essai n'est
 *    plus en cours (abonnement pris, essai terminé).
 */
import { useEffect } from 'react';
import { useAuth } from '@/lib/auth';
import { useAppTrial, useTrialMilestones } from '@/lib/data/hooks-trial';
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
  return null;
}
