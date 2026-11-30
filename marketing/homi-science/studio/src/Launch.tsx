// Vidéos de lancement HOMI (motion design, style Keynote / Liquid Glass). Écrans : uniquement des captures réelles de HOMI.
import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/manrope/500.css';
import '@fontsource/manrope/700.css';
import '@fontsource/manrope/800.css';
import L from './launch.json';
import taps from '../public/real/taps.json';
import { clamp, ease, fadeIn, FPS } from './anim';
import { IPhone, Screen, Touch, type Shot } from './IPhone';

const INK = '#1F1B1A', MUTED = '#5C5855', FONT = '"Manrope", sans-serif';
type Sc = { key: string; start: number; end: number; vo: number; voDur: number };
const R = (f: string) => `real/${f}.png`;
const seq = (list: string[], from: number, each: number): Shot[] => list.map((f, i) => ({ f: R(f), start: from + i * each, end: from + (i + 1) * each }));
const sp = (frame: number, at: number, cfg = { damping: 16, stiffness: 120, mass: 0.8 }) => spring({ frame: frame - at * FPS, fps: FPS, config: cfg });

// ---------- décor commun
const Backdrop: React.FC<{ t: number; dark?: number }> = ({ t, dark = 0 }) => (
  <AbsoluteFill style={{ background: '#F4F4F7', overflow: 'hidden' }}>
    {[['#D9D2FF', -260, -200, 0], ['#FFE0CC', 520, 380, 1.7], ['#CFF1E4', -180, 1250, 3.1], ['#FFD6E4', 600, 1500, 4.4]].map(([c, x, y, ph], i) => (
      <div key={i} style={{ position: 'absolute', left: (x as number) + Math.sin(t * 0.35 + (ph as number)) * 70, top: (y as number) + Math.cos(t * 0.3 + (ph as number)) * 60,
        width: 820, height: 820, borderRadius: 999, background: `radial-gradient(circle, ${c} 0%, transparent 68%)`, opacity: 0.9 }} />
    ))}
    {dark > 0 && <AbsoluteFill style={{ background: `rgba(14,12,16,${dark})` }} />}
  </AbsoluteFill>
);
const Glass: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ background: 'rgba(255,255,255,0.55)', border: '1.5px solid rgba(255,255,255,0.9)', borderRadius: 999, backdropFilter: 'blur(24px)',
    boxShadow: '0 10px 30px rgba(30,25,40,0.10), inset 0 1px 0 rgba(255,255,255,0.9)', ...style }}>{children}</div>
);
const Chip: React.FC<{ text: string; o: number }> = ({ text, o }) => (
  <Glass style={{ padding: '14px 30px', fontFamily: FONT, fontWeight: 700, fontSize: 36, color: INK, opacity: o, transform: `translateY(${(1 - o) * 16}px) scale(${0.96 + 0.04 * o})`, whiteSpace: 'nowrap' }}>{text}</Glass>
);
const Big: React.FC<{ children: React.ReactNode; o: number; size?: number; color?: string; style?: React.CSSProperties }> = ({ children, o, size = 84, color = INK, style }) => (
  <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: size, lineHeight: `${size * 1.08}px`, letterSpacing: -size * 0.035, color, textAlign: 'center',
    opacity: o, transform: `translateY(${(1 - o) * 40}px)`, filter: `blur(${(1 - o) * 10}px)`, ...style }}>{children}</div>
);
/** Sous-titres animés mot à mot, dans une pilule en verre, zone sûre (y ≈ 1450). */
const Captions: React.FC<{ t: number; cues: any[]; hide: [number, number][] }> = ({ t, cues, hide }) => {
  if (hide.some(([a, b]) => t >= a && t < b)) return null;
  const c = cues.find((x) => t >= x.start && t < x.end + 0.08); if (!c) return null;
  return (
    <div style={{ position: 'absolute', top: 1450, left: 90, right: 150, display: 'flex', justifyContent: 'center' }}>
      <div style={{ background: 'rgba(20,18,22,0.72)', borderRadius: 26, padding: '12px 26px', backdropFilter: 'blur(14px)', fontFamily: FONT, fontWeight: 700, fontSize: 46, lineHeight: '58px', textAlign: 'center' }}>
        {c.words.map((w: any, i: number) => <span key={i} style={{ color: t >= w.s ? '#FFFFFF' : 'rgba(255,255,255,0.42)' }}>{w.w} </span>)}
      </div>
    </div>
  );
};
/** Badge App Store (texte, sans logo Apple : remplacer par le badge officiel fourni par Apple si disponible). */
const StoreBadge: React.FC<{ o: number }> = ({ o }) => (
  <div style={{ background: '#000', color: '#fff', borderRadius: 22, padding: '16px 40px', fontFamily: FONT, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, textAlign: 'left', border: '2px solid #A6A6A6' }}>
    <div style={{ fontSize: 22, fontWeight: 500, letterSpacing: 0.3 }}>Disponible sur</div>
    <div style={{ fontSize: 46, fontWeight: 700, letterSpacing: -0.5, lineHeight: '50px' }}>l’App Store</div>
  </div>
);
/** Icône HOMI avec anneau de téléchargement puis « Ouvrir ». */
const Download: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  const p = interpolate(t, [at, at + 1.6], [0, 1], { ...clamp, easing: ease }); const done = t > at + 1.7;
  const r = 118, C = 2 * Math.PI * r;
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 34, opacity: fadeIn(t, at - 0.4) }}>
      <div style={{ position: 'relative', width: 260, height: 260 }}>
        <Img src={staticFile('homi-app-icon.svg')} style={{ position: 'absolute', left: 22, top: 22, width: 216, height: 216, borderRadius: 50, boxShadow: '0 18px 40px rgba(0,0,0,0.18)', filter: done ? 'none' : 'saturate(0.6) brightness(0.92)' }} />
        {!done && <svg width="260" height="260" style={{ position: 'absolute', left: 0, top: 0, transform: 'rotate(-90deg)' }}>
          <circle cx="130" cy="130" r={r} stroke="rgba(0,0,0,0.12)" strokeWidth="10" fill="none" />
          <circle cx="130" cy="130" r={r} stroke="#0A84FF" strokeWidth="10" fill="none" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * (1 - p)} />
        </svg>}
      </div>
      <div style={{ fontFamily: FONT }}>
        <div style={{ fontWeight: 800, fontSize: 56, color: INK }}>HOMI</div>
        <div style={{ fontWeight: 500, fontSize: 28, color: MUTED, marginBottom: 14 }}>Disponible sur iPhone</div>
        <div style={{ display: 'inline-block', background: done ? '#0A84FF' : 'rgba(10,132,255,0.12)', color: done ? '#fff' : '#0A84FF', fontWeight: 800, fontSize: 30, borderRadius: 999, padding: '10px 34px' }}>{done ? 'OUVRIR' : 'OBTENIR'}</div>
      </div>
    </div>
  );
};
const Logo: React.FC<{ o: number; w?: number; style?: React.CSSProperties }> = ({ o, w = 520, style }) => (
  <Img src={staticFile('homi-logo-encre.svg')} style={{ width: w, opacity: o, transform: `scale(${0.85 + 0.15 * o})`, filter: `blur(${(1 - o) * 12}px)`, ...style }} />
);
const Center: React.FC<{ children: React.ReactNode; top?: number; style?: React.CSSProperties }> = ({ children, top, style }) => (
  <div style={{ position: 'absolute', left: 0, right: 0, top, display: 'flex', flexDirection: 'column', alignItems: 'center', ...style }}>{children}</div>
);
/** Téléphone avec carrousel d'écrans et étiquette de fonctionnalité au-dessus. */
const Showcase: React.FC<{ t: number; from: number; items: [string, string][]; each: number; scale?: number; top?: number }> = ({ t, from, items, each, scale = 1.28, top = 290 }) => {
  const shots = seq(items.map((x) => x[0]), from, each);
  const k = Math.min(items.length - 1, Math.max(0, Math.floor((t - from) / each)));
  const local = t - (from + k * each);
  const enter = interpolate(t, [from - 0.6, from + 0.2], [0, 1], { ...clamp, easing: ease });
  return (<>
    <Center top={top - 110}><Chip text={items[k][1]} o={Math.min(fadeIn(local, 0, 0.25), enter)} /></Center>
    <Center top={top} style={{ perspective: 2400 }}>
      <div style={{ transform: `translateY(${(1 - enter) * 700}px) rotateX(${(1 - enter) * 28}deg) rotateY(${Math.sin(t * 0.5) * 3}deg)` }}>
        <IPhone scale={scale}><Screen shots={shots} dt={t} /></IPhone>
      </div>
    </Center>
  </>);
};
const TwoPhones: React.FC<{ t: number; from: number; left: Shot[]; right: Shot[]; rightTouch?: { x: number; y: number; at: number }; labels: [string, string]; top?: number }> = ({ t, from, left, right, rightTouch, labels, top = 330 }) => {
  const e1 = interpolate(t, [from - 0.4, from + 0.4], [0, 1], { ...clamp, easing: ease }), e2 = interpolate(t, [from, from + 0.8], [0, 1], { ...clamp, easing: ease });
  return (
    <div style={{ position: 'absolute', top, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 26, perspective: 2400 }}>
      {[[left, labels[0], e1, 8], [right, labels[1], e2, -8]].map(([sh, lb, e, ry], i) => (
        <div key={i} style={{ textAlign: 'center', opacity: e as number, transform: `translateY(${(1 - (e as number)) * 500}px) rotateY(${ry}deg)` }}>
          <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 30, color: INK, marginBottom: 14 }}>{lb as string}</div>
          <IPhone scale={1.08}><Screen shots={sh as Shot[]} dt={t} overlay={i === 1 && rightTouch ? <Touch {...rightTouch} dt={t} /> : undefined} /></IPhone>
        </div>
      ))}
    </div>
  );
};
const tap = (folder: string, shot: number) => (taps as any)[folder].find((x: any) => x.shot === shot);

