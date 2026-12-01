"""Décors originaux HOMI en 4 couches de profondeur (fond, arrière, milieu, premier plan) + accessoires."""
import math, random, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'animation_engine'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'rigs'))
from engine import *
from characters import lit, shd, hil, LIGHTS

B = (-700, -900, 1780, 2820)  # étendue monde des calques


def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def halo(pen, cx, cy, r, color, alpha=70, rings=6):
    for i in range(rings, 0, -1):
        pen.poly(ellipse_pts(cx, cy, r * i / rings, r * i / rings, 36), color + (int(alpha / rings * 1.6),))


def light_shaft(pen, pts, color, alpha=46):
    pen.poly(pts, color + (alpha,))


# ================================================================ accessoires
def suitcase(pen, x, y, w, h, L, seed, closed=True):
    body = lit((214, 120, 92), L); dark = shd((214, 120, 92), L)
    s = pen.shape(rrect(x, y, x + w, y + h, 26), body, 4.6, seed, smooth=False)
    pen.clipped(rrect(x, y, x + w, y + h, 26), rect(x + w * 0.62, y - 10, x + w + 20, y + h + 10), dark + (170,))
    for i in range(1, 4):  # nervures de coque
        xx = x + w * i / 4; pen.line([(xx, y + 18), (xx + 2, y + h - 18)], 2.0, seed + i, mix(dark, INK, 0.4), 160)
    pen.line([(x + 14, y + 14), (x + w - 14, y + 14), (x + w - 14, y + h - 14), (x + 14, y + h - 14)], 2.4, seed + 9, INK, 220, closed=True)
    pen.shape(rrect(x + w * 0.38, y - 46, x + w * 0.62, y + 6, 12), lit((60, 46, 52), L), 3.6, seed + 10, smooth=False)  # poignée
    pen.poly(rrect(x + w * 0.42, y - 32, x + w * 0.58, y - 4, 6), body)
    for xx in (x + 30, x + w - 30):  # roulettes
        pen.shape(ellipse_pts(xx, y + h + 12, 14, 14, 12), lit((40, 34, 40), L), 3, seed + int(xx))


def digital_clock(pen, x, y, L, text='03:17', seed=0):
    pen.shape(rrect(x - 10, y, x + 250, y + 110, 18), lit((44, 40, 56), L), 4, seed, smooth=False)
    pen.poly(rrect(x + 6, y + 16, x + 234, y + 94, 10), (24, 14, 18, 255))
    SEG = {'a': ((5, 0), (27, 0)), 'b': ((30, 3), (30, 29)), 'c': ((30, 35), (30, 61)), 'd': ((5, 64), (27, 64)),
           'e': ((2, 35), (2, 61)), 'f': ((2, 3), (2, 29)), 'g': ((5, 32), (27, 32))}
    DIG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
    for i, ch in enumerate(text):
        bx = x + 22 + i * 42
        if ch == ':':
            for yy in (y + 44, y + 70): pen.poly(ellipse_pts(bx + 10, yy, 4.5, 4.5, 8), (255, 130, 104, 255))
            continue
        for k, nm in enumerate(DIG.get(ch, '')):
            (x0, y0), (x1, y1) = SEG[nm]
            pen.line([(bx + x0, y + 24 + y0), (bx + x1, y + 24 + y1)], 6, seed + i * 10 + k, (255, 128, 104), 255, taper=(0.1, 0.1), wobble=0.1, samples=2)


def crib(pen, x, y, w, h, L, seed):
    wood = lit((236, 214, 182), L)
    pen.shape(rect(x, y + h - 40, x + w, y + h), wood, 4, seed, smooth=False)
    pen.shape(rect(x, y, x + w, y + 30), wood, 4, seed + 1, smooth=False)
    for i in range(10):
        xx = x + 20 + i * (w - 40) / 9
        pen.shape(rect(xx - 7, y + 30, xx + 7, y + h - 40), wood, 2.6, seed + 2 + i, smooth=False)
    for xx in (x - 10, x + w - 14):
        pen.shape(rect(xx, y - 30, xx + 24, y + h + 60), mix(wood, INK, 0.12), 4, seed + 20 + int(xx), smooth=False)


