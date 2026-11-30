// Démonstrations HOMI : uniquement des écrans et libellés qui existent dans le code (voir HOMI_APP_COMPONENTS/SPEC.md).
// Données fictives : bébé « Noé », 4 mois. Aucune donnée réelle d'utilisateur.
import React from 'react';
import { interpolate } from 'remotion';
import { C } from './theme';
import { clamp, ease } from './anim';
import { AnswerCard, BarChart, BigButton, Button, Caption, Card, ChildChip, Chip, Ctx, Dock, Header, InputBar, Notification, Phone, RelayStrip, Screen, Segmented, Tap, Toast, TodaySummary } from './HomiUI';

const useDt = () => React.useContext(Ctx).dt;
/** Bascule entre écrans : glissement + fondu (type Keynote). */
const Swap: React.FC<{ at: number; a: React.ReactNode; b: React.ReactNode }> = ({ at, a, b }) => {
  const dt = useDt(); const p = interpolate(dt, [at, at + 0.45], [0, 1], { ...clamp, easing: ease });
  return (<>
    {p < 1 && <div style={{ position: 'absolute', inset: 0, opacity: 1 - p, transform: `translateX(${-p * 60}px)` }}>{a}</div>}
    {p > 0 && <div style={{ position: 'absolute', inset: 0, opacity: p, transform: `translateX(${(1 - p) * 60}px)` }}>{b}</div>}
  </>);
};
const Tabs: React.FC<{ active: number; tap?: number }> = ({ active, tap }) => {
  const names = ['Aujourd’hui', 'Profil', 'Notifications', 'Tendances', 'Sécurité'];
  return <div style={{ display: 'flex', gap: 6, marginBottom: 12, overflow: 'hidden' }}>
    {names.map((n, i) => <Chip key={n} label={n} selected={i === active} tap={i === 3 ? tap : undefined} />)}
  </div>;
};
const DAYS = ['L', 'M', 'M', 'J', 'V', 'S', 'D'];
const AssistantHeader = () => <Header title="Assistant des articles" sub="Répond à partir des articles sourcés, sur votre téléphone" />;

// ---------- E1 : noter endormissement / réveil, puis Tendances
const E1 = () => {
  const dt = useDt();
  const asleep = dt >= 1.15 && dt < 3.85;
  const state = dt < 1.15 ? 'Éveillé depuis 1 h 35' : dt < 2.7 ? 'Endormi depuis 0 min (sieste)' : dt < 3.85 ? 'Endormi depuis 33 min (sieste)' : 'Éveillé depuis 0 min';
  const today = (
    <Screen><ChildChip /><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={0} tap={5.2} />
      <TodaySummary tiles={[['☾', 'Sieste(s)', dt < 3.85 ? '2' : '3'], ['◔', 'Sommeil de jour', dt < 3.85 ? '1 h 50' : '2 h 23'], ['☆', 'Réveils (nuit)', '2']]} />
      <Card><div style={{ fontWeight: 600, fontSize: 19, marginBottom: 12 }}>{state}</div>
        {asleep ? <BigButton label="Mon enfant se réveille" icon="☀" tap={3.7} /> : <BigButton label="Mon enfant s’endort" icon="☾" tap={1.0} />}
        <Button label="Autre heure…" variant="ghost" />
      </Card>
      {dt > 2.7 && dt < 3.5 && <div style={{ textAlign: 'center', fontFamily: '"Instrument Serif"', fontStyle: 'italic', fontSize: 22, color: C.primary }}>33 minutes plus tard…</div>}
      <Toast at={1.15} text="Noé : sieste notée depuis 13 h 05." /><Toast at={3.85} text="Réveil de Noé noté à 13 h 38." until={5.1} />
      <Dock /></Screen>);
  const trends = (
    <Screen><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={3} />
      <Card><Caption>Vue jour par jour</Caption><div style={{ display: 'flex', gap: 6, margin: '8px 0' }}><Chip label="7 jours" selected /><Chip label="14 jours" /></div>
        <BarChart values={[13.1, 12.4, 13.6, 12.9, 13.4, 12.2, 13.0]} labels={DAYS} at={5.5} /></Card>
      <Card><Caption>Moyennes sur 7 jours</Caption><div style={{ fontSize: 14.5, marginTop: 6, lineHeight: '22px' }}>Siestes : 3 par jour<br />Coucher moyen : vers 19 h 45</div></Card>
      <Dock /></Screen>);
  return <Swap at={5.35} a={today} b={trends} />;
};

