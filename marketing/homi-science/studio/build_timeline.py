"""Construit la timeline de chaque épisode à partir des voix réelles (la vidéo suit la narration),
puis écrit : src/data.json (pour Remotion), les SRT et les pistes audio séparées (voix, musique, bruitages, mix)."""
import json, os, re, subprocess
import numpy as np
from scipy.io import wavfile

ROOT = os.path.dirname(os.path.abspath(__file__))
HS = os.path.dirname(ROOT)
SND = os.path.join(HS, 'HOMI_SOUND_LIBRARY')
OUT = os.path.join(HS, 'LIVRAISON')
SR = 48000
scripts = json.load(open(os.path.join(HS, 'HOMI_SCIENCE_TEMPLATES', 'scripts.json')))
durs = json.load(open(os.path.join(ROOT, 'public', 'durations.json')))

# Démonstrations avec les VRAIES captures de l'app (public/real) : (fichier, durée) ; « + » = toast de validation
TAPS = json.load(open(os.path.join(ROOT, 'public', 'real', 'taps.json')))
AURA_SEQ = [('01',1.0),('02',1.0),('03',0.5),('+04',2.6)]
REAL = {
 'E1': {'demo': [('', 0, [('01',1.0),('02',0.6),('+03',1.3),('04',1.1),('05',0.6),('+06',1.2),('07',0.6),('08',1.0),('09',1.6)])]},
 'E2': {'demo': [('', 0, [('01',1.4),('02',0.6),('03',1.8),('E3/06',2.4)])]},
 'E3': {'demo': [('', 0, [('01',1.0),('02',0.6),('+03',1.3),('04',0.6),('05',1.6),('06',1.6)])]},
 'E4': {'demo': [('Téléphone de maman', 0, [('01',1.0),('02',0.6),('03',0.6),('+04',1.6),('05',2.4),('09',3.0)]),
                 ('Téléphone de Sam (coparent)', 3.6, [('06',1.4),('07',0.6),('+08',3.6)])]},
 'E5': {'demo': [('', 0, [('01',1.4),('02',0.6),('03',2.0),('04',2.6)])]},
}
def plan(ep, folder, phones):
    out = []; tot = 0
    for label, off, seq in phones:
        t = off; shots = []; taps = []; oks = []
        for f, d in seq:
            ok = f.startswith('+'); f = f.lstrip('+'); fo = folder
            if '/' in f: fo, f = f.split('/')
            idx = int(f)
            if ok: oks.append(round(t + 0.15, 3))
            shots.append({'f': f'real/{fo}/{f}.png', 'start': round(t, 3), 'end': round(t + d, 3)})
            for tp in (TAPS.get(fo, []) if fo == folder else []):
                if tp['shot'] == idx: taps.append({'x': tp['x'], 'y': tp['y'], 'at': round(t + d - 0.12, 3)})
            t += d
        out.append({'label': label, 'start': off, 'shots': shots, 'taps': taps, 'oks': oks}); tot = max(tot, t)
    return out, tot
DEMO_MIN = {}

def mp3_to_np(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)
def wav(name):
    sr, x = wavfile.read(os.path.join(SND, name)); x = x.astype(np.float64)/32767
    return x.mean(1) if x.ndim == 2 else x
def place(buf, x, t, g=1.0):
    i = int(t*SR); j = min(len(buf), i+len(x)); buf[i:j] += x[:j-i]*g

def split_cues(text, start, dur):
    # coupe en segments lisibles (≤ 42 car.), durée proportionnelle au nombre de caractères
    parts = re.split(r'(?<=[.?!…,])\s+', text.strip()); segs = []
    for p in parts:
        words = p.split(); cur = ''
        for w in words:
            if len(cur)+len(w)+1 > 34 and cur: segs.append(cur); cur = w
            else: cur = (cur+' '+w).strip()
        if cur: segs.append(cur)
    tot = sum(len(s) for s in segs); t0 = start; cues = []
    for s in segs:
        d = dur*len(s)/tot; cues.append({'start': round(t0,3), 'end': round(t0+d,3), 'text': s}); t0 += d
    return cues

