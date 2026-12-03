/** Choix après la démo (03/12/2026) : « Tester 3 jours » ou « S'abonner maintenant », mémorisé jusqu'à l'onboarding. */
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
import { loadProgress, saveProgress } from '@/features/firstWin/model';
import { t as tr } from '@/i18n';

describe('choix essai / abonnement', () => {
  it('garde le choix « payer » puis l’efface', async () => {
    expect((await saveProgress({ intent: 'pay' })).intent).toBe('pay');
    expect((await loadProgress())?.intent).toBe('pay');
    await saveProgress({ intent: null });
    expect((await loadProgress())?.intent).toBeNull();
  });
  it('libellés traduits', () => {
    expect(tr('fw.choice.trial')).not.toMatch(/^fw\./);
    expect(tr('fw.choice.pay')).not.toMatch(/^fw\./);
  });
});

describe('filet de sécurité de l’essai', () => {
  // eslint-disable-next-line @typescript-eslint/no-require-imports
  const { shouldGrantTrial } = require('@/features/trial/TrialWatcher') as typeof import('@/features/trial/TrialWatcher');
  it('offre l’essai seulement à qui n’en a jamais eu ni abonnement, et pas juste après « Payer »', () => {
    expect(shouldGrantTrial('none', false)).toBe(true);
    expect(shouldGrantTrial('none', true)).toBe(false);
    for (const p of ['active', 'expired', 'subscribed']) expect(shouldGrantTrial(p, false)).toBe(false);
  });
  it('« Payer maintenant » est retenu pour l’ouverture en cours', () => {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const m = require('@/features/firstWin/model') as typeof import('@/features/firstWin/model');
    expect(m.payChosenNow()).toBe(false);
    m.markPayChosen();
    expect(m.payChosenNow()).toBe(true);
  });
});
