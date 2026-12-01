/**
 * Paywall de FIN D'ESSAI HOMI (01/12/2026) — affiché par PremiumGate quand le serveur ne donne plus accès et qu'un essai a
 * existé. Réutilise le paywall blanc (PaywallWhite) en mode `expired` :
 *  - formules RÉELLES de la boutique (RevenueCat : mensuel, 6 mois, annuel, Famille ; démonstration : grille signalée),
 *    l'ANNUEL en tête et présélectionné ; équivalent mensuel et économie calculés seulement à partir des prix réels
 *    (offerCard / savingVsMonthly : rien sans prix mensuel réel dans la même devise) ;
 *  - bouton « Continuer avec HOMI Premium » ; montant, durée et renouvellement sous le bouton (termsFor) ; si la boutique
 *    propose encore un essai d'introduction, c'est SA durée qui est écrite (trialDays après éligibilité), jamais inventée ;
 *  - liens : Restaurer, Conditions, Confidentialité, Gérer l'abonnement, Mes données, Urgences, Déconnexion, Suppression.
 * Achat : `purchase()` → « confirmé » seulement quand le serveur voit le droit ; les droits sont relus ensuite.
 */
import React, { useEffect, useRef, useState } from 'react';
import { Platform, View } from 'react-native';
import { router } from 'expo-router';
import { aiAssistantOnline } from '@/config/features';
import { useInvalidate } from '@/lib/data/hooks';
import { track } from '@/lib/analytics/events';
import { PurchaseError } from '@/lib/premium/purchaseErrors';
import type { Plan } from '@/lib/premium/plans';
import { purchasesSdk } from '@/lib/purchaseMode';
import { motionHaptic } from '@/motion';
import { useTheme } from '@/theme/ThemeProvider';
import { useOfferCatalog } from '@/features/firstWin/hooks';
import { defaultOfferKey, type PurchasePhase } from '@/features/firstWin/offer';
import { PaywallWhite } from '@/features/firstWin/PaywallWhite';
import { INTEGRATED_DIRECTION } from '@/features/firstWin/Offers';

/** Formule présélectionnée à la fin de l'essai : l'annuel (si la boutique le propose), sinon la première carte. */
export const EXPIRED_DEFAULT_OFFER = 'premium:annual';

const ACCOUNT_ROUTES = {
  manage: '/settings/subscription',
  data: '/settings/privacy',
  emergency: '/emergency',
  signout: '/settings?signout=1',
  delete: '/settings/account',
} as const;

export function TrialExpiredOffers({ now: fixedNow }: { now?: Date } = {}) {
  const th = useTheme();
  const inv = useInvalidate();
  const { cards, catalog, refetch } = useOfferCatalog();
  const [selected, setSelected] = useState<string | null>(null);
  const [phase, setPhase] = useState<PurchasePhase>('idle');
  const viewed = useRef(false);
  const now = useRef(fixedNow ?? new Date()).current;
  const props = { source: 'trial_expired' };

  useEffect(() => {
    if (catalog !== 'ready') return;
    if (!selected || !cards.some((c) => c.key === selected)) setSelected(defaultOfferKey(cards, EXPIRED_DEFAULT_OFFER));
  }, [catalog, cards, selected]);
  useEffect(() => {
    if (viewed.current || catalog !== 'ready') return;
    viewed.current = true;
    void track('paywall_viewed', props);
  }, [catalog]); // eslint-disable-line react-hooks/exhaustive-deps
  const card = cards.find((c) => c.key === selected) ?? null;
  const refresh = () => inv('subscriptions', 'access', 'premium', 'credits');

  function select(key: string) {
    setSelected(key);
    setPhase('idle');
    const c = cards.find((x) => x.key === key);
    if (c) void track('subscription_selected', { ...props, tier: c.tier, period: c.period });
  }

  async function buy() {
    if (!card || phase === 'buying') return;
    setPhase('buying');
    void track('purchase_started', { ...props, tier: card.tier, period: card.period, trial: card.trialDays > 0 });
    try {
      const out = await purchasesSdk().purchase(card.plan as Plan);
      refresh();
      if (out !== 'confirmed') {
        void track('purchase_failed', { ...props, tier: card.tier, period: card.period, outcome: out });
        return setPhase(out);
      }
      motionHaptic('success');
      void track('purchase_completed', { ...props, tier: card.tier, period: card.period, trial: card.trialDays > 0 });
      setPhase('confirmed');
    } catch (e) {
      void track('purchase_failed', { ...props, tier: card.tier, period: card.period, outcome: e instanceof PurchaseError ? e.kind : 'unknown' });
      setPhase('failed');
    }
  }

  async function restore() {
    if (phase === 'buying' || phase === 'restoring') return;
    setPhase('restoring');
    try {
      const ok = await purchasesSdk().restore();
      refresh();
      if (!ok) return setPhase('restore_none');
      void track('purchase_restored', props);
      setPhase('restored');
    } catch {
      setPhase('restore_failed');
    }
  }

  function close() {
    void track('paywall_closed', { ...props, tier: card?.tier, period: card?.period });
    if (router.canGoBack()) router.back(); else router.replace('/settings');
  }

  return (
    <View style={{ flex: 1, backgroundColor: th.colors.background }} testID="trial-expired">
      <PaywallWhite expired direction={INTEGRATED_DIRECTION} variant="generic" need={null} result={null} cards={cards} selectedKey={selected}
        onSelect={select} catalog={catalog} phase={phase} aiOnline={aiAssistantOnline()} now={now} reminder={Platform.OS === 'ios' || Platform.OS === 'android'}
        onBuy={() => void buy()} onRetry={refetch} onRestore={() => void restore()} onClose={close}
        onLegal={(doc) => router.push(`/legal/${doc}`)}
        onAccount={(to) => router.push(ACCOUNT_ROUTES[to] as never)} />
    </View>
  );
}