// ---------- E2 : comparer les nuits, puis Assistant des articles
const E2 = () => {
  const dt = useDt(); const fourteen = dt >= 1.6;
  const vals7 = [12.8, 13.2, 12.6, 11.9, 11.4, 11.7, 11.2]; const vals14 = [13.4, 13.1, 13.6, 13.0, 13.5, 13.3, 13.2, 12.8, 13.2, 12.6, 11.9, 11.4, 11.7, 11.2];
  const trends = (
    <Screen><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={3} />
      <Card><Caption>Vue jour par jour</Caption><div style={{ display: 'flex', gap: 6, margin: '8px 0' }}><Chip label="7 jours" selected={!fourteen} /><Chip label="14 jours" selected={fourteen} tap={1.4} /></div>
        <BarChart values={fourteen ? vals14 : vals7} labels={fourteen ? [...DAYS, ...DAYS] : DAYS} at={fourteen ? 1.6 : 0.3} /></Card>
      <Card style={{ fontSize: 13.5, lineHeight: '20px' }}>
        <div>3 déc. : 3 siestes 2 h 10 · coucher 19 h 40 · réveil 6 h 50 · <b>5 réveils</b></div>
        <div style={{ color: C.textMuted }}>26 nov. : 3 siestes 2 h 30 · coucher 19 h 30 · réveil 7 h 05 · 1 réveil</div></Card>
      <Dock active={5} /></Screen>);
  const assistant = (
    <Screen><AssistantHeader />
      <InputBar text="Bébé se réveille plus souvent la nuit" typeFrom={3.6} sendTap={4.9} />
      {dt > 5.0 && <AnswerCard at={5.2} article="Le sommeil de bébé : rythmes, cycles et nuits" heading="Des nuits qui changent"
        body="Le sommeil de bébé évolue au fil des mois. Des réveils plus fréquents pendant un temps sont possibles."
        keep={['Observer sur plusieurs jours', 'Ce n’est pas un échec des parents']} />}
      <Dock active={5} /></Screen>);
  return <Swap at={3.3} a={trends} b={assistant} />;
};

// ---------- E3 : noter un réveil de nuit, puis article « Coucher bébé en sécurité »
const E3 = () => {
  const dt = useDt();
  const night = (
    <Screen><ChildChip /><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={0} />
      <Card><div style={{ fontWeight: 600, fontSize: 19, marginBottom: 12 }}>{dt < 1.05 ? 'Endormi depuis 20 h (nuit)' : 'Réveil pendant la nuit noté'}</div>
        <BigButton label="Réveil pendant la nuit" icon="☾" tap={0.9} /><BigButton label="Réveil du matin" icon="☀" /></Card>
      <Toast at={1.05} text="Réveil de Noé noté à 2 h 14." until={2.5} /><Dock /></Screen>);
  const assistant = (
    <Screen><AssistantHeader />
      <InputBar text="Coucher bébé en sécurité" typeFrom={2.5} typeDur={0.01} />
      <AnswerCard at={2.8} article="Coucher bébé en sécurité" heading="Pour chaque sommeil"
        body="Sur le dos, à plat, dans son propre lit, dans une turbulette."
        keep={['Matelas ferme, lit dégagé', 'Ni tour de lit, ni couette, ni oreiller', 'Chambre à 18-20 °C']} />
      <Dock active={5} /></Screen>);
  return <Swap at={2.55} a={night} b={assistant} />;
};

