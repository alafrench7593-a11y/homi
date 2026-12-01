/**
 * Bandeau discret de l'essai HOMI sur l'accueil (01/12/2026), bandeau existant (`Banner`, ton « info ») :
 *  - jour 1 : bienvenue ;
 *  - jour 2 : deux outils à essayer, choisis par le moteur de recommandations RÉEL (profil, parcours, données du foyer)
 *    parmi ceux jamais ouverts sur cet appareil ; aucune statistique ;
 *  - jour 3 : la fin approche, compte à rebours discret (heure de l'appareil : affichage seulement) et lien vers les
 *    abonnements.
 * Rien hors essai en cours (abonné·e, essai terminé, aucun essai).
 */
import React, { useMemo } from 'react';
import { Pressable, View } from 'react-native';
import { router } from 'expo-router';
import { Banner, Text } from '@/components/ui';
import { useRecentTools } from '@/features/hubs/recentTools';
import { useRecommendations } from '@/features/homeToday/useRecommendations';
import { useToolHub } from '@/features/toolHub/useToolHub';
import { useAppTrial } from '@/lib/data/hooks-trial';
import { canonicalToolId } from '@/lib/journeys/tools';
import { countdownParts } from '@/lib/premium/trial';
import { useTheme } from '@/theme/ThemeProvider';
import { MIN_TOUCH, spacing } from '@/theme/tokens';
import { t as tr } from '@/i18n';

export function trialTimeLabel(remainingMs: number): string {
  const { hours, minutes } = countdownParts(remainingMs);
  return hours > 0 ? tr('apptrial.time.hm', { h: hours, m: minutes }) : tr('apptrial.time.m', { m: minutes });
}

function Link({ label, onPress, testID }: { label: string; onPress: () => void; testID: string }) {
  const th = useTheme();
  return (
    <Pressable accessibilityRole="link" onPress={onPress} hitSlop={6} testID={testID} style={{ minHeight: MIN_TOUCH, justifyContent: 'center', alignSelf: 'flex-start' }}>
      <Text variant="small" weight="bold" color={th.colors.primary}>{label}</Text>
    </Pressable>
  );
}

/** Jour 2 : outils recommandés pour ce profil, jamais ouverts sur cet appareil (2 au plus). */
function DayTwoSuggestions() {
  const hub = useToolHub();
  const { forYou } = useRecommendations();
  const known = useRecentTools((s) => s.knownTools);
  const items = useMemo(() => forYou
    .filter((r) => !known.includes(canonicalToolId(r.id) ?? r.id))
    .map((r) => hub.resolve(r.id, r.childId ? { type: 'child', id: r.childId } : null))
    .filter((e): e is NonNullable<typeof e> => !!e)
    .slice(0, 2), [forYou, known, hub]);
  if (!items.length) return <Text variant="small">{tr('apptrial.banner.day2.none')}</Text>;
  return (
    <View testID="home-trial-suggestions">
      <Text variant="small">{tr('apptrial.banner.day2')}</Text>
      {items.map((e) => (
        <Link key={e.tool.id} label={tr('apptrial.banner.try', { name: e.tool.label })} onPress={() => hub.openNow(e)} testID={`home-trial-try-${e.tool.id}`} />
      ))}
    </View>
  );
}

export function TrialBanner() {
  const s = useAppTrial();
  if (s.phase !== 'active' || !s.day) return null;
  const title = tr('apptrial.banner.day', { day: s.day });
  if (s.day === 1) {
    return <View testID="home-trial-day1"><Banner tone="info" icon="gift" title={title}>{tr('apptrial.banner.day1')}</Banner></View>;
  }
  if (s.day === 2) {
    return <View testID="home-trial-day2"><Banner tone="info" icon="gift" title={title}><DayTwoSuggestions /></Banner></View>;
  }
  return (
    <View testID="home-trial-day3">
      <Banner tone="info" icon="clock" title={title}
        action={<Link label={tr('apptrial.banner.plans')} onPress={() => router.push('/settings/subscription')} testID="home-trial-plans" />}>
        <View style={{ gap: spacing.xxs }}>
          <Text variant="small">{tr('apptrial.banner.day3')}</Text>
          <Text variant="caption" muted style={{ fontVariant: ['tabular-nums'] }} testID="home-trial-countdown">
            {tr('apptrial.banner.left', { time: trialTimeLabel(s.remainingMs) })}
          </Text>
        </View>
      </Banner>
    </View>
  );
}
