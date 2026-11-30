import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate } from 'remotion';
import data from './data.json';
import { C, F } from './theme';
import { clamp, ease, fadeIn, FPS, window_ } from './anim';
import { Explain } from './Explain';
import { RealDemo, AuraScene } from './RealDemo';
import { IPhone, Screen as IScreen } from './IPhone';

type Seg = { start: number; end: number; voice?: number };
const SCN: Record<string, { hook: string; clip?: string; outro: string; split?: string }> = {
  E1: { hook: 's1_crib_sleep', clip: 'E1', outro: 's1_crib_sleep' },
  E2: { hook: 's3_mom_bed_phone', clip: 'E2', outro: 's8_family_calm_day' },
  E3: { hook: 's4_mom_arms_crib', clip: 'E3', outro: 's1_crib_sleep' },
  E4: { hook: 's6_dad_bottle_night', clip: 'E4', outro: 's8_family_calm_day', split: 's5_mom_alone_night' },
  E5: { hook: 's7_mom_confused_day', outro: 's8_family_calm_day' },
};
const NUM: Record<string, number> = { E1: 1, E2: 2, E3: 3, E4: 4, E5: 5 };

/** Image plein cadre avec léger mouvement de caméra (Ken Burns). */
const Still: React.FC<{ name: string; t: number; blur?: number; from?: number; to?: number }> = ({ name, t, blur = 0, from = 1.04, to = 1.12 }) => (
  <Img src={staticFile(`scenes/${name}.png`)} style={{ position: 'absolute', width: '100%', height: '100%', objectFit: 'cover',
    transform: `scale(${interpolate(t, [0, 12], [from, to], clamp)})`, filter: blur ? `blur(${blur}px) brightness(0.8)` : undefined }} />
);
const Clip: React.FC<{ name: string }> = ({ name }) => (
  <OffthreadVideo src={staticFile(`clips/${name}.mp4`)} muted style={{ position: 'absolute', width: '100%', height: '100%', objectFit: 'cover' }} />
);

const HookText: React.FC<{ text: string; t: number; dur: number }> = ({ text, t, dur }) => {
  const words = text.split(' ');
  return (
    <div style={{ position: 'absolute', top: 210, left: 70, right: 70, textAlign: 'center', fontFamily: F.title, fontWeight: 700, fontSize: 76, lineHeight: '86px',
      letterSpacing: -2, color: '#fff', textShadow: '0 4px 28px rgba(20,10,15,0.75), 0 2px 6px rgba(20,10,15,0.6)' }}>
      {words.map((w, i) => { const at = (i / words.length) * dur * 0.9; const o = fadeIn(t, at, 0.25);
        return <span key={i} style={{ opacity: o, display: 'inline-block', transform: `translateY(${(1 - o) * 18}px)`, marginRight: 18 }}>{w}</span>; })}
    </div>
  );
};

const Subs: React.FC<{ cues: { start: number; end: number; text: string }[]; t: number; hide: [number, number]; exS0: number }> = ({ cues, t, hide, exS0 }) => {
  if (t < exS0 || (t >= hide[0] && t < hide[1]) || t >= (hide as any)[2] || (t >= (hide as any)[3] && t < (hide as any)[4])) return null;
  const c = cues.find((x) => t >= x.start && t < x.end + 0.05);
  if (!c) return null;
  return (
    <div style={{ position: 'absolute', left: 90, right: 150, top: 1350, display: 'flex', justifyContent: 'center' }}>
      <div style={{ background: 'rgba(30,20,22,0.78)', color: '#fff', fontFamily: F.body, fontWeight: 700, fontSize: 46, lineHeight: '58px', borderRadius: 22,
        padding: '12px 26px', textAlign: 'center' }}>{c.text}</div>
    </div>
  );
};

