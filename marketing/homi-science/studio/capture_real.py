"""Captures RÉELLES de l'application HOMI (version web, mode « Découvrir sans compte », données fictives).
Prérequis : version web exportée et servie sur http://localhost:8081 (origine autorisée par défaut par les fonctions).
Sortie : public/real/<EP>/NN.png (1170×2532) + public/real/taps.json (centre des éléments pressés, en px CSS 390×844)."""
import json, os, sys
from datetime import datetime, timedelta, timezone
from playwright.sync_api import sync_playwright

B = os.environ.get('NAV_URL', 'http://localhost:8081')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public', 'real')
PARIS = timezone(timedelta(hours=1))
DAY = datetime(2026, 12, 3, tzinfo=PARIS)
TAPS, LOG = {}, []
ONLY = sys.argv[1:]

def mutate(pg, js):
    pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('toietmoi.demo.v1')); (" + js + ")(s); localStorage.setItem('toietmoi.demo.v1', JSON.stringify(s)); }")
def demo(pg, js):
    return pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('toietmoi.demo.v1')); return (" + js + ")(s); }")
def vis(loc): return loc.filter(visible=True).first
def tid(pg, t): return vis(pg.locator(f'[data-testid="{t}"]'))
def txt(pg, t, exact=False): return vis(pg.get_by_text(t, exact=exact))

class Shots:
    def __init__(self, pg, ep): self.pg, self.ep, self.n = pg, ep, 0; os.makedirs(os.path.join(OUT, ep), exist_ok=True); TAPS[ep] = []
    def shot(self, label):
        self.n += 1; f = f'{self.n:02d}.png'
        self.pg.screenshot(path=os.path.join(OUT, self.ep, f)); LOG.append(f'{self.ep}/{f} {label}')
    def tap(self, loc, wait=1300, label=''):
        loc.scroll_into_view_if_needed(); self.pg.wait_for_timeout(300)
        bb = loc.bounding_box(); self.shot('avant ' + label)
        TAPS[self.ep].append({'shot': self.n, 'x': round(bb['x'] + bb['width'] / 2), 'y': round(bb['y'] + bb['height'] / 2), 'label': label})
        loc.click(); self.pg.wait_for_timeout(wait)

SEED = """s => {
  const me = s.session.userId; const c = s.tables.children.find(x => x.first_name === 'Lina');
  c.first_name = 'Léo'; c.sex = 'male';
  const b = new Date('2026-08-03T10:00:00+02:00'); c.birth_date = b.toISOString().slice(0, 10);
  s.tables.subscriptions = (s.tables.subscriptions || []).filter(x => x.user_id !== me);
  s.tables.subscriptions = s.tables.subscriptions.filter(x => x.user_id !== 'papa-demo');
  s.tables.subscriptions.push({ id: 'sub-papa', user_id: 'papa-demo', status: 'active', plan: 'premium', store: 'app_store', product_id: 'aufildenous_premium_annual', period_type: 'annual', expires_at: '2027-12-31T00:00:00Z', will_renew: true, created_at: '2026-09-01T00:00:00Z' });
  s.tables.subscriptions.push({ id: 'sub-video', user_id: me, status: 'active', plan: 'premium', store: 'app_store', product_id: 'aufildenous_premium_annual', period_type: 'annual', expires_at: '2027-12-31T00:00:00Z', will_renew: true, created_at: '2026-09-01T00:00:00Z' });
  s.tables.household_members = (s.tables.household_members || []).filter(x => x.user_id !== 'papa-demo');
  s.tables.household_members.push({ household_id: c.household_id, user_id: 'papa-demo', role: 'coparent', joined_at: '2026-09-01T00:00:00Z' });
  s.tables.profiles = (s.tables.profiles || []).filter(x => x.id !== 'papa-demo');
  s.tables.profiles.push({ id: 'papa-demo', display_name: 'Papa', journeys: [], interests: [], locale: 'fr', timezone: 'Europe/Paris', onboarding_completed: true, home_shortcuts: ['bottle', 'diaper', 'sleep', 'question'], hide_weight_module: false, theme: 'system' });
  s.tables.sleeps = (s.tables.sleeps || []).filter(x => x.child_id !== c.id);
  const add = (id, st, en, kind, w) => s.tables.sleeps.push({ id, child_id: c.id, household_id: c.household_id, started_at: st.toISOString(), ended_at: en.toISOString(), kind, wakeups: w });
  for (let d = 14; d >= 1; d--) {
    const day = new Date('2026-12-03T00:00:00+01:00'); day.setDate(day.getDate() - d);
    const at = (h, m) => { const x = new Date(day); x.setHours(h, m, 0, 0); return x; };
    add('n1-' + d, at(8, 40 + (d % 3) * 5), at(9, 25 + (d % 3) * 5), 'nap', 0);
    add('n2-' + d, at(11, 50), at(13, 15 + (d % 2) * 10), 'nap', 0);
    add('n3-' + d, at(15, 40), at(16, 15), 'nap', 0);
    const nightStart = at(19, 40 + (d % 2) * 5); const nightEnd = new Date(nightStart.getTime() + (11 * 60 + 5) * 60000);
    add('nn-' + d, nightStart, nightEnd, 'night', d <= 4 ? 5 - (d % 2) : 1 + (d % 2));
  }
  const today = (h, m) => { const x = new Date('2026-12-03T00:00:00+01:00'); x.setHours(h, m, 0, 0); return x; };
  add('t-n1', today(8, 40), today(9, 25), 'nap', 0);
  add('t-n2', today(10, 50), today(11, 55), 'nap', 0);
}"""

