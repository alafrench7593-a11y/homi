"""HOMI — Épisode 01 « Elle a préparé sa valise pendant qu'il dormait. »

python3 ep01.py frames <shot> <t>   -> image test
python3 ep01.py render [shots...]   -> MP4 par plan (FINAL + CLEAN)
python3 ep01.py audio               -> pistes + mix
python3 ep01.py assemble            -> concat + mux
"""
import sys, os, math, json, random, subprocess
from functools import lru_cache
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
for d in ('animation_engine', 'rigs', 'environments'): sys.path.insert(0, os.path.join(ROOT, d))
from engine import *
from characters import *
from sets import *
import numpy as np

HS = os.path.dirname(ROOT)
VO = os.path.join(ROOT, 'audio', 'vo'); OUT = os.path.join(ROOT, 'renders', 'EP01'); EPD = os.path.dirname(os.path.abspath(__file__))
REAL = os.path.join(HS, 'studio', 'public', 'real', 'LAUNCH')
SR = 48000

# ================================================================ texte et calage des voix
TEXT = {
 'N1': "À trois heures dix-sept du matin, Léa prépare sa valise.",
 'N2': "Son mari dort. Il ne sait pas encore pourquoi elle part.",
 'L1': "Même maintenant…",
 'N3': "Depuis six mois, elle se réveille presque toutes les nuits.",
 'N4': "Les biberons. Les rendez-vous. Les courses. Le linge. Les nuits.",
 'N5': "Et surtout, penser à tout… tout le temps.",
 'T1': "Mais je t'aide, moi !",
 'L2': "Tu m'aides quand je te le demande.",
 'T2': "Bah… fallait juste me demander !",
 'L3': "Je ne veux pas être ta mère pour que tu sois un père.",
 'T3': "Léa… qu'est-ce que tu fais ?",
 'L4': "Je suis fatiguée de devoir penser pour deux.",
 'T4': "Je ne savais pas que tu le vivais comme ça.",
 'L5': "Parce que tu ne me l'as jamais demandé.",
 'N6': "Ce matin-là, ils n'ont pas tout réglé.",
 'N7': "Mais ils ont commencé à rendre visible ce que Léa portait seule.",
 'T5': "Cette fois, je m'en occupe. Sans que tu me le rappelles.",
 'N8': "Elle ne voulait pas seulement qu'il l'aide.",
 'N9': "Elle voulait qu'ils soient deux à porter leur famille.",
 'N10': "Et chez vous, qui pense à tout ?",
}
START = dict(N1=0.55, N2=4.5, L1=13.6, N3=15.2, N4=20.8, N5=25.6, T1=32.2, L2=33.9, T2=36.0, L3=40.3, T3=50.6, L4=52.7,
             T4=55.8, L5=58.5, N6=61.5, N7=64.3, T5=71.7, N8=77.0, N9=80.4, N10=84.0)
SPEAKER = lambda k: {'N': 'narr', 'L': 'lea', 'T': 'thomas'}[k[0]]
TOTAL = 91.0