export const Episode: React.FC<{ ep: string; subtitles: boolean }> = ({ ep, subtitles }) => {
  const frame = useCurrentFrame(); const t = frame / FPS;
  const d = (data as any)[ep]; const S: Record<string, Seg> = d.segments; const sc = SCN[ep];
  const exS = S.explain.start, exEnd = (S.safe ?? S.explain).end, demoS = S.demo.start, auraS = S.aura.start, storeS = S.store.start, outS = S.outro.start, sigS = S.signature.start;
  const scrim = interpolate(t, [exS - 0.3, exS + 0.3], [0, 1], clamp);
  const demoIn = interpolate(t, [demoS - 0.35, demoS + 0.25], [0, 1], { ...clamp, easing: ease });
  const outIn = interpolate(t, [outS - 0.3, outS + 0.3], [0, 1], { ...clamp, easing: ease });
  const sigIn = interpolate(t, [sigS - 0.2, sigS + 0.4], [0, 1], { ...clamp, easing: ease });

  return (
    <AbsoluteFill style={{ background: '#1d1416', fontFamily: F.body }}>
      {/* 1. Accroche + explication : décor du personnage */}
      {t < demoS + 0.5 && (
        <AbsoluteFill>
          {sc.split ? (
            <div style={{ position: 'absolute', inset: 0, display: 'flex' }}>
              <div style={{ flex: 1, position: 'relative', overflow: 'hidden', borderRight: '6px solid #FAEADF' }}><Still name={sc.split} t={t} /></div>
              <div style={{ flex: 1, position: 'relative', overflow: 'hidden' }}>{t < 5 ? <Sequence from={0} durationInFrames={5 * FPS}><Clip name={sc.clip!} /></Sequence> : <Still name={sc.hook} t={t} />}</div>
              {t < exS && ['Famille A', 'Famille B'].map((x, i) => <div key={x} style={{ position: 'absolute', top: 1120, left: i ? 600 : 60, fontFamily: F.title, fontWeight: 700, fontSize: 44, color: '#fff', background: 'rgba(30,20,22,0.6)', borderRadius: 18, padding: '8px 20px', opacity: fadeIn(t, 1.2) }}>{x}</div>)}
            </div>
          ) : sc.clip && t < 5.0 ? <Sequence from={0} durationInFrames={5 * FPS}><Clip name={sc.clip} /></Sequence> : <Still name={sc.hook} t={t} />}
          <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(20,10,15,${0.55 + 0.25 * scrim}) 0%, rgba(20,10,15,${0.1 + 0.45 * scrim}) 45%, rgba(20,10,15,${0.25 + 0.4 * scrim}) 100%)` }} />
          {t < exS + 0.3 && <div style={{ opacity: 1 - scrim }}><HookText text={d.lines.hook} t={t - S.hook.start} dur={S.hook.voice!} /></div>}
          {t >= exS - 0.3 && t < exEnd + 0.4 && <Explain ep={ep} t={t - exS} d={S.explain.voice!} safeT={S.safe ? t - S.safe.start : -1} />}
          {t >= exS && t < exEnd + 0.3 && (
            <div style={{ position: 'absolute', top: 150, left: 60, right: 60, display: 'flex', justifyContent: 'space-between', alignItems: 'center', opacity: window_(t, exS, exEnd + 0.3) }}>
              <div style={{ background: '#1F1B1A', borderRadius: 999, padding: '10px 22px', fontWeight: 700, fontSize: 26, color: '#FFFFFF' }}>HOMI Science · Épisode {NUM[ep]}</div>
            </div>)}
          {t >= exS && t < exEnd + 0.3 && <div style={{ position: 'absolute', top: 1220, left: 60, right: 60, textAlign: 'center', fontSize: 25, color: 'rgba(255,255,255,0.92)', opacity: window_(t, exS + 0.6, exEnd + 0.3), textShadow: '0 2px 8px rgba(0,0,0,0.6)' }}>{d.caption}</div>}
        </AbsoluteFill>
      )}

      {/* 1 bis. HOMI est disponible sur l'App Store (iPhone réaliste, écran d'accueil réel) */}
      {t >= storeS - 0.4 && t < demoS + 0.4 && (() => {
        const o = interpolate(t, [storeS - 0.4, storeS + 0.2, demoS - 0.2, demoS + 0.4], [0, 1, 1, 0], clamp);
        const rise = interpolate(t, [storeS - 0.2, storeS + 0.9], [0, 1], { ...clamp, easing: ease });
        return (
          <AbsoluteFill style={{ opacity: o, background: 'linear-gradient(180deg, #F7F7F9, #ECECEF)', alignItems: 'center' }}>
            <Img src={staticFile('homi-logo-encre.svg')} style={{ position: 'absolute', top: 150, width: 380, opacity: fadeIn(t, storeS, 0.5) }} />
            <div style={{ position: 'absolute', top: 330, perspective: 2400 }}>
              <div style={{ transform: `translateY(${(1 - rise) * 900}px) rotateX(${(1 - rise) * 30}deg)` }}>
                <IPhone scale={1.12}><IScreen shots={[{ f: 'real/LAUNCH/welcome.png', start: 0, end: 999 }]} dt={t} /></IPhone>
              </div>
            </div>
            <div style={{ position: 'absolute', top: 1360, background: '#000', color: '#fff', borderRadius: 22, padding: '14px 36px', border: '2px solid #A6A6A6', fontFamily: F.body, opacity: fadeIn(t, storeS + 1.2, 0.4) }}>
              <div style={{ fontSize: 20, fontWeight: 500 }}>Disponible sur</div><div style={{ fontSize: 42, fontWeight: 700, lineHeight: '46px' }}>l’App Store</div>
            </div>
          </AbsoluteFill>);
      })()}

      {/* 2. Démonstration HOMI (fond poudré de l'app) */}
      {t >= demoS - 0.4 && t < outS + 0.4 && (
        <AbsoluteFill style={{ opacity: demoIn * (1 - outIn), background: 'linear-gradient(180deg, #F7F7F9, #ECECEF)' }}>
          <Img src={staticFile('homi-logo-encre.svg')} style={{ position: 'absolute', top: 1700, left: 390, width: 300, opacity: 0.85 }} />
          {t < auraS + 0.3 && <div style={{ position: 'absolute', inset: 0, opacity: interpolate(t, [auraS - 0.3, auraS + 0.2], [1, 0], clamp) }}><RealDemo ep={ep} phones={d.real.demo} dt={t - demoS} /></div>}
          {t >= auraS - 0.3 && <div style={{ position: 'absolute', inset: 0, opacity: interpolate(t, [auraS - 0.3, auraS + 0.2], [0, 1], clamp) }}><AuraScene phone={d.real.aura[0]} dt={t - auraS} line={d.lines.aura} voice={S.aura.voice!} /></div>}
        </AbsoluteFill>
      )}

      {/* 3. Conclusion */}
      {t >= outS - 0.4 && (
        <AbsoluteFill style={{ opacity: outIn }}>
          <Still name={sc.outro} t={t - outS} from={1.12} to={1.02} />
          <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(20,10,15,0.65), rgba(20,10,15,0.05) 50%, rgba(20,10,15,0.3))' }} />
          <div style={{ position: 'absolute', top: 260, left: 80, right: 80, textAlign: 'center', fontFamily: F.title, fontWeight: 700, fontSize: 78, lineHeight: '88px', letterSpacing: -2,
            color: '#fff', textShadow: '0 4px 28px rgba(20,10,15,0.7)', opacity: fadeIn(t, outS + 0.1, 0.6), transform: `translateY(${(1 - fadeIn(t, outS + 0.1, 0.6)) * 30}px)` }}>{d.lines.outro}</div>
        </AbsoluteFill>
      )}

      {/* 4. Signature */}
      {t >= sigS - 0.2 && (
        <AbsoluteFill style={{ opacity: sigIn, background: 'linear-gradient(180deg, #F7F7F9, #ECECEF)', alignItems: 'center', justifyContent: 'center', textAlign: 'center', color: '#1F1B1A' }}>
          <Img src={staticFile('homi-logo-encre.svg')} style={{ width: 560, marginTop: -120, transform: `scale(${0.9 + 0.1 * sigIn})` }} />
          <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 64, letterSpacing: 14, color: '#1F1B1A', marginTop: 30 }}>SCIENCE</div>
          <div style={{ fontSize: 36, fontWeight: 600, marginTop: 10 }}>Saison 1 — Épisode {NUM[ep]}</div>
          <div style={{ fontFamily: F.serif, fontStyle: 'italic', fontSize: 50, marginTop: 34, color: '#1F1B1A' }}>« Comprendre. Accompagner. Grandir ensemble. »</div>
          <div style={{ fontSize: 26, color: '#55524F', marginTop: 60, maxWidth: 800 }}>Contenu éducatif, ne remplace pas un avis médical.</div>
        </AbsoluteFill>
      )}

      {subtitles && <Subs cues={d.cues} t={t} exS0={exS} hide={[storeS - 0.1, demoS, outS - 0.2, auraS - 0.1, outS] as any} />}
    </AbsoluteFill>
  );
};
