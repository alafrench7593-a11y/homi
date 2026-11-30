// Comparaisons pédagogiques animées (exemples illustratifs, jamais des normes).
import React from 'react';
import { interpolate } from 'remotion';
import { C, F } from './theme';
import { clamp, ease, fadeIn } from './anim';

const Panel: React.FC<{ title: string; note?: string; children: React.ReactNode; o: number }> = ({ title, note, children, o }) => (
  <div style={{ position: 'absolute', left: 60, right: 60, top: 300, borderRadius: 44, background: 'rgba(255,250,246,0.93)', border: '2px solid rgba(255,255,255,0.9)',
    boxShadow: '0 30px 80px rgba(30,15,20,0.35)', padding: '44px 44px 36px', opacity: o, transform: `translateY(${(1 - o) * 60}px) scale(${0.96 + 0.04 * o})`, fontFamily: F.body, color: C.text }}>
    <div style={{ fontFamily: F.title, fontWeight: 700, fontSize: 52, letterSpacing: -1.5, lineHeight: '58px', marginBottom: 28 }}>{title}</div>
    {children}
    {note && <div style={{ marginTop: 26, fontSize: 26, color: C.textMuted, fontStyle: 'italic' }}>{note}</div>}
  </div>
);
const grow = (t: number, a: number, d = 0.9) => interpolate(t, [a, a + d], [0, 1], { ...clamp, easing: ease });

/** Frise : segments [début, fin] dans une échelle [0,max]. */
const Track: React.FC<{ label: string; segs: { a: number; b: number; color: string; text?: string }[]; marks?: { at: number; text: string; color?: string; show: number }[]; max: number; g: number; t: number }> = ({ label, segs, marks = [], max, g, t }) => (
  <div style={{ marginBottom: 34 }}>
    <div style={{ fontWeight: 700, fontSize: 32, marginBottom: 12 }}>{label}</div>
    <div style={{ position: 'relative', height: 64, borderRadius: 20, background: 'rgba(128,83,42,0.08)' }}>
      {segs.map((s, i) => {
        const w = Math.max(0, Math.min(1, (g * max - s.a) / (s.b - s.a)));
        return <div key={i} style={{ position: 'absolute', top: 6, bottom: 6, left: `${(s.a / max) * 100}%`, width: `${((s.b - s.a) / max) * 100 * w}%`, borderRadius: 14,
          background: s.color, color: '#fff', fontSize: 22, fontWeight: 700, display: 'flex', alignItems: 'center', paddingLeft: 14, overflow: 'hidden', whiteSpace: 'nowrap' }}>{w > 0.6 ? s.text : ''}</div>;
      })}
      {marks.map((m, i) => { const o = fadeIn(t, m.show, 0.35); return (
        <div key={i} style={{ position: 'absolute', left: `${(m.at / max) * 100}%`, top: -12, bottom: -12, width: 4, marginLeft: -2, background: m.color ?? C.danger, opacity: o, borderRadius: 4 }}>
          <div style={{ position: 'absolute', top: 92, left: -120, width: 240, textAlign: 'center', fontSize: 22, fontWeight: 700, color: m.color ?? C.danger }}>{m.text}</div>
        </div>); })}
    </div>
  </div>
);
const Axis: React.FC<{ ticks: string[] }> = ({ ticks }) => (
  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 22, color: C.textMuted, marginTop: -8, marginBottom: 30 }}>{ticks.map((x, i) => <span key={i}>{x}</span>)}</div>
);

const E1: React.FC<{ t: number; d: number }> = ({ t, d }) => {
  const g = grow(t, 0.6, 3.2), g2 = grow(t, d * 0.45, 3.2);
  return (<Panel title="Même âge, deux siestes différentes" note="Durées illustratives, pas des normes." o={fadeIn(t, 0, 0.5)}>
    <Track label="Bébé A" max={120} g={g} t={t} segs={[{ a: 0, b: 32, color: C.lavenderInk, text: '1 cycle' }]} marks={[{ at: 32, text: 'réveil, a besoin d’aide', show: 3.4 }]} />
    <div style={{ height: 30 }} />
    <Track label="Bébé B" max={120} g={g2} t={t} segs={[{ a: 0, b: 50, color: C.lavenderInk, text: 'cycle 1' }, { a: 51, b: 101, color: '#9C88E8', text: 'cycle 2' }]}
      marks={[{ at: 50.5, text: 'enchaîne', color: C.success, show: d * 0.45 + 1.6 }]} />
    <div style={{ height: 24 }} />
    <Axis ticks={['0', '30 min', '60 min', '90 min', '2 h']} />
    <div style={{ fontSize: 28, opacity: fadeIn(t, 1.2) }}>Un cycle dure souvent <b>autour de 50 minutes</b> chez le jeune bébé.</div>
  </Panel>);
};

