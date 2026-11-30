// iPhone réaliste (proportions iPhone 15/16 Pro : écran 393×852 pt ramené à 390×844) : contour titane, Dynamic Island,
// barre d'état iOS, indicateur d'accueil. La capture réelle (390×790) est posée sous la barre d'état (54 pt).
import React from 'react';
import { Img, interpolate, staticFile } from 'remotion';
import status from '../public/real/status.json';
import { clamp } from './anim';

const SB = 54;
const StatusBar: React.FC<{ dark: boolean; bg: string }> = ({ dark, bg }) => {
  const c = dark ? '#FFFFFF' : '#000000';
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: 390, height: SB, background: bg, display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '6px 30px 0 44px', boxSizing: 'border-box', fontFamily: '-apple-system, "SF Pro Text", "Manrope", sans-serif' }}>
      <div style={{ fontWeight: 700, fontSize: 17, color: c, letterSpacing: -0.3 }}>9:41</div>
      <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
        <svg width="18" height="12" viewBox="0 0 18 12">{[0, 1, 2, 3].map((i) => <rect key={i} x={i * 4.6} y={9 - i * 2.8} width="3.2" height={3 + i * 2.8} rx="0.9" fill={c} />)}</svg>
        <svg width="16" height="12" viewBox="0 0 16 12" fill="none" stroke={c} strokeWidth="1.9" strokeLinecap="round"><path d="M1.5 4.2a9.5 9.5 0 0 1 13 0" /><path d="M4 7a5.8 5.8 0 0 1 8 0" /><circle cx="8" cy="9.8" r="1.2" fill={c} stroke="none" /></svg>
        <svg width="27" height="13" viewBox="0 0 27 13"><rect x="0.5" y="0.5" width="23" height="12" rx="3.6" fill="none" stroke={c} strokeOpacity="0.4" /><rect x="2.3" y="2.3" width="19.4" height="8.4" rx="2.2" fill={c} /><rect x="24.6" y="4.2" width="1.8" height="4.6" rx="0.9" fill={c} fillOpacity="0.45" /></svg>
      </div>
    </div>
  );
};

export type Shot = { f: string; start: number; end: number };

/** Écran : une suite de captures réelles avec fondu, + éléments superposés (doigt, ondes…). */
export const Screen: React.FC<{ shots: Shot[]; dt: number; overlay?: React.ReactNode }> = ({ shots, dt, overlay }) => {
  let i = shots.findIndex((s) => dt >= s.start && dt < s.end); if (i < 0) i = dt < shots[0].start ? 0 : shots.length - 1;
  const cur = shots[i]; const prev = shots[i - 1];
  const fade = prev ? interpolate(dt, [cur.start, cur.start + 0.2], [0, 1], clamp) : 1;
  const st = (status as Record<string, { bg: string; dark: boolean }>)[cur.f] ?? { bg: '#F7F7F9', dark: false };
  return (
    <>
      <StatusBar dark={st.dark} bg={st.bg} />
      <div style={{ position: 'absolute', left: 0, top: SB, width: 390, height: 790, overflow: 'hidden' }}>
        {prev && fade < 1 && <Img src={staticFile(prev.f)} style={{ position: 'absolute', left: 0, top: 0, width: 390, height: 790 }} />}
        <Img src={staticFile(cur.f)} style={{ position: 'absolute', left: 0, top: 0, width: 390, height: 790, opacity: fade }} />
        {overlay}
      </div>
      <div style={{ position: 'absolute', left: 130, bottom: 8, width: 130, height: 5, borderRadius: 3, background: st.dark ? 'rgba(255,255,255,0.8)' : 'rgba(0,0,0,0.75)' }} />
    </>
  );
};

/** Coque d'iPhone. `scale` = taille en px par point iOS. */
export const IPhone: React.FC<{ scale: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ scale, children, style }) => {
  const W = 390, H = 844, B = 13; // épaisseur du contour
  return (
    <div style={{ width: (W + 2 * B) * scale, height: (H + 2 * B) * scale, position: 'relative', ...style }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${scale})`, transformOrigin: 'top left', width: W + 2 * B, height: H + 2 * B }}>
        {/* boutons latéraux */}
        <div style={{ position: 'absolute', left: -3, top: 150, width: 4, height: 32, borderRadius: 2, background: '#8E8E93' }} />
        <div style={{ position: 'absolute', left: -3, top: 205, width: 4, height: 62, borderRadius: 2, background: '#8E8E93' }} />
        <div style={{ position: 'absolute', left: -3, top: 280, width: 4, height: 62, borderRadius: 2, background: '#8E8E93' }} />
        <div style={{ position: 'absolute', right: -3, top: 230, width: 4, height: 96, borderRadius: 2, background: '#8E8E93' }} />
        {/* contour titane */}
        <div style={{ position: 'absolute', inset: 0, borderRadius: 68, background: 'linear-gradient(145deg, #C9C9CE 0%, #8E8E93 18%, #E6E6EA 50%, #7C7C82 82%, #BDBDC2 100%)',
          boxShadow: '0 50px 100px rgba(20,20,30,0.30), 0 12px 30px rgba(20,20,30,0.18)' }} />
        <div style={{ position: 'absolute', inset: 3, borderRadius: 65, background: '#0B0B0C' }} />
        {/* écran */}
        <div style={{ position: 'absolute', left: B, top: B, width: W, height: H, borderRadius: 55, overflow: 'hidden', background: '#F7F7F9' }}>
          {children}
          {/* Dynamic Island */}
          <div style={{ position: 'absolute', left: (W - 124) / 2, top: 11, width: 124, height: 36, borderRadius: 18, background: '#000' }} />
          {/* reflet vitre */}
          <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(120deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0) 35%)', pointerEvents: 'none' }} />
        </div>
      </div>
    </div>
  );
};

/** Doigt + onde à une position de l'écran (points iOS, sous la barre d'état). */
export const Touch: React.FC<{ x: number; y: number; at: number; dt: number }> = ({ x, y, at, dt }) => {
  const finger = interpolate(dt, [at - 0.45, at - 0.1, at + 0.15, at + 0.4], [0, 1, 1, 0], clamp);
  const p = (dt - at) / 0.5;
  if (finger <= 0 && (p < 0 || p > 1)) return null;
  return (<>
    {p >= 0 && p <= 1 && <div style={{ position: 'absolute', left: x - 50, top: y - 50, width: 100, height: 100, borderRadius: 99, background: 'rgba(255,255,255,0.6)', transform: `scale(${0.2 + p * 1.3})`, opacity: 1 - p }} />}
    <div style={{ position: 'absolute', left: x - 20, top: y - 20, width: 40, height: 40, borderRadius: 99, background: 'rgba(30,30,35,0.28)', border: '2.5px solid rgba(255,255,255,0.95)', opacity: finger, transform: `scale(${interpolate(finger, [0, 1], [1.5, 1])})`, boxShadow: '0 4px 12px rgba(0,0,0,0.3)' }} />
  </>);
};
