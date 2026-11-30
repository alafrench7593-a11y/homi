/**
 * Lien ambassadeur : /r/<code>?c=<campagne>&f=<fonctionnalité>
 * Compte un clic anonyme agrégé et garde le code 30 jours sur l'appareil.
 *  - Dans l'app (ouverte par lien universel, 30/11/2026) : ouvre l'inscription, ou l'accueil si la personne est déjà
 *    connectée ; le code sera rattaché par la garde de session.
 *  - Sur le web : page d'atterrissage (le code gardé dans le navigateur ne suit pas dans l'app iPhone) — le code en
 *    grand, « Copier », l'App Store (iPhone), « Ouvrir HOMI » et la marche à suivre dans le paywall, ou continuer sur le web.
 * Aucune donnée personnelle collectée ici ; un code invalide mène simplement à l'accueil (app) ou le dit (web).
 */
import { useEffect, useState } from 'react';
import { ActivityIndicator, Linking, Platform, View } from 'react-native';
import { router, useLocalSearchParams } from 'expo-router';
import { Button, Card, Text } from '@/components/ui';
import { BRAND } from '@/config/brand';
import { t as tr, type TKey } from '@/i18n';
import { backend } from '@/lib/backend';
import { useAuth } from '@/lib/auth';
import { normalizeCode, recordAffiliateClick, rememberAffiliateCode } from '@/lib/affiliateReferral';
import { appStoreUrl, isAppleMobile } from '@/lib/appLinks';
import { useTheme } from '@/theme/ThemeProvider';
import { radius, spacing } from '@/theme/tokens';

export default function AffiliateLink() {
  const { code, c, f } = useLocalSearchParams<{ code?: string; c?: string; f?: string }>();
  const { session, ready } = useAuth();
  const valid = normalizeCode(code);
  const web = Platform.OS === 'web';

  useEffect(() => {
    if (!ready) return;
    (async () => {
      if (valid) {
        await rememberAffiliateCode(valid, 'link', c, f);
        await recordAffiliateClick((fn, args) => backend.rpc(fn, args), valid, c, f);
      }
      if (!web) router.replace(session ? '/app' : valid ? '/auth/sign-up' : '/app');
    })();
  }, [ready, session, valid, c, f, web]);

  if (!web) {
    return (
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }} testID="affiliate-link">
        <ActivityIndicator />
      </View>
    );
  }
  return <Landing code={valid} signedIn={!!session} />;
}

function Landing({ code, signedIn }: { code: string | null; signedIn: boolean }) {
  const t = useTheme();
  const [copied, setCopied] = useState(false);
  const nav = typeof navigator !== 'undefined' ? navigator : null;
  const apple = !!nav && isAppleMobile(nav.userAgent ?? '', (nav as Navigator & { maxTouchPoints?: number }).maxTouchPoints ?? 0);
  const copy = async () => {
    if (!code) return;
    try { await nav?.clipboard?.writeText(shown); setCopied(true); setTimeout(() => setCopied(false), 2500); } catch { /* sélection manuelle possible */ }
  };
  const steps: TKey[] = ['amb.land.step1', 'amb.land.step2', 'amb.land.step3'];
  // Affiché et copié en majuscules (lisible, comme le code d'offre Apple) ; le paywall accepte les deux casses
  const shown = code ? code.toUpperCase() : '';
  // Même onglet : sur iPhone, l'App Store (ou HOMI) s'ouvre directement, sans fenêtre bloquée par le navigateur
  const go = (url: string) => { if (typeof window !== 'undefined') window.location.href = url; else void Linking.openURL(url); };

  return (
    <View style={{ flex: 1, backgroundColor: t.colors.background, alignItems: 'center', justifyContent: 'center', padding: spacing.lg }} testID="affiliate-landing">
      <View style={{ width: '100%', maxWidth: 440, gap: spacing.md }}>
        <Text variant="title" accessibilityRole="header">{tr('amb.land.title')}</Text>
        {code ? (
          <>
            <Text variant="body" muted>{tr('amb.land.lead')}</Text>
            <View style={{ borderRadius: radius.lg, borderWidth: 1, borderColor: t.colors.border, backgroundColor: t.colors.surface, paddingVertical: spacing.lg, alignItems: 'center' }}>
              <Text testID="affiliate-code" selectable style={{ fontSize: 34, fontWeight: '800', letterSpacing: 3, color: t.colors.text, fontVariant: ['tabular-nums'] }} maxFontSizeMultiplier={1.3}>{shown}</Text>
            </View>
            <Button label={copied ? tr('amb.land.copied') : tr('amb.land.copy')} icon={copied ? 'check' : 'copy'} variant="secondary" full onPress={() => void copy()} testID="affiliate-copy" />
            {apple && BRAND.appStoreId ? (
              <>
                <Button label={tr('amb.land.store')} icon="download" size="lg" full onPress={() => go(appStoreUrl(BRAND.appStoreId))} testID="affiliate-store" />
                <Button label={tr('amb.land.open')} variant="ghost" full onPress={() => go(`${BRAND.scheme}://r/${encodeURIComponent(code)}`)} testID="affiliate-open" />
              </>
            ) : null}
            <Card>
              {steps.map((k, i) => (
                <View key={k} style={{ flexDirection: 'row', gap: spacing.sm, paddingVertical: spacing.xxs }}>
                  <Text variant="body" weight="bold" style={{ fontVariant: ['tabular-nums'] }}>{`${i + 1}.`}</Text>
                  <Text variant="body" style={{ flex: 1 }}>{tr(k)}</Text>
                </View>
              ))}
            </Card>
          </>
        ) : <Text variant="body" muted testID="affiliate-invalid">{tr('amb.land.invalid')}</Text>}
        <Button label={tr('amb.land.web')} variant="ghost" full onPress={() => router.replace(signedIn ? '/app' : code ? '/auth/sign-up' : '/app')} testID="affiliate-web" />
      </View>
    </View>
  );
}
