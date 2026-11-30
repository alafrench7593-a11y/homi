"""Captures RÉELLES de l'application HOMI (branche homi/fondations, version web, démo « /start/sample », données fictives).
Sortie : public/real/<EP>/NN.png (1170×2532) + public/real/taps.json ; robot Aura : public/real/BOT/<état>.png"""
import json, os, sys
from datetime import datetime, timedelta, timezone
from playwright.sync_api import sync_playwright

B = os.environ.get('NAV_URL', 'http://localhost:8081')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'public', 'real')
CHROME = '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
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
def has(pg, t): return pg.locator(f'[data-testid="{t}"]').filter(visible=True).count() > 0
def txt(pg, t, exact=False): return vis(pg.get_by_text(t, exact=exact))

class Shots:
    def __init__(self, pg, ep): self.pg, self.ep, self.n = pg, ep, 0; os.makedirs(os.path.join(OUT, ep), exist_ok=True); TAPS[ep] = []
    def shot(self, label):
        self.n += 1; f = f'{self.n:02d}.png'
        self.pg.screenshot(path=os.path.join(OUT, self.ep, f)); LOG.append(f'{self.ep}/{f} {label}')
    def tap(self, loc, wait=1300, label=''):
        loc.scroll_into_view_if_needed(); self.pg.wait_for_timeout(350)
        bb = loc.bounding_box(); self.shot('avant ' + label)
        TAPS[self.ep].append({'shot': self.n, 'x': round(bb['x'] + bb['width'] / 2), 'y': round(bb['y'] + bb['height'] / 2), 'label': label})
        loc.click(); self.pg.wait_for_timeout(wait)

SEED = """s => {
  const me = s.session.userId; const c = s.tables.children.find(x => x.first_name === 'Lina');
  c.first_name = 'Léo'; c.sex = 'male'; c.birth_date = '2026-08-03';
  const others = (s.tables.household_members || []).filter(m => m.household_id === c.household_id).map(m => m.user_id);
  s.tables.subscriptions = (s.tables.subscriptions || []).filter(x => !others.includes(x.user_id) && x.user_id !== me);
  for (const u of new Set([me, ...others])) s.tables.subscriptions.push({ id: 'sub-' + u, user_id: u, status: 'active', plan: 'premium', store: 'app_store', product_id: 'homi_premium_annual', period_type: 'annual', expires_at: '2027-12-31T00:00:00Z', will_renew: true, created_at: '2026-09-01T00:00:00Z' });
  s.tables.sleeps = (s.tables.sleeps || []).filter(x => x.child_id !== c.id);
  const add = (id, st, en, kind, w) => s.tables.sleeps.push({ id, child_id: c.id, household_id: c.household_id, started_at: st.toISOString(), ended_at: en ? en.toISOString() : null, kind, wakeups: w });
  for (let d = 14; d >= 1; d--) {
    const day = new Date('2026-12-03T00:00:00+01:00'); day.setDate(day.getDate() - d);
    const at = (h, m) => { const x = new Date(day); x.setHours(h, m, 0, 0); return x; };
    add('n1-' + d, at(8, 40 + (d % 3) * 5), at(9, 25 + (d % 3) * 5), 'nap', 0);
    add('n2-' + d, at(11, 50), at(13, 15 + (d % 2) * 10), 'nap', 0);
    add('n3-' + d, at(15, 40), at(16, 15), 'nap', 0);
    const ns = at(19, 40 + (d % 2) * 5); add('nn-' + d, ns, new Date(ns.getTime() + 665 * 60000), 'night', d <= 4 ? 5 - (d % 2) : 1 + (d % 2));
  }
  const today = (h, m) => { const x = new Date('2026-12-03T00:00:00+01:00'); x.setHours(h, m, 0, 0); return x; };
  add('t-n1', today(8, 40), today(9, 25), 'nap', 0); add('t-n2', today(10, 50), today(11, 55), 'nap', 0);
}"""

def session(p, hour, minute=0, extra=None):
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={'width': 390, 'height': 790}, device_scale_factor=3, locale='fr-FR', timezone_id='Europe/Paris')
    pg = ctx.new_page(); pg.clock.install(time=DAY + timedelta(hours=hour, minutes=minute))
    pg.on('pageerror', lambda e: LOG.append('PAGE ' + str(e)[:160]))
    pg.goto(B + '/welcome'); pg.wait_for_timeout(2500)
    pg.evaluate("() => location.assign('/start/sample')"); pg.wait_for_timeout(6000)
    mutate(pg, SEED)
    if extra: mutate(pg, extra)
    pg.reload(); pg.wait_for_timeout(3500)
    cid = demo(pg, "s => s.tables.children.find(c => c.first_name === 'Léo').id")
    return b, pg, cid

