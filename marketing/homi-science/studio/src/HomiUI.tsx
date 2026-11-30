// Répliques web fidèles des composants HOMI (src/components/ui.tsx, Glass.tsx, Dock.tsx, Charts.tsx, features/motionViz.tsx).
import React from 'react';
import { interpolate, staticFile } from 'remotion';
import { C, F, glass } from './theme';
import { clamp, ease, fadeIn } from './anim';

export const Ctx = React.createContext({ dt: 0 });
const useDt = () => React.useContext(Ctx).dt;

/** Pression tactile : cercle qui s'étend + légère compression de l'élément. */
export const Tap: React.FC<{ at?: number; children: React.ReactNode; style?: React.CSSProperties; radius?: number }> = ({ at, children, style, radius = 999 }) => {
  const dt = useDt();
  const p = at === undefined ? -1 : (dt - at) / 0.5;
  const press = at !== undefined && dt > at - 0.12 && dt < at + 0.18 ? 0.95 : 1;
  const finger = at === undefined ? 0 : interpolate(dt, [at - 0.45, at - 0.1, at + 0.25, at + 0.5], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: 'relative', transform: `scale(${press})`, transition: 'none', ...style }}>
      {children}
      {p >= 0 && p <= 1 && (
        <div style={{ position: 'absolute', left: '50%', top: '50%', width: 140, height: 140, marginLeft: -70, marginTop: -70,
          borderRadius: 999, background: 'rgba(255,255,255,0.55)', transform: `scale(${0.2 + p * 1.4})`, opacity: 1 - p, pointerEvents: 'none' }} />
      )}
      {finger > 0 && (
        <div style={{ position: 'absolute', left: '50%', top: '50%', width: 54, height: 54, marginLeft: -27, marginTop: -27, borderRadius: 999,
          background: 'rgba(58,38,33,0.28)', border: '3px solid rgba(255,255,255,0.9)', opacity: finger,
          transform: `scale(${interpolate(finger, [0, 1], [1.4, 1])})`, boxShadow: '0 4px 14px rgba(0,0,0,0.25)' }} />
      )}
    </div>
  );
};

export const Phone: React.FC<{ children: React.ReactNode; scale?: number; style?: React.CSSProperties }> = ({ children, scale = 1.55, style }) => (
  <div style={{ width: 390 * scale + 28, height: 844 * scale + 28, borderRadius: 64 * scale / 1.55 + 14, background: '#1d1416', padding: 14,
    boxShadow: '0 40px 90px rgba(58,38,33,0.45), inset 0 0 0 2px #3a2a2c', ...style }}>
    <div style={{ width: 390 * scale, height: 844 * scale, borderRadius: 56 * scale / 1.55, overflow: 'hidden', position: 'relative' }}>
      <div style={{ width: 390, height: 844, transform: `scale(${scale})`, transformOrigin: 'top left', position: 'relative' }}>{children}</div>
    </div>
  </div>
);