def session(p, hour, minute=0):
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, locale='fr-FR', timezone_id='Europe/Paris')
    pg = ctx.new_page(); pg.clock.install(time=DAY + timedelta(hours=hour, minutes=minute))
    pg.on('pageerror', lambda e: LOG.append('PAGE ' + str(e)[:160]))
    pg.goto(B + '/welcome'); pg.wait_for_timeout(2500)
    txt(pg, 'Découvrir sans compte').click(); pg.wait_for_timeout(4500)
    pg.evaluate("""() => { const raw = localStorage.getItem('toietmoi.ui'); const v = raw ? JSON.parse(raw) : { state: {}, version: 0 };
      v.state = { ...(v.state || {}), simpleMode: false }; localStorage.setItem('toietmoi.ui', JSON.stringify(v)); }""")
    mutate(pg, SEED); pg.reload(); pg.wait_for_timeout(3500)
    cid = demo(pg, "s => s.tables.children.find(c => c.first_name === 'Léo').id")
    return b, pg, cid

def go(pg, path, wait=3000): pg.goto(B + path); pg.wait_for_timeout(wait)
def tab(pg, name): return vis(pg.locator('[data-testid="sleep-tabs"]').get_by_text(name, exact=True))

def ask_local(S, pg, q):
    go(pg, '/assistant/local'); S.shot('assistant vide')
    inp = tid(pg, 'local-input'); inp.click(); inp.fill(q); pg.wait_for_timeout(400); S.shot('question tapée')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    if pg.locator('[data-testid="local-answer"]').filter(visible=True).count() == 0:
        btn = pg.get_by_role('button').filter(has_text='Envoyer');
        if btn.count(): btn.first.click(); pg.wait_for_timeout(2500)
    S.shot('réponse')

def E1(p):
    b, pg, cid = session(p, 13, 5); S = Shots(pg, 'E1')
    go(pg, f'/sleep/{cid}', 3500)
    S.tap(tid(pg, 'sleep-asleep'), 900, "Mon enfant s'endort"); S.shot('toast sieste notée')
    pg.clock.fast_forward('33:00'); pg.wait_for_timeout(1500); S.shot('endormi depuis 33 min')
    S.tap(tid(pg, 'sleep-awake'), 900, 'Mon enfant se réveille'); S.shot('toast réveil noté')
    S.tap(tab(pg, 'Tendances'), 1800, 'Tendances'); S.shot('tendances')
    w = pg.locator('[data-testid="sleep-weekly"]').filter(visible=True)
    if w.count(): w.first.scroll_into_view_if_needed(); pg.wait_for_timeout(1200); S.shot('graphique 7 jours')
    b.close()

def E2(p):
    b, pg, cid = session(p, 22, 41); S = Shots(pg, 'E2')
    go(pg, f'/sleep/{cid}', 3500); tab(pg, 'Tendances').click(); pg.wait_for_timeout(1800)
    w = pg.locator('[data-testid="sleep-weekly"]').filter(visible=True)
    if w.count(): w.first.scroll_into_view_if_needed(); pg.wait_for_timeout(1000)
    S.shot('vue 7 jours')
    c14 = txt(pg, '14 jours', True)
    if c14.count(): S.tap(c14, 1500, '14 jours'); S.shot('vue 14 jours')
    ask_local(S, pg, 'Bébé se réveille plus souvent la nuit')
    b.close()

def E3(p):
    b, pg, cid = session(p, 2, 14); S = Shots(pg, 'E3')
    mutate(pg, f"""s => {{ const c = s.tables.children.find(x => x.id === '{cid}'); s.tables.sleeps.push({{ id: 'tonight', child_id: c.id, household_id: c.household_id, started_at: '2026-12-02T19:45:00Z', ended_at: null, kind: 'night', wakeups: 0 }}); }}""")
    go(pg, f'/sleep/{cid}', 3500); S.shot('nuit en cours')
    btn = txt(pg, 'Réveil pendant la nuit')
    if btn.count(): S.tap(btn, 900, 'Réveil pendant la nuit'); S.shot('réveil noté')
    ask_local(S, pg, 'Coucher bébé en sécurité')
    b.close()