def go(pg, path, wait=3200): pg.goto(B + path); pg.wait_for_timeout(wait)
def tab(pg, name): return vis(pg.locator('[data-testid="sleep-tabs"]').get_by_text(name, exact=True))

def aura_ask(S, pg, q, wait=6000, shot_label='réponse'):
    go(pg, '/ask', 3500)
    if has(pg, 'aura-consent-accept'): S.tap(tid(pg, 'aura-consent-accept'), 1500, 'J’accepte')
    if has(pg, 'aura-intro-later'): tid(pg, 'aura-intro-later').click(); pg.wait_for_timeout(800)
    S.shot('Aura')
    inp = tid(pg, 'aura-input'); inp.click(); inp.fill(q); pg.wait_for_timeout(500); S.shot('question tapée')
    S.tap(tid(pg, 'aura-send'), wait, 'Envoyer')
    S.shot(shot_label)

def E1(p):
    b, pg, cid = session(p, 13, 5); S = Shots(pg, 'E1')
    go(pg, f'/sleep/{cid}', 3800); S.shot('sommeil')
    S.tap(tid(pg, 'sleep-asleep'), 900, "Mon enfant s'endort"); S.shot('toast sieste notée')
    pg.clock.fast_forward('33:00'); pg.wait_for_timeout(1500); S.shot('endormi depuis 33 min')
    S.tap(tid(pg, 'sleep-awake'), 900, 'Mon enfant se réveille'); S.shot('toast réveil noté')
    pg.evaluate('window.scrollTo(0,0)')
    S.tap(tab(pg, 'Tendances'), 1800, 'Tendances'); S.shot('tendances')
    if has(pg, 'sleep-weekly'): tid(pg, 'sleep-weekly').scroll_into_view_if_needed(); pg.wait_for_timeout(1000); S.shot('graphique')
    b.close()

def E2(p):
    b, pg, cid = session(p, 22, 41); S = Shots(pg, 'E2')
    go(pg, f'/sleep/{cid}', 3800); tab(pg, 'Tendances').click(); pg.wait_for_timeout(1800)
    if has(pg, 'sleep-weekly'): tid(pg, 'sleep-weekly').scroll_into_view_if_needed(); pg.wait_for_timeout(900)
    S.shot('tendances')
    c14 = pg.get_by_text('14 jours', exact=True).filter(visible=True)
    if c14.count(): S.tap(c14.first, 1500, '14 jours'); S.shot('14 jours')
    aura_ask(S, pg, 'Léo se réveille plus souvent la nuit depuis quelques jours')
    leo = pg.get_by_role('button', name='Léo', exact=True).filter(visible=True)
    if not leo.count(): leo = pg.get_by_text('Léo', exact=True).filter(visible=True)
    if leo.count(): S.tap(leo.last, 4000, 'Léo'); S.shot('réponse Léo')
    b.close()

def E3(p):
    night = "s => { const c = s.tables.children.find(x => x.first_name === 'Léo'); s.tables.sleeps.push({ id: 'tonight', child_id: c.id, household_id: c.household_id, started_at: '2026-12-02T19:45:00Z', ended_at: null, kind: 'night', wakeups: 0 }); }"
    b, pg, cid = session(p, 2, 14, night); S = Shots(pg, 'E3')
    go(pg, f'/sleep/{cid}', 3800); S.shot('nuit en cours')
    if has(pg, 'sleep-night-waking'): S.tap(tid(pg, 'sleep-night-waking'), 1000, 'Réveil pendant la nuit'); S.shot('réveil noté')
    pg.evaluate('window.scrollTo(0,0)')
    if has(pg, 'sleep-safety-link'): S.tap(tid(pg, 'sleep-safety-link'), 2500, 'Sécurité du sommeil'); S.shot('sécurité du sommeil')
    else:
        sec = pg.get_by_text('Sécurité', exact=True).filter(visible=True)
        if sec.count(): S.tap(sec.first, 2500, 'Sécurité'); S.shot('sécurité du sommeil')
    pg.mouse.wheel(0, 500); pg.wait_for_timeout(800); S.shot('sécurité (suite)')
    b.close()