// ---------- E4 : deux téléphones synchronisés (Relais de nuit)
const nights = (s0: string) => [{ day: 'mer.', name: 'Papa', state: s0 }, { day: 'jeu.', name: 'Maman', state: 'prochaine' }, { day: 'ven.', name: 'Papa', state: 'prévue' }, { day: 'sam.', name: 'Maman', state: 'prévue' }, { day: 'dim.', name: 'Papa', state: 'prévue' }];
const E4Mom = () => {
  const dt = useDt();
  return (<Screen><Header title="Relais de nuit" sub="Qui se lève, quelle nuit. Sans compter les points." />
    {dt < 1.15 ? (<>
      <Caption>Préparer un planning</Caption><div style={{ height: 8 }} />
      <Segmented options={['Chacun son tour', 'Toujours la même personne', 'Nuit par nuit']} index={0} />
      <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 6 }}>Qui participe (dans l’ordre) ?</div>
      <div style={{ display: 'flex', gap: 6, marginBottom: 12 }}><Chip label="Papa (1)" selected /><Chip label="Maman (2)" selected /></div>
      <Card style={{ fontSize: 13.5 }}>Nuits : 7 · De 22 h à 6 h</Card>
      <Button label="Enregistrer ce planning" tap={1.0} />
    </>) : (<>
      <Caption>Nuits prévues</Caption><div style={{ height: 6 }} />
      <RelayStrip nights={nights('à confirmer')} confirmedAt={4.85} />
      <Card style={{ fontSize: 14 }}>Nuit du mercredi 3 décembre · 22:00 – 06:00<div style={{ color: dt > 4.85 ? C.success : C.textMuted, fontWeight: 700, marginTop: 4 }}>{dt > 4.85 ? 'Papa · confirmée ✓' : 'Papa · à confirmer'}</div></Card>
    </>)}
    <Toast at={1.15} text="Planning enregistré. Chacun peut confirmer sa nuit." until={2.6} /><Dock active={1} /></Screen>);
};
const E4Dad = () => {
  const dt = useDt();
  const tonight = (<Screen><Header title="Relais de nuit" sub="Qui se lève, quelle nuit. Sans compter les points." />
    <Card><div style={{ display: 'flex', gap: 12, alignItems: 'center' }}><div style={{ width: 52, height: 52, borderRadius: 99, background: 'rgba(120,79,95,0.15)', color: C.lavender, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 24 }}>☾</div>
      <div><Caption>CETTE NUIT</Caption><div style={{ fontWeight: 700, fontSize: 28 }}>Vous</div></div></div>
      <div style={{ fontSize: 14, color: C.textMuted, margin: '8px 0 12px' }}>22:00 – 06:00 · commence dans 3 heures · {dt > 4.85 ? 'confirmée' : 'à confirmer'}</div>
      <div style={{ display: 'flex', gap: 8 }}><Button label="Je confirme" tap={4.7} style={{ flex: 1 }} /><Button label="Proposer un échange" variant="secondary" style={{ flex: 1.4 }} /></div></Card>
    <Toast at={4.85} text="Nuit confirmée." until={5.6} /><Dock active={1} /></Screen>);
  const bottle = (<Screen><Header title="Ajouter : biberon" sub="PROFIL CONCERNÉ Noé" />
    <Card><div style={{ fontSize: 14, fontWeight: 600 }}>Heure du biberon</div><div style={{ fontSize: 22, fontWeight: 700, margin: '4px 0 10px' }}>2 h 10</div>
      <div style={{ fontSize: 14, fontWeight: 600 }}>Quantité bue (facultatif)</div><div style={{ display: 'flex', gap: 6, marginTop: 6 }}><Chip label="90 ml" /><Chip label="120 ml" selected /><Chip label="150 ml" /></div></Card>
    <Button label="Enregistrer pour Noé" tap={6.4} /><Toast at={6.55} text="Biberon enregistré." /><Dock active={2} /></Screen>);
  const home = (<Screen><Header title="Relais de nuit" sub="Qui se lève, quelle nuit. Sans compter les points." /><Card style={{ opacity: 0.6 }}>Mes nuits à venir</Card><Dock active={1} /></Screen>);
  return (<>
    <Swap at={3.5} a={home} b={<Swap at={5.7} a={tonight} b={bottle} />} />
    <Notification at={2.3} tap={3.4} title="Une nuit de relais vous est confiée" body="Nuit du 03/12 à 22:00." />
  </>);
};