// ======================= VIDÉO 1 — HOMI est enfin disponible sur iPhone
const L1: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const S: Sc[] = (L as any).L1.scenes; const [a, b, c, d] = S;
  const feats: [string, string][] = [['LAUNCH/pregnancy', 'Suivi de grossesse'], ['LAUNCH/baby', 'Suivi bébé'], ['LAUNCH/agenda', 'Planning familial'], ['LAUNCH/missions', 'Tâches partagées'], ['LAUNCH/cycle', 'Suivi du cycle'], ['LAUNCH/household', 'Organisation familiale']];
  const t7 = tap('E4', 7);
  return (<>
    <Backdrop t={t} />
    {t < b.start + 0.6 && (<>
      <Center top={interpolate(t, [0, 1.4, 2.0], [760, 760, 170], { ...clamp, easing: ease })}><Logo o={sp(frame, 0.2)} w={interpolate(t, [1.4, 2.0], [560, 380], { ...clamp, easing: ease })} /></Center>
      <Center top={interpolate(sp(frame, 1.6), [0, 1], [1950, 300])} style={{ perspective: 2400 }}>
        <div style={{ transform: `rotateX(${(1 - sp(frame, 1.6)) * 35}deg)` }}><IPhone scale={1.28}><Screen shots={[{ f: R('LAUNCH/welcome'), start: 0, end: 99 }]} dt={t} /></IPhone></div>
      </Center>
    </>)}
    {t >= b.start - 0.6 && t < c.start + 0.4 && <div style={{ opacity: interpolate(t, [c.start - 0.3, c.start + 0.3], [1, 0], clamp) }}><Showcase t={t} from={b.start} items={feats} each={(b.end - b.start) / feats.length} /></div>}
    {t >= c.start - 0.3 && t < d.start + 0.3 && (<div style={{ opacity: interpolate(t, [c.start - 0.3, c.start + 0.2, d.start - 0.2, d.start + 0.3], [0, 1, 1, 0], clamp) }}>
      <Center top={200}><Chip text="Synchronisé entre les deux parents" o={fadeIn(t, c.start + 0.3)} /></Center>
      <TwoPhones t={t} from={c.start} labels={['Maman', 'Sam, coparent']} top={330}
        left={[{ f: R('E4/04'), start: c.start, end: c.start + 3.2 }, { f: R('E4/09'), start: c.start + 3.2, end: 99 }]}
        right={[{ f: R('E4/06'), start: c.start, end: c.start + 1.6 }, { f: R('E4/07'), start: c.start + 1.6, end: c.start + 2.3 }, { f: R('E4/08'), start: c.start + 2.3, end: 99 }]}
        rightTouch={{ x: t7.x, y: t7.y, at: c.start + 2.2 }} />
    </div>)}
    {t >= d.start - 0.3 && (<>
      <Center top={260}><Logo o={sp(frame, d.start)} w={460} /></Center>
      <Center top={470}><Big o={fadeIn(t, d.start + 0.6, 0.6)} size={76}>Votre famille,<br />autrement.</Big></Center>
      <Center top={760}><Download t={t} at={d.start + 1.4} /></Center>
      <Center top={1120}><StoreBadge o={fadeIn(t, d.start + 2.2, 0.5)} /></Center>
    </>)}
    <Captions t={t} cues={(L as any).L1.cues} hide={[[d.start, 99]]} />
  </>);
};