export const Screen: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${C.gradient.join(',')})`, fontFamily: F.body, color: C.text }}>
    <div style={{ height: 46, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', padding: '0 30px 6px', fontSize: 15, fontWeight: 600 }}>
      <span>22:41</span><span style={{ letterSpacing: 1 }}>●●● ▮</span>
    </div>
    <div style={{ padding: '8px 24px 0' }}>{children}</div>
  </div>
);

export const Header: React.FC<{ title: string; sub?: string; glyph?: string }> = ({ title, sub, glyph }) => (
  <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 14 }}>
    {glyph && <div style={{ width: 52, height: 52, borderRadius: 16, background: `linear-gradient(160deg, ${C.nacre.join(',')})`, display: 'flex',
      alignItems: 'center', justifyContent: 'center', fontSize: 24, color: '#fff' }}>{glyph}</div>}
    <div>
      <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 28, lineHeight: '32px', letterSpacing: -1 }}>{title}</div>
      {sub && <div style={{ fontSize: 14, color: C.textMuted, marginTop: 2 }}>{sub}</div>}
    </div>
  </div>
);

export const ChildChip: React.FC = () => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 10, ...glass(999), padding: '8px 14px 8px 8px', minHeight: 50, marginBottom: 12, width: 'fit-content' }}>
    <div style={{ width: 36, height: 36, borderRadius: 999, background: '#9CC1A2', color: '#2B2433', fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', border: '2.5px solid #E0607E' }}>N</div>
    <div><div style={{ fontWeight: 700, fontSize: 15 }}>Noé</div><div style={{ fontSize: 12.5, color: C.textMuted }}>Bébé · 4 mois</div></div>
    <span style={{ marginLeft: 6, color: C.textMuted }}>⌄</span>
  </div>
);

export const Card: React.FC<{ children: React.ReactNode; style?: React.CSSProperties; tone?: 'soft' | 'gold' }> = ({ children, style, tone }) => (
  <div style={{ ...glass(24, 2), padding: 16, marginBottom: 12, ...(tone === 'gold' ? { background: 'rgba(240,215,180,0.55)' } : tone === 'soft' ? { background: 'rgba(250,234,223,0.7)' } : {}), ...style }}>{children}</div>
);

export const Caption: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.textMuted }) => (
  <div style={{ fontSize: 12.5, fontWeight: 600, letterSpacing: 1.1, textTransform: 'uppercase', color }}>{children}</div>
);

export const BigButton: React.FC<{ label: string; icon: string; tap?: number }> = ({ label, icon, tap }) => (
  <Tap at={tap} style={{ marginBottom: 10 }}>
    <div style={{ minHeight: 76, borderRadius: 24, background: `linear-gradient(180deg, ${C.primaryGradient.join(',')})`, color: '#fff',
      display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 17,
      boxShadow: '0 6px 14px rgba(107,63,46,0.24)', gap: 2 }}>
      <span style={{ fontSize: 22 }}>{icon}</span>{label}
    </div>
  </Tap>
);

export const Button: React.FC<{ label: string; variant?: 'primary' | 'secondary' | 'ghost'; tap?: number; style?: React.CSSProperties }> = ({ label, variant = 'primary', tap, style }) => (
  <Tap at={tap} style={style}>
    <div style={{ height: 50, borderRadius: 999, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: 15, padding: '0 18px',
      ...(variant === 'primary' ? { background: `linear-gradient(180deg, ${C.primaryGradient.join(',')})`, color: '#fff', boxShadow: '0 6px 14px rgba(107,63,46,0.24)' }
        : variant === 'secondary' ? { background: 'rgba(255,250,246,0.72)', border: '1.5px solid rgba(184,134,90,0.30)', color: C.text }
          : { background: 'rgba(255,250,246,0.5)', border: '1.5px solid rgba(184,134,90,0.24)', color: C.primary }) }}>{label}</div>
  </Tap>
);

export const Chip: React.FC<{ label: string; selected?: boolean; tap?: number }> = ({ label, selected, tap }) => (
  <Tap at={tap}>
    <div style={{ minHeight: 40, borderRadius: 999, padding: '0 14px', display: 'flex', alignItems: 'center', fontSize: 14, fontWeight: 600, whiteSpace: 'nowrap',
      ...(selected ? { background: C.primary, color: '#fff' } : { background: 'rgba(255,250,246,0.7)', border: '1.5px solid rgba(135,83,63,0.16)', color: C.text }) }}>{label}</div>
  </Tap>
);

export const Segmented: React.FC<{ options: string[]; index: number }> = ({ options, index }) => (
  <div style={{ display: 'flex', background: C.surfaceAlt, border: `1.5px solid ${C.border}`, borderRadius: 999, padding: 4, marginBottom: 12 }}>
    {options.map((o, i) => (
      <div key={o} style={{ flex: 1, textAlign: 'center', padding: '9px 4px', borderRadius: 999, fontSize: 12.5,
        ...(i === index ? { background: C.primary, color: '#fff', fontWeight: 700 } : { color: C.text, fontWeight: 600 }) }}>{o}</div>
    ))}
  </div>
);

export const TodaySummary: React.FC<{ tiles: [string, string, string][]; title?: string }> = ({ tiles, title = 'AUJOURD’HUI' }) => (
  <div style={{ marginBottom: 12 }}>
    <Caption>{title}</Caption>
    <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
      {tiles.map(([icon, label, value]) => (
        <div key={label} style={{ flex: 1, ...glass(20), padding: 10 }}>
          <div style={{ width: 28, height: 28, borderRadius: 999, background: 'rgba(122,92,224,0.14)', color: C.lavenderInk, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 15 }}>{icon}</div>
          <div style={{ fontWeight: 700, fontSize: value.length > 6 ? 17 : 22, marginTop: 6 }}>{value}</div>
          <div style={{ fontSize: 11.5, color: C.textMuted }}>{label}</div>
        </div>
      ))}
    </div>
  </div>
);

export const Toast: React.FC<{ at: number; text: string; until?: number }> = ({ at, text, until = at + 2.2 }) => {
  const dt = useDt();
  const o = Math.min(fadeIn(dt, at, 0.3), interpolate(dt, [until - 0.3, until], [1, 0], clamp));
  if (o <= 0) return null;
  return (
    <div style={{ position: 'absolute', left: 20, right: 20, bottom: 104, borderRadius: 18, background: 'rgba(58,38,33,0.92)', color: '#fff', padding: '14px 16px',
      fontSize: 15, fontWeight: 600, display: 'flex', gap: 10, alignItems: 'center', opacity: o, transform: `translateY(${(1 - o) * 20}px)`, zIndex: 20 }}>
      <span style={{ color: '#9fe0b8' }}>✓</span>{text}
    </div>
  );
};

export const Dock: React.FC<{ active?: number }> = ({ active = 2 }) => {
  const tabs = [['⌂', 'Accueil'], ['▦', 'Agenda'], ['〰', 'Suivi'], ['', ''], ['☺', 'Communauté'], ['✉', 'Questions'], ['●', 'Profil']];
  return (
    <div style={{ position: 'absolute', left: 12, right: 12, bottom: 18, height: 64, borderRadius: 24, background: 'rgba(255,248,246,0.85)', border: '1px solid rgba(255,255,255,0.9)',
      boxShadow: '0 10px 30px rgba(180,80,122,0.16)', display: 'flex', alignItems: 'center', justifyContent: 'space-around', zIndex: 10 }}>
      {tabs.map(([ic, lb], i) => i === 3 ? (
        <div key="orb" style={{ width: 50, height: 50, borderRadius: 999, background: `linear-gradient(160deg, ${C.nacre.join(',')})`, display: 'grid', gridTemplateColumns: '8px 8px', gap: 4, alignContent: 'center', justifyContent: 'center' }}>
          {[0, 1, 2, 3].map((k) => <div key={k} style={{ width: 7.5, height: 7.5, background: '#fff', borderRadius: k === 3 ? 999 : 2 }} />)}
        </div>
      ) : (
        <div key={lb} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', fontSize: 9.5, color: i === active ? '#2A1A26' : '#6B5560', fontWeight: i === active ? 700 : 500 }}>
          <span style={{ fontSize: 18 }}>{ic}</span>{lb}
        </div>
      ))}
    </div>
  );
};

/** Graphique « Vue jour par jour » (Charts.tsx) : barres rx 8, dernière en primary, autres en accent 0.65. */
export const BarChart: React.FC<{ values: number[]; labels: string[]; at: number; unit?: string }> = ({ values, labels, at, unit = 'h' }) => {
  const dt = useDt(); const max = Math.max(...values) * 1.15;
  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', gap: 8, height: 150, padding: '0 4px' }}>
      {values.map((v, i) => {
        const g = interpolate(dt, [at + i * 0.07, at + i * 0.07 + 0.6], [0, 1], { ...clamp, easing: ease });
        const last = i === values.length - 1;
        return (
          <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', height: '100%' }}>
            <div style={{ fontSize: 11, color: C.textMuted, opacity: g, marginBottom: 3 }}>{v.toFixed(1).replace('.', ',')}{unit}</div>
            <div style={{ width: '100%', height: (v / max) * 110 * g, borderRadius: 8, background: last ? C.primary : C.accent, opacity: last ? 1 : 0.65 }} />
            <div style={{ fontSize: 11.5, color: C.textMuted, marginTop: 4 }}>{labels[i]}</div>
          </div>
        );
      })}
    </div>
  );
};

export const Notification: React.FC<{ at: number; title: string; body: string; tap?: number }> = ({ at, title, body, tap }) => {
  const dt = useDt();
  const y = interpolate(dt, [at, at + 0.45], [-140, 0], { ...clamp, easing: ease });
  const out = tap !== undefined ? interpolate(dt, [tap + 0.2, tap + 0.5], [0, -160], clamp) : 0;
  if (dt < at) return null;
  return (
    <div style={{ position: 'absolute', top: 10 + y + out, left: 10, right: 10, zIndex: 30 }}>
      <Tap at={tap} radius={22}>
        <div style={{ borderRadius: 22, background: 'rgba(250,246,244,0.96)', boxShadow: '0 10px 30px rgba(0,0,0,0.22)', padding: '12px 14px', display: 'flex', gap: 10 }}>
          <img src={staticFile('logo-mark.png')} style={{ width: 36, height: 36, borderRadius: 9, background: '#fff' }} />
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, color: C.textMuted }}><b style={{ color: C.text }}>HOMI</b><span>maintenant</span></div>
            <div style={{ fontWeight: 700, fontSize: 14.5 }}>{title}</div>
            <div style={{ fontSize: 13.5, color: C.textMuted }}>{body}</div>
          </div>
        </div>
      </Tap>
    </div>
  );
};

/** RelayStrip (features/motionViz.tsx) : fil de nuits, anneau courant, bâton qui glisse. */
export const RelayStrip: React.FC<{ nights: { day: string; name: string; state: string }[]; confirmedAt?: number }> = ({ nights, confirmedAt }) => {
  const dt = useDt();
  const baton = ((dt % 1.8) / 1.8) * (nights.length - 1) * 70;
  return (
    <div style={{ position: 'relative', height: 92, marginBottom: 10 }}>
      <div style={{ position: 'absolute', top: 38, left: 20, right: 20, height: 2, background: 'rgba(255,255,255,0.78)' }} />
      <div style={{ position: 'absolute', top: 33, left: 14 + baton, width: 12, height: 12, borderRadius: 99, background: C.primary }} />
      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
        {nights.map((n, i) => {
          const conf = n.state === 'confirmée' || (i === 0 && confirmedAt !== undefined && dt > confirmedAt);
          const size = i === 0 ? 22 : 16;
          return (
            <div key={i} style={{ width: 62, display: 'flex', flexDirection: 'column', alignItems: 'center', fontSize: 11 }}>
              <div style={{ color: C.textMuted, height: 18 }}>{n.day}</div>
              <div style={{ width: size, height: size, borderRadius: 99, border: `3px solid ${i === 0 ? C.primary : C.lavender}`, background: conf ? C.lavender : 'rgba(255,250,246,0.9)', margin: `${(22 - size) / 2 + 6}px 0` }} />
              <div style={{ fontWeight: 700, fontSize: 12 }}>{n.name}</div>
              <div style={{ color: C.textMuted, fontSize: 10.5 }}>{i === 0 && conf ? 'confirmée' : n.state}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/** Carte réponse de l'Assistant des articles (src/app/assistant/local.tsx). */
export const AnswerCard: React.FC<{ at: number; article: string; heading: string; body: string; keep: string[] }> = ({ at, article, heading, body, keep }) => {
  const dt = useDt(); const o = fadeIn(dt, at, 0.5);
  return (
    <div style={{ ...glass(24, 2), padding: 20, opacity: o, transform: `translateY(${(1 - o) * 30}px)` }}>
      <div style={{ color: C.gold, fontSize: 13, fontWeight: 600, display: 'flex', gap: 6 }}>📖 D’après « {article} »</div>
      <div style={{ fontWeight: 700, fontSize: 17, margin: '8px 0 4px' }}>{heading}</div>
      <div style={{ fontSize: 14.5, lineHeight: '21px' }}>{body}</div>
      <div style={{ marginTop: 10, borderRadius: 18, background: 'rgba(128,83,42,0.09)', padding: 12 }}>
        <Caption color={C.gold}>À RETENIR</Caption>
        {keep.map((k, i) => <div key={k} style={{ fontSize: 13.5, marginTop: 5, opacity: fadeIn(dt, at + 0.3 + i * 0.25, 0.3) }}>✓ {k}</div>)}
      </div>
      <div style={{ marginTop: 10, display: 'inline-block', borderRadius: 999, background: C.primary, color: '#fff', fontWeight: 700, fontSize: 13, padding: '8px 14px' }}>Lire l’article complet</div>
    </div>
  );
};

export const InputBar: React.FC<{ text: string; typeFrom: number; typeDur?: number; sendTap?: number }> = ({ text, typeFrom, typeDur = 1.2, sendTap }) => {
  const dt = useDt(); const n = Math.round(interpolate(dt, [typeFrom, typeFrom + typeDur], [0, text.length], clamp));
  return (
    <div style={{ display: 'flex', gap: 8, alignItems: 'center', borderRadius: 24, background: 'rgba(255,250,246,0.9)', border: '1.5px solid rgba(184,134,90,0.3)', padding: '6px 6px 6px 16px', marginBottom: 12 }}>
      <div style={{ flex: 1, fontSize: 15, color: n ? C.text : C.textMuted }}>{n ? text.slice(0, n) : 'Posez votre question…'}</div>
      <Tap at={sendTap}><div style={{ width: 40, height: 40, borderRadius: 999, background: C.primary, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>➤</div></Tap>
    </div>
  );
};
