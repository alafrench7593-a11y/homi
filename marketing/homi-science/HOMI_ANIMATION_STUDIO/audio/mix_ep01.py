"""Pistes audio EP01 : voix, musique (bibliothèque HOMI, générée maison), bruitages synthétisés, mix -14 LUFS."""
import os, sys, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'episodes', 'EP01'))
import ep01 as E

SR = 48000; N = int(SR * (E.TOTAL + 0.5)); SND = os.path.join(os.path.dirname(ROOT), 'HOMI_SOUND_LIBRARY')
OUT = os.path.join(ROOT, 'renders', 'EP01', 'audio'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(5)


def wav(n):
    sr, x = wavfile.read(os.path.join(SND, n)); x = x.astype(np.float64) / 32767
    return x.mean(1) if x.ndim == 2 else x


def place(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


def bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


def env(n, a=0.005, r=0.05):
    e = np.ones(n); ia, ir = int(a * SR), int(r * SR); e[:ia] = np.linspace(0, 1, ia); e[-ir:] = np.linspace(1, 0, ir); return e


def zipper(dur, rate0=40, rate1=90):
    n = int(dur * SR); x = np.zeros(n); t = 0.0
    while t < dur:
        r = rate0 + (rate1 - rate0) * t / dur; i = int(t * SR); k = int(0.004 * SR)
        if i + k < n: x[i:i + k] += rng.normal(0, 1, k) * np.exp(-np.linspace(0, 6, k))
        t += 1 / r * rng.uniform(0.8, 1.2)
    return bp(x, 1500, 9000) * 0.5


def baby_cry(dur):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n); s = 0
    while s < dur:  # sanglots : vagues de 0,9–1,3 s
        L = rng.uniform(0.9, 1.3); i0, i1 = int(s * SR), min(n, int((s + L) * SR)); tt = t[i0:i1] - s
        f0 = 430 + 120 * np.sin(np.pi * tt / L) + 25 * np.sin(2 * np.pi * 6 * tt)
        ph = 2 * np.pi * np.cumsum(f0) / SR; sig = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 9))
        sig = bp(sig, 600, 4000) + 0.3 * bp(sig, 1800, 3200)
        out[i0:i1] += sig * np.sin(np.pi * tt / L) ** 0.6; s += L + rng.uniform(0.15, 0.35)
    return out / (np.abs(out).max() + 1e-9) * 0.55


def rustle(dur, g=0.4):
    n = int(dur * SR); return bp(rng.normal(0, 1, n), 400, 5000) * env(n, 0.08, 0.2) * g * (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 9, n))))


def step():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 85 * t) * np.exp(-t * 40) + bp(rng.normal(0, 1, n), 200, 1500) * np.exp(-t * 60) * 0.4) * 0.8


def scribble(dur):
    n = int(dur * SR); m = (np.sin(np.linspace(0, dur * 2 * np.pi * 5, n)) > -0.2).astype(float)
    return bp(rng.normal(0, 1, n), 2500, 8000) * m * 0.25


def clink():
    n = int(0.6 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2300, 9), (3410, 12), (5120, 16))) * 0.2


def pen_circle(dur): return bp(rng.normal(0, 1, int(dur * SR)), 3000, 9000) * 0.18 * env(int(dur * SR), 0.05, 0.1)


vo = np.zeros(N); mu = np.zeros(N); fx = np.zeros(N)
for k, s in E.START.items():
    place(vo, E.load_mp3(os.path.join(E.VO, k + '.mp3')), s, 1.0 if k[0] != 'L' or k != 'L1' else 0.8)

# ---- musique : nappe calme la nuit, silence absolu pendant la réplique centrale, nappe claire au matin
calm = wav('pad_calm.wav'); bright = wav('pad_bright.wav')
m1 = np.tile(calm, 5)[:N]; m2 = np.tile(bright, 5)[:N]
e1 = np.zeros(N); e2 = np.zeros(N)
def ramp(e, a, b, v0, v1): i, j = int(a * SR), int(b * SR); e[i:j] = np.linspace(v0, v1, j - i)
def hold(e, a, b, v): e[int(a * SR):int(b * SR)] = v
ramp(e1, 0.3, 3, 0, 0.55); hold(e1, 3, 37.6, 0.55); ramp(e1, 37.6, 38.4, 0.55, 0)  # coupe avant le silence
ramp(e1, 43.8, 46.6, 0, 0.45); hold(e1, 46.6, 60.0, 0.45); ramp(e1, 60.0, 62.0, 0.45, 0)
ramp(e2, 61.0, 63.0, 0, 0.5); hold(e2, 63.0, 89.0, 0.5); ramp(e2, 89.0, 91.0, 0.5, 0)
mu = m1 * e1 + m2 * e2