def E4(p):
    b, pg, cid = session(p, 19, 0); S = Shots(pg, 'E4')
    me = demo(pg, "s => s.session.userId")
    go(pg, '/family/nights', 3500)
    pr = txt(pg, 'Préparer un planning')
    if pr.count(): pr.scroll_into_view_if_needed(); pg.wait_for_timeout(700); S.shot('maman : préparer un planning')
    save = vis(pg.get_by_role('button').filter(has_text='Enregistrer ce planning'))
    S.tap(save, 900, 'Enregistrer ce planning')
    ok = pg.get_by_role('button', name='Enregistrer', exact=True).filter(visible=True)
    if ok.count(): S.tap(ok.last, 1200, 'Enregistrer (confirmation)')
    S.shot('maman : planning enregistré')
    go(pg, '/family/nights', 3000); S.shot('maman : nuits prévues')
    # même foyer, téléphone de papa (session du coparent)
    mutate(pg, "s => { s.session.userId = 'papa-demo'; }"); go(pg, '/family/nights', 3500); S.shot('papa : relais de nuit')
    cf = vis(pg.get_by_role('button').filter(has_text='Je confirme ma prochaine nuit'))
    if cf.count(): S.tap(cf, 1300, 'Je confirme ma prochaine nuit'); S.shot('papa : nuit confirmée')
    go(pg, f'/bottle/{cid}', 3500); S.shot('papa : biberon')
    nb = vis(pg.get_by_role('button').filter(has_text='Noter'))
    if nb.count():
        S.tap(nb, 1500, 'Noter le biberon'); S.shot('papa : formulaire biberon')
        sv = vis(pg.get_by_role('button').filter(has_text='Enregistrer pour'))
        if sv.count(): S.tap(sv, 1500, 'Enregistrer pour Léo'); S.shot('papa : biberon enregistré')
    mutate(pg, f"s => {{ s.session.userId = '{me}'; }}"); go(pg, '/family/nights', 3500); S.shot('maman : nuit de papa confirmée')
    b.close()

def E5(p):
    b, pg, cid = session(p, 13, 30); S = Shots(pg, 'E5')
    go(pg, f'/sleep/{cid}', 3500); S.shot('aujourd’hui')
    for t in ['Planning de la journée']:
        l = txt(pg, t)
        if l.count(): l.scroll_into_view_if_needed(); pg.wait_for_timeout(900); S.shot('planning de la journée')
    pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(400)
    S.tap(tab(pg, 'Tendances'), 1800, 'Tendances'); S.shot('moyennes 7 jours')
    ask_local(S, pg, 'Routine du soir')
    b.close()

def AURA(p):
    b, pg, cid = session(p, 14, 12); S = Shots(pg, 'AURA')
    go(pg, '/', 3500)
    card = pg.locator('[data-testid="home-ai-open"]').filter(visible=True)
    if card.count(): card.first.scroll_into_view_if_needed(); pg.wait_for_timeout(800); S.shot('carte Mon assistant IA')
    go(pg, '/track', 3500)
    sel = vis(pg.get_by_text('Ma grossesse', exact=True))
    if sel.count(): sel.click(); pg.wait_for_timeout(1200); S.shot('choix du profil')
    noe = pg.get_by_text('Léo', exact=True).filter(visible=True)
    if noe.count(): S.tap(noe.last, 2200, 'Léo')
    S.shot('suivi Noé')
    op = tid(pg, 'quick-open')
    if op.count(): S.tap(op, 900, 'Saisie vocale ou en une phrase')
    t = tid(pg, 'quick-text'); t.click(); t.fill('Léo a bu 120 ml à 14 h 10'); pg.wait_for_timeout(400); S.shot('phrase')
    S.tap(tid(pg, 'quick-parse'), 1500, 'Analyser'); S.shot('résultat')
    cf = vis(pg.get_by_role('button').filter(has_text='Vérifier et enregistrer'))
    if cf.count(): S.tap(cf, 2200, 'Vérifier et enregistrer'); S.shot('formulaire pré-rempli')
    sv = vis(pg.get_by_role('button').filter(has_text='Enregistrer pour'))
    if sv.count(): S.tap(sv, 1600, 'Enregistrer pour Léo'); S.shot('enregistré')
    b.close()

with sync_playwright() as p:
    for name, fn in [('E1', E1), ('E2', E2), ('E3', E3), ('E4', E4), ('E5', E5), ('AURA', AURA)]:
        if ONLY and name not in ONLY: continue
        try: fn(p)
        except Exception as e: LOG.append(f'ERREUR {name}: {str(e)[:300]}')
old = json.load(open(os.path.join(OUT, 'taps.json'))) if os.path.exists(os.path.join(OUT, 'taps.json')) else {}
old.update(TAPS); json.dump(old, open(os.path.join(OUT, 'taps.json'), 'w'), ensure_ascii=False, indent=1)
print('\n'.join(LOG))
