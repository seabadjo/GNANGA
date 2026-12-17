# Découpe le rendu FL (rendu/themes.wav) en 5 morceaux d'après themes_epiques.json,
# avec fondu de sortie et normalisation, puis encode en OGG pour le jeu.
import json, os, subprocess, sys

ici = os.path.dirname(os.path.abspath(__file__))
FFMPEG = r'C:\Users\Yao\cbi\ffmpeg.exe'
SRC = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\Yao\Documents\Gnanga_sons\rendu\themes.wav'
WWW = os.path.join(ici, '..', '..', 'app', 'src', 'main', 'assets', 'www', 'audio')
os.makedirs(WWW, exist_ok=True)

import wave
with wave.open(SRC) as w: LONG = w.getnframes() / w.getframerate()

for t in json.load(open(os.path.join(ici, 'themes_epiques.json'), encoding='utf-8')):
    d, f = t['debut'], min(t['fin_queue'], LONG)
    dur = f - d
    out = os.path.join(WWW, t['nom'] + '.ogg')
    filtre = f"afade=t=in:d=0.05,afade=t=out:st={dur - 4:.2f}:d=4,loudnorm=I=-16:TP=-1.5:LRA=11"
    subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-ss', f'{d:.3f}', '-t', f'{dur:.3f}',
                    '-i', SRC, '-af', filtre, '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '3', out], check=True)
    print(t['nom'], f'{dur:.0f}s', f'{os.path.getsize(out) / 1e6:.1f} MB')