def load_mp3(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


@lru_cache(None)
def analysis():
    """énergie (100 Hz) + calage mot à mot sur les zones voisées (pas de Whisper disponible)."""
    out = {}
    for k, txt in TEXT.items():
        x = load_mp3(os.path.join(VO, k + '.mp3')); hop = SR // 100
        rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
        env = rms / (rms.max() + 1e-9); voiced = env > 0.08
        # bouche close sur les silences de moins de 60 ms ignorée
        idx = np.where(voiced)[0]; t0, t1 = (idx[0] / 100, idx[-1] / 100) if len(idx) else (0, len(x) / SR)
        vt = [i / 100 for i in range(len(voiced)) if voiced[i]]
        words = txt.replace('…', '… ').split(); lens = [len(w.strip(".,!?…")) + 1 for w in words]; tot = sum(lens)
        wt = []; acc = 0
        for w, l in zip(words, lens):
            a = vt[int(acc / tot * (len(vt) - 1))]; acc += l; b = vt[int(acc / tot * (len(vt) - 1))]
            wt.append(dict(w=w, s=round(START[k] + a, 3), e=round(START[k] + b + 0.01, 3)))
        out[k] = dict(env=env.tolist(), words=wt, dur=len(x) / SR, t0=t0, t1=t1)
    return out


LETTER_VIS = [('ou', 'U'), ('au', 'O'), ('eau', 'O'), ('on', 'O'), ('an', 'A'), ('en', 'A')]


def letter_vis(ch):
    ch = ch.lower()
    if ch in 'mbp': return 'M'
    if ch in 'aàâ': return 'A'
    if ch in 'oôu': return 'O'
    if ch in 'eéèêiîy': return 'E'
    if ch in 'fv': return 'F'
    if ch in 'stdnlrzcçjgkqx': return 'S'
    return 'E'


def vis_at(who, tg):
    """visème du personnage à l'instant global tg (None s'il ne parle pas)."""
    A = analysis()
    for k in TEXT:
        if SPEAKER(k) != who: continue
        s = START[k]; d = A[k]['dur']
        if not (s <= tg < s + d): continue
        i = int((tg - s) * 100); env = A[k]['env']; e = env[i] if i < len(env) else 0
        if e < 0.08: return 'M' if e > 0.03 else 'rest'
        for w in A[k]['words']:
            if w['s'] <= tg < w['e']:
                word = w['w'].strip(".,!?…'"); f = (tg - w['s']) / max(0.05, w['e'] - w['s'])
                ch = word[min(len(word) - 1, int(f * len(word)))] if word else 'e'
                v = letter_vis(ch)
                if who == 'lea' and k == 'L1': v = 'whisper'
                if e < 0.25 and v == 'A': v = 'E'
                return v
        return 'S'
    return None


def speaking(who, tg):
    return vis_at(who, tg) not in (None, 'rest')


# ================================================================ sous-titres (1 à 3 mots, jamais avant la parole)
@lru_cache(None)
def chunks():
    out = []
    for k in TEXT:
        ws = analysis()[k]['words']; cur = []
        for w in ws:
            cur.append(w)
            end = w['w'][-1] in '.,!?…' or len(cur) == 3 or (len(cur) == 2 and len(cur[0]['w']) + len(w['w']) > 14)
            if end:
                out.append(dict(text=' '.join(x['w'] for x in cur).rstrip(','), s=cur[0]['s'], e=cur[-1]['e'] + 0.12, key=k)); cur = []
        if cur: out.append(dict(text=' '.join(x['w'] for x in cur), s=cur[0]['s'], e=cur[-1]['e'] + 0.12, key=k))
    for i in range(len(out) - 1):  # pas de chevauchement
        if out[i]['e'] > out[i + 1]['s']: out[i]['e'] = out[i + 1]['s']
    return out


def caption_at(tg):
    for c in chunks():
        if c['s'] <= tg < c['e']: return c['text'], int((tg - c['s']) * FPS)
    return None, 0


# ================================================================ jeu d'acteur
def blink_at(t, seed):
    ph = (t + seed * 0.913) % 3.7
    return ph < 0.11


def micro(e, t, seed, amt=1.0):
    """micro-expressions : variation toutes les 0,3–0,8 s"""
    nz = vnoise(seed, 64); e = dict(e)
    e['brow_in'] += 2.2 * amt * smooth_noise(nz, t * 1.9)
    e['smile'] += 0.08 * amt * smooth_noise(nz, 20 + t * 1.6)
    e['raise'] += 1.5 * amt * smooth_noise(nz, 40 + t * 1.4)
    return e


def lerp(a, b, k): return a + (b - a) * k


def P(**kw):
    d = dict(x=540, y=1100, scale=1.0, tilt=0, yaw=0, gaze=(0, 0), vis='rest', blink=False, breathe=0, light=-1)
    d.update(kw); return d


def act(who, base, t, tg, seed, e, amt=1.0, talk_bob=True):
    v = vis_at(who, tg)
    base['expr'] = micro(e, t, seed, amt)
    base['vis'] = v or 'rest'
    base['blink'] = blink_at(t, seed) and base['expr']['lid'] > 0.1
    base['breathe'] = math.sin(t * 2 * math.pi / 3.6)
    if v and v != 'rest' and talk_bob:
        base['tilt'] = base.get('tilt', 0) + 1.6 * math.sin(tg * 5.3)
    base['tilt'] = base.get('tilt', 0) + 0.8 * math.sin(t * 1.3 + seed)
    return base


# ================================================================ calques (mémo par processus)
_LC = {}


def layer(name, fn, bounds=(-400, -300, 1500, 2300), scale=1.0, blur=0, depth=1.0):
    key = (name, bounds, scale, blur, depth)
    if key not in _LC: _LC[key] = Layer(fn, bounds, scale, blur, depth)
    return _LC[key]


def comp(layers, cam, t, chars=None, after=None):
    """layers : liste de Layer ou 'chars' ; renvoie RGBA 1080x1920"""
    cp = cam.at(*t) if isinstance(t, tuple) else cam
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    for L in layers:
        if L == 'chars':
            if chars:
                pen = Pen(W, H, SS, M=Camera.matrix(*cp)); chars(pen); img.alpha_composite(pen.out())
        elif callable(L):
            pen = Pen(W, H, SS, M=Camera.matrix(*cp)); L(pen); img.alpha_composite(pen.out())
        else:
            img.alpha_composite(L.render(cp))
    return img


# ---------------------------------------------------------------- jeux de calques réutilisés
def BED(L='night', blur=0, clock='03:17', suit=True, cs=1.0):
    suit = suit and blur < 5
    bb = (-700, -100, 1500, 2100)
    return [layer('bf' + L, bedroom_far(L), bb, 0.8, blur + 1, 0.55), layer('bb' + L, bedroom_back(L), bb, 0.8, blur, 0.8),
            layer('bm' + L, bedroom_mid(L), bb, 1.0, blur, 1.0), layer('bc' + clock + L, bedroom_clock(L, clock), (1040, 970, 1330, 1140), 3.0 * cs, blur, 1.0),
            'chars', layer('bfg' + L + str(suit), bedroom_fg(L, suit), (0, 1380, 560, 1820), 1.6, 0, 1.15)]


def KIT(L='warm', blur=0, table=False):
    bb = (-400, -200, 1500, 2200)
    ls = [layer('kf' + L, kitchen_far(L), bb, 0.8, blur + 1, 0.6), layer('kb' + L + str(table), kitchen_back(L, table), bb, 0.9, blur, 0.85), 'chars',
          layer('km' + L + str(table), kitchen_mid(L, table), bb, 1.0, max(0, blur - 2), 1.0)]
    if table: ls.insert(3, layer('kt' + L, table_props(L), (0, 1250, 1100, 1650), 1.6, 0, 1.0))
    if L == 'day': ls.append(layer('ksh', kitchen_fg(L), bb, 0.5, 8, 1.05))
    return ls


def LIV(blur=0):
    bb = (-500, -200, 1700, 2200)
    return [layer('lf', living_far(), bb, 0.8, blur + 1, 0.6), layer('lm', living_mid(), bb, 1.0, blur, 0.9), 'chars', layer('lfg', living_fg(), bb, 1.0, 0, 1.1)]


# ================================================================ PLANS
SHOTS = []


def shot(name, t0, t1, desc, kind='MS', whip=False, warmth=1.0):
    def deco(fn):
        SHOTS.append(dict(name=name, t0=t0, t1=t1, desc=desc, fn=fn, kind=kind, whip=whip, warmth=warmth)); return fn
    return deco


LEA_N = expr('fatigue'); NIGHT = 'night'


def lea_bed_pose(t, tg, s=0.5, x=330, y=1236, e=None, **kw):
    p = P(**{**dict(x=x, y=y, scale=s, yaw=0.35, gaze=(0.4, 0.2), legs='sit', armL=dict(a1=-8, a2=18, hand='relaxed'), armR=dict(a1=10, a2=-24, hand='relaxed')), **kw})
    return act('lea', p, t, tg, 11, e or LEA_N)


def thomas_sleep(pen, t, tg, eyes='closed', x=730, y=972, s=0.44, e=None, vis=None):
    pen.push(M_t(x, y + math.sin(t * 2 * math.pi / 4.2) * 2), M_s(s))
    sleeping_head(pen, 'thomas', eyes, t, NIGHT, 900, vis or (vis_at('thomas', tg) or 'rest'), e)
    pen.pop()
    duv = (58, 74, 160)
    pen.shape([(560, 1010), (760, 1000), (1060, 1006), (1066, 1090), (560, 1090)], duv, 4.6, 960 + int(t * 0))
    pen.line([(600, 1040), (700, 1060), (820, 1050)], 2.2, 961, INK, 160)


# ---------------------------------------------------------------- SCÈNE 1 — LA VALISE
@shot('01_noir', 0.0, 0.4, "Noir. Fermeture éclair qui claque.", 'BLACK')
def s01(t, tg, u):
    return Image.new('RGBA', (W, H), (8, 6, 10, 255))


@shot('02_reveil', 0.4, 2.3, "Insert réveil 03:17, lueur saumon, chambre cobalt. Poussée lente.", 'INSERT')
def s02(t, tg, u):
    cam = Camera((1185, 1060, 3.4), (1185, 1056, 3.9), drift=1.2, seed=2)
    return comp(BED(blur=0), cam, (u, t), lambda pen: None)


@shot('03_zip', 2.3, 4.2, "TGP : main tremblante de Léa tire le curseur de la valise.", 'ECU')
def s03(t, tg, u):
    def draw(pen):
        body = lit((214, 120, 92), NIGHT)
        pen.poly([(-900, -900), (2000, -900), (2000, 2900), (-900, 2900)], body)
        pen.clipped([(-900, -900), (2000, -900), (2000, 2900), (-900, 2900)], [(-900, 1300), (2000, 900), (2000, 2900), (-900, 2900)], shd((214, 120, 92), NIGHT) + (200,))
        for i in range(-6, 12): pen.line([(i * 180, -200), (i * 180 + 400, 2400)], 1.6, 300 + i, mix(body, INK, 0.5), 90)
        # rail de fermeture + dents
        a0, a1 = (-200, 1260), (1300, 700)
        k = 0.15 + 0.62 * ease(u * 1.15)
        zx, zy = a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k
        pen.line([a0, a1], 26, 310, lit((40, 36, 46), NIGHT), 255, taper=(0, 0), wobble=0.3)
        n = 60
        for i in range(n):
            f = i / n; x, y = a0[0] + (a1[0] - a0[0]) * f, a0[1] + (a1[1] - a0[1]) * f
            if f > k: pen.line([(x - 6, y - 16), (x + 6, y + 14)], 3, 320 + i, (190, 186, 196), 220, taper=(0.2, 0.2))
            else: pen.line([(x - 9, y - 4), (x + 9, y + 4)], 4, 320 + i, (200, 196, 206), 255, taper=(0.1, 0.1))
        pen.shape([(zx - 40, zy - 26), (zx + 44, zy - 50), (zx + 62, zy + 6), (zx - 22, zy + 30)], (196, 196, 206), 4, 330)
        pen.shape([(zx + 30, zy - 10), (zx + 110, zy + 90), (zx + 86, zy + 120), (zx + 8, zy + 18)], (176, 176, 186), 4, 331)
        pen.push(M_t(zx + 70, zy + 70), M_r(math.radians(-150)), M_s(2.6))
        draw_hand(pen, 'lea', 'grip', NIGHT, 340, s=1, tremble=1.0, t=tg)
        pen.pop()
        pen.push(M_t(zx + 210, zy + 300), M_r(math.radians(-120)))
        limb(pen, (0, 0), (0, -900), 120, 140, lit(CHARS['lea']['cloth'], NIGHT), 350)
        pen.pop()
    cam = Camera((540, 960, 1.0), (600, 900, 1.08), drift=2, seed=3, shake=1.5)
    return comp(['chars'], cam, (u, t), draw)


@shot('04_large', 4.2, 6.6, "Plan large : Léa assise au bord du lit, valise fermée, Thomas dort.", 'WIDE')
def s04(t, tg, u):
    def draw(pen):
        thomas_sleep(pen, t, tg)
        person(pen, 'lea', lea_bed_pose(t, tg, tilt=-6), t, NIGHT, 10)
    cam = Camera((560, 1180, 0.92), (600, 1180, 0.98), drift=3, seed=4)
    return comp(BED(), cam, (u, t), draw)


@shot('05_yeux', 6.6, 8.8, "GP : visage de Léa, yeux humides. Poussée vers les yeux.", 'CU')
def s05(t, tg, u):
    def draw(pen):
        person(pen, 'lea', act('lea', P(x=420, y=1240, scale=1.0, yaw=0.3, gaze=(0.6, 0.1), armL=None, armR=None), t, tg, 12, expr('grief'), 0.6), t, NIGHT, 10)
    cam = Camera((440, 1080, 1.55), (430, 1040, 1.95), drift=2, seed=5)
    return comp(BED(blur=7), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 2 — LA NUIT
def crib_baby(pen, t, state='cry'):
    pen.push(M_t(-320, 1290), M_s(1.1)); baby(pen, state, t, NIGHT, 700); pen.pop()
    crib(pen, -600, 980, 560, 560, NIGHT, 46)


@shot('06_berceau', 8.8, 10.2, "Insert berceau : Noé pleure, bras qui s'agitent.", 'INSERT', whip=True)
def s06(t, tg, u):
    cam = Camera((-320, 1270, 2.0), (-320, 1250, 2.25), drift=3, seed=6, shake=2)
    return comp(BED(blur=2), cam, (u, t), lambda pen: crib_baby(pen, t))


@shot('07_fige', 10.2, 11.8, "GP Léa se fige, regard qui glisse vers le berceau.", 'CU')
def s07(t, tg, u):
    g = lerp(0.6, -1.0, spring(t * 1.6, 9, 6))
    def draw(pen):
        person(pen, 'lea', act('lea', P(x=420, y=1240, yaw=lerp(0.3, -0.25, ease(t * 1.4)), gaze=(g, 0)), t, tg, 12, expr('fear')), t, NIGHT, 10)
    cam = Camera((430, 1060, 1.7), (420, 1060, 1.78), drift=2, seed=7)
    return comp(BED(blur=7), cam, (u, t), draw)


@shot('08_dort', 11.8, 13.4, "PR : Thomas dort profondément, respiration lente.", 'MS')
def s08(t, tg, u):
    cam = Camera((760, 1000, 2.0), (740, 1000, 2.1), drift=2, seed=8)
    return comp(BED(blur=1), cam, (u, t), lambda pen: thomas_sleep(pen, t, tg))


@shot('09_murmure', 13.4, 15.0, "GP Léa : « Même maintenant… » (murmure)", 'CU')
def s09(t, tg, u):
    def draw(pen):
        person(pen, 'lea', act('lea', P(x=420, y=1240, yaw=0.45, gaze=(0.9, 0.2), tilt=-4), t, tg, 13, expr('grief', tear=1)), t, NIGHT, 10)
    cam = Camera((470, 1060, 1.9), (470, 1050, 2.05), drift=1.5, seed=9)
    return comp(BED(blur=8), cam, (u, t), draw)


def lea_hold(t, tg, state, x, y, s, e, seed=14, rock=0.0, **kw):
    r = math.sin(t * 2.2) * rock
    p = P(**{**dict(x=x, y=y, scale=s, yaw=0.15, gaze=(0.2, 0.9), tilt=-8 + r * 3, rot=r * 2, legs='stand',
          baby=dict(x=-6, y=190, rot=-66 + r * 6, s=1.12, state=state),
          armL=dict(a1=12, a2=78, hand='hold', rot=-20), armR=dict(a1=-14, a2=-70, hand='hold', rot=20)), **kw})
    return act('lea', p, t, tg, seed, e)


@shot('10_prend', 15.0, 17.6, "PM : Léa prend Noé dans ses bras (pose qui se cale avec rebond).", 'MS')
def s10(t, tg, u):
    k = spring(t * 1.5, 8, 5)
    def draw(pen):
        person(pen, 'lea', lea_hold(t, tg, 'cry' if t < 1.4 else 'awake', -120, lerp(1300, 1180, k), 0.72, expr('fatigue')), t, NIGHT, 10)
    cam = Camera((-140, 1260, 1.25), (-120, 1240, 1.32), drift=3, seed=10)
    return comp(BED(blur=3), cam, (u, t), draw)


@shot('11_berce', 17.6, 20.4, "Plan d'ensemble : Léa berce Noé devant la fenêtre, clair de lune.", 'WIDE')
def s11(t, tg, u):
    def draw(pen):
        person(pen, 'lea', lea_hold(t, tg, 'sleep', 520, 1060, 0.62, expr('fatigue', lid=0.5), rock=1.0), t, NIGHT, 10)
    cam = Camera((540, 980, 0.95), (560, 960, 1.02), drift=3, seed=11)
    return comp(BED(), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 3 — LE TRAVAIL INVISIBLE
def n4_cuts():
    ws = analysis()['N4']['words']  # 'Les biberons.' 'Les rendez-vous.' 'Les courses.' 'Le linge.' 'Les nuits.'
    return [ws[0]['s'], ws[2]['s'], ws[4]['s'], ws[6]['s'], ws[8]['s'], ws[-1]['e']]


def _cut(i):
    c = n4_cuts(); return (20.4 if i == 0 else round(c[i] - 0.05, 2)), round(c[i + 1] - 0.05, 2) if i < 4 else 25.6


@shot('12_biberons', *_cut(0), "Flash matin : trois biberons sur le plan de travail, la main de Léa en saisit un.", 'INSERT', whip=True, warmth=0.6)
def s12(t, tg, u):
    def draw(pen):
        pen.push(M_t(-150, 1200 - 60 * ease(t * 2)), M_r(math.radians(-170)))
        draw_hand(pen, 'lea', 'grip', 'day', 400); pen.pop()
        pen.push(M_t(-150, 1250 - 60 * ease(t * 2)), M_r(math.radians(10)))
        limb(pen, (0, 0), (60, 600), 52, 64, lit(CHARS['lea']['cloth'], 'day'), 401); pen.pop()
    cam = Camera((-170, 1050, 2.6), (-160, 1040, 2.8), drift=2, seed=12)
    return comp(KIT('day'), cam, (u, t), draw)


@shot('13_rdv', *_cut(1), "Flash après-midi : calendrier mural, « Pédiatre 10 h » entouré.", 'INSERT', warmth=0.6)
def s13(t, tg, u):
    def bg(pen):
        pen.poly(rect(-900, -900, 2000, 2900), lit((214, 206, 190), 'day'))
        wall_marks(pen, -900, -900, 2000, 2900, 80, 410)
        pen.shape(rect(160, 420, 920, 1500), (250, 248, 242), 4.4, 411, smooth=False)
        pen.shape(rect(160, 420, 920, 600), lit(PAL['salmon'], 'day'), 4.4, 412, smooth=False)
        pen.text(240, 470, 'NOVEMBRE', 64, (250, 248, 242))
        for i in range(6): pen.line([(180, 640 + i * 140), (900, 640 + i * 140)], 1.6, 413 + i, INK, 140, taper=(0.02, 0.02))
        for j in range(1, 7): pen.line([(160 + j * 108, 620), (160 + j * 108, 1480)], 1.6, 420 + j, INK, 140, taper=(0.02, 0.02))
        n = 1
        for i in range(6):
            for j in range(7):
                if n <= 30: pen.text(172 + j * 108, 648 + i * 140, str(n), 26, (60, 50, 60)); n += 1
        pen.text(392, 838, 'Pédiatre', 22, (200, 60, 50)); pen.text(392, 866, '10 h', 22, (200, 60, 50))
    def draw(pen):
        k = min(1, t / 0.6)
        pts = ellipse_pts(430, 862, 70, 52, 30, -1.2, -1.2 + 2 * math.pi * k)
        if len(pts) > 2: pen.line(pts, 6, 430, (210, 50, 40), 255, taper=(0.1, 0.3))
    cam = Camera((520, 900, 1.3), (480, 880, 1.45), drift=2, seed=13)
    return comp([layer('cal', bg, (-200, 200, 1300, 1700), 1.6)], cam, (u, t), draw) if False else comp([layer('cal', bg, (-200, 200, 1300, 1700), 1.6), 'chars'], cam, (u, t), draw)


@shot('14_courses', *_cut(2), "Flash soir : sac de courses, liste à la main.", 'INSERT', warmth=0.9)
def s14(t, tg, u):
    def draw(pen):
        pen.poly(rect(-900, -900, 2000, 2900), lit((196, 150, 120), 'warm'))
        wood_grain(pen, -300, 1300, 1400, 2200, 440, INK_FINE, 90, 40)
        pen.shape([(260, 900), (820, 900), (860, 1500), (220, 1500)], lit((222, 190, 140), 'warm'), 5, 441, smooth=False)
        for i in range(5): pen.line([(300 + i * 110, 920), (290 + i * 115, 1480)], 1.5, 442 + i, INK_FINE, 90)
        pen.shape([(560, 560), (620, 540), (660, 940), (600, 950)], lit((238, 196, 120), 'warm'), 4, 450)  # baguette
        for i in range(4): pen.line([(580, 620 + i * 80), (630, 600 + i * 80)], 2, 451 + i, INK, 200)
        pen.shape([(330, 700), (380, 690), (420, 930), (360, 940)], lit((120, 170, 110), 'warm'), 4, 455)  # poireau
        pen.shape([(330, 700), (300, 600), (350, 640), (380, 590), (380, 690)], lit((70, 130, 80), 'warm'), 3.6, 456)
        pen.shape(rect(680, 720, 800, 940), lit((246, 246, 240), 'warm'), 4, 457, smooth=False)  # brique de lait
        pen.text(690, 780, 'LAIT', 30, (60, 90, 170))
        sw = math.sin(t * 3) * 3
        pen.push(M_t(170 + sw, 1180), M_r(math.radians(-8)))
        pen.shape(rect(-120, -220, 180, 200), (252, 250, 244), 3.6, 460, smooth=False)
        for i, w in enumerate(['couches T3', 'lait 2e âge', 'compotes', 'lingettes']):
            pen.text(-100, -190 + i * 52, '– ' + w, 26, (40, 40, 80))
        pen.pop()
        pen.push(M_t(220 + sw, 1400), M_r(math.radians(170))); draw_hand(pen, 'lea', 'grip', 'warm', 462); pen.pop()
    cam = Camera((520, 1040, 1.0), (540, 1020, 1.08), drift=2, seed=14)
    return comp(['chars'], cam, (u, t), draw)


@shot('15_linge', *_cut(3), "Flash nuit : Léa plie un petit body, pile de linge.", 'INSERT', warmth=0.4)
def s15(t, tg, u):
    def draw(pen):
        pen.poly(rect(-900, -900, 2000, 2900), lit((110, 120, 190), NIGHT))
        cols = [PAL['cream'], PAL['lavender'], (150, 200, 230), PAL['salmon']]
        for i in range(6):  # pile de linge
            y = 1460 - i * 70; c = cols[i % 4]
            pen.shape(rrect(240 + (i % 2) * 20, y, 840 - (i % 3) * 18, y + 80, 26), lit(c, NIGHT), 4, 470 + i)
            pen.line([(300, y + 40), (500, y + 46), (760, y + 38)], 1.8, 480 + i, INK, 130)
        k = ease(t * 1.6)
        bx, by = 540, 860 - 40 * k
        body = [(bx - 120, by - 120 + 40 * k), (bx + 120, by - 120 + 40 * k), (bx + 150, by - 60), (bx + 100, by - 40), (bx + 100, by + 140 - 80 * k), (bx - 100, by + 140 - 80 * k), (bx - 100, by - 40), (bx - 150, by - 60)]
        pen.shape(body, lit(PAL['cream'], NIGHT), 4.4, 490)
        pen.dots([(bx + random.Random(491 + i).uniform(-80, 80), by + random.Random(591 + i).uniform(-80, 60)) for i in range(10)], 6, lit(PAL['salmon'], NIGHT), 200)
        for s, x in ((-1, bx - 150), (1, bx + 150)):
            pen.push(M_t(x, by - 60), M_r(math.radians(180 - s * 40 + s * 30 * k))); draw_hand(pen, 'lea', 'grip', NIGHT, 495 + s, s=s); pen.pop()
    cam = Camera((540, 1000, 1.0), (540, 990, 1.06), drift=2, seed=15)
    return comp(['chars'], cam, (u, t), draw)


@shot('16_nuits', *_cut(4), "Flash : réveil 04:02, encore debout.", 'INSERT', warmth=0.3)
def s16(t, tg, u):
    cam = Camera((1185, 1060, 3.6), (1185, 1056, 3.8), drift=1, seed=16)
    return comp(BED(clock='04:02'), cam, (u, t), lambda pen: None)


@shot('17_penser', 25.6, 29.6, "GP Léa épuisée ; autour d'elle tournent les petits soucis du quotidien.", 'CU')
def s17(t, tg, u):
    def draw(pen):
        person(pen, 'lea', act('lea', P(x=540, y=1260, yaw=0.0, gaze=(0, -0.4), tilt=-3), t, tg, 17, expr('fatigue', lid=0.6)), t, NIGHT, 10)
        icons = ['bib', 'cal', 'cart', 'sock', 'pill', 'clock']
        for i, ic in enumerate(icons):
            a = math.pi * (1.05 + 0.9 * i / (len(icons) - 1)) + 0.12 * math.sin(t * 0.9 + i); r = 360 + 16 * math.sin(t * 2 + i)
            x, y = 540 + math.cos(a) * r, 1010 + math.sin(a) * r * 0.62
            k = min(1, max(0, (t - i * 0.25) * 3))
            if k <= 0: continue
            pen.push(M_t(x, y), M_s(0.9 * k), M_r(math.sin(t * 3 + i) * 0.2))
            pen.shape(ellipse_pts(0, 0, 58, 58, 20), (250, 246, 236, 235), 3.6, 600 + i)
            if ic == 'bib': pen.shape(rrect(-14, -30, 14, 34, 8), lit((232, 240, 246), 'day'), 2.6, 610); pen.shape(rect(-16, -36, 16, -28), lit(PAL['amber'], 'day'), 2.4, 611, smooth=False)
            elif ic == 'cal': pen.shape(rect(-30, -26, 30, 30), (255, 255, 255), 2.6, 612, smooth=False); pen.poly(rect(-30, -26, 30, -12), lit(PAL['salmon'], 'day'))
            elif ic == 'cart': pen.line([(-34, -24), (-24, -24), (-14, 18), (26, 18), (32, -12), (-20, -12)], 3.4, 613); pen.dots([(-8, 30), (20, 30)], 5, INK, 255)
            elif ic == 'sock': pen.shape([(-10, -34), (12, -34), (12, 10), (30, 20), (24, 34), (-10, 30)], lit(PAL['lavender'], 'day'), 2.6, 614)
            elif ic == 'pill': pen.shape(rrect(-30, -12, 30, 12, 12), lit(PAL['salmon'], 'day'), 2.6, 615); pen.line([(0, -12), (0, 12)], 2, 616)
            else: pen.line(ellipse_pts(0, 0, 28, 28, 16), 3, 617, closed=True); pen.line([(0, 0), (0, -18), (0, 0), (14, 6)], 3, 618)
            pen.pop()
    cam = Camera((540, 1080, 1.2), (540, 1040, 1.42), drift=2, seed=17)
    return comp(BED(blur=9), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 4 — LA DISPUTE (la veille au soir)
def k_lea(t, tg, e, x=300, y=890, s=0.62, **kw):
    p = P(**{**dict(x=x, y=y, scale=s, yaw=0.3, gaze=(0.8, 0), light=-1, armL=dict(a1=-6, a2=-30, hand='relaxed'), armR=dict(a1=14, a2=40, hand='relaxed')), **kw})
    return act('lea', p, t, tg, 21, e)


def k_tho(t, tg, e, x=800, y=870, s=0.64, arms='down', ka=1.0, **kw):
    if arms == 'open':
        aL = dict(a1=lerp(-6, -46, ka), a2=lerp(-10, -110, ka), hand='open', rot=lerp(0, 60, ka)); aR = dict(a1=lerp(6, 46, ka), a2=lerp(10, 110, ka), hand='open', rot=lerp(0, -60, ka))
    elif arms == 'chest':
        aL = dict(a1=8, a2=110, hand='fist'); aR = dict(a1=-8, a2=-118, hand='open')
    else:
        aL = dict(a1=-6, a2=-12, hand='relaxed'); aR = dict(a1=6, a2=12, hand='relaxed')
    p = P(**{**dict(x=x, y=y, scale=s, yaw=-0.3, gaze=(-0.8, 0), light=1, armL=aL, armR=aR), **kw})
    return act('thomas', p, t, tg, 31, e)


@shot('18_veille', 29.6, 31.0, "Whip vers la cuisine, la veille au soir. Carton « La veille ».", 'WIDE', whip=True, warmth=1.3)
def s18(t, tg, u):
    def draw(pen):
        person(pen, 'lea', k_lea(t, tg, expr('fatigue'), gaze=(0, 0.6)), t, 'warm', 20)
    cam = Camera((540, 960, 0.9), (540, 960, 0.94), drift=3, seed=18)
    return comp(KIT('warm'), cam, (u, t), draw)


@shot('19_entre', 31.0, 33.6, "Plan large : Thomas entre : « Mais je t'aide, moi ! »", 'WIDE', warmth=1.3)
def s19(t, tg, u):
    x = lerp(1400, 820, ease(t / 1.1)); bob = abs(math.sin(t * 7)) * 10 * (1 - ease(t / 1.1))
    k = spring(max(0, tg - 32.2) * 1.4, 9, 5)
    def draw(pen):
        person(pen, 'lea', k_lea(t, tg, expr('fatigue'), gaze=(0.9, 0)), t, 'warm', 20)
        person(pen, 'thomas', k_tho(t, tg, expr('defensive'), x=x, y=870 + bob, arms='chest' if k > 0.05 else 'down'), t, 'warm', 30)
    cam = Camera((560, 960, 0.92), (600, 940, 0.98), drift=3, seed=19)
    return comp(KIT('warm'), cam, (u, t), draw)


@shot('20_lea_aide', 33.6, 35.8, "GP Léa, contrechamp : « Tu m'aides quand je te le demande. »", 'CU', warmth=1.3)
def s20(t, tg, u):
    def draw(pen):
        person(pen, 'lea', k_lea(t, tg, expr('firm'), x=380, y=1130, s=1.0, yaw=0.4, gaze=(0.9, 0)), t, 'warm', 20)
    cam = Camera((420, 980, 1.55), (420, 960, 1.65), drift=2, seed=20)
    return comp(KIT('warm', blur=8), cam, (u, t), draw)


@shot('21_tho_demander', 35.8, 38.4, "GP Thomas, haussement d'épaules, paumes ouvertes : « Bah… fallait juste me demander ! »", 'CU', warmth=1.3)
def s21(t, tg, u):
    ka = spring(max(0, tg - 36.4) * 1.3, 9, 5)
    def draw(pen):
        person(pen, 'thomas', k_tho(t, tg, expr('defensive', smile=0.2), x=640, y=1120, s=0.95, arms='open', ka=ka, yaw=-0.35, tilt=4 * ka), t, 'warm', 30)
    cam = Camera((640, 1000, 1.3), (640, 990, 1.36), drift=2, seed=21)
    return comp(KIT('warm', blur=8), cam, (u, t), draw)


@shot('22_silence', 38.4, 40.0, "Plan à deux, silence. Les regards se croisent.", 'MS', warmth=1.2)
def s22(t, tg, u):
    def draw(pen):
        person(pen, 'lea', k_lea(t, tg, expr('grief', tear=0), gaze=(0.9, 0), x=330), t, 'warm', 20)
        person(pen, 'thomas', k_tho(t, tg, expr('defensive'), x=780, arms='down'), t, 'warm', 30)
    cam = Camera((560, 1000, 1.18), (560, 1000, 1.22), drift=1, seed=22)
    return comp(KIT('warm', blur=1), cam, (u, t), draw)


@shot('23_mere', 40.0, 43.8, "TGP Léa : « Je ne veux pas être ta mère pour que tu sois un père. »", 'ECU', warmth=1.2)
def s23(t, tg, u):
    def draw(pen):
        person(pen, 'lea', k_lea(t, tg, expr('firm', tear=1 if t > 2.6 else 0), x=540, y=1240, s=1.0, yaw=0.15, gaze=(0.5, 0)), t, 'warm', 20)
    cam = Camera((540, 1080, 1.7), (540, 1060, 2.05), drift=1.5, seed=23)
    return comp(KIT('warm', blur=10), cam, (u, t), draw)


@shot('24_choc', 43.8, 46.6, "GP Thomas : le choc, puis la tête qui baisse.", 'CU', warmth=1.2)
def s24(t, tg, u):
    k = ease((t - 1.0) / 1.2)
    def draw(pen):
        e = blend_expr(expr('shock'), expr('guilt'), k)
        p = k_tho(t, tg, e, x=560, y=1130, s=0.95, yaw=-0.2, gaze=(lerp(-0.6, 0, k), lerp(0, 0.9, k)), tilt=lerp(-3, 8, k) - 6 * spring(t * 2, 12, 6) * (1 - k))
        person(pen, 'thomas', p, t, 'warm', 30)
    cam = Camera((560, 1000, 1.5), (560, 1000, 1.58), drift=1, seed=24)
    return comp(KIT('warm', blur=9), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 5 — LA PRISE DE CONSCIENCE
@shot('25_reveil', 46.6, 48.6, "Retour chambre : Thomas ouvre les yeux.", 'MS', whip=True, warmth=0.5)
def s25(t, tg, u):
    eyes = 'closed' if t < 0.8 else 'open'
    cam = Camera((740, 990, 2.3), (730, 990, 2.45), drift=1.5, seed=25)
    return comp(BED(blur=1), cam, (u, t), lambda pen: thomas_sleep(pen, t, tg, eyes, e=expr('neutral', lid=lerp(0.3, 1.0, ease(t - 0.8)))))


@shot('26_valise', 48.6, 50.4, "Point de vue Thomas : la valise fermée au pied du lit. Poussée.", 'INSERT', warmth=0.5)
def s26(t, tg, u):
    cam = Camera((300, 1580, 1.4), (290, 1600, 1.85), drift=1, seed=26)
    def draw(pen):
        person(pen, 'lea', lea_bed_pose(t, tg, e=expr('grief'), baby=dict(x=-10, y=250, rot=-64, s=0.95, state='sleep'), armL=dict(a1=12, a2=78, hand='hold', rot=-20), armR=dict(a1=-14, a2=-70, hand='hold', rot=20)), t, NIGHT, 10)
    return comp(BED(blur=0), cam, (u, t), draw)


@shot('27_tho_quoi', 50.4, 52.4, "GP Thomas se redresse : « Léa… qu'est-ce que tu fais ? »", 'CU', warmth=0.5)
def s27(t, tg, u):
    k = spring(t * 1.2, 7, 5)
    def draw(pen):
        p = P(x=760, y=lerp(1240, 1150, k), scale=0.95, yaw=-0.35, gaze=(-0.8, 0.2), light=1, rot=lerp(-25, 0, k),
              armL=dict(a1=-20, a2=-40, hand='open'), armR=dict(a1=10, a2=20, hand='relaxed'))
        person(pen, 'thomas', act('thomas', p, t, tg, 33, expr('fear')), t, NIGHT, 30)
        pen.shape([(300, 1350), (1300, 1320), (1300, 2000), (300, 2000)], (58, 74, 160), 5, 970)
        fabric_folds(pen, [[(500, 1400), (600, 1500)], [(900, 1380), (1000, 1520)]], 971)
    cam = Camera((760, 1000, 1.35), (750, 990, 1.42), drift=2, seed=27)
    return comp(BED(blur=8, suit=False), cam, (u, t), draw)


@shot('28_lea_deux', 52.4, 55.4, "GP Léa, Noé endormi contre elle : « Je suis fatiguée de devoir penser pour deux. »", 'CU', warmth=0.5)
def s28(t, tg, u):
    def draw(pen):
        person(pen, 'lea', lea_hold(t, tg, 'sleep', 420, 1170, 0.95, expr('firm', tired=1.0), seed=15, rock=0.3), t, NIGHT, 10)
    cam = Camera((420, 1100, 1.25), (420, 1080, 1.35), drift=2, seed=28)
    return comp(BED(blur=8), cam, (u, t), draw)


@shot('29_tho_savais', 55.4, 58.2, "PR Thomas regarde Noé puis Léa, à voix basse : « Je ne savais pas que tu le vivais comme ça. »", 'MS', warmth=0.5)
def s29(t, tg, u):
    gz = (-0.8, 0.7) if t < 0.9 else (-0.8, -0.1)
    def draw(pen):
        p = P(x=780, y=1140, scale=0.9, yaw=-0.3, gaze=gz, light=1, armL=dict(a1=-14, a2=-30, hand='relaxed'), armR=dict(a1=10, a2=20, hand='relaxed'))
        person(pen, 'thomas', act('thomas', p, t, tg, 34, expr('guilt'), talk_bob=False), t, NIGHT, 30)
        pen.shape([(300, 1420), (1300, 1400), (1300, 2000), (300, 2000)], (58, 74, 160), 5, 970)
    cam = Camera((760, 1060, 1.3), (760, 1050, 1.38), drift=1.5, seed=29)
    return comp(BED(blur=8, suit=False), cam, (u, t), draw)


@shot('30_lea_demande', 58.2, 61.0, "GP Léa : « Parce que tu ne me l'as jamais demandé. » Tenue.", 'CU', warmth=0.5)
def s30(t, tg, u):
    def draw(pen):
        person(pen, 'lea', lea_hold(t, tg, 'sleep', 440, 1180, 0.98, expr('grief', tear=1, lid=0.7), seed=16, rock=0.15, ), t, NIGHT, 10)
    cam = Camera((440, 1060, 1.45), (440, 1040, 1.62), drift=1, seed=30)
    return comp(BED(blur=9), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 6 — LE CHANGEMENT
def t_lea(t, tg, e, **kw):
    p = P(**{**dict(x=280, y=1070, scale=0.62, yaw=0.35, gaze=(0.8, 0.2), armL=dict(a1=-10, a2=-50, hand='relaxed'), armR=dict(a1=24, a2=70, hand='grip')), **kw})
    return act('lea', p, t, tg, 41, e)


def t_tho(t, tg, e, write=False, **kw):
    w = math.sin(t * 9) * 4 if write else 0
    p = P(**{**dict(x=820, y=1060, scale=0.64, yaw=-0.3, gaze=(-0.4, 0.6) if write else (-0.8, 0), light=1,
          armL=dict(a1=10 + w, a2=50 + w, hand='grip'), armR=dict(a1=-10, a2=-40, hand='relaxed')), **kw})
    return act('thomas', p, t, tg, 42, e)


@shot('31_matin', 61.0, 64.0, "Lendemain matin, table de cuisine, rayon de soleil. Ils parlent, sans réconciliation instantanée.", 'WIDE', whip=True, warmth=0.8)
def s31(t, tg, u):
    def draw(pen):
        person(pen, 'lea', t_lea(t, tg, expr('fatigue', lid=0.7)), t, 'day', 40)
        person(pen, 'thomas', t_tho(t, tg, expr('guilt'), write=False), t, 'day', 30)
    cam = Camera((540, 1080, 0.95), (540, 1060, 1.02), drift=3, seed=31)
    return comp(KIT('day', table=True), cam, (u, t), draw)


NOTE = ['Moi :', '– biberon du soir', '– RDV pédiatre jeudi', '– courses du samedi', '– une nuit sur deux']


@shot('32_carnet', 64.0, 67.6, "Insert : Thomas écrit ses propres engagements dans un carnet.", 'INSERT', warmth=0.8)
def s32(t, tg, u):
    def draw(pen):
        pen.poly(rect(-900, -900, 2000, 2900), lit((196, 140, 96), 'day'))
        wood_grain(pen, -500, -300, 1600, 2300, 700, INK_FINE, 90, 46)
        pen.shape([(120, 380), (980, 340), (1020, 1640), (100, 1680)], (252, 250, 244), 5, 701, smooth=False)
        for i in range(14): pen.line([(140, 520 + i * 80), (990, 490 + i * 80)], 1.6, 702 + i, (120, 150, 200), 150, taper=(0.02, 0.02))
        nchar = int(t / 3.3 * sum(len(s) for s in NOTE)); x_end, y_end = 180, 470
        for i, line in enumerate(NOTE):
            if nchar <= 0: break
            s = line[:nchar]; nchar -= len(line)
            pen.text(180, 450 + i * 160 - i * 6, s, 62 if i else 70, (34, 40, 90), font=FONT.replace('ExtraBold', 'Medium').replace('800', '500'))
            x_end, y_end = 180 + len(s) * 30, 500 + i * 154
        pen.push(M_t(x_end + 20, y_end - 10), M_r(math.radians(-35)))
        pen.shape(rrect(-14, -380, 14, 0, 10), lit(PAL['cobalt'], 'day'), 3.6, 720); pen.poly([(-10, 0), (10, 0), (0, 30)], (40, 40, 60))
        pen.pop()
        pen.push(M_t(x_end + 40, y_end + 40), M_r(math.radians(-160 + math.sin(t * 9) * 4))); draw_hand(pen, 'thomas', 'grip', 'day', 721); pen.pop()
    cam = Camera((560, 900, 1.05), (600, 980, 1.12), drift=2, seed=32)
    return comp(['chars', layer('ksh2', kitchen_fg('day'), (-400, -200, 1500, 2200), 0.5, 8, 1.0)], cam, (u, t), draw)


@shot('33_homi', 67.6, 71.4, "Vrais écrans HOMI dans l'iPhone de Thomas : missions partagées, agenda familial, suivi biberon.", 'APP', warmth=0.6)
def s33(t, tg, u):
    def draw(pen):
        pen.poly(rect(-900, -900, 2000, 2900), lit((196, 140, 96), 'day'))
        wood_grain(pen, -500, -300, 1600, 2300, 730, INK_FINE, 70, 46)
        iphone(pen, 250, 230, 580, 'day', 731)
        pen.push(M_t(560, 1500), M_r(math.radians(-10))); draw_hand(pen, 'thomas', 'grip', 'day', 732); pen.pop()
    cam = Camera((540, 960, 1.0), (540, 950, 1.03), drift=1.5, seed=33)
    return comp([layer('ksh2', kitchen_fg('day'), (-400, -200, 1500, 2200), 0.5, 8, 1.0), 'chars'], cam, (u, t), draw)


APP_SCREENS = [('missions.png', 0.0), ('agenda.png', 1.3), ('bottle.png', 2.55)]


def app_overlay(img, t):
    cam = Camera((540, 960, 1.0), (540, 950, 1.03), drift=1.5, seed=33).at(t / 3.8, t)
    M = Camera.matrix(*cam); x0, y0 = (M @ np.array([250 + 580 * 0.045, 230 + 580 * 0.045, 1]))[:2]; x1, y1 = (M @ np.array([250 + 580 * 0.955, 230 + 580 * 2.07 - 580 * 0.045, 1]))[:2]
    cur = [s for s in APP_SCREENS if s[1] <= t][-1]; nxt = [s for s in APP_SCREENS if s[1] > t]
    def scr(f):
        im = Image.open(os.path.join(REAL, f)).convert('RGB').resize((int(x1 - x0), int(y1 - y0)), Image.LANCZOS)
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], int(im.size[0] * 0.12), fill=255)
        return im, m
    im, m = scr(cur[0]); img = img.copy(); img.paste(im, (int(x0), int(y0)), m)
    if nxt and nxt[0][1] - t < 0.25:  # fondu court
        a = 1 - (nxt[0][1] - t) / 0.25; im2, m2 = scr(nxt[0][0]); m2 = Image.eval(m2, lambda v: int(v * a)); img.paste(im2, (int(x0), int(y0)), m2)
    # doigt de Thomas qui touche l'écran
    for tt in (1.15, 2.4):
        if 0 <= t - tt < 0.35:
            r = int(26 + 50 * (t - tt)); d = ImageDraw.Draw(img, 'RGBA'); cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.86
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(242, 180, 90, int(255 * (1 - (t - tt) / 0.35))), width=6)
    return img


@shot('34_tho_occupe', 71.4, 75.2, "GP Thomas, calme et décidé : « Cette fois, je m'en occupe. Sans que tu me le rappelles. »", 'CU', warmth=0.8)
def s34(t, tg, u):
    def draw(pen):
        person(pen, 'thomas', t_tho(t, tg, expr('determined'), x=600, y=1150, scale=0.95, yaw=-0.25, gaze=(-0.6, 0)), t, 'day', 30)
    cam = Camera((600, 1010, 1.4), (600, 1000, 1.5), drift=1.5, seed=34)
    return comp(KIT('day', blur=8, table=True), cam, (u, t), draw)


@shot('35_lea_sourit', 75.2, 76.6, "GP Léa : un léger sourire, prudent.", 'CU', warmth=0.8)
def s35(t, tg, u):
    k = ease(t / 1.0)
    def draw(pen):
        person(pen, 'lea', t_lea(t, tg, blend_expr(expr('fatigue'), expr('soft'), k), x=460, y=1150, scale=0.95, yaw=0.3, gaze=(0.7, 0)), t, 'day', 40)
    cam = Camera((470, 1010, 1.45), (470, 1000, 1.52), drift=1.5, seed=35)
    return comp(KIT('day', blur=8, table=True), cam, (u, t), draw)


# ---------------------------------------------------------------- SCÈNE 7 — FIN
def bag(pen, x, y, L, seed):
    pen.shape([(x, y), (x + 300, y), (x + 320, y + 240), (x - 20, y + 240)], lit((120, 150, 130), L), 4.6, seed, smooth=False)
    pen.line(ellipse_pts(x + 150, y, 100, 80, 16, math.pi, 2 * math.pi), 7, seed + 1, INK)
    pen.shape(rect(x + 110, y + 90, x + 190, y + 150), lit(PAL['amber'], L), 3, seed + 2, smooth=False)


@shot('36_soir', 76.6, 80.2, "Soir, salon chaud : Thomas prépare le sac de Noé pendant que Léa se repose.", 'WIDE', whip=True, warmth=1.4)
def s36(t, tg, u):
    reach = 0.5 + 0.5 * math.sin(t * 2.4)
    def draw(pen):
        p = P(x=180, y=1080, scale=0.6, yaw=0.2, gaze=(0.3, 0.3), tilt=-10, rot=-6, armL=dict(a1=-10, a2=-40, hand='relaxed'), armR=dict(a1=20, a2=70, hand='relaxed'))
        person(pen, 'lea', act('lea', p, t, tg, 51, expr('soft', lid=0.45)), t, 'warm', 50)
        pen.shape([(-40, 1260), (420, 1240), (460, 1500), (-80, 1500)], lit(PAL['amber'], 'warm'), 4.4, 560)  # plaid
        fabric_folds(pen, [[(60, 1300), (120, 1420)], [(260, 1280), (300, 1440)]], 561)
        p2 = P(x=1360, y=1040, scale=0.62, yaw=-0.2, gaze=(0, 0.8), light=1, armL=dict(a1=-30 + 20 * reach, a2=-70 + 30 * reach, hand='grip'), armR=dict(a1=24, a2=60, hand='relaxed'))
        person(pen, 'thomas', act('thomas', p2, t, tg, 52, expr('determined')), t, 'warm', 30)
    def fg(pen):
        bag(pen, 1180, 1160, 'warm', 570)
        bottle(pen, 1520, 1150, 'warm', 575, 0.7)
    cam = Camera((640, 1080, 0.86), (700, 1070, 0.92), drift=3, seed=36)
    return comp(LIV() + [fg], cam, (u, t), draw)


@shot('37_valise_fermee', 80.2, 83.4, "La valise est toujours dans la chambre, fermée, sous la lampe.", 'INSERT', warmth=1.4)
def s37(t, tg, u):
    cam = Camera((290, 1560, 1.5), (300, 1540, 1.62), drift=1, seed=37)
    return comp(BED('warm', blur=0), cam, (u, t), lambda pen: None)


@shot('38_repos', 83.4, 86.4, "Léa ferme les yeux, apaisée ; Thomas tient Noé. « Et chez vous, qui pense à tout ? »", 'MS', warmth=1.4)
def s38(t, tg, u):
    def draw(pen):
        p = P(x=200, y=1120, scale=0.8, yaw=0.25, gaze=(0.3, 0), tilt=-12, rot=-6, armL=dict(a1=-6, a2=-12, hand='relaxed'), armR=dict(a1=6, a2=12, hand='relaxed'))
        person(pen, 'lea', act('lea', p, t, tg, 53, blend_expr(expr('soft'), expr('sleep'), ease(t / 2))), t, 'warm', 50)
        p2 = P(x=820, y=1100, scale=0.82, yaw=-0.2, gaze=(0, 0.9), light=1, tilt=8 + math.sin(t * 2.2) * 2,
               baby=dict(x=6, y=330, rot=66, s=1.12, state='sleep'), armL=dict(a1=-4, a2=-20, hand='hold'), armR=dict(a1=4, a2=20, hand='hold'))
        person(pen, 'thomas', act('thomas', p2, t, tg, 54, expr('soft')), t, 'warm', 30)
    cam = Camera((520, 1060, 1.0), (520, 1040, 1.06), drift=2, seed=38)
    return comp(LIV(blur=3), cam, (u, t), draw)


LOGO = os.path.join(ROOT, 'props', 'homi_logo_ink.png')


@shot('39_fin', 86.4, 91.0, "Carton final HOMI : « Votre famille, mieux organisée. » + conditions d'essai.", 'END', warmth=0.6)
def s39(t, tg, u):
    img = Image.new('RGBA', (W, H), PAL['cream'] + (255,))
    pen = Pen(W, H, SS); pen.line([(140, 1180), (540, 1196), (940, 1180)], 5, 990, INK, int(255 * min(1, t * 2)))
    img.alpha_composite(pen.out())
    lg = Image.open(LOGO).convert('RGBA'); k = 0.86 + 0.06 * ease(t / 1.2); lg = lg.resize((int(lg.width * k), int(lg.height * k)), Image.LANCZOS)
    a = min(1, t * 2.2); lg.putalpha(Image.eval(lg.getchannel('A'), lambda v: int(v * a)))
    img.alpha_composite(lg, ((W - lg.width) // 2, 760))
    return img


def end_text(img, t):
    if t > 0.5: img = title_text(img, 'Votre famille, mieux organisée.', 1230, 56, (31, 27, 26), int(255 * min(1, (t - 0.5) * 2)))
    if t > 1.2:
        a = int(255 * min(1, (t - 1.2) * 2))
        img = title_text(img, 'Disponible sur l’App Store', 1340, 44, (35, 58, 140), a)
        img = title_text(img, 'Essai gratuit de 3 jours, puis abonnement payant,', 1640, 30, (90, 80, 80), a)
        img = title_text(img, 'facturé automatiquement sauf annulation', 1684, 30, (90, 80, 80), a)
        img = title_text(img, 'au moins 24 h avant la fin de l’essai.', 1728, 30, (90, 80, 80), a)
    return img


# ================================================================ rendu d'une image
def find(name):
    for s in SHOTS:
        if s['name'] == name: return s


def whip_blur(img, amount):
    if amount <= 0: return img
    a = np.asarray(img.convert('RGB'), np.float32); n = 7; acc = np.zeros_like(a)
    for i in range(n): acc += np.roll(a, int((i - n / 2) * amount * 9), axis=1)
    return Image.fromarray((acc / n).astype(np.uint8))


def frame(s, i):
    """renvoie (final, clean) pour l'image i du plan s"""
    t = i / FPS; dur = s['t1'] - s['t0']; tg = s['t0'] + t; u = min(1, t / dur)
    img = s['fn'](t, tg, u).convert('RGB')
    nf = int(round(dur * FPS))
    if s['whip'] and i < 5: img = whip_blur(img, (5 - i) / 5)
    nx = SHOTS.index(s) + 1
    if nx < len(SHOTS) and SHOTS[nx]['whip'] and i >= nf - 4: img = whip_blur(img, (i - (nf - 5)) / 4)
    if s['kind'] != 'BLACK': img = treat(img, tg, s['warmth'])
    if s['name'] == '33_homi': img = app_overlay(img, t)
    if s['name'] == '39_fin': img = end_text(img, t)
    if s['name'] == '18_veille': img = title_text(img, 'La veille au soir', 260, 54, (246, 236, 216), int(255 * min(1, t * 3)))
    if s['name'] == '38_repos' and tg >= START['N10']:
        img = title_text(img, 'Et chez vous, qui pense à tout ?', 330, 60, (246, 236, 216), int(255 * min(1, (tg - START['N10']) * 3)))
    clean = img
    txt, age = caption_at(tg)
    if s['name'] in ('38_repos',) and txt and 'chez vous' in (TEXT['N10'] if txt in TEXT['N10'] else ''): txt = None
    final = caption(img, txt, age) if txt else img
    return final, clean


def render_shot(name):
    s = find(name); nf = int(round((s['t1'] - s['t0']) * FPS)); os.makedirs(os.path.join(OUT, 'shots'), exist_ok=True)
    enc = lambda p: subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), p], stdin=subprocess.PIPE)
    pf, pc = enc(os.path.join(OUT, 'shots', f'{name}.mp4')), enc(os.path.join(OUT, 'shots', f'{name}_clean.mp4'))
    for i in range(nf):
        f, c = frame(s, i); pf.stdin.write(f.tobytes()); pc.stdin.write(c.tobytes())
    pf.stdin.close(); pc.stdin.close(); pf.wait(); pc.wait()
    return name, nf


def check_timeline():
    prev = 0
    for s in SHOTS:
        assert abs(s['t0'] - prev) < 1e-6, (s['name'], s['t0'], prev); prev = s['t1']
    assert abs(prev - TOTAL) < 1e-6, prev


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'frames':
        os.makedirs(os.path.join(ROOT, 'quality_control', 'tests'), exist_ok=True)
        for nm in sys.argv[2].split(','):
            s = find(nm) if not nm.isdigit() else SHOTS[int(nm)]
            dur = s['t1'] - s['t0']
            for frac in [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '0.5').split(',')]:
                f, c = frame(s, min(int(dur * FPS) - 1, int(frac * dur * FPS)))
                f.save(os.path.join(ROOT, 'quality_control', 'tests', f"{s['name']}_{frac}.png"))
    elif cmd == 'check':
        check_timeline(); print(len(SHOTS), 'plans OK'); print(json.dumps(chunks()[:6], ensure_ascii=False))
    elif cmd == 'render':
        from multiprocessing import Pool
        names = sys.argv[2:] or [s['name'] for s in SHOTS]
        names = sorted(names, key=lambda n: -(find(n)['t1'] - find(n)['t0']))
        with Pool(4) as p:
            for r in p.imap_unordered(render_shot, names): print('ok', r, flush=True)
