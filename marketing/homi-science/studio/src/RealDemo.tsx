// Démonstration avec les VRAIES captures de l'application HOMI (version web, mode démo, données fictives).
import React from 'react';
import { Img, interpolate, staticFile } from 'remotion';
import { C, F } from './theme';
import { clamp, ease, fadeIn } from './anim';
import { IPhone, Screen, Touch } from './IPhone';

type Shot = { f: string; start: number; end: number };
type PhoneSeq = { label: string; start: number; shots: Shot[]; taps: { x: number; y: number; at: number }[]; oks: number[] };

const Frame: React.FC<{ scale: number; children: React.ReactNode }> = ({ scale, children }) => (
  <div style={{ width: 390 * scale + 28, height: 844 * scale + 28, borderRadius: 62 * scale / 1.5 + 14, background: '#1d1416', padding: 14,
    boxShadow: '0 40px 90px rgba(58,38,33,0.45), inset 0 0 0 2px #3a2a2c' }}>
    <div style={{ width: 390 * scale, height: 844 * scale, borderRadius: 54 * scale / 1.5, overflow: 'hidden', position: 'relative', background: '#F2DDD8' }}>
      <div style={{ width: 390, height: 844, transform: `scale(${scale})`, transformOrigin: 'top left', position: 'relative' }}>{children}</div>
    </div>
  </div>
);

export const RealPhone: React.FC<{ seq: PhoneSeq; dt: number; scale: number; notif?: unknown }> = ({ seq, dt, scale }) => (
  <IPhone scale={scale * 0.95}>
    <Screen shots={seq.shots} dt={dt} overlay={<>{seq.taps.map((tp, k) => <Touch key={k} x={tp.x} y={tp.y} at={tp.at} dt={dt} />)}</>} />
  </IPhone>
);

export const RealDemo: React.FC<{ phones: PhoneSeq[]; dt: number; ep: string }> = ({ phones, dt, ep }) => {
  const enter = (off: number) => interpolate(dt, [off, off + 0.6], [0, 1], { ...clamp, easing: ease });
  if (phones.length === 2) {
    return (
      <div style={{ display: 'flex', gap: 22, justifyContent: 'center', alignItems: 'flex-start', paddingTop: 230 }}>
        {phones.map((ph, k) => {
          const e = enter(ph.start);
          return (
            <div key={k} style={{ textAlign: 'center', opacity: e, transform: `translateY(${(1 - e) * 400}px) rotate(${k ? 2 : -2}deg)` }}>
              <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 30, color: C.text, marginBottom: 16 }}>{ph.label}</div>
              <RealPhone seq={ph} dt={Math.max(dt, ph.start)} scale={1.2}
/>
            </div>);
        })}
      </div>);
  }
  const e = enter(0);
  return (
    <div style={{ display: 'flex', justifyContent: 'center', paddingTop: 40, opacity: e, transform: `translateY(${(1 - e) * 500}px)` }}>
      <RealPhone seq={phones[0]} dt={dt} scale={1.5} />
    </div>);
};

/** Aura : le vrai robot d'Aura (AuraBot.tsx) et le vrai écran /ask de HOMI. */
export const AuraScene: React.FC<{ phone: PhoneSeq; dt: number; line: string; voice: number }> = ({ phone, dt, line, voice }) => {
  const e = interpolate(dt, [0, 0.6], [0, 1], { ...clamp, easing: ease });
  const speaking = dt > 0.2 && dt < 0.2 + voice;
  const pulse = speaking ? 1 + 0.05 * Math.sin(dt * 14) * Math.abs(Math.sin(dt * 3.1)) : 1;
  const words = line.split(' ');
  return (
    <div style={{ position: 'absolute', inset: 0 }}>
      <div style={{ position: 'absolute', top: 120, left: 70, right: 70, display: 'flex', gap: 28, alignItems: 'center', opacity: e }}>
        <div style={{ position: 'relative', width: 210, height: 230, flexShrink: 0, borderRadius: 40, overflow: 'hidden', background: '#F4F4F6',
          boxShadow: '0 16px 40px rgba(20,20,30,0.14)', transform: `translateY(${Math.sin(dt * 2.2) * 6}px) scale(${pulse})` }}>
          {/* Vrai robot d'Aura (AuraBot.tsx), capturé dans l'app : coucou → écoute → réflexion → réponse */}
          <Img src={staticFile(`real/BOT/${dt < 1.0 ? 'Coucou' : dt < 2.2 ? 'Écoute' : dt < 2.9 ? 'Réflexion' : 'Réponse'}_big.png`)} style={{ position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', objectFit: 'cover' }} />
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 64, color: '#1F1B1A', letterSpacing: -1 }}>Aura</div>
          <div style={{ marginTop: 6, borderRadius: 26, borderTopLeftRadius: 6, background: '#FFFFFF', padding: '16px 22px', fontFamily: F.body, fontWeight: 600, fontSize: 32, lineHeight: '42px', color: '#1F1B1A', boxShadow: '0 10px 26px rgba(20,20,30,0.10)' }}>
            {words.map((w, i) => <span key={i} style={{ opacity: fadeIn(dt, 0.2 + (i / words.length) * voice, 0.2) }}>{w} </span>)}
          </div>
        </div>
      </div>
      <div style={{ position: 'absolute', top: 470, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: e, transform: `translateY(${(1 - e) * 300}px)` }}>
        <RealPhone seq={phone} dt={dt} scale={1.2} />
      </div>
      <div style={{ position: 'absolute', top: 1540, left: 80, right: 80, textAlign: 'center', fontFamily: F.body, fontSize: 25, color: '#55524F', opacity: fadeIn(dt, 1) }}>
        Aura, ton assistante HOMI · tu peux annuler ou modifier chaque enregistrement
      </div>
    </div>
  );
};
