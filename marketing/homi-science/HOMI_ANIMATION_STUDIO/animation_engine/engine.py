"""HOMI Animation Studio — moteur de dessin et de rendu.

Tout est dessiné par code : aucune image générée, aucun asset copié.
- ink()      : trait encré à épaisseur variable (Catmull-Rom, pression, pointes effilées, tremblé)
- Pen        : dessin vectoriel suréchantillonné avec pile de transformations affines
- Camera     : poussée, dérive, parallaxe par profondeur
- treat()    : traitement final (unsharp, chroma, décalage RVB, bloom, chaleur, noirs relevés, vignette, grain)
- Captions   : sous-titres jaunes nets, brûlés après le traitement
"""
import math, random, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 2
INK = (23, 11, 8)          # #170B08
INK_FINE = (77, 20, 10)    # #4D140A
FONT = '/home/user/homi/homi-film/public/fonts/Manrope_800ExtraBold.ttf'

# ---------------------------------------------------------------- palette verrouillée
PAL = dict(cobalt=(35, 58, 140), cobalt_d=(22, 34, 84), salmon=(238, 143, 120), cream=(246, 236, 216),
           lavender=(168, 155, 203), amber=(242, 180, 90))


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ---------------------------------------------------------------- bruit déterministe
def vnoise(seed, n=64):
    r = random.Random(seed); return [r.uniform(-1, 1) for _ in range(n)]


def smooth_noise(vals, t):
    """bruit 1D lissé, t en [0, len)"""
    n = len(vals); i = int(math.floor(t)) % n; f = t - math.floor(t); f = f * f * (3 - 2 * f)
    return vals[i] * (1 - f) + vals[(i + 1) % n] * f


# ---------------------------------------------------------------- géométrie
def catmull(pts, samples=8, closed=False):
    P = [np.array(p, float) for p in pts]
    if len(P) < 3:
        return [tuple(p) for p in np.linspace(P[0], P[-1], samples * 2)]
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(samples):
            t = s / samples; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-2])
    return [tuple(p) for p in out]


def ink(pts, width=4.0, seed=0, taper=(0.25, 0.3), wobble=0.6, swell=0.35, closed=False, samples=8):
    """Polyline -> polygone plein à épaisseur variable (pression qui gonfle, extrémités en pointe, tremblé)."""
    c = np.array(catmull(pts, samples, closed))
    if len(c) < 2:
        return []
    seg = np.diff(c, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); s = np.concatenate([[0], np.cumsum(L)])
    tot = s[-1] if s[-1] > 0 else 1; u = s / tot
    tang = np.gradient(c, axis=0); tn = np.hypot(tang[:, 0], tang[:, 1]) + 1e-9
    nrm = np.stack([-tang[:, 1] / tn, tang[:, 0] / tn], 1)
    nz = vnoise(seed, 32)
    w = np.empty(len(c))
    for i, t in enumerate(u):
        p = 1.0 + swell * math.sin(math.pi * t) + 0.18 * smooth_noise(nz, t * 6)
        if not closed:
            a, b = taper
            if a > 0 and t < a: p *= (t / a) ** 0.7
            if b > 0 and t > 1 - b: p *= ((1 - t) / b) ** 0.7
        w[i] = max(0.0, width * 0.5 * p)
    wob = np.array([smooth_noise(nz, 7 + t * 9) for t in u]) * wobble
    ctr = c + nrm * wob[:, None]
    left = ctr + nrm * w[:, None]; right = ctr - nrm * w[:, None]
    return [tuple(p) for p in np.concatenate([left, right[::-1]])]


def jitter(pts, amt=1.2, seed=0):
    r = random.Random(seed); return [(x + r.uniform(-amt, amt), y + r.uniform(-amt, amt)) for x, y in pts]


def ellipse_pts(cx, cy, rx, ry, n=28, a0=0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (0 if a1 - a0 >= 2 * math.pi - 1e-6 else 1))]


def rrect(x0, y0, x1, y1, r, n=5):
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return pts


def lerp_pts(a, b, t):
    return [(a[i][0] + (b[i][0] - a[i][0]) * t, a[i][1] + (b[i][1] - a[i][1]) * t) for i in range(len(a))]


