/**
 * Rappels LOCAUX de l'essai HOMI (01/12/2026) : début du jour 3 (J+2) et 6 h avant la fin.
 *  - programmés seulement si la permission des notifications est DÉJÀ accordée (jamais de demande ici) ;
 *  - texte neutre sur l'écran verrouillé (ni montant, ni santé, ni enfant) ;
 *  - annulés dès que l'essai n'est plus en cours (abonnement pris, essai terminé) ; reprogrammés seulement si le plan change.
 * Le plan (dates) est calculé par `trialReminderPlan` (src/lib/premium/trial.ts, testé).
 */
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Platform } from 'react-native';
import { t as tr } from '@/i18n';
import { trialReminderPlan, type TrialState } from '@/lib/premium/trial';

export const APP_TRIAL_REMINDERS_KEY = 'homi.app-trial-reminders.v1';

interface Saved { signature: string; ids: string[] }

let chain: Promise<unknown> = Promise.resolve();

export function syncAppTrialReminders(s: TrialState, now: Date = new Date()): Promise<number> {
  const run = chain.catch(() => undefined).then(() => doSync(s, now));
  chain = run.catch(() => undefined);
  return run.catch(() => 0);
}

async function doSync(s: TrialState, now: Date): Promise<number> {
  if (Platform.OS !== 'ios' && Platform.OS !== 'android') return 0;
  const plan = trialReminderPlan(s, now);
  const signature = JSON.stringify(plan.map((p) => [p.kind, p.at.toISOString()]));
  let saved: Saved = { signature: '[]', ids: [] };
  try { saved = (JSON.parse((await AsyncStorage.getItem(APP_TRIAL_REMINDERS_KEY)) ?? 'null') as Saved | null) ?? saved; } catch { /* rien */ }
  if (saved.signature === signature) return 0;
  // eslint-disable-next-line @typescript-eslint/no-require-imports
  const Notifications = require('expo-notifications') as typeof import('expo-notifications');
  await Promise.all(saved.ids.map((id) => Notifications.cancelScheduledNotificationAsync(id).catch(() => undefined)));
  const ids: string[] = [];
  if (plan.length) {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const n = require('@/lib/notifications') as typeof import('@/lib/notifications');
    if ((await n.getPermission().catch(() => 'denied')) === 'granted') {
      for (const p of plan) {
        try {
          ids.push(await Notifications.scheduleNotificationAsync({
            content: {
              title: tr('apptrial.rem.title'),
              body: tr(p.kind === 'day3' ? 'apptrial.rem.day3' : 'apptrial.rem.ending'),
              data: { url: p.kind === 'day3' ? '/' : '/settings/subscription', source: 'app_trial', kind: 'trial' },
            },
            trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: p.at, channelId: 'reminders' },
          }));
        } catch { /* refusée par le système */ }
      }
    }
  }
  try { await AsyncStorage.setItem(APP_TRIAL_REMINDERS_KEY, JSON.stringify({ signature: ids.length || !plan.length ? signature : '[]', ids })); } catch { /* rien */ }
  return ids.length;
}