def mug(pen, x, y, color, L, seed):
    pen.shape(rrect(x, y, x + 70, y + 84, 10), lit(color, L), 3.6, seed, smooth=False)
    pen.line(ellipse_pts(x + 76, y + 40, 18, 20, 12, -math.pi / 2, math.pi / 2), 5, seed + 1, INK)
    pen.poly(ellipse_pts(x + 35, y + 4, 33, 7, 16), lit((90, 56, 40), L))


def bottle(pen, x, y, L, seed, fill=0.6):
    glass = lit((232, 240, 246), L)
    body = rrect(x, y + 60, x + 70, y + 230, 18)
    pen.shape(body, glass + (230,), 3.6, seed, smooth=False)
    pen.clipped(body, rect(x - 5, y + 230 - 170 * fill, x + 80, y + 240), lit((250, 244, 226), L) + (255,))
    for i in range(1, 6): pen.line([(x + 46, y + 230 - i * 28), (x + 66, y + 230 - i * 28)], 1.6, seed + i, INK, 200)
    pen.shape(rect(x - 4, y + 34, x + 74, y + 64), lit(PAL['amber'], L), 3.4, seed + 9, smooth=False)
    pen.shape([(x + 14, y + 34), (x + 24, y), (x + 46, y), (x + 56, y + 34)], lit((232, 190, 150), L), 3, seed + 10)


def iphone(pen, x, y, w, L, seed):
    h = w * 2.07
    pen.shape(rrect(x, y, x + w, y + h, w * 0.16), (30, 28, 34), 4, seed, smooth=False)
    return (x + w * 0.045, y + w * 0.045, x + w * 0.955, y + h - w * 0.045)


# ================================================================ CHAMBRE (nuit)
def bedroom_far(L='night'):
    def f(pen):
        wall = lit((70, 86, 168), L)
        pen.poly(rect(*B), wall)
        r = random.Random(3)
        for i in range(-8, 20):  # papier peint : rangées de tirets
            pen.dash_row(-700, -600 + i * 120, 1780, -600 + i * 120, 26, 1.8, 30 + i, mix(wall, PAL['lavender'], 0.5), 90)
        wall_marks(pen, -700, -900, 1780, 1600, 60, 4, INK_FINE, 50)
        # fenêtre : nuit, lune, halo
        pen.poly(rect(260, 220, 820, 760), (26, 36, 96))
        halo(pen, 640, 380, 190, (220, 230, 255), 60)
        pen.shape(ellipse_pts(640, 380, 54, 54, 26), (236, 238, 248), 3, 11)
        for _ in range(26): pen.dots([(r.uniform(270, 810), r.uniform(230, 740))], r.uniform(1, 2.4), (240, 240, 255), 200)
        pen.poly(rect(260, 600, 820, 760), (20, 26, 70))  # silhouettes d'immeubles
        for i in range(7):
            bx = 260 + i * 80; bh = r.uniform(60, 180)
            pen.poly(rect(bx, 760 - bh - 60, bx + 70, 760), (16, 22, 58))
            for j in range(3): pen.poly(rect(bx + 14 + j * 18, 700 - bh + r.uniform(0, 40), bx + 24 + j * 18, 716 - bh + r.uniform(0, 40)), (242, 180, 90, 160)) if r.random() < .3 else None
        pen.line([(260, 220), (820, 220), (820, 760), (260, 760)], 5, 12, INK, closed=True)
        pen.line([(540, 220), (540, 760)], 4, 13, INK); pen.line([(260, 490), (820, 490)], 4, 14, INK)
    return f