# ---------------------------------------------------------------- affine
def M_t(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
def M_r(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
def M_s(sx, sy=None): return np.array([[sx, 0, 0], [0, sx if sy is None else sy, 0], [0, 0, 1]], float)


class Pen:
    """Dessin vectoriel suréchantillonné. Coordonnées locales -> matrice courante -> pixels."""

    def __init__(self, w=W, h=H, ss=SS, bg=None, M=None):
        self.w, self.h, self.ss = w, h, ss
        self.img = Image.new('RGBA', (w * ss, h * ss), bg + (255,) if bg else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img, 'RGBA')
        self.M = (M if M is not None else np.eye(3)).copy(); self.stack = []

    def push(self, *mats):
        self.stack.append(self.M.copy())
        for m in mats: self.M = self.M @ m

    def pop(self): self.M = self.stack.pop()

    @property
    def scale(self): return math.sqrt(abs(np.linalg.det(self.M[:2, :2])))

    def tx(self, pts):
        if not pts: return []
        a = np.array(pts, float); a = a @ self.M[:2, :2].T + self.M[:2, 2]; a *= self.ss
        return [tuple(p) for p in a]

    def poly(self, pts, fill):
        p = self.tx(pts)
        if len(p) >= 3: self.d.polygon(p, fill=fill if len(fill) == 4 else fill + (255,))

    def line(self, pts, width=4, seed=0, color=INK, alpha=255, closed=False, **kw):
        """width = épaisseur visée en pixels écran (bornée 1,5–7 px comme une plume fine)."""
        if len(pts) < 2: return
        sc = self.scale; wpx = max(1.5, min(7.5, width * min(1.0, 0.45 + 0.55 * sc)))
        pl = ink(pts, wpx / max(sc, 1e-6), seed, closed=closed, **kw)
        self.poly(pl, color + (alpha,))

    def shape(self, pts, fill, lw=4, seed=0, outline=True, jit=0.8, smooth=True, color=INK, gaps=True):
        """aplat découpé à la main + contour encré en plusieurs coups de plume."""
        base = catmull(pts, 6, closed=True) if smooth else pts
        base = jitter(base, jit / max(self.scale, 0.3), seed)
        self.poly(base, fill)
        if outline and lw > 0:
            n = len(base); r = random.Random(seed + 7)
            k = 3 if gaps else 1; starts = sorted(r.sample(range(n), k)) if n > 6 and gaps else [0]
            for i, s0 in enumerate(starts):
                e = starts[(i + 1) % len(starts)] if len(starts) > 1 else s0 + n
                if e <= s0: e += n
                seg = [base[j % n] for j in range(s0, e + 2)]
                self.line(seg, lw, seed + i, color, taper=(0.12, 0.12), samples=1)
        return base

    def clipped(self, clip_pts, shape_pts, fill):
        """remplit shape ∩ clip (ombre portée cel à bord net)."""
        a = self.tx(catmull(clip_pts, 6, True)); b = self.tx(shape_pts)
        if len(a) < 3 or len(b) < 3: return
        xs = [p[0] for p in a]; ys = [p[1] for p in a]
        x0, y0 = int(max(0, min(xs))), int(max(0, min(ys))); x1, y1 = int(min(self.img.width, max(xs) + 2)), int(min(self.img.height, max(ys) + 2))
        if x1 <= x0 or y1 <= y0: return
        m1 = Image.new('L', (x1 - x0, y1 - y0), 0); m2 = m1.copy()
        ImageDraw.Draw(m1).polygon([(x - x0, y - y0) for x, y in a], fill=255)
        ImageDraw.Draw(m2).polygon([(x - x0, y - y0) for x, y in b], fill=fill[3] if len(fill) == 4 else 255)
        m = ImageChops.multiply(m1, m2)
        self.img.paste(Image.new('RGBA', m.size, fill[:3] + (255,)), (x0, y0), m)

    def ticks(self, pts, length=6, angle=0.5, width=2, seed=0, color=INK, alpha=200):
        r = random.Random(seed)
        for x, y in pts:
            a = angle + r.uniform(-0.3, 0.3); l = length * r.uniform(0.6, 1.2)
            self.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], width, r.randint(0, 9999), color, alpha, taper=(0.4, 0.5), wobble=0.1, samples=2)

    def dots(self, pts, r=1.4, color=INK, alpha=160):
        for x, y in pts:
            self.poly(ellipse_pts(x, y, r, r, 8), color + (alpha,))

    def dash_row(self, x0, y0, x1, y1, n=8, width=2, seed=0, color=INK, alpha=150):
        rr = random.Random(seed)
        for i in range(n):
            t0 = i / n + rr.uniform(0, 0.03); t1 = t0 + 0.5 / n
            self.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], width, seed + i, color, alpha, taper=(0.3, 0.3), wobble=0.2, samples=2)

    def text(self, x, y, s, size, color=INK, font=None, alpha=255):
        (px, py), = self.tx([(x, y)])
        f = ImageFont.truetype(font or FONT.replace('800ExtraBold', '500Medium'), max(6, int(size * self.scale * self.ss)))
        self.d.text((px, py), s, font=f, fill=color + (alpha,))

    def out(self):
        return self.img.reduce(self.ss) if self.ss > 1 else self.img


