"""Timeline des 3 vidéos de lancement (la vidéo suit la voix) + pistes audio + SRT."""
import json, os, re, subprocess
import numpy as np
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.abspath(__file__)); HS = os.path.dirname(ROOT)
SND = os.path.join(HS, 'HOMI_SOUND_LIBRARY'); SR = 48000
VO = os.path.join(ROOT, 'public', 'vo', 'launch')
TXT = {
 'L1a': "Et si toute votre vie de famille tenait dans une seule application ?",
 'L1b': "Votre grossesse, votre bébé, votre couple, votre organisation familiale et votre quotidien. Tout au même endroit.",
 'L1c': "Moins de charge mentale. Plus de temps pour l'essentiel.",
 'L1d': "HOMI. Votre famille, autrement. Maintenant disponible sur l'App Store.",
 'L2a': "Une application pour votre cycle. Une pour votre grossesse. Une pour bébé. Une pour les courses. Une pour votre planning…",
 'L2b': "Et si on simplifiait tout ça ?",
 'L2c': "De votre désir de grossesse jusqu'aux dix ans de votre enfant, HOMI vous accompagne à chaque étape.",
 'L2d': "Une famille. Une application. Un quotidien mieux organisé. HOMI, disponible dès maintenant sur l'App Store.",
 'L3a': "Penser aux vaccins. Au prochain biberon. Aux courses. Aux rendez-vous. Aux tâches ménagères. Et ne rien oublier…",
 'L3b': "Pourquoi faudrait-il qu'une seule personne pense à tout ?",
 'L3c': "Avec HOMI, partagez votre quotidien, synchronisez vos informations avec votre partenaire, répartissez les tâches, et retrouvez toutes les informations importantes de votre famille.",
 'L3d': "Parce qu'être parent, c'est aussi apprendre à fonctionner ensemble.",
 'L3e': "HOMI. Pour votre famille. Pour votre couple. Pour vous aussi. Disponible maintenant sur l'App Store.",
}
# (clé voix, début de la scène, décalage de la voix dans la scène, durée minimale de la scène)
PLAN = {
 'L1': [('L1a', 0.0, 0.4, 4.2), ('L1b', None, 0.2, 11.0), ('L1c', None, 0.2, 5.8), ('L1d', None, 0.3, 5.2)],
 'L2': [('L2a', 0.0, 0.3, 8.9), ('L2b', None, 0.1, 2.7), ('L2c', None, 0.4, 13.0), ('L2d', None, 0.3, 8.0)],
 'L3': [('L3a', 0.0, 0.3, 7.6), ('L3b', None, 0.9, 3.9), ('L3c', None, 0.2, 10.8), ('L3d', None, 0.2, 4.0), ('L3e', None, 0.3, 7.6)],
}
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def mp3(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)
def wav(n):
    sr, x = wavfile.read(os.path.join(SND, n)); x = x.astype(np.float64) / 32767
    return x.mean(1) if x.ndim == 2 else x
def place(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x));
    if j > i: buf[i:j] += x[:j - i] * g
def words(text, start, d):
    ws = text.split(); tot = sum(len(w) + 1 for w in ws); t = start; out = []
    for w in ws:
        wd = d * (len(w) + 1) / tot; out.append({'w': w, 's': round(t, 3), 'e': round(t + wd, 3)}); t += wd
    return out
def cues(text, start, d):
    parts = re.split(r'(?<=[.?!…,])\s+', text); segs = []
    for p in parts:
        cur = ''
        for w in p.split():
            if len(cur) + len(w) + 1 > 30 and cur: segs.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        if cur: segs.append(cur)
    tot = sum(len(s) for s in segs); t = start; out = []
    for s in segs:
        sd = d * len(s) / tot; out.append({'text': s, 'start': round(t, 3), 'end': round(t + sd, 3), 'words': words(s, t, sd)}); t += sd
    return out
def srt_t(s): return f'{int(s // 3600):02}:{int(s % 3600 // 60):02}:{int(s % 60):02},{int(round((s % 1) * 1000)):03}'

data = {}
for vid, plan in PLAN.items():
    t = 0.0; scenes = []; allc = []
    for k, s0, off, mind in plan:
        d = dur(os.path.join(VO, k + '.mp3')); start = t
        span = max(mind, off + d + 0.5)
        scenes.append({'key': k, 'start': round(start, 3), 'end': round(start + span, 3), 'vo': round(start + off, 3), 'voDur': round(d, 3)})
        allc += cues(TXT[k], start + off, d); t += span
    total = round(t + 0.4, 2)
    data[vid] = {'scenes': scenes, 'cues': allc, 'duration': total}
    n = int(SR * (total + 0.5)); vo = np.zeros(n); mu = np.zeros(n); fx = np.zeros(n)
    for sc in scenes: place(vo, mp3(os.path.join(VO, sc['key'] + '.mp3')), sc['vo'])
    pad = wav('pad_bright.wav'); m = np.tile(pad, int(np.ceil(n / len(pad))))[:n]
    env = np.ones(n); fi = int(SR * 1.2); env[:fi] = np.linspace(0, 1, fi); env[-fi:] = np.linspace(1, 0, fi)
    if vid == 'L3':  # oppression puis silence, la musique ne revient qu'avec HOMI
        s1, s2 = scenes[0], scenes[1]
        env[:int(SR * s2['start'] + SR * 1.6)] = 0
        k0 = int(SR * (s2['start'] + 1.6)); env[k0:k0 + fi] = np.linspace(0, 1, fi)
        place(fx, wav('drone_rise.wav'), 0.2, 0.55)
        for i in range(9): place(fx, wav('ping.wav'), 0.5 + i * 0.75, 0.35 + i * 0.03)
    mu += m * env * 0.6
    for sc in scenes[1:]: place(fx, wav('whoosh.wav'), max(0, sc['start'] - 0.3), 0.35)
    place(fx, wav('impact_soft.wav'), scenes[-1]['start'], 0.4)
    place(fx, wav('success.wav'), scenes[-1]['end'] - 2.0, 0.45)
    duck = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(SR * 0.3)) / int(SR * 0.3), 'same'); mu *= 1 - 0.6 * np.clip(duck * 3, 0, 1)
    out = os.path.join(HS, 'LIVRAISON', 'LANCEMENT', vid, 'audio'); os.makedirs(out, exist_ok=True)
    def wr(nm, x, g):
        y = np.clip(x * g, -1, 1); wavfile.write(os.path.join(out, nm), SR, (np.stack([y, y], 1) * 32767).astype(np.int16))
    wr('voix.wav', vo, 1); wr('musique.wav', mu, 0.55); wr('bruitages.wav', fx, 0.8); wr('mix_brut.wav', vo + mu * 0.55 + fx * 0.8, 0.9)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(out, 'mix_brut.wav'), '-af', 'highpass=f=60,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', os.path.join(out, 'mix_final.wav')], check=True)
    os.remove(os.path.join(out, 'mix_brut.wav'))
    with open(os.path.join(HS, 'LIVRAISON', 'LANCEMENT', vid, f'HOMI_Lancement_{vid}.srt'), 'w') as f:
        for i, c in enumerate(allc, 1): f.write(f"{i}\n{srt_t(c['start'])} --> {srt_t(c['end'])}\n{c['text']}\n\n")
    print(vid, total, [(s['key'], s['start'], s['end']) for s in scenes])
json.dump(data, open(os.path.join(ROOT, 'src', 'launch.json'), 'w'), ensure_ascii=False, indent=1)