// ---------- E5 : planning de la journée, puis Tendances (moyennes 7 jours)
const Dot: React.FC<{ dashed?: boolean; label: string; sub: string }> = ({ dashed, label, sub }) => (
  <div style={{ display: 'flex', gap: 10, alignItems: 'flex-start', marginBottom: 10 }}>
    <div style={{ width: 12, height: 12, borderRadius: 99, marginTop: 4, ...(dashed ? { border: `2px dashed ${C.lavenderInk}` } : { background: C.lavenderInk }) }} />
    <div><div style={{ fontWeight: 700, fontSize: 14.5 }}>{label}</div><div style={{ fontSize: 13, color: C.textMuted }}>{sub}</div></div>
  </div>
);
const E5 = () => {
  const dt = useDt();
  const items: [boolean, string, string][] = [[false, 'Nuit', '19 h 45 – 6 h 50 · 11 h 05'], [false, 'Sieste', '8 h 40 – 9 h 25 · 45 min'], [false, 'Sieste', '11 h 50 – 13 h 20 · 1 h 30'], [true, 'Sieste estimée', 'vers 15 h 40'], [true, 'Routine du soir', 'vers 19 h 15'], [true, 'Coucher estimé', 'vers 19 h 45']];
  const plan = (<Screen><ChildChip /><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={0} tap={2.8} />
    <Card><Caption>Planning de la journée</Caption><div style={{ height: 10 }} />
      {items.map(([d, l, s], i) => <div key={i} style={{ opacity: interpolate(dt, [0.3 + i * 0.25, 0.6 + i * 0.25], [0, 1], clamp) }}><Dot dashed={d} label={l} sub={s} /></div>)}
      <div style={{ fontSize: 13, color: C.textMuted }}>Sommeil de jour : 2 h 15 · 2 siestes</div></Card><Dock /></Screen>);
  const trends = (<Screen><Header title="Sommeil de Noé" sub="4 mois" /><Tabs active={3} />
    <Card><Caption>Moyennes sur 7 jours</Caption><div style={{ fontSize: 14.5, marginTop: 6, lineHeight: '22px' }}>Coucher moyen : vers 19 h 45<br />Réveil moyen : vers 6 h 55<br />Siestes : 3 par jour</div></Card>
    <Card><Caption>Vue jour par jour</Caption><div style={{ height: 6 }} /><BarChart values={[13.0, 12.7, 13.2, 12.9, 13.1, 12.8, 13.0]} labels={DAYS} at={3.2} /></Card><Dock /></Screen>);
  const assistant = (<Screen><AssistantHeader />
    <AnswerCard at={5.8} article="Construire la routine du soir de bébé, à deux : bain, repas, câlin, coucher" heading="Une routine calme et régulière"
      body="Les mêmes étapes, dans le même ordre, chaque soir."
      keep={['Observer avant de tout changer', 'Garder des horaires réguliers']} /><Dock active={5} /></Screen>);
  return <Swap at={2.95} a={plan} b={<Swap at={5.6} a={trends} b={assistant} />} />;
};

export const Demo: React.FC<{ ep: string; dt: number }> = ({ ep, dt }) => {
  const enter = interpolate(dt, [0, 0.7], [0, 1], { ...clamp, easing: ease });
  const phone = (child: React.ReactNode, scale = 1.75, rot = 0) => (
    <div style={{ transform: `translateY(${(1 - enter) * 500}px) rotate(${rot}deg)`, opacity: enter }}>
      <Phone scale={scale}><div style={{ position: 'absolute', inset: 0 }}>{child}</div></Phone>
    </div>);
  return (
    <Ctx.Provider value={{ dt }}>
      {ep === 'E4' ? (
        <div style={{ display: 'flex', gap: 22, justifyContent: 'center', alignItems: 'center', paddingTop: 90 }}>
          <div style={{ textAlign: 'center' }}>{phone(<E4Mom />, 1.2, -2)}<Label>Téléphone de maman</Label></div>
          <div style={{ textAlign: 'center' }}>{phone(<E4Dad />, 1.2, 2)}<Label>Téléphone de papa</Label></div>
        </div>
      ) : (
        <div style={{ display: 'flex', justifyContent: 'center', paddingTop: 40 }}>
          {phone(ep === 'E1' ? <E1 /> : ep === 'E2' ? <E2 /> : ep === 'E3' ? <E3 /> : <E5 />, 1.5)}
        </div>
      )}
    </Ctx.Provider>
  );
};
const Label: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ marginTop: 18, fontFamily: '"Manrope"', fontWeight: 700, fontSize: 30, color: C.text }}>{children}</div>
);