# ---------------------------------------------------------------- textures réutilisables
def wood_grain(pen, x0, y0, x1, y1, seed=0, color=INK_FINE, alpha=70, step=26):
    r = random.Random(seed); y = y0 + step * 0.5
    while y < y1:
        pts = []; ph = r.uniform(0, 6)
        for i in range(9):
            x = x0 + (x1 - x0) * i / 8; pts.append((x, y + 3 * math.sin(ph + i * 0.9)))
        pen.line(pts, 1.6, r.randint(0, 999), color, alpha, taper=(0.15, 0.2))
        if r.random() < 0.3:  # noeud
            cx = r.uniform(x0 + 30, x1 - 30); pen.line(ellipse_pts(cx, y + 6, 14, 5, 12), 1.4, r.randint(0, 999), color, alpha, closed=True)
        y += step * r.uniform(0.8, 1.3)


def plank_seams(pen, x0, y0, x1, y1, n, seed=0, alpha=110):
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n; pen.line([(x, y0), (x + 2, y1)], 2.2, seed + i, INK, alpha, taper=(0.05, 0.05))


def wall_marks(pen, x0, y0, x1, y1, n=40, seed=0, color=INK_FINE, alpha=55):
    r = random.Random(seed)
    pen.dots([(r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n)], 1.3, color, alpha)
    pen.ticks([(r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(n // 3)], 7, 1.2, 1.5, seed + 1, color, alpha)


def fabric_folds(pen, pts_list, seed=0, alpha=150):
    for i, pts in enumerate(pts_list):
        pen.line(pts, 2.4, seed + i, INK, alpha, taper=(0.3, 0.6))


# ---------------------------------------------------------------- caméra
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)


def spring(t, k=10.0, damp=5.5):
    """0 -> 1 avec dépassement (snap puis stabilisation)."""
    if t <= 0: return 0.0
    return 1 - math.exp(-damp * t) * math.cos(k * t)


class Camera:
    """cx, cy, zoom (+ rot) interpolés entre deux clés, avec micro-dérive."""

    def __init__(self, a, b=None, curve=ease, drift=4.0, seed=0, shake=0.0):
        self.a, self.b, self.curve, self.drift, self.seed, self.shake = a, b or a, curve, drift, seed, shake
        self.nz = vnoise(seed, 32); self.nz2 = vnoise(seed + 1, 32)

    def at(self, u, t):
        e = self.curve(u)
        cx, cy, z = [self.a[i] + (self.b[i] - self.a[i]) * e for i in range(3)]
        rot = (self.a[3] if len(self.a) > 3 else 0) + ((self.b[3] if len(self.b) > 3 else 0) - (self.a[3] if len(self.a) > 3 else 0)) * e
        cx += smooth_noise(self.nz, t * 0.6) * self.drift; cy += smooth_noise(self.nz2, t * 0.5) * self.drift
        if self.shake:
            cx += smooth_noise(self.nz, t * 14) * self.shake; cy += smooth_noise(self.nz2, t * 13) * self.shake
        return cx, cy, z, rot

    @staticmethod
    def matrix(cx, cy, z, rot=0.0, depth=1.0, ref=(540, 960)):
        """monde -> écran ; depth<1 = plus loin (moins de parallaxe)."""
        zd = z ** depth; ccx = ref[0] + (cx - ref[0]) * depth; ccy = ref[1] + (cy - ref[1]) * depth
        return M_t(W / 2, H / 2) @ M_r(rot * depth) @ M_s(zd) @ M_t(-ccx, -ccy)


class Layer:
    """calque de décor pré-rendu (rendu une fois, transformé à chaque image)."""

    def __init__(self, draw_fn, bounds=(-500, -700, 1580, 2620), scale=1.0, blur=0, depth=1.0):
        self.x0, self.y0, x1, y1 = bounds; self.k = scale; self.depth = depth
        w, h = int((x1 - self.x0) * scale), int((y1 - self.y0) * scale)
        pen = Pen(w, h, SS, M=M_s(scale) @ M_t(-self.x0, -self.y0)); draw_fn(pen)
        self.img = pen.out()
        if blur: self.img = self.img.filter(ImageFilter.GaussianBlur(blur))

    def render(self, cam_params):
        Mw = Camera.matrix(*cam_params, depth=self.depth) @ M_t(self.x0, self.y0) @ M_s(1 / self.k)
        inv = np.linalg.inv(Mw)
        return self.img.transform((W, H), Image.AFFINE, tuple(inv[:2].flatten()), Image.BICUBIC)


# ---------------------------------------------------------------- traitement final
@functools.lru_cache(1)
def _vignette():
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    return np.clip(1 - 0.38 * np.clip(d - 0.45, 0, 1) ** 1.6, 0, 1)[..., None].astype(np.float32)


@functools.lru_cache(1)
def _mottle():
    r = np.random.default_rng(7); m = r.normal(0, 1, (H // 24 + 8, W // 24 + 8)).astype(np.float32)
    im = Image.fromarray(((m * 30) + 128).clip(0, 255).astype(np.uint8)).resize(((W // 24 + 8) * 24, (H // 24 + 8) * 24), Image.BICUBIC)
    return (np.asarray(im, np.float32) - 128) / 128


def treat(img, t, warmth=1.0):
    """image RGB 1080x1920 -> image traitée (finition celluloïd)."""
    img = img.convert('RGB')
    img = img.filter(ImageFilter.GaussianBlur(0.55))                     # adoucir l'encre ~1 px
    img = img.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=2))
    y, cb, cr = img.convert('YCbCr').split()                            # chroma plus floue que la luminance
    cb = cb.filter(ImageFilter.GaussianBlur(1.6)); cr = cr.filter(ImageFilter.GaussianBlur(1.6))
    img = Image.merge('YCbCr', (y, cb, cr)).convert('RGB')
    a = np.asarray(img, np.float32)
    a[:, 2:, 0] = a[:, :-2, 0]; a[:, :-2, 2] = a[:, 2:, 2]                # décalage des canaux ~2 px
    small = Image.fromarray(np.clip((a - 170) * 2.2, 0, 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR)
    bloom = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR), np.float32)
    a = a + bloom * 0.16
    a[..., 0] *= 1.0 + 0.035 * warmth; a[..., 2] *= 1.0 - 0.035 * warmth  # chaleur
    lift = np.array([30, 18, 14], np.float32)                           # noirs relevés vers le brun
    a = lift + a * (1 - lift / 255)
    mo = _mottle(); ox = int(t * 6) % 24; oy = int(t * 4) % 24          # marbrure lente
    a *= (1 + 0.025 * mo[oy:oy + H, ox:ox + W])[..., None]
    a *= _vignette()
    g = np.random.default_rng(int(t * 1000)).normal(0, 4.2, (H, W)).astype(np.float32)  # grain luminance seule
    a += g[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- sous-titres
@functools.lru_cache(8)
def _font(size): return ImageFont.truetype(FONT, size)


def caption(img, text, age_frames, y=1470, size=86):
    """1 à 3 mots, jaune #FFE21A, contour sombre ; 3 premières images atténuées."""
    if not text: return img
    img = img.convert('RGBA'); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = _font(size); text = text.strip()
    bb = d.textbbox((0, 0), text, font=f, stroke_width=10)
    while bb[2] - bb[0] > W - 120 and size > 50:
        size -= 6; f = _font(size); bb = d.textbbox((0, 0), text, font=f, stroke_width=10)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]
    a = 150 if age_frames < 3 else 255
    d.text((x + 4, y + 6), text, font=f, fill=(20, 8, 6, int(a * 0.55)), stroke_width=10, stroke_fill=(20, 8, 6, int(a * 0.55)))
    d.text((x, y), text, font=f, fill=(255, 226, 26, a), stroke_width=10, stroke_fill=(23, 11, 8, a))
    return Image.alpha_composite(img, lay).convert('RGB')


def title_text(img, text, y, size=64, color=(246, 236, 216), alpha=255, font=FONT):
    img = img.convert('RGBA'); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(font, size); bb = d.textbbox((0, 0), text, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), text, font=f, fill=color + (alpha,))
    return Image.alpha_composite(img, lay).convert('RGB')