# ---- bruitages (pic aligné sur l'image d'impact)
amb = np.tile(wav('night_ambience.wav'), 6)[:N]; ea = np.zeros(N)
hold(ea, 0, 29.6, 0.35); hold(ea, 46.6, 61.0, 0.35); fx += amb * ea
place(fx, zipper(0.35, 70, 110), 0.02, 0.9)                     # noir : fermeture qui claque
tick = wav('clock_tick.wav'); place(fx, tick[:int(1.9 * SR)], 0.4, 0.5)
place(fx, zipper(1.7, 25, 60), 2.4, 0.8)                         # main tremblante
place(fx, rustle(0.8, 0.25), 4.3)                                # Léa assise
place(fx, baby_cry(4.0), 8.75, 0.55); place(fx, baby_cry(1.6) * np.linspace(1, 0, int(1.6 * SR)), 12.75, 0.4)
place(fx, rustle(1.2, 0.35), 15.1)                                # elle prend Noé
for c in E.n4_cuts()[:5]: place(fx, wav('ping.wav'), c - 0.05, 0.25)
place(fx, clink(), E.n4_cuts()[0] + 0.3, 0.6)                    # biberons
place(fx, pen_circle(0.6), E.n4_cuts()[1], 1.0)                  # cercle au stylo
place(fx, rustle(0.6, 0.5), E.n4_cuts()[2] + 0.1)                # sac de courses
place(fx, rustle(0.7, 0.3), E.n4_cuts()[3] + 0.1)                # linge
place(fx, tick[:int(1 * SR)], E.n4_cuts()[4], 0.5)               # réveil 04:02
for i in range(6): place(fx, wav('ping.wav'), 25.6 + i * 0.25 + 0.2, 0.12)  # pensées qui apparaissent
for t in np.arange(31.0, 32.1, 0.36): place(fx, step(), t, 0.5)  # pas de Thomas
place(fx, wav('impact_soft.wav'), 40.3, 0.0)
place(fx, wav('drone_rise.wav')[:int(3.0 * SR)] * np.linspace(0.2, 1, int(3.0 * SR)), 41.0, 0.35)  # tension sous « ta mère »
place(fx, wav('impact_soft.wav'), 43.75, 0.6)                    # réaction de Thomas
place(fx, rustle(1.0, 0.4), 47.3); place(fx, rustle(1.0, 0.5), 50.4)
place(fx, clink(), 61.4, 0.4)
place(fx, scribble(3.3), 64.2, 1.0)
place(fx, wav('notification.wav'), 67.8, 0.35)
for tt in (1.15, 2.4): place(fx, wav('tap_1.wav'), 67.6 + tt, 0.8)
place(fx, rustle(1.4, 0.25), 77.2); place(fx, wav('success.wav'), 79.6, 0.0)
for s in E.SHOTS:
    if s['whip']: place(fx, wav('whoosh.wav'), s['t0'] - 0.3, 0.4)
place(fx, wav('signature.wav'), 86.5, 0.55)

# ---- ducking de la musique et des ambiances sous les voix
act = (np.abs(vo) > 0.01).astype(float); k = int(0.35 * SR)
cs = np.concatenate([[0], np.cumsum(act)]); idx = np.arange(N); lo = np.clip(idx - k // 2, 0, N); hi = np.clip(idx + k // 2, 0, N)
duck = np.clip((cs[hi] - cs[lo]) / k * 3, 0, 1)
mu *= 1 - 0.55 * duck

def wr(nm, x, g=1.0):
    y = np.clip(x * g, -1, 1); wavfile.write(os.path.join(OUT, nm), SR, (np.stack([y, y], 1) * 32767).astype(np.int16))

wr('voix.wav', vo); wr('musique.wav', mu, 1.6); wr('bruitages.wav', fx, 0.8)
mix = vo + mu * 1.6 + fx * 0.8; wr('mix_brut.wav', mix / max(1, np.abs(mix).max()), 0.95)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'mix_brut.wav'), '-af',
                'highpass=f=60,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000',
                '-t', str(E.TOTAL), os.path.join(OUT, 'mix_final.wav')], check=True)
os.remove(os.path.join(OUT, 'mix_brut.wav'))
print('audio ok')
