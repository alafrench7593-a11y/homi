"""Personnages HOMI (originaux) : Léa, Thomas, Noé.

Rigs découpés articulés dessinés par code. Repère du personnage : base du cou en (0,0), y vers le bas.
Chaque partie a sa graine fixe -> les détails immobiles restent stables d'une image à l'autre.
"""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'animation_engine'))
from engine import *

# ---------------------------------------------------------------- éclairages (2 tons par setup)
LIGHTS = {
    'night': dict(tint=(70, 82, 160), k=0.30, sh=(52, 50, 120), hi=(250, 160, 140), rim=(238, 143, 120)),
    'day':   dict(tint=(205, 222, 240), k=0.10, sh=(122, 118, 176), hi=(255, 244, 225), rim=(255, 236, 200)),
    'warm':  dict(tint=(255, 190, 120), k=0.14, sh=(128, 92, 120), hi=(255, 226, 170), rim=(242, 180, 90)),
}


def lit(c, L):
    li = LIGHTS[L]; return mix(c, li['tint'], li['k'])


def shd(c, L):
    li = LIGHTS[L]; return mix(lit(c, L), li['sh'], 0.42)


def hil(c, L):
    li = LIGHTS[L]; return mix(lit(c, L), li['hi'], 0.30)


CHARS = {
    'lea': dict(skin=(240, 178, 158), blush=(236, 128, 112), lip=(196, 96, 92), hair=(66, 40, 32), iris=(98, 58, 34),
                cloth=(170, 158, 206), cloth2=(246, 236, 216), sw=116, ua=172, fa=160, build=1.0),
    'thomas': dict(skin=(226, 160, 136), blush=(214, 116, 98), lip=(176, 92, 84), hair=(34, 26, 26), iris=(70, 52, 40),
                   cloth=(132, 160, 148), cloth2=(96, 120, 112), sw=148, ua=188, fa=172, build=1.18),
}

HEAD = {
    'lea': [(0, -132), (50, -124), (78, -92), (86, -44), (84, -2), (76, 38), (56, 76), (26, 102), (0, 108), (-26, 102), (-56, 76), (-76, 38), (-84, -2), (-86, -44), (-78, -92), (-50, -124)],
    'thomas': [(0, -136), (58, -128), (88, -94), (94, -40), (94, 6), (90, 50), (76, 88), (36, 114), (0, 118), (-36, 114), (-76, 88), (-90, 50), (-94, 6), (-94, -40), (-88, -94), (-58, -128)],
}

# ---------------------------------------------------------------- expressions
EXPR = {
    #            brow_in brow_out raise  lid  pupil smile  tired tear  jaw
    'neutral':   (0,     0,       0,     1.0, 1.0,  0.0,   0.3,  0,    0),
    'blink':     (0,     0,       0,     0.0, 1.0,  0.0,   0.3,  0,    0),
    'anger':     (12,    -4,      -4,    0.7, 0.85, -0.6,  0.2,  0,    0),
    'joy':       (-2,    2,       3,     0.75, 1.0, 0.9,   0.1,  0,    0),
    'smug':      (-1,    4,       2,     0.6, 1.0,  0.5,   0.1,  0,    0),
    'shock':     (-10,   -6,      10,    1.35, 0.55, -0.2, 0.0,  0,    0.6),
    'grief':     (-12,   6,       2,     0.62, 1.0, -0.7,  0.8,  1,    0),
    'fatigue':   (-4,    4,       -2,    0.55, 1.0, -0.3,  1.0,  0,    0),
    'fear':      (-10,   0,       8,     1.2, 0.7,  -0.5,  0.5,  0,    0.2),
    'firm':      (6,     0,       -2,    0.8, 0.95, -0.2,  0.7,  0,    0),
    'soft':      (-4,    2,       1,     0.8, 1.0,  0.45,  0.5,  0,    0),
    'sleep':     (0,     0,       -2,    0.0, 1.0,  0.0,   0.2,  0,    0),
    'defensive': (4,     -2,      4,     1.05, 0.9, -0.3,  0.1,  0,    0),
    'guilt':     (-9,    5,       0,     0.7, 1.0,  -0.4,  0.3,  0,    0),
    'determined':(4,     0,       0,     0.9, 1.0,  0.15,  0.2,  0,    0),
}
KEYS = ('brow_in', 'brow_out', 'raise', 'lid', 'pupil', 'smile', 'tired', 'tear', 'jaw')


def expr(name, **over):
    d = dict(zip(KEYS, EXPR[name])); d.update(over); return d


def blend_expr(a, b, t):
    return {k: a[k] + (b[k] - a[k]) * t for k in KEYS}