def bedroom_back(L='night'):
    def f(pen):
        cur = lit(PAL['lavender'], L)
        for x0, x1, s in ((150, 300, 1), (780, 930, -1)):  # rideaux à plis
            pen.shape([(x0, 180), (x1, 180), (x1 + s * 10, 860), (x0 - s * 10, 870)], cur, 4, int(x0))
            for k in range(1, 4): pen.line([(x0 + (x1 - x0) * k / 4, 200), (x0 + (x1 - x0) * k / 4 + 6, 850)], 2.2, int(x0) + k, INK, 140)
        pen.line([(120, 176), (960, 176)], 6, 21, INK)
        pen.shape(rect(1120, 300, 1360, 560), lit(PAL['cream'], L), 4, 22, smooth=False)  # cadre photo
        pen.poly(rect(1140, 320, 1340, 540), lit(PAL['amber'], L))
        pen.line([(1150, 500), (1220, 420), (1260, 470), (1300, 430), (1330, 520)], 3, 23, INK, 200)
        pen.shape(rect(-560, 420, -160, 450), lit((120, 90, 70), L), 3.6, 24, smooth=False)  # étagère
        for i in range(5): pen.shape(rect(-540 + i * 60, 330 + i % 2 * 20, -500 + i * 60, 420), lit([PAL['salmon'], PAL['amber'], PAL['cream']][i % 3], L), 3, 25 + i, smooth=False)
        pen.poly(rect(-700, 1580, 1780, 2820), lit((92, 66, 70), L))  # plancher
        plank_seams(pen, -700, 1580, 1780, 2820, 18, 26, 90)
        wood_grain(pen, -700, 1600, 1780, 2800, 27, INK_FINE, 50, 40)
    return f


def bedroom_mid(L='night', clock='03:17', lamp=True):
    def f(pen):
        wood = lit((150, 98, 74), L)
        pen.shape([(300, 780), (1040, 780), (1050, 1180), (290, 1180)], wood, 5, 31, smooth=False)  # tête de lit
        wood_grain(pen, 310, 800, 1030, 1170, 32, INK_FINE, 80, 30)
        pen.shape(rrect(560, 900, 900, 1060, 60), lit(PAL['cream'], L), 4, 33)  # oreiller Thomas
        pen.shape(rrect(330, 920, 600, 1070, 60), lit(PAL['cream'], L), 4, 34)  # oreiller Léa (vide)
        # table de nuit + lampe + réveil
        pen.shape(rect(1060, 1110, 1330, 1480), lit((120, 84, 66), L), 4.6, 35, smooth=False)
        pen.line([(1070, 1240), (1320, 1240)], 3, 36, INK, 200)
        pen.poly(ellipse_pts(1190, 1268, 14, 7, 10), lit(PAL['amber'], L))
        if lamp:
            halo(pen, 1240, 900, 300, (255, 150, 120), 90)
            pen.shape([(1180, 860), (1300, 860), (1330, 980), (1150, 980)], (255, 176, 140), 4, 37)
            pen.shape(rect(1232, 980, 1248, 1100), lit((60, 50, 60), L), 3, 38, smooth=False)
            pen.shape(ellipse_pts(1240, 1104, 50, 10, 14), lit((60, 50, 60), L), 3, 39)
        # couette (cache le corps de Thomas)
        duv = lit(PAL['cobalt'], L) if L != 'night' else (58, 74, 160)
        pen.shape([(270, 1040), (520, 1000), (1060, 1010), (1090, 1330), (1060, 1560), (260, 1560), (240, 1300)], duv, 5, 41)
        r = random.Random(42)
        for i in range(30):  # motif de couette : petits losanges crème
            x, y = r.uniform(300, 1030), r.uniform(1080, 1530)
            pen.line([(x - 8, y), (x, y - 8), (x + 8, y), (x, y + 8)], 1.8, 43 + i, mix(duv, PAL['cream'], 0.6), 190, closed=True)
        fabric_folds(pen, [[(620, 1080), (700, 1200), (690, 1320)], [(900, 1060), (960, 1190)], [(380, 1200), (450, 1380), (430, 1520)]], 44, 170)
        pen.poly(rect(260, 1560, 1090, 1620), lit((90, 60, 54), L))
        pen.line([(260, 1560), (1090, 1560)], 4, 45, INK)
        crib(pen, -600, 980, 560, 560, L, 46)
    return f


