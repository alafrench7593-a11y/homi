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