# visèmes : (ouverture, largeur, rond, dents)
VIS = {'rest': (0.0, 1.0, 0, 0), 'M': (0.0, 0.94, 0, 0), 'A': (1.0, 1.06, 0, 1), 'O': (0.7, 0.7, 1, 0), 'E': (0.38, 1.2, 0, 1),
       'F': (0.18, 1.0, 0, 2), 'S': (0.24, 1.08, 0, 1), 'U': (0.45, 0.62, 1, 0), 'cry': (1.25, 1.3, 0, 1), 'whisper': (0.25, 0.95, 0, 1)}


# ---------------------------------------------------------------- tête
def _yaw_x(x, yaw, k=24):
    side = 1 if x * yaw > 0 else -1
    return x * (1 - 0.22 * abs(yaw) * (1 if side < 0 else -0.3)) + yaw * k


def draw_eye(pen, who, cx, cy, side, e, gaze, L, seed, cry=False):
    c = CHARS[who]; w = 40 if who == 'lea' else 38; h = 15 if who == 'lea' else 13
    o = max(0.0, e['lid']); s = side
    up = [(-w / 2, 1), (-w / 4, -h * 0.95), (w / 6, -h * 1.05), (w / 2, -2)]
    lo = [(w / 2, -2), (w / 5, h * 0.55), (-w / 4, h * 0.58), (-w / 2, 1)]
    up_o = [(x, y * o if y < 0 else y) for x, y in up]
    P = lambda pts: [(cx + s * x, cy + y) for x, y in pts]
    if o > 0.12 and not cry:
        white = P(catmull(up_o, 5) + catmull(lo, 5))
        pen.poly(white, (250, 246, 238) if L != 'night' else (196, 200, 228))
        ir = h * 0.78; gx, gy = gaze; icx = cx + s * 1 + gx * 7; icy = cy + 1 + gy * 3
        pen.clipped(white, ellipse_pts(icx, icy, ir, ir, 20), lit(c['iris'], L) + (255,))
        pr = ir * 0.48 * e['pupil']
        pen.clipped(white, ellipse_pts(icx, icy, pr, pr, 14), (20, 10, 10, 255))
        pen.clipped(white, ellipse_pts(icx - 3, icy - 4, 2.6, 2.6, 8), (255, 255, 255, 230))
        if e['tear'] > 0:
            pen.clipped(white, [(cx - w / 2, cy + 2), (cx + w / 2, cy + 2), (cx + w / 2, cy + h), (cx - w / 2, cy + h)], (150, 190, 235, 150))
        # paupière supérieure : trait épais + ombre de paupière
        pen.clipped(white, [(cx - w, cy - h * 2), (cx + w, cy - h * 2), (cx + w, cy - h * o * 0.55), (cx - w, cy - h * o * 0.55)], shd(c['skin'], L) + (110,))
        pen.line(P(up_o + [(w / 2 + 6, -h * 0.35 * o - 3)]), 5.2, seed, INK, taper=(0.2, 0.35))
        pen.line(P([(w / 2 - 3, 4), (w / 5, h * 0.55), (-w / 4, h * 0.6)]), 1.8, seed + 1, INK_FINE, 200, taper=(0.4, 0.4))
    else:
        k = -1 if cry else 1  # yeux plissés de pleurs = arc inversé
        pen.line(P([(-w / 2, 0), (-w / 5, 3 * k + 1), (w / 5, 3 * k + 1), (w / 2 + 4, -1)]), 4.6, seed, INK, taper=(0.25, 0.35))
    # pli de paupière + cerne
    pen.line(P([(-w / 2 + 6, -h * 1.05 - 5), (0, -h * 1.35 - 5), (w / 2 - 2, -h * 0.9 - 6)]), 1.7, seed + 2, INK_FINE, 170, taper=(0.4, 0.4))
    if e['tired'] > 0.05:
        tc = mix(shd(c['skin'], L), PAL['lavender'], 0.4)
        pen.poly(P([(-w / 2 + 4, h * 0.9), (0, h * 1.25 + 6 * e['tired']), (w / 2 - 2, h * 0.7), (0, h * 1.0)]), tc + (int(120 * e['tired']),))
        pen.line(P([(-w / 3, h * 1.2 + 4 * e['tired']), (w / 3, h * 1.0 + 3 * e['tired'])]), 1.4, seed + 3, INK_FINE, int(150 * e['tired']), taper=(0.5, 0.5))
    if e['tear'] > 0.5:
        tx, ty = cx + s * (w * 0.1), cy + h + 6
        pen.shape([(tx, ty), (tx + 5, ty + 12), (tx, ty + 18), (tx - 5, ty + 12)], (190, 220, 250, 220), 1.4, seed + 4, gaps=False)