const night = (dots: number[], label: string, t: number, show: number, color: string) => (
  <div style={{ marginBottom: 40 }}>
    <div style={{ fontWeight: 700, fontSize: 32, marginBottom: 12 }}>{label}</div>
    <div style={{ position: 'relative', height: 64, borderRadius: 20, background: 'linear-gradient(90deg,#2f2a4f,#3d3566,#2f2a4f)' }}>
      {dots.map((h, i) => { const o = fadeIn(t, show + i * 0.35, 0.3); return (
        <div key={i} style={{ position: 'absolute', top: 14, left: `${(h / 11) * 100}%`, width: 36, height: 36, marginLeft: -18, borderRadius: 99, background: color, opacity: o, transform: `scale(${0.5 + o * 0.5})`, boxShadow: `0 0 18px ${color}` }} />); })}
    </div>
  </div>
);
const E2: React.FC<{ t: number; d: number }> = ({ t, d }) => (
  <Panel title="Le même bébé, deux périodes" note="Exemple illustratif : ce n’est pas systématique à 4 mois." o={fadeIn(t, 0, 0.5)}>
    {night([3.5, 8.5], 'Période A · nuits plutôt calmes', t, 0.8, '#F6D38B')}
    {night([1.5, 3, 4.5, 6, 7.5, 9.5], 'Période B · réveils plus fréquents', t, d * 0.3, '#FF9E9E')}
    <Axis ticks={['20 h', '22 h', '0 h', '2 h', '4 h', '7 h']} />
    <div style={{ fontSize: 28, opacity: fadeIn(t, d * 0.65) }}>Développement, alimentation, environnement : <b>plusieurs facteurs</b> peuvent jouer.</div>
  </Panel>
);

const row = (k: string, a: string, b: string, o: number) => (
  <div key={k} style={{ display: 'flex', gap: 16, alignItems: 'center', marginBottom: 18, opacity: o, transform: `translateX(${(1 - o) * -40}px)` }}>
    <div style={{ width: 230, fontWeight: 700, fontSize: 30 }}>{k}</div>
    <div style={{ flex: 1, borderRadius: 18, background: 'rgba(230,190,150,0.45)', padding: '14px 18px', fontSize: 27 }}>{a}</div>
    <div style={{ flex: 1, borderRadius: 18, background: 'rgba(120,79,95,0.14)', padding: '14px 18px', fontSize: 27 }}>{b}</div>
  </div>
);
const E3: React.FC<{ t: number; d: number; safeT: number }> = ({ t, d, safeT }) => {
  if (safeT >= 0) {
    const items = ['Sur le dos, à plat', 'Matelas ferme', 'Dans une turbulette', 'Sans tour de lit, couette ni oreiller'];
    return (<Panel title="Pour dormir en sécurité" note="Chambre à 18-20 °C · dans ta chambre les 6 premiers mois, pas dans ton lit · pas de tabac." o={fadeIn(safeT, 0, 0.5)}>
      {items.map((x, i) => <div key={x} style={{ display: 'flex', gap: 18, alignItems: 'center', fontSize: 36, fontWeight: 600, marginBottom: 22, opacity: fadeIn(safeT, 0.8 + i * 1.6, 0.4) }}>
        <div style={{ width: 52, height: 52, borderRadius: 99, background: C.success, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30 }}>✓</div>{x}</div>)}
    </Panel>);
  }
  return (<Panel title="Des bras au lit, tout change" o={fadeIn(t, 0, 0.5)}>
    <div style={{ display: 'flex', gap: 16, marginBottom: 18, fontSize: 26, color: C.textMuted, fontWeight: 700 }}><div style={{ width: 230 }} /><div style={{ flex: 1 }}>Dans tes bras</div><div style={{ flex: 1 }}>Dans son lit</div></div>
    {row('Chaleur', 'ta chaleur', 'un lit plus frais', fadeIn(t, 0.9))}
    {row('Odeur', 'ton odeur', 'une odeur neutre', fadeIn(t, 1.9))}
    {row('Mouvement', 'bercé', 'immobile', fadeIn(t, 2.9))}
    {row('Environnement', 'contact', 'un espace à soi', fadeIn(t, 4.2))}
  </Panel>);
};