def E4(p):
    b, pg, cid = session(p, 19, 0); S = Shots(pg, 'E4')
    me = demo(pg, "s => s.session.userId")
    other = demo(pg, f"s => {{ const c = s.tables.children.find(x => x.id === '{cid}'); const m = s.tables.household_members.find(x => x.household_id === c.household_id && x.user_id !== s.session.userId); return m ? m.user_id : null; }}")
    go(pg, '/family/nights', 3500); S.shot('maman : relais de nuit')
    save = vis(pg.get_by_role('button').filter(has_text='Enregistrer ce planning'))
    S.tap(save, 1000, 'Enregistrer ce planning')
    ok = pg.get_by_role('button', name='Enregistrer', exact=True).filter(visible=True)
    if ok.count(): S.tap(ok.last, 1300, 'Enregistrer (confirmation)')
    S.shot('maman : planning enregistré')
    go(pg, '/family/nights', 3200); S.shot('maman : nuits prévues')
    if other:
        mutate(pg, f"s => {{ s.session.userId = '{other}'; }}"); go(pg, '/family/nights', 3500); S.shot('coparent : relais de nuit')
        cf = pg.get_by_role('button').filter(has_text='Je confirme').filter(visible=True)
        if cf.count(): S.tap(cf.last, 1400, 'Je confirme'); S.shot('coparent : nuit confirmée')
        mutate(pg, f"s => {{ s.session.userId = '{me}'; }}"); go(pg, '/family/nights', 3500); S.shot('maman : nuit confirmée')
    else: LOG.append('E4 : aucun coparent dans la démo')
    b.close()

def E5(p):
    b, pg, cid = session(p, 13, 30); S = Shots(pg, 'E5')
    go(pg, f'/sleep/{cid}', 3800); S.shot('aujourd’hui')
    if has(pg, 'sleep-timeline'): tid(pg, 'sleep-timeline').scroll_into_view_if_needed(); pg.wait_for_timeout(900); S.shot('planning de la journée')
    pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(400)
    S.tap(tab(pg, 'Tendances'), 1800, 'Tendances'); S.shot('tendances')
    pg.evaluate('window.scrollTo(0,0)'); tab(pg, 'Aujourd’hui').click(); pg.wait_for_timeout(1500)
    for t in ['sleep-timeline', 'sleep-day-summary', 'sleep-next']:
        if has(pg, t): tid(pg, t).scroll_into_view_if_needed(); pg.wait_for_timeout(900); S.shot('journée : ' + t); break
    b.close()

def AURA(p):
    b, pg, cid = session(p, 14, 12); S = Shots(pg, 'AURA')
    aura_ask(S, pg, 'Léo a bu 120 ml à 14 h 10', 5000, 'action proposée')
    for t in ['aura-intent-save', 'aura-intent-go']:
        if has(pg, t): S.tap(tid(pg, t), 2000, 'Enregistrer'); S.shot('enregistré'); break
    b.close()

def BOT(p):
    b = p.chromium.launch(executable_path=CHROME)
    pg = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=4, locale='fr-FR').new_page()
    pg.goto(B + '/welcome'); pg.wait_for_timeout(2500); pg.evaluate("() => location.assign('/start/sample')"); pg.wait_for_timeout(6000)
    go(pg, '/dev/aura-bot', 4000); os.makedirs(os.path.join(OUT, 'BOT'), exist_ok=True)
    for lab in ['Repos', 'Coucou', 'Écoute', 'Réflexion', 'Réponse', 'Inquiétude']:
        el = pg.get_by_text(lab, exact=True).filter(visible=True)
        if not el.count(): LOG.append('BOT absent : ' + lab); continue
        card = el.first.locator('xpath=..'); card.scroll_into_view_if_needed(); pg.wait_for_timeout(700)
        card.screenshot(path=os.path.join(OUT, 'BOT', f'{lab}.png')); LOG.append('BOT ' + lab)
    b.close()

with sync_playwright() as p:
    for name, fn in [('E1', E1), ('E2', E2), ('E3', E3), ('E4', E4), ('E5', E5), ('AURA', AURA), ('BOT', BOT)]:
        if ONLY and name not in ONLY: continue
        try: fn(p)
        except Exception as e: LOG.append(f'ERREUR {name}: {str(e)[:300]}')
tp = os.path.join(OUT, 'taps.json')
old = json.load(open(tp)) if os.path.exists(tp) else {}
old.update(TAPS); json.dump(old, open(tp, 'w'), ensure_ascii=False, indent=1)
print('\n'.join(LOG))