def draw_brow(pen, who, cx, cy, side, e, L, seed):
    c = CHARS[who]; s = side; th = 7.5 if who == 'thomas' else 6.0
    y0 = cy - 30 - e['raise']
    pts = [(cx + s * -16, y0 + e['brow_in']), (cx + s * 6, y0 - 7 - e['brow_in'] * 0.2), (cx + s * 30, y0 + e['brow_out'] - 1)]
    pen.line(pts, th, seed, lit(c['hair'], L), 255, taper=(0.08, 0.6), swell=0.6)


def draw_mouth(pen, who, cx, cy, e, vis, L, seed):
    c = CHARS[who]
    op, wd, rnd, teeth = VIS.get(vis, VIS['rest'])
    hw = 22 * wd * (1.12 if who == 'thomas' else 1.0); oh = op * 22; sm = e['smile'] * 6
    if oh < 1.5:
        pts = [(cx - hw, cy - sm), (cx - hw * 0.4, cy + 1.5), (cx + hw * 0.4, cy + 1.5), (cx + hw, cy - sm)]
        pen.line(pts, 3.6, seed, INK, taper=(0.3, 0.3))
        pen.line([(cx - hw * 0.5, cy + 9), (cx + hw * 0.5, cy + 9)], 1.6, seed + 1, mix(lit(c['lip'], L), INK, 0.4), 160, taper=(0.5, 0.5))
        for sx in (-1, 1):
            pen.line([(cx + sx * hw, cy - sm - 3), (cx + sx * (hw + 4), cy - sm + 3)], 1.6, seed + 2 + sx, INK, 200, taper=(0.4, 0.4))
        return
    if rnd:
        outer = ellipse_pts(cx, cy + oh * 0.45, hw * 0.95, oh * 0.62 + 6, 22)
        inner = ellipse_pts(cx, cy + oh * 0.45, hw * 0.62, oh * 0.5 + 2, 18)
    else:
        outer = [(cx - hw - 3, cy - sm), (cx - hw * 0.45, cy - 6), (cx, cy - 4), (cx + hw * 0.45, cy - 6), (cx + hw + 3, cy - sm),
                 (cx + hw * 0.6, cy + oh + 6), (cx, cy + oh + 9), (cx - hw * 0.6, cy + oh + 6)]
        inner = [(cx - hw, cy - sm + 1), (cx, cy - 1), (cx + hw, cy - sm + 1), (cx + hw * 0.55, cy + oh), (cx, cy + oh + 2), (cx - hw * 0.55, cy + oh)]
    pen.shape(outer, lit(c['lip'], L), 2.4, seed, gaps=False, jit=0.3)
    pen.shape(inner, (58, 18, 18), 2.6, seed + 1, gaps=False, jit=0.2)
    if teeth:  # dents du haut (+ gencive), dents du bas si large
        ti = catmull(inner, 6, True)
        pen.clipped(inner, [(cx - hw, cy - 8), (cx + hw, cy - 8), (cx + hw, cy + max(4, oh * 0.28)), (cx - hw, cy + max(4, oh * 0.28))], (246, 242, 232, 255))
        pen.clipped(inner, [(cx - hw, cy - 8), (cx + hw, cy - 8), (cx + hw, cy - 1), (cx - hw, cy - 1)], (214, 110, 112, 255))
        if teeth == 1 and oh > 8:
            pen.clipped(inner, [(cx - hw, cy + oh - 3), (cx + hw, cy + oh - 3), (cx + hw, cy + oh + 6), (cx - hw, cy + oh + 6)], (236, 230, 220, 255))
    if oh > 9:
        pen.clipped(inner, ellipse_pts(cx, cy + oh + 2, hw * 0.5, oh * 0.35, 16), (206, 96, 104, 255))


