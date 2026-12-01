/**
 * Fin d'onboarding — « TrialStart » (01/12/2026) : l'essai HOMI de 72 h, sans paiement ni carte. Remplace l'écran
 * Premium de l'onboarding. Aucune formule, aucun prix, aucun appel d'achat : le bouton du pied d'écran (onboarding.tsx)
 * appelle `start_app_trial` (le serveur ouvre l'essai, une seule fois par compte).
 *  - Le nombre d'outils vient du catalogue réel (CATEGORY_TOOLS.length), jamais écrit en dur.
 *  - Essai déjà utilisé (`ineligible`) : écran honnête (« Ton essai gratuit a déjà été utilisé ») ; les formules sont
 *    proposées par le pied d'écran, rien n'est caché.
 * Composition en registre (même famille que l'ancienne étape Premium) : filet vertical, aucune carte, jetons du thème.
 */
import React from 'react';
import { View, useWindowDimensions } from 'react-native';
import { Banner, Icon, Text, type IconName } from '@/components/ui';
import { Cascade } from '@/motion';
import { HeroArt, heroSize } from '@/features/entry/HeroArt';
import { StepTitle } from '@/features/onboarding/kit';
import { CATEGORY_TOOLS } from '@/lib/journeys/tools';
import { useTheme } from '@/theme/ThemeProvider';
import { spacing } from '@/theme/tokens';
import { formatNumber, t as tr, type TKey } from '@/i18n';

/** Ce que l'essai ouvre : les grandes familles réelles du catalogue. */
export const TRIAL_POINTS: { key: TKey; icon: IconName }[] = [
  { key: 'apptrial.start.tools', icon: 'grid' },
  { key: 'apptrial.start.aura', icon: 'message-circle' },
  { key: 'apptrial.start.baby', icon: 'heart' },
  { key: 'apptrial.start.home', icon: 'home' },
  { key: 'apptrial.start.sync', icon: 'refresh-cw' },
];

export const trialToolCount = () => CATEGORY_TOOLS.length;

export function TrialStart({ state = 'offer', error }: { state?: 'offer' | 'ineligible'; error?: string | null }) {
  const t = useTheme();
  const win = useWindowDimensions();
  if (state === 'ineligible') {
    return (
      <View style={{ gap: spacing.lg }} testID="onb-trial-used">
        <HeroArt name="foyer-maison" size={heroSize(win, { max: 150, min: 88, reserve: 620 })} testID="onb-trial-art" />
        <StepTitle title={tr('apptrial.used.title')} lead={tr('apptrial.used.body')} />
      </View>
    );
  }
  return (
    <View style={{ gap: spacing.lg }} testID="onb-trial">
      <View style={{ gap: spacing.sm }}>
        <HeroArt name="foyer-maison" size={heroSize(win, { max: 150, min: 88, reserve: 680 })} testID="onb-trial-art" />
        <StepTitle title={tr('apptrial.start.title')} lead={tr('apptrial.start.sub')} />
      </View>
      <View style={{ gap: spacing.sm }} accessibilityRole="list">
        {TRIAL_POINTS.map((p, i) => {
          const label = p.key === 'apptrial.start.tools' ? tr(p.key, { count: formatNumber(trialToolCount()) }) : tr(p.key);
          return (
            <Cascade key={p.key} index={i}>
              <View accessible accessibilityLabel={label} testID={`onb-trial-${p.key.split('.').pop()}`}
                style={{ flexDirection: 'row', gap: spacing.sm, alignItems: 'center', paddingLeft: spacing.sm, borderLeftWidth: 2, borderLeftColor: t.colors.primary }}>
                <Icon name={p.icon} size={18} color={t.colors.primary} />
                <Text weight="bold" style={{ flex: 1 }}>{label}</Text>
              </View>
            </Cascade>
          );
        })}
      </View>
      <View style={{ gap: spacing.xs, paddingTop: spacing.sm, borderTopWidth: 1, borderTopColor: t.material.lines.separator }}>
        <View style={{ flexDirection: 'row', gap: spacing.xs, alignItems: 'flex-start' }}>
          <Icon name="check" size={16} color={t.colors.success} />
          <Text variant="small" style={{ flex: 1 }} testID="onb-trial-note">{tr('apptrial.start.note')}</Text>
        </View>
      </View>
      {error ? <View accessibilityLiveRegion="polite"><Banner tone="danger">{error}</Banner></View> : null}
    </View>
  );
}