// ======================= VIDÉO 2 — Vous n'avez plus besoin de 10 applications
const GLYPHS = ['M12 2v20M2 12h20', 'M3 6h18M3 12h18M3 18h12', 'M4 4h16v16H4z', 'M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z', 'M7 3h10v4a5 5 0 0 1-10 0z M12 12v9', 'M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z', 'M6 2v6a6 6 0 0 0 12 0V2', 'M3 3h18v18H3zM3 9h18M9 21V9', 'M9 18V5l12-2v13', 'M20 6L9 17l-5-5'];
const COLORS = ['#FF6B6B', '#4D96FF', '#6BCB77', '#FFD93D', '#B983FF', '#FF9F45', '#00C2CB', '#F38BA0', '#5F6CAF', '#2EC4B6'];
const L2: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const S: Sc[] = (L as any).L2.scenes; const [a, b, c, d] = S;
  const icons = Array.from({ length: 42 }, (_, i) => ({ x: 60 + ((i * 137) % 900), y: 230 + ((i * 263) % 1150), at: 0.3 + i * 0.19, g: i % GLYPHS.length, col: COLORS[(i * 7) % COLORS.length], r: ((i * 53) % 30) - 15 }));
  const merge = interpolate(t, [b.start, b.start + 1.4], [0, 1], { ...clamp, easing: ease });
  const feats: [string, string][] = [['LAUNCH/cycle', 'Cycle et fertilité'], ['LAUNCH/pregnancy', 'Grossesse'], ['LAUNCH/postpartum', 'Post-partum'], ['LAUNCH/breastfeed', 'Allaitement'], ['LAUNCH/bottle', 'Biberons'], ['LAUNCH/sleep', 'Sommeil'], ['LAUNCH/diversification', 'Diversification'], ['LAUNCH/household', 'Organisation du foyer'], ['LAUNCH/missions', 'Espace coparent'], ['LAUNCH/community', 'Communauté'], ['LAUNCH/aura', 'Aura, votre assistante']];
  return (<>
    <Backdrop t={t} />
    {t < c.start + 0.3 && icons.map((ic, i) => {
      const s = sp(frame, ic.at, { damping: 12, stiffness: 160, mass: 0.6 }); if (s <= 0.01) return null;
      const x = interpolate(merge, [0, 1], [ic.x, 540 - 60]), y = interpolate(merge, [0, 1], [ic.y, 860 - 60]);
      const jitter = merge < 0.05 ? Math.sin(t * 9 + i) * 2.5 * Math.min(1, t / 6) : 0;
      return (
        <div key={i} style={{ position: 'absolute', left: x + jitter, top: y, width: 120, height: 120, borderRadius: 30, background: ic.col, opacity: (1 - merge) * s,
          transform: `scale(${s * (1 - merge * 0.6)}) rotate(${ic.r * (1 - merge)}deg)`, boxShadow: '0 12px 24px rgba(0,0,0,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <svg width="62" height="62" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d={GLYPHS[ic.g]} /></svg>
        </div>);
    })}
    {t >= b.start + 0.9 && t < c.start + 0.6 && <Center top={680}><Img src={staticFile('homi-app-icon.svg')} style={{ width: 360, height: 360, borderRadius: 82, opacity: fadeIn(t, b.start + 0.9, 0.4) * interpolate(t, [c.start, c.start + 0.5], [1, 0], clamp), transform: `scale(${sp(frame, b.start + 0.9)})`, boxShadow: '0 30px 70px rgba(0,0,0,0.25)' }} /></Center>}
    {t >= c.start - 0.6 && t < d.start + 0.4 && (<div style={{ opacity: interpolate(t, [d.start - 0.3, d.start + 0.3], [1, 0], clamp) }}>
      <Center top={130}><div style={{ width: 760, height: 10, borderRadius: 5, background: 'rgba(0,0,0,0.08)', overflow: 'hidden' }}><div style={{ width: `${interpolate(t, [c.start, d.start], [4, 100], clamp)}%`, height: '100%', background: INK, borderRadius: 5 }} /></div>
        <div style={{ width: 760, display: 'flex', justifyContent: 'space-between', fontFamily: FONT, fontWeight: 700, fontSize: 24, color: MUTED, marginTop: 10 }}><span>Désir d’enfant</span><span>10 ans</span></div></Center>
      <Showcase t={t} from={c.start} items={feats} each={(d.start - c.start) / feats.length} top={300} />
    </div>)}
    {t >= d.start - 0.3 && (<>
      <Center top={250}>{['Une famille.', 'Une application.', 'Un quotidien mieux organisé.'].map((x, i) => <Big key={x} o={fadeIn(t, d.vo + i * 0.9, 0.5)} size={i === 2 ? 64 : 82}>{x}</Big>)}</Center>
      <Center top={700}><Logo o={sp(frame, d.vo + 3.0)} w={440} /></Center>
      <Center top={900}><Download t={t} at={d.vo + 3.6} /></Center>
      <Center top={1240}><StoreBadge o={fadeIn(t, d.vo + 4.2, 0.5)} /></Center>
    </>)}
    <Captions t={t} cues={(L as any).L2.cues} hide={[[d.start, 99]]} />
  </>);
};

// ======================= VIDÉO 3 — La charge mentale
const REM = [['Vaccin de Léo', 'Demain · 9 h 00'], ['Prochain biberon', 'Dans 20 min'], ['Courses', 'Lait, couches, pain'], ['Rendez-vous pédiatre', 'Jeudi · 17 h 30'], ['Tâches ménagères', 'Linge à étendre'], ['Inscription crèche', 'Avant vendredi'], ['Médicament', '20 h 00'], ['Anniversaire de Mamie', 'Samedi'], ['Facture cantine', 'À payer']];
const L3: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  const S: Sc[] = (L as any).L3.scenes; const [a, b, c, d, e] = S;
  const darkness = interpolate(t, [0, a.end], [0.05, 0.55], clamp);
  const t7 = tap('E4', 7);
  return (<>
    <Backdrop t={t} dark={t < b.start ? darkness : 0} />
    {t < b.start + 0.2 && REM.map(([ti, su], i) => {
      const at = 0.5 + i * 0.75; const s = sp(frame, at, { damping: 13, stiffness: 150, mass: 0.6 }); if (s <= 0.01) return null;
      const x = [60, 520, 120, 470, 80, 560, 300, 40, 430][i], y = [240, 360, 560, 700, 900, 1040, 1180, 1320, 1460][i];
      const shake = Math.sin(t * 14 + i) * interpolate(t, [3, a.end], [0, 5], clamp);
      return (
        <div key={i} style={{ position: 'absolute', left: x + shake, top: y, width: 480, borderRadius: 30, padding: '20px 24px', background: 'rgba(250,250,252,0.86)', backdropFilter: 'blur(20px)',
          boxShadow: '0 16px 40px rgba(0,0,0,0.22)', transform: `scale(${s}) rotate(${(i % 2 ? 1 : -1) * 2}deg)`, opacity: s, fontFamily: FONT }}>
          <div style={{ fontSize: 22, color: MUTED, fontWeight: 600 }}>Rappel · maintenant</div>
          <div style={{ fontSize: 34, fontWeight: 800, color: INK }}>{ti}</div>
          <div style={{ fontSize: 26, color: MUTED }}>{su}</div>
        </div>);
    })}
    {t >= b.start && t < c.start + 0.4 && (
      <AbsoluteFill style={{ background: '#0E0C10', opacity: interpolate(t, [b.start, b.start + 0.3, c.start - 0.5, c.start + 0.3], [0, 1, 1, 0], clamp) }}>
        <Center top={720}><Big o={fadeIn(t, b.vo, 0.7)} size={70} color="#FFFFFF">Pourquoi faudrait-il qu’une seule personne pense à tout ?</Big></Center>
      </AbsoluteFill>)}
    {t >= c.start - 0.2 && t < d.start + 0.4 && (<div style={{ opacity: interpolate(t, [c.start - 0.2, c.start + 0.4, d.start - 0.2, d.start + 0.3], [0, 1, 1, 0], clamp) }}>
      <Center top={190}><Chip text={t < c.start + 3.6 ? 'Tâches et agenda partagés' : t < c.start + 7.2 ? 'Relais de nuit synchronisé' : 'Aura note pour vous'} o={1} /></Center>
      <TwoPhones t={t} from={c.start} labels={['Camille', 'Sam']} top={320}
        left={[{ f: R('LAUNCH/missions'), start: c.start, end: c.start + 3.6 }, { f: R('E4/04'), start: c.start + 3.6, end: c.start + 7.2 }, { f: R('LAUNCH/agenda'), start: c.start + 7.2, end: 99 }]}
        right={[{ f: R('LAUNCH/family'), start: c.start, end: c.start + 3.6 }, { f: R('E4/06'), start: c.start + 3.6, end: c.start + 5.2 }, { f: R('E4/07'), start: c.start + 5.2, end: c.start + 5.8 }, { f: R('E4/08'), start: c.start + 5.8, end: c.start + 7.2 }, { f: R('AURA/04'), start: c.start + 7.2, end: 99 }]}
        rightTouch={{ x: t7.x, y: t7.y, at: c.start + 5.7 }} />
    </div>)}
    {t >= d.start - 0.3 && t < e.start + 0.3 && <Center top={700} style={{ opacity: interpolate(t, [e.start - 0.3, e.start + 0.2], [1, 0], clamp) }}><Big o={fadeIn(t, d.vo, 0.6)} size={74}>Parce qu’être parent, c’est aussi apprendre à fonctionner ensemble.</Big></Center>}
    {t >= e.start - 0.2 && (<>
      <Center top={220}><Logo o={sp(frame, e.vo)} w={440} /></Center>
      <Center top={420}>{['Pour votre famille.', 'Pour votre couple.', 'Pour vous aussi.'].map((x, i) => <Big key={x} o={fadeIn(t, e.vo + 0.8 + i * 0.9, 0.5)} size={70}>{x}</Big>)}</Center>
      <Center top={830}><Download t={t} at={e.vo + 3.6} /></Center>
      <Center top={1170}><StoreBadge o={fadeIn(t, e.vo + 4.3, 0.5)} /></Center>
    </>)}
    <Captions t={t} cues={(L as any).L3.cues} hide={[[b.start, c.start], [d.start, 99]]} />
  </>);
};

export const Launch: React.FC<{ vid: string }> = ({ vid }) => {
  const frame = useCurrentFrame(); const t = frame / FPS;
  return <AbsoluteFill style={{ background: '#F4F4F7' }}>{vid === 'L1' ? <L1 t={t} frame={frame} /> : vid === 'L2' ? <L2 t={t} frame={frame} /> : <L3 t={t} frame={frame} />}</AbsoluteFill>;
};