def draw_head(pen, who, e, vis='rest', yaw=0.0, gaze=(0, 0), L='day', light=-1, blink=False, cry=False, seed=100):
    """tête centrée en (0,0). light=-1 : lumière venant de la gauche."""
    c = CHARS[who]; skin = lit(c['skin'], L); jaw = e['jaw'] + VIS.get(vis, VIS['rest'])[0] * 0.35
    out = [(_yaw_x(x, yaw, 8), y + (max(0, y - 40) / 70 * 16 * jaw)) for x, y in HEAD[who]]
    hair = lit(c['hair'], L); hair_sh = mix(hair, INK, 0.35)
    # cheveux arrière
    if who == 'lea':
        back = [(-88, -70), (-96, -10), (-86, 52), (-64, 84), (64, 84), (86, 52), (96, -10), (88, -70), (60, -130), (0, -146), (-60, -130)]
        pen.shape([(x + yaw * 6, y) for x, y in back], hair_sh, 4, seed + 1)
    # oreilles
    for s in (-1, 1):
        ex = _yaw_x(s * (86 if who == 'lea' else 92), yaw, 8)
        if s * yaw > 0.6: continue
        pen.shape(ellipse_pts(ex + s * 6, -6, 13, 24, 14), skin, 3.2, seed + 3 + s)
        pen.line([(ex + s * 8, -18), (ex + s * 12, -4), (ex + s * 6, 8)], 1.8, seed + 5 + s, INK_FINE, 180)
    face = pen.shape(out, skin, 4.4, seed + 10, smooth=(who == 'lea'))
    # ombre cel (1 ton) côté opposé à la lumière + reflet (1 ton)
    sx = -light
    yo = yaw * 20
    sh = [(sx * 30 + yo, -140), (sx * 50 + yo, -80), (sx * 62 + yo, -20), (sx * 56 + yo, 30), (sx * 40 + yo, 76), (sx * 12 + yo, 112), (sx * 160, 140), (sx * 160, -140)]
    pen.clipped(out, [(-130, -150), (130, -150), (130, -86), (40, -84), (0, -74), (-40, -84), (-130, -80)], shd(c['skin'], L) + (120,))
    pen.clipped(out, sh, shd(c['skin'], L) + (150,))
    pen.clipped(out, [(x, y + 6) for x, y in [(-120, 66), (120, 66), (120, 200), (-120, 200)]] if jaw > 0.3 else [(0, 0)] * 3, shd(c['skin'], L) + (60,))
    hx = light * 40 + yaw * 20
    pen.clipped(out, ellipse_pts(hx, -78, 26, 18, 16), hil(c['skin'], L) + (130,))
    # joues (rose saumon), pores
    for s in (-1, 1):
        pen.poly(ellipse_pts(_yaw_x(s * 50, yaw), 28, 20, 13, 18), lit(c['blush'], L) + (95,))
    r = random.Random(seed + 20)
    pen.dots([(_yaw_x(r.choice([-1, 1]) * r.uniform(36, 66), yaw), r.uniform(12, 44)) for _ in range(6)], 0.8, INK_FINE, 45)
    # barbe légère (Thomas) : ombre bleutée + poils directionnels, jamais sur la bouche
    if who == 'thomas':
        beard = [(-90, 10), (-88, 52), (-74, 90), (-36, 116 + jaw * 14), (0, 120 + jaw * 16), (36, 116 + jaw * 14), (74, 90), (88, 52), (90, 10), (66, 36), (40, 46), (_yaw_x(24, yaw), 50), (_yaw_x(-24, yaw), 50), (-40, 46), (-66, 36)]
        pen.clipped(out, beard, mix(mix(hair, (96, 104, 150), 0.35), skin, 0.5) + (60,))
        rr = random.Random(seed + 30); pts = []
        for _ in range(70):
            x = rr.uniform(-84, 84); y = rr.uniform(30, 112)
            if abs(x - yaw * 20) < 30 and 44 < y < 92: continue
            if y > 112 - abs(x) * 0.35: continue
            pts.append((x, y + jaw * 10 * max(0, y - 40) / 70))
        pen.ticks(pts, 4.5, 1.75, 1.3, seed + 31, hair, 170)
        # moustache fine
        mx = _yaw_x(0, yaw, 20)
        pen.line([(mx - 26, 50), (mx - 8, 45), (mx + 8, 45), (mx + 26, 50)], 4.0, seed + 32, mix(hair, skin, 0.2), 210, taper=(0.4, 0.4))
    # yeux, sourcils, nez, bouche
    eo = dict(e); eo['lid'] = 0.0 if blink else e['lid']
    for s in (-1, 1):
        ex = _yaw_x(s * 34, yaw)
        if s * yaw < -0.7: continue
        draw_eye(pen, who, ex, -10, s, eo, gaze, L, seed + 40 + s * 5, cry)
        draw_brow(pen, who, ex, -10, s, e, L, seed + 60 + s * 5)
    nx = _yaw_x(0, yaw, 30)
    if who == 'lea':
        pen.line([(nx + 3, -8), (nx + 9, 22), (nx + 12, 32), (nx + 2, 38)], 2.8, seed + 70, INK, taper=(0.5, 0.2))
        pen.line([(nx - 10, 35), (nx - 3, 38)], 1.8, seed + 71, INK, 220)
    else:
        pen.line([(nx + 2, -16), (nx + 12, 18), (nx + 20, 36), (nx + 4, 44)], 3.4, seed + 70, INK, taper=(0.4, 0.15))
        pen.line([(nx - 12, 40), (nx - 3, 44)], 2.0, seed + 71, INK, 220)
        pen.clipped(out, [(nx + 2, -14), (nx + 18, 34), (nx + 2, 42), (nx - 4, 30)], shd(c['skin'], L) + (120,))
    pen.line([(nx - 14, 40), (nx - 22, 46)], 1.4, seed + 72, INK_FINE, 150)  # pli nasogénien fin
    draw_mouth(pen, who, _yaw_x(0, yaw, 20), 66 + jaw * 6, e, 'cry' if cry else vis, L, seed + 80)
    # cheveux avant
    if who == 'lea':
        bun = ellipse_pts(8 + yaw * 10, -150, 46, 34, 22)
        pen.shape(bun, hair, 4, seed + 90)
        pen.line([(-20 + yaw * 10, -160), (10, -174), (36, -156)], 2, seed + 91, hair_sh, 220)
        pen.line([(-14 + yaw * 10, -142), (20, -150), (44, -138)], 2, seed + 92, mix(hair, (255, 255, 255), 0.15), 200)
        front = [(-86, -60), (-90, -96), (-60, -128), (0, -138), (58, -130), (88, -98), (86, -62), (64, -86), (30, -100), (-6, -88), (-30, -100), (-62, -84)]
        pen.shape([(x + yaw * 10, y) for x, y in front], hair, 4.2, seed + 93)
        for i, (a, b) in enumerate([((-80, -70), (-92, 30)), ((80, -66), (94, 26)), ((-40, -96), (-56, -60)), ((20, -100), (40, -70))]):
            pen.line([(a[0] + yaw * 10, a[1]), ((a[0] + b[0]) / 2 + 6, (a[1] + b[1]) / 2), (b[0] + yaw * 10, b[1])], 2.2, seed + 95 + i, hair_sh, 230, taper=(0.1, 0.6))
        # mèche folle
        pen.line([(-10 + yaw * 10, -132), (-22, -120), (-14, -104)], 2.0, seed + 99, hair, 255)
    else:
        cap = [(-92, -64), (-96, -104), (-64, -142), (0, -154), (62, -146), (96, -110), (94, -62), (74, -92), (36, -106), (-6, -100), (-50, -98), (-74, -88)]
        pen.shape([(x + yaw * 8, y) for x, y in cap], hair, 4.2, seed + 93)
        r2 = random.Random(seed + 94)
        pen.ticks([(r2.uniform(-80, 80) + yaw * 8, r2.uniform(-140, -100)) for _ in range(22)], 9, -2.0, 1.6, seed + 95, mix(hair, (255, 255, 255), 0.2), 200)
    return face


