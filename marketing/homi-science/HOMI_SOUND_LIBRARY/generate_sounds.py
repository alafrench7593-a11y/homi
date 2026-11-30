"""HOMI_SOUND_LIBRARY — bruitages et nappes 100 % originaux, synthétisés (aucune licence tierce).
Usage : python3 generate_sounds.py  -> écrit les .wav (48 kHz) dans ce dossier.
"""
import numpy as np, os
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 48000
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)

def t(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.1):
    e = np.ones(n); ai = int(SR*a); ri = int(SR*r)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri) ** 2
    return e
def lp(x, f, o=2): b, a = butter(o, f/(SR/2)); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f/(SR/2), 'high'); return lfilter(b, a, x)
def save(name, x, peak=0.8):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x / (np.abs(x).max() + 1e-9) * peak
    wavfile.write(os.path.join(OUT, name), SR, (x * 32767).astype(np.int16))

def tone(f, d, decay=6.0):
    x = t(d); return np.sin(2*np.pi*f*x) * np.exp(-decay*x)

# Pression tactile : clic doux (bois)
def tap(seed):
    n = rng.standard_normal(int(SR*0.04)) * np.exp(-np.linspace(0, 30, int(SR*0.04)))
    return lp(hp(n, 900), 4500) + 0.4*tone(1800+seed*120, 0.04, 80)
for i in range(3): save(f'tap_{i+1}.wav', tap(i), 0.5)

# Validation : deux notes montantes (do-mi)
ok = np.concatenate([tone(1046.5, 0.12, 18), tone(1318.5, 0.35, 9)])
save('success.wav', ok, 0.55)

# Notification : carillon trois notes (sol-do-mi)
chime = np.zeros(int(SR*1.0))
for k, (f, s) in enumerate([(784, 0), (1046.5, 0.12), (1318.5, 0.24)]):
    seg = tone(f, 0.7, 5) + 0.3*tone(f*2, 0.7, 9); i = int(SR*s); chime[i:i+len(seg)] += seg[:len(chime)-i]
save('notification.wav', chime, 0.55)

# Transition : souffle doux (bruit filtré balayé)
n = rng.standard_normal(int(SR*0.8)); e = np.sin(np.linspace(0, np.pi, len(n)))**2
save('whoosh.wav', lp(hp(n, 300), 2500) * e, 0.35)

# Tic-tac d'horloge (1 s)
tick = np.zeros(SR); c = lp(hp(rng.standard_normal(600), 2000), 7000) * np.exp(-np.linspace(0, 12, 600))
tick[:600] += c; tick[SR//2:SR//2+600] += 0.7*c
save('clock_tick.wav', np.tile(tick, 4), 0.35)

# Ambiance de nuit : bruit rose très doux + souffle d'aération
def pink(nsamp):
    w = np.fft.rfft(rng.standard_normal(nsamp)); f = np.fft.rfftfreq(nsamp); f[0] = 1
    return np.fft.irfft(w / np.sqrt(f), nsamp)
amb = lp(pink(SR*20), 900)
save('night_ambience.wav', amb, 0.25)

# Nappe musicale (pad) : accord Fa maj9 -> Ré m7, très doux, 24 s, boucle
def pad(freqs, d):
    x = t(d); s = np.zeros_like(x)
    for f in freqs:
        for det in (-0.6, 0, 0.6):
            s += np.sin(2*np.pi*(f+det)*x + rng.uniform(0, 6)) / len(freqs)
    return lp(s, 1800) * env(len(x), 1.5, 1.5)
chords = [[174.6, 220, 261.6, 329.6, 392], [146.8, 220, 261.6, 349.2, 440], [130.8, 196, 246.9, 329.6, 392], [174.6, 220, 261.6, 329.6, 392]]
music = np.concatenate([pad(c, 6) for c in chords])
L = music; R = np.roll(music, 300)
save('pad_calm.wav', np.stack([L, R], 1), 0.3)

# Glockenspiel doux pour la signature
sig = np.zeros(int(SR*2.5))
for f, s in [(523.25, 0), (659.25, 0.18), (783.99, 0.36), (1046.5, 0.6)]:
    seg = tone(f, 1.8, 3) + 0.2*tone(f*3, 1.8, 6); i = int(SR*s); sig[i:i+len(seg)] += seg[:len(sig)-i]
save('signature.wav', sig, 0.5)
print('ok', sorted(f for f in os.listdir(OUT) if f.endswith('.wav')))

# --- Lancement : montée oppressante, ping de rappel, nappe lumineuse, impact doux
x = t(7.0); f = 55 + 25 * x / 7
drone = (np.sin(2*np.pi*f*x) + 0.5*np.sin(2*np.pi*f*1.5*x) + 0.3*lp(rng.standard_normal(len(x)), 400)) * (x / 7) ** 1.6
save('drone_rise.wav', drone, 0.6)
save('ping.wav', tone(1567.98, 0.35, 14) + 0.4*tone(2349.3, 0.35, 18), 0.4)
bright = np.concatenate([pad([261.6, 329.6, 392, 493.9, 587.3], 6), pad([220, 277.2, 329.6, 440, 554.4], 6), pad([293.7, 349.2, 440, 523.3, 659.3], 6), pad([261.6, 329.6, 392, 493.9, 587.3], 6)])
save('pad_bright.wav', np.stack([bright, np.roll(bright, 240)], 1), 0.3)
imp = lp(rng.standard_normal(int(SR*1.2)), 180) * np.exp(-np.linspace(0, 6, int(SR*1.2))) + 0.6*tone(65.4, 1.2, 3)
save('impact_soft.wav', imp, 0.6)
print('lancement ok')