def srt_time(s):
    h=int(s//3600); m=int(s%3600//60); sec=s%60
    return f'{h:02}:{m:02}:{int(sec):02},{int(round((sec%1)*1000)):03}'

data = {}
for ep, sc in scripts.items():
    L = sc['lines']; t = 0.3; seg = {}; cues = []
    order = ['hook','explain'] + (['safe'] if 'safe' in L else []) + ['store','demo','aura','outro']
    real = {'demo': plan(ep, ep, REAL[ep]['demo']), 'aura': plan(ep, 'AURA', [('', 0, AURA_SEQ)])}
    for k in order:
        d = durs[f'{ep}-{k}']
        seg[k] = {'start': round(t,3), 'voice': d}
        cues += split_cues(L[k], t, d)
        span = max(d + 0.6, real[k][1] + 0.3) if k in real else (max(d + 1.0, 3.6) if k == 'store' else d + (0.6 if k == 'hook' else 0.5))
        seg[k]['end'] = round(t + span, 3); t += span
    total = round(t + 3.2, 2)  # signature finale
    seg['signature'] = {'start': round(t,3), 'end': total}
    data[ep] = {'title': sc['title'], 'caption': sc['caption'], 'segments': seg, 'cues': cues,
                'real': {k: v[0] for k, v in real.items()}, 'duration': total, 'lines': L}

    # ---- audio : voix / musique / bruitages
    n = int(SR*(total+0.5)); vo = np.zeros(n); mu = np.zeros(n); fx = np.zeros(n)
    for k in order: place(vo, mp3_to_np(os.path.join(ROOT,'public','vo',f'{ep}-{k}.mp3')), seg[k]['start'])
    pad = wav('pad_calm.wav'); reps = int(np.ceil(n/len(pad))); m = np.tile(pad, reps)[:n]
    fade = np.ones(n); fi = int(SR*1.5); fade[:fi] = np.linspace(0,1,fi); fade[-fi:] = np.linspace(1,0,fi)
    mu += m*fade*0.5
    night = ep in ('E1','E2','E3','E4')
    if night:
        amb = wav('night_ambience.wav'); a = np.tile(amb, int(np.ceil(n/len(amb))))[:n]
        e = np.zeros(n); e[:int(SR*seg['demo']['start'])] = 1; fx += a*e*0.35
    if ep in ('E1','E2'): place(fx, wav('clock_tick.wav'), 0.0, 0.5)
    tapn = 0
    for k in ('demo', 'aura'):
        place(fx, wav('whoosh.wav'), max(0, seg[k]['start'] - 0.3), 0.35)
        for ph in real[k][0]:
            for tp in ph['taps']: tapn += 1; place(fx, wav(f'tap_{(tapn % 3) + 1}.wav'), seg[k]['start'] + tp['at'], 0.6)
            for o in ph['oks']: place(fx, wav('success.wav'), seg[k]['start'] + o, 0.45)
    for k in ('explain','outro'): place(fx, wav('whoosh.wav'), max(0, seg[k]['start']-0.35), 0.35)
    place(fx, wav('signature.wav'), seg['signature']['start'], 0.5)
    place(fx, wav('whoosh.wav'), max(0, seg['store']['start'] - 0.3), 0.35); place(fx, wav('success.wav'), seg['store']['start'] + 1.6, 0.4)
    # ducking : la musique baisse sous la voix
    env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(SR*0.3))/int(SR*0.3), 'same')
    mu *= 1 - 0.65*np.clip(env*3, 0, 1)
    d = os.path.join(OUT, ep, 'audio'); os.makedirs(d, exist_ok=True)
    def wr(name, x, g):
        y = np.clip(x*g, -1, 1); wavfile.write(os.path.join(d, name), SR, (np.stack([y,y],1)*32767).astype(np.int16))
    wr('voix.wav', vo, 1.0); wr('musique.wav', mu, 0.55); wr('bruitages.wav', fx, 0.8)
    mix = vo*1.0 + mu*0.55 + fx*0.8; wr('mix_brut.wav', mix, 0.9)
    subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(d,'mix_brut.wav'),'-af',
        'highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9',
        '-ar','48000',os.path.join(d,'mix_final.wav')], check=True)
    os.remove(os.path.join(d,'mix_brut.wav'))
    with open(os.path.join(OUT, ep, f'HOMI_Science_S1_{ep}.srt'), 'w') as f:
        for i, c in enumerate(cues, 1): f.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}\n\n")
    print(ep, 'durée', total, 's')

json.dump(data, open(os.path.join(ROOT,'src','data.json'),'w'), ensure_ascii=False, indent=1)