def bedroom_clock(L='night', text='03:17'):
    def f(pen): digital_clock(pen, 1070, 1000, L, text, 40)
    return f


def bedroom_fg(L='night', suit=True):
    def f(pen):
        if suit: suitcase(pen, 60, 1460, 430, 300, L, 51)
    return f


# ================================================================ CUISINE (soir / matin)
def kitchen_far(L='warm'):
    def f(pen):
        wall = lit((214, 206, 190) if L != 'night' else (90, 98, 160), L)
        pen.poly(rect(*B), wall)
        wall_marks(pen, -700, -900, 1780, 1700, 50, 61)
        sky = (255, 196, 140) if L == 'warm' else (196, 222, 246)
        pen.poly(rect(120, 260, 620, 780), lit(sky, L))
        if L == 'warm':
            pen.poly(rect(120, 600, 620, 780), mix(lit(sky, L), PAL['salmon'], 0.5))
        else:
            halo(pen, 520, 360, 200, (255, 250, 230), 80)
        pen.line([(120, 260), (620, 260), (620, 780), (120, 780)], 5, 62, INK, closed=True); pen.line([(370, 260), (370, 780)], 4, 63, INK)
    return f


def kitchen_back(L='warm', table=False):
    def f(pen):
        if table:
            pen.poly(rect(-700, 1180, 1780, 2820), lit((176, 168, 158), L))
            pen.line([(-700, 1180), (1780, 1180)], 3, 69, INK, 160)
        tile = lit(PAL['cream'], L)
        pen.poly(rect(-700, 800, 1780, 1180), tile)  # crédence carrelée
        for x in range(-700, 1780, 70): pen.line([(x, 800), (x + 1, 1180)], 1.4, x, INK_FINE, 90, taper=(0.02, 0.02))
        for y in range(800, 1180, 70): pen.line([(-700, y), (1780, y + 1)], 1.4, y, INK_FINE, 90, taper=(0.02, 0.02))
        sage = lit((140, 168, 150), L)
        for i in range(5):  # placards hauts
            x = 680 + i * 220
            pen.shape(rect(x, 200, x + 210, 700), sage, 4.4, 70 + i, smooth=False)
            pen.line([(x + 20, 220), (x + 190, 220), (x + 190, 680), (x + 20, 680)], 2, 75 + i, mix(sage, INK, 0.5), 150, closed=True)
            pen.shape(rect(x + 92, 600, x + 118, 612), lit((60, 50, 50), L), 2, 80 + i, smooth=False)
        pen.shape(rect(-700, 200, 80, 700), sage, 4.4, 85, smooth=False)
        if L == 'warm':  # suspension
            pen.line([(380, -900), (380, 120)], 3, 86, INK)
            halo(pen, 380, 190, 260, (255, 190, 120), 80)
            pen.shape([(300, 120), (460, 120), (520, 220), (240, 220)], lit(PAL['amber'], L), 4, 87)
    return f


def kitchen_mid(L='warm', table=False):
    def f(pen):
        wood = lit((196, 140, 96), L)
        if not table:
            pen.shape(rect(-700, 1180, 1780, 1250), lit(PAL['cream'], L), 4.6, 91, smooth=False)  # plan de travail
            pen.poly(rect(-700, 1250, 1780, 2820), lit((140, 168, 150), L))
            for i in range(-3, 9):
                x = i * 240; pen.line([(x, 1260), (x, 2820)], 3, 92 + i, INK, 160)
                pen.shape(rect(x + 100, 1300, x + 140, 1314), lit((60, 50, 50), L), 2, 100 + i, smooth=False)
            mug(pen, 900, 1096, PAL['salmon'], L, 110)
            for i in range(3): bottle(pen, -300 + i * 90, 950, L, 120 + i, 0.2 + i * 0.3)
            pen.shape([(1100, 1180), (1140, 1040), (1240, 1040), (1280, 1180)], lit((236, 236, 240), L), 3.6, 130)  # bouilloire
        else:
            pen.shape([(-200, 1360), (1280, 1360), (1400, 1700), (-320, 1700)], wood, 5, 140, smooth=False)  # table
            wood_grain(pen, -180, 1380, 1260, 1690, 141, INK_FINE, 90, 34)
            pen.poly(rect(-320, 1700, 1400, 1760), mix(wood, INK, 0.35))
    return f