const E4: React.FC<{ t: number; d: number }> = ({ t, d }) => {
  const max = 8; // 22 h → 6 h
  const wakes = [1.5, 3.5, 5, 6.75];
  const g = grow(t, 0.5, 2.5), g2 = grow(t, d * 0.4, 2.5);
  const famA = { maman: [{ a: 0, b: 1.5 }, { a: 2, b: 3.5 }, { a: 4, b: 5 }, { a: 5.5, b: 6.75 }, { a: 7.2, b: 8 }], papa: [{ a: 0, b: 8 }] };
  const famB = { maman: [{ a: 0, b: 5 }, { a: 5.5, b: 8 }], papa: [{ a: 0, b: 1.5 }, { a: 2, b: 3.5 }, { a: 4, b: 8 }] };
  const tr = (label: string, segs: { a: number; b: number }[], gg: number, color: string) =>
    <Track label={label} max={max} g={gg} t={t} segs={segs.map((s) => ({ ...s, color }))} />;
  return (<Panel title="Même bébé, même nuit" note="Exemple illustratif. Les relais s’adaptent à l’allaitement et aux contraintes de chacun." o={fadeIn(t, 0, 0.5)}>
    <div style={{ fontWeight: 700, fontSize: 28, color: C.danger, marginBottom: 6 }}>Famille A · maman assure tous les réveils</div>
    {tr('Sommeil de maman', famA.maman, g, '#C98B7A')}
    <div style={{ fontWeight: 700, fontSize: 28, color: C.success, margin: '10px 0 6px', opacity: fadeIn(t, d * 0.4) }}>Famille B · relais organisés</div>
    <div style={{ opacity: fadeIn(t, d * 0.4) }}>{tr('Sommeil de maman', famB.maman, g2, C.lavenderInk)}{tr('Sommeil de papa', famB.papa, g2, '#7FA88A')}</div>
    <Axis ticks={['22 h', '0 h', '2 h', '4 h', '6 h']} />
    <div style={{ fontSize: 22, color: C.textMuted }}>Réveils de bébé : {wakes.map((w) => `${Math.floor(22 + w) % 24} h${w % 1 ? String(Math.round((w % 1) * 60)).padStart(2, '0') : ''}`).join(' · ')}</div>
  </Panel>);
};

const E5: React.FC<{ t: number; d: number }> = ({ t, d }) => {
  const days = ['Lun.', 'Mar.', 'Mer.', 'Jeu.', 'Ven.'];
  const chaos = [[1, 3.5, 7], [2.2, 5, 8.2], [0.5, 4.2], [3, 6, 9], [1.6, 7.4]];
  const calm = [[1.5, 4.8, 8], [1.6, 4.9, 8], [1.4, 4.7, 7.9], [1.5, 4.8, 8.1], [1.5, 4.8, 8]];
  const cal = (title: string, data: number[][], color: string, show: number, ok: boolean) => (
    <div style={{ flex: 1, opacity: fadeIn(t, show) }}>
      <div style={{ fontWeight: 700, fontSize: 28, color: ok ? C.success : C.danger, marginBottom: 14, minHeight: 72 }}>{title}</div>
      {data.map((row, i) => (
        <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 14 }}>
          <div style={{ width: 70, fontSize: 22, color: C.textMuted }}>{days[i]}</div>
          <div style={{ flex: 1, position: 'relative', height: 40, borderRadius: 12, background: 'rgba(128,83,42,0.08)' }}>
            {row.map((h, k) => <div key={k} style={{ position: 'absolute', top: 6, height: 28, left: `${(h / 10) * 100}%`, width: '12%', borderRadius: 8, background: color, opacity: fadeIn(t, show + 0.3 + i * 0.2 + k * 0.05, 0.3) }} />)}
          </div>
        </div>))}
    </div>);
  return (<Panel title="Tout changer, ou observer ?" note="Exemple illustratif : aucun horaire n’est imposé." o={fadeIn(t, 0, 0.5)}>
    <div style={{ display: 'flex', gap: 34 }}>
      {cal('A · horaires changés chaque jour', chaos, '#C98B7A', 0.6, false)}
      {cal('B · observer, puis ajuster', calm, C.lavenderInk, d * 0.35, true)}
    </div>
  </Panel>);
};

export const Explain: React.FC<{ ep: string; t: number; d: number; safeT: number }> = ({ ep, t, d, safeT }) =>
  ep === 'E1' ? <E1 t={t} d={d} /> : ep === 'E2' ? <E2 t={t} d={d} /> : ep === 'E3' ? <E3 t={t} d={d} safeT={safeT} /> : ep === 'E4' ? <E4 t={t} d={d} /> : <E5 t={t} d={d} />;
