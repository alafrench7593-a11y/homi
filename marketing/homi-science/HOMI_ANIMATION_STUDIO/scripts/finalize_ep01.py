"""Assemblage EP01 : concat des plans (copie de flux), mux audio, SRT, script, liste des plans, storyboard PDF, planches QA."""
import os, sys, subprocess, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'episodes', 'EP01'))
import ep01 as E
from PIL import Image, ImageDraw, ImageFont

R = os.path.join(ROOT, 'renders', 'EP01'); D = os.path.join(ROOT, 'episodes', 'EP01'); QC = os.path.join(ROOT, 'quality_control', 'EP01')
os.makedirs(QC, exist_ok=True)
run = lambda *a: subprocess.run(list(a), check=True)

# ---- concat + mux
for tag, suf in (() if os.environ.get('SKIP_CONCAT') else (('FINAL', ''), ('CLEAN', '_clean'))):
    lst = os.path.join(R, f'concat{suf}.txt')
    with open(lst, 'w') as f:
        for s in E.SHOTS: f.write(f"file '{os.path.join(R, 'shots', s['name'] + suf + '.mp4')}'\n")
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(R, f'video{suf}.mp4'))
    run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(R, f'video{suf}.mp4'), '-i', os.path.join(R, 'audio', 'mix_final.wav'),
        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', os.path.join(D, f'HOMI_EP01_{tag}.mp4'))

# ---- SRT
def ts(s): return f'{int(s // 3600):02}:{int(s % 3600 // 60):02}:{int(s % 60):02},{int(round((s % 1) * 1000)):03}'
with open(os.path.join(D, 'HOMI_EP01_CAPTIONS.srt'), 'w') as f:
    for i, c in enumerate(E.chunks(), 1): f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['text']}\n\n")

# ---- liste des plans
with open(os.path.join(D, 'HOMI_EP01_SHOTLIST.md'), 'w') as f:
    f.write('# HOMI EP01 — Liste des plans\n\n30 i/s · 1080×1920 · un MP4 par plan dans `renders/EP01/shots/`.\n\n| # | Plan | Début | Fin | Durée | Cadre | Action / dialogue |\n|---|---|---|---|---|---|---|\n')
    for i, s in enumerate(E.SHOTS, 1):
        f.write(f"| {i} | `{s['name']}` | {s['t0']:.2f} | {s['t1']:.2f} | {s['t1'] - s['t0']:.2f} s | {s['kind']}{' + whip' if s['whip'] else ''} | {s['desc']} |\n")

# ---- script
with open(os.path.join(D, 'HOMI_EP01_SCRIPT.md'), 'w') as f:
    f.write("# HOMI — Épisode 01 : « Elle a préparé sa valise pendant qu'il dormait. »\n\n"
            "Fiction. Personnages originaux : Léa (29 ans), Thomas (32 ans), Noé (6 mois).\n\n"
            "Voix (Sume, Sonic 3.6, voix de catalogue, aucune personne réelle imitée) : narratrice « Maëlle B », Léa « Inaya », Thomas « Maxime ».\n\n")
    for k, s in sorted(E.START.items(), key=lambda kv: kv[1]):
        who = {'narr': 'NARRATRICE', 'lea': 'LÉA', 'thomas': 'THOMAS'}[E.SPEAKER(k)]
        f.write(f"- **{s:05.2f} s — {who}** : {E.TEXT[k]}\n")
    f.write("\nCarton final : **HOMI — Votre famille, mieux organisée.** · Disponible sur l’App Store · "
            "« Essai gratuit de 3 jours, puis abonnement payant, facturé automatiquement sauf annulation au moins 24 h avant la fin de l’essai. »\n\n"
            "HOMI est présenté comme un outil d'organisation partagée : pas de thérapie de couple, pas de promesse de résultat.\n")

# ---- storyboard PDF (image du milieu de chaque plan) + planches QA début / milieu / fin
font = ImageFont.truetype(E.FONT.replace('800ExtraBold', '500Medium'), 22); fontb = ImageFont.truetype(E.FONT, 30)
thumbs = []
for i, s in enumerate(E.SHOTS, 1):
    p = os.path.join(R, 'shots', s['name'] + '_clean.mp4'); dur = s['t1'] - s['t0']; row = []
    for j, frac in enumerate((0.04, 0.5, 0.96)):
        out = os.path.join(QC, f"{i:02d}_{s['name']}_{j}.png")
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, min(dur * frac, dur - 3 / 30)):.3f}', '-i', p, '-frames:v', '1', out)
        row.append(Image.open(out).convert('RGB'))
    sheet = Image.new('RGB', (3 * 360, 640)); [sheet.paste(im.resize((360, 640)), (k * 360, 0)) for k, im in enumerate(row)]
    sheet.save(os.path.join(QC, f"{i:02d}_{s['name']}_sheet.jpg"), quality=85)
    thumbs.append((s, row[1]))
pages = []
for k in range(0, len(thumbs), 6):
    pg = Image.new('RGB', (1654, 2339), (250, 246, 238)); d = ImageDraw.Draw(pg)
    d.text((80, 60), "HOMI EP01 — Storyboard · « Elle a préparé sa valise pendant qu'il dormait. »", font=fontb, fill=(31, 27, 26))
    for n, (s, im) in enumerate(thumbs[k:k + 6]):
        x = 80 + (n % 3) * 510; y = 150 + (n // 3) * 1080
        pg.paste(im.resize((450, 800)), (x, y)); d.rectangle([x, y, x + 450, y + 800], outline=(31, 27, 26), width=3)
        idx = E.SHOTS.index(s) + 1
        d.text((x, y + 812), f"{idx:02d} · {s['name']} · {s['t0']:.1f}–{s['t1']:.1f} s · {s['kind']}", font=font, fill=(35, 58, 140))
        words = s['desc'].split(); line = ''; yy = y + 845
        for w in words:
            if d.textlength(line + ' ' + w, font=font) > 450: d.text((x, yy), line, font=font, fill=(31, 27, 26)); yy += 28; line = w
            else: line = (line + ' ' + w).strip()
        d.text((x, yy), line, font=font, fill=(31, 27, 26))
    pages.append(pg)
pages[0].save(os.path.join(D, 'HOMI_EP01_STORYBOARD.pdf'), save_all=True, append_images=pages[1:], resolution=150)
print('finalisé')