def kitchen_fg(L='day', shaft=True):
    def f(pen):
        if shaft and L == 'day':
            light_shaft(pen, [(120, 260), (620, 260), (1300, 1800), (300, 1800)], (255, 236, 190), 40)
    return f


def table_props(L='day'):
    def f(pen):
        mug(pen, 140, 1300, PAL['salmon'], L, 150); mug(pen, 860, 1310, PAL['cobalt'], L, 151)
        pen.shape([(380, 1420), (700, 1400), (720, 1560), (370, 1580)], lit((250, 248, 240), L), 3.6, 152, smooth=False)
        for i in range(5): pen.line([(400, 1446 + i * 24), (690, 1430 + i * 24)], 1.4, 153 + i, (120, 150, 200), 160, taper=(0.02, 0.02))
    return f


# ================================================================ SALON (soir chaud)
def living_far(L='warm'):
    def f(pen):
        wall = lit((226, 170, 140), L)
        pen.poly(rect(*B), wall)
        for i in range(-12, 30):  # papier peint à rayures fines
            x = i * 90; pen.line([(x, -900), (x + 4, 1500)], 2, 200 + i, mix(wall, PAL['salmon'], 0.6), 120, taper=(0.02, 0.02))
        wall_marks(pen, -700, -900, 1780, 1500, 50, 201)
        pen.poly(rect(-700, 1500, 1780, 2820), lit((150, 104, 80), L))
        plank_seams(pen, -700, 1500, 1780, 2820, 16, 202, 90); wood_grain(pen, -700, 1520, 1780, 2800, 203, INK_FINE, 50, 44)
    return f


def living_mid(L='warm'):
    def f(pen):
        halo(pen, 1180, 700, 380, (255, 196, 120), 110)
        pen.shape([(1100, 600), (1260, 600), (1300, 760), (1060, 760)], lit(PAL['cream'], L), 4, 210)
        pen.shape(rect(1172, 760, 1188, 1460), lit((60, 50, 60), L), 3, 211, smooth=False)
        sofa = lit(PAL['cobalt'], L)
        pen.shape(rrect(-260, 1000, 900, 1260, 70), sofa, 5, 212)  # dossier
        pen.shape(rrect(-320, 1220, 960, 1500, 60), sofa, 5, 213)  # assise
        pen.shape(rrect(-360, 1080, -200, 1500, 60), mix(sofa, INK, 0.12), 5, 214)
        pen.shape(rrect(800, 1080, 980, 1500, 60), mix(sofa, INK, 0.12), 5, 215)
        pen.shape(rrect(-180, 1060, 120, 1250, 50), lit(PAL['amber'], L), 4, 216)  # coussin
        fabric_folds(pen, [[(200, 1240), (260, 1300)], [(500, 1250), (560, 1320)]], 217, 150)
    return f


def living_fg(L='warm'):
    def f(pen):
        pen.shape(rect(1040, 1380, 1780, 1460), lit((176, 124, 90), L), 5, 230, smooth=False)  # table basse / plan
        wood_grain(pen, 1050, 1390, 1770, 1450, 231, INK_FINE, 80, 20)
    return f


# ================================================================ inserts plein cadre
def insert_bg(color, seed=0, pattern=True):
    def f(pen):
        pen.poly(rect(*B), color)
        if pattern: wall_marks(pen, -700, -900, 1780, 2820, 80, seed, INK_FINE, 40)
    return f