# ---------------------------------------------------------------- mains
def draw_hand(pen, who, kind, L, seed, s=1, tremble=0.0, t=0.0):
    """main en repère local : poignet en (0,0), doigts vers +y. s=-1 miroir."""
    c = CHARS[who]; skin = lit(c['skin'], L); sk_sh = shd(c['skin'], L); k = c['build']
    pen.push(M_s(s * k * 1.75, k * 1.75))
    if tremble: pen.push(M_r(math.sin(t * 38) * tremble * 0.05))
    palm = [(-20, 0), (22, 0), (26, 30), (22, 52), (-20, 54), (-26, 28)]
    curl = {'relaxed': 0.35, 'open': 0.0, 'grip': 0.95, 'point': 0.9, 'fist': 1.2, 'hold': 0.6}[kind]
    fingers = []
    for i, (fx, ln) in enumerate([(-17, 34), (-5, 40), (7, 38), (18, 30)]):
        cu = curl if not (kind == 'point' and i == 1) else 0.0
        spread = (i - 1.5) * (0.12 if kind == 'open' else 0.04)
        a = spread; p0 = (fx, 50); m1 = (fx + math.sin(a) * ln * 0.5, 50 + math.cos(a) * ln * 0.5)
        a2 = a - cu * 1.4; tip = (m1[0] + math.sin(a2) * ln * 0.55, m1[1] + math.cos(a2) * ln * 0.55)
        fingers.append((p0, m1, tip))
    for i, (p0, m1, tip) in enumerate(fingers):
        poly = ink([p0, m1, tip], 11.5, seed + i, taper=(0.0, 0.0), wobble=0.0, swell=0.05, samples=4)
        pen.poly(poly, skin); pen.line(poly[: len(poly) // 2] + [tip], 2.2, seed + 10 + i, INK, taper=(0.1, 0.3))
        pen.line([(m1[0] - 4, m1[1]), (m1[0] + 3, m1[1] + 1)], 1.3, seed + 20 + i, INK_FINE, 160)  # pli d'articulation
        pen.line(ellipse_pts(tip[0], tip[1] - 2, 3.4, 2.6, 8, math.pi, 2 * math.pi), 1.1, seed + 30 + i, INK_FINE, 150)  # ongle court
    pen.shape(palm, skin, 3.0, seed + 40)
    pen.clipped(palm, [(4, 0), (30, 0), (30, 60), (8, 60)], sk_sh + (120,))
    for i, x in enumerate((-14, -2, 10)):
        pen.line([(x - 2, 46), (x + 2, 47)], 1.4, seed + 50 + i, INK_FINE, 150)  # bosses de jointures
    th_a = 0.9 if kind in ('open', 'point') else 0.4
    thumb = ink([(-20, 18), (-30 - 8 * th_a, 36), (-30 - 4 * th_a, 54)], 12, seed + 60, taper=(0, 0), wobble=0, swell=0.05, samples=4)
    pen.poly(thumb, skin); pen.line(thumb[: len(thumb) // 2], 2.2, seed + 61, INK, taper=(0.1, 0.3))
    if tremble: pen.pop()
    pen.pop()


# ---------------------------------------------------------------- corps
def limb(pen, p0, p1, r0, r1, fill, seed, lw=3.4):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    pts = [(p0[0] + nx * r0, p0[1] + ny * r0), (p1[0] + nx * r1, p1[1] + ny * r1)] + ellipse_pts(p1[0], p1[1], r1, r1, 8, math.atan2(ny, nx), math.atan2(ny, nx) + math.pi)[1:-1] + \
          [(p1[0] - nx * r1, p1[1] - ny * r1), (p0[0] - nx * r0, p0[1] - ny * r0)] + ellipse_pts(p0[0], p0[1], r0, r0, 8, math.atan2(ny, nx) + math.pi, math.atan2(ny, nx) + 2 * math.pi)[1:-1]
    pen.shape(pts, fill, lw, seed, smooth=False, jit=0.5)


def arm(pen, who, side, sh, a1, a2, hand, L, seed, sleeve_full, hand_rot=0.0, tremble=0.0, t=0.0):
    c = CHARS[who]; ua, fa = c['ua'], c['fa']; k = c['build']
    r = lambda d: math.radians(d)
    el = (sh[0] + math.sin(r(a1)) * ua, sh[1] + math.cos(r(a1)) * ua)
    wr = (el[0] + math.sin(r(a2)) * fa, el[1] + math.cos(r(a2)) * fa)
    cloth = lit(c['cloth'], L); skin = lit(c['skin'], L)
    limb(pen, sh, el, 40 * k, 34 * k, cloth, seed)
    limb(pen, el, wr, 33 * k, 25 * k, cloth if sleeve_full else skin, seed + 1)
    if not sleeve_full:  # manche courte : bord de manche
        mid = ((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2)
        limb(pen, sh, (sh[0] + (el[0] - sh[0]) * 0.62, sh[1] + (el[1] - sh[1]) * 0.62), 43 * k, 38 * k, cloth, seed + 2)
    else:
        pen.line([(wr[0] - 22, wr[1] - 6), (wr[0] + 22, wr[1] - 2)], 2.0, seed + 3, INK, 200)
    pen.push(M_t(*wr), M_r(-r(a2) + r(hand_rot)))
    draw_hand(pen, who, hand, L, seed + 10, s=1 if side > 0 else -1, tremble=tremble, t=t)
    pen.pop()
    return wr


def draw_torso(pen, who, L, seed, breathe=0.0, light=-1):
    c = CHARS[who]; sw = c['sw']; cloth = lit(c['cloth'], L)
    b = 1 + breathe * 0.012
    if who == 'lea':
        tor = [(-36, -4), (-sw, 26), (-sw - 14, 84), (-sw - 4, 260), (-sw + 4, 520), (sw - 4, 520), (sw + 4, 260), (sw + 14, 84), (sw, 26), (36, -4)]
    else:
        tor = [(-40, -6), (-sw, 22), (-sw - 18, 80), (-sw - 6, 270), (-sw + 6, 540), (sw - 6, 540), (sw + 6, 270), (sw + 18, 80), (sw, 22), (40, -6)]
    tor = [(x * b, y * (1 + breathe * 0.006)) for x, y in tor]
    pen.shape(tor, cloth, 4.4, seed)
    pen.clipped(tor, [(-light * 30, -20), (-light * 260, -20), (-light * 260, 600), (-light * 60, 600)], shd(c['cloth'], L) + (140,))
    r = random.Random(seed + 5)
    if who == 'lea':  # vrai motif de pyjama : petits pois crème
        pts = [(x, y) for y in range(40, 520, 46) for x in range(-sw + 20, sw - 10, 46)]
        for (x, y) in pts:
            x2 = x + (23 if (y // 46) % 2 else 0) + r.uniform(-3, 3)
            if abs(x2) < sw - 6: pen.dots([(x2, y + r.uniform(-3, 3))], 4.2, lit(c['cloth2'], L), 200)
        pen.line([(-46, 0), (-20, 46), (0, 58), (20, 46), (46, 0)], 3.0, seed + 6, INK, 230)  # encolure
    else:
        pen.line([(-44, -2), (-22, 30), (0, 38), (22, 30), (44, -2)], 3.2, seed + 6, INK, 230)
        pen.line([(-36, 6), (-18, 32), (0, 40), (18, 32), (36, 6)], 1.6, seed + 7, mix(cloth, INK, 0.5), 200)
    fabric_folds(pen, [[(-sw + 30, 160), (-sw + 60, 230), (-sw + 50, 320)], [(sw - 40, 200), (sw - 70, 280)], [(-20, 380), (10, 450), (0, 510)]], seed + 8, 140)
    return tor


def draw_neck(pen, who, L, seed, light=-1):
    c = CHARS[who]; w = 34 if who == 'lea' else 46
    neck = [(-w, -60), (-w - 4, 100), (w + 4, 100), (w, -60)]
    pen.shape(neck, lit(c['skin'], L), 3.4, seed, smooth=False)
    pen.clipped(neck, [(-80, -60), (80, -60), (80, 30), (-80, 44)], shd(c['skin'], L) + (170,))


def draw_legs_stand(pen, who, L, seed):
    c = CHARS[who]; pants = lit(c['cloth'] if who == 'lea' else (70, 76, 96), L)
    for s in (-1, 1):
        limb(pen, (s * 62, 500), (s * 64, 860), 70, 54, pants, seed + s)
        limb(pen, (s * 64, 860), (s * 66, 1180), 52, 40, pants, seed + 10 + s)
        pen.shape(ellipse_pts(s * 76, 1196, 56, 22, 14), lit((60, 50, 60), L) if who == 'thomas' else lit(c['skin'], L), 3, seed + 20 + s)


def draw_legs_sit(pen, who, L, seed):
    c = CHARS[who]; pants = lit(c['cloth'], L)
    for s, dx in ((-1, -60), (1, 60)):
        limb(pen, (dx, 520), (dx * 1.3 + 20 * s, 720), 62, 50, pants, seed + s)
        limb(pen, (dx * 1.3 + 20 * s, 720), (dx * 1.3 + 10 * s, 980), 44, 34, pants, seed + 10 + s)
        pen.shape(ellipse_pts(dx * 1.3 + 30 * s, 995, 52, 20, 14), lit(c['skin'], L), 3, seed + 20 + s)


# ---------------------------------------------------------------- personne complète
def person(pen, who, P, t, L='day', seed=0):
    """P : dict de pose. Clés : x,y,scale,rot,tilt,yaw,gaze,expr,vis,blink,breathe,armL,armR,baby,legs,light,tremble,cry"""
    light = P.get('light', -1)
    pen.push(M_t(P['x'], P['y']), M_s(P.get('scale', 1)), M_r(math.radians(P.get('rot', 0))))
    if P.get('legs') == 'sit': draw_legs_sit(pen, who, L, seed + 500)
    if P.get('legs') == 'stand': draw_legs_stand(pen, who, L, seed + 500)
    draw_torso(pen, who, L, seed + 100, P.get('breathe', 0), light)
    sw = CHARS[who]['sw']; full = who == 'lea'
    arms_front = []
    for side, key in ((-1, 'armL'), (1, 'armR')):
        a = P.get(key)
        if a and a.get('behind'):
            arm(pen, who, side, (side * (sw - 26), 72), a['a1'], a['a2'], a.get('hand', 'relaxed'), L, seed + 200 + side * 20, full, a.get('rot', 0), P.get('tremble', 0), t)
        elif a: arms_front.append((side, a))
    pen.push(M_t(0, -96), M_r(math.radians(P.get('tilt', 0))))
    draw_neck(pen, who, L, seed + 300, light)
    pen.push(M_t(0, -66))
    draw_head(pen, who, P['expr'], P.get('vis', 'rest'), P.get('yaw', 0), P.get('gaze', (0, 0)), L, light, P.get('blink', False), P.get('cry', False), seed + 400)
    pen.pop(); pen.pop()
    for side, a in arms_front:
        arm(pen, who, side, (side * (sw - 26), 72), a['a1'], a['a2'], a.get('hand', 'relaxed'), L, seed + 200 + side * 20, full, a.get('rot', 0), P.get('tremble', 0), t)
    if P.get('baby'):
        B = P['baby']; pen.push(M_t(B.get('x', 0), B.get('y', 250)), M_r(math.radians(B.get('rot', -62))), M_s(B.get('s', 1.0)))
        baby(pen, B.get('state', 'sleep'), t, L, seed + 700); pen.pop()
    pen.pop()


# ---------------------------------------------------------------- Noé, 6 mois
def baby(pen, state, t, L='night', seed=700):
    """repère : centre de la tête en (0,0), corps vers +y."""
    skin = lit((246, 196, 176), L); suit = lit((58, 108, 196), L); suit_sh = shd((58, 108, 196), L)
    kick = math.sin(t * 7) * (6 if state == 'cry' else 1.5)
    body = [(-56, 40), (-70, 120), (-60, 230), (-30, 262), (30, 262), (60, 230), (70, 120), (56, 40)]
    pen.shape(body, suit, 3.6, seed)
    pen.clipped(body, [(10, 0), (120, 0), (120, 300), (30, 300)], suit_sh + (150,))
    r = random.Random(seed + 1)  # motif : petites étoiles crème
    for _ in range(9):
        x, y = r.uniform(-48, 48), r.uniform(70, 240)
        pen.line([(x - 5, y), (x + 5, y)], 2.0, r.randint(0, 999), lit(PAL['cream'], L), 220); pen.line([(x, y - 5), (x, y + 5)], 2.0, r.randint(0, 999), lit(PAL['cream'], L), 220)
    for s in (-1, 1):  # bras potelés
        a = math.radians(30 * s + (kick * 3 * s if state == 'cry' else 0))
        p1 = (s * 58 + math.sin(a) * 40, 80 + math.cos(a) * 40)
        limb(pen, (s * 50, 70), p1, 18, 15, suit, seed + 5 + s, 3)
        pen.shape(ellipse_pts(p1[0], p1[1] + 12, 13, 13, 12), skin, 2.6, seed + 8 + s)
    head = ellipse_pts(0, 0, 66, 62, 30)
    pen.shape(head, skin, 4, seed + 10)
    pen.clipped(head, [(20, -80), (90, -80), (90, 80), (10, 80)], shd((246, 196, 176), L) + (110,))
    pen.ticks([(r.uniform(-34, 34), r.uniform(-62, -46)) for _ in range(12)], 8, -1.8, 1.4, seed + 11, lit((150, 100, 70), L), 200)
    for s in (-1, 1):
        pen.poly(ellipse_pts(s * 36, 20, 16, 11, 14), lit((240, 140, 130), L) + (110,))
    if state == 'cry':
        for s in (-1, 1):
            pen.line([(s * 34 - 13, -6), (s * 26, -2), (s * 34 + 13, -6)], 4, seed + 20 + s, INK)
            pen.line([(s * 30 - 10, -24), (s * 22, -28)], 3, seed + 22 + s, INK)
        o = 1 + 0.25 * math.sin(t * 9)
        pen.shape([(-16, 24), (16, 24), (12, 24 + 26 * o), (-12, 24 + 26 * o)], (70, 20, 24), 2.8, seed + 25, gaps=False)
        pen.poly(ellipse_pts(0, 24 + 20 * o, 8, 5, 10), (210, 100, 110))
    elif state == 'awake':
        for s in (-1, 1):
            pen.poly(ellipse_pts(s * 26, -4, 12, 13, 16), (30, 22, 30)); pen.poly(ellipse_pts(s * 26 - 3, -8, 3.5, 3.5, 8), (255, 255, 255))
            pen.line([(s * 26 - 13, -16), (s * 26 + 12, -18)], 3.4, seed + 20 + s, INK)
        pen.line([(-7, 30), (0, 33), (7, 30)], 2.6, seed + 25, INK)
    else:
        for s in (-1, 1): pen.line([(s * 26 - 12, -2), (s * 26, 4), (s * 26 + 12, -2)], 3.6, seed + 20 + s, INK)
        pen.line([(-6, 30), (6, 30)], 2.4, seed + 25, INK)
    pen.line([(4, 6), (8, 16), (2, 18)], 2.0, seed + 26, INK_FINE, 200)


# ---------------------------------------------------------------- Thomas couché (lit)
def sleeping_head(pen, who, eyes, t, L='night', seed=900, vis='rest', e=None):
    """tête posée sur l'oreiller, couchée sur le côté (rotation -78°)."""
    e = e or expr('sleep' if eyes == 'closed' else 'shock' if eyes == 'shock' else 'neutral')
    pen.push(M_r(math.radians(-78)))
    draw_head(pen, who, e, vis, 0.25, (0.3, 0), L, -1, eyes == 'closed', False, seed)
    pen.pop()
