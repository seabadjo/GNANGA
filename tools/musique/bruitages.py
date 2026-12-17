# Prépare les bruitages du combat (sources CC0, téléchargées dans Documents\Gnanga_sons\sfx_dl) :
#  - Kenney "Impact Sounds" (kenney.nl, CC0)        : coups, garde, pas, chutes, cloche
#  - OpenGameArt "Swishes sound pack" (CC0)          : sifflement des coups
#  - OpenGameArt "male grunt/yelling sounds" (CC0)   : efforts, cris
#  - OpenGameArt "hurt sound effects" (CC0)          : douleur
#  - OpenGameArt "Crowd shouting ambience" (CC0)     : foule
#  - OpenGameArt "Applause in a large hall" (CC0)    : applaudissements
# Sortie : app/src/main/assets/www/sfx/*.ogg (mono, 22 kHz, silences coupés, crête normalisée).
import os, subprocess

FF = r'C:\Users\Yao\cbi\ffmpeg.exe'
S = r'C:\Users\Yao\Documents\Gnanga_sons\sfx_dl'
K = os.path.join(S, 'x_kenney_impact', 'Audio')
Y = os.path.join(S, 'x_yelling', 'yelling sounds')
W = os.path.join(S, 'x_swishes', 'swishes')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'app', 'src', 'main', 'assets', 'www', 'sfx')
os.makedirs(OUT, exist_ok=True)

TRIM = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse'
L = []  # (sortie, source, filtre en plus, gain de crête dB)
for i in range(5):
    L += [(f'coup{i}', f'{K}/impactPunch_medium_00{i}.ogg', '', -1),
          (f'lourd{i}', f'{K}/impactPunch_heavy_00{i}.ogg', '', -1),
          (f'garde{i}', f'{K}/impactSoft_medium_00{i}.ogg', '', -6),
          (f'pas{i}', f'{K}/footstep_carpet_00{i}.ogg', '', -14),
          (f'chute{i}', f'{K}/impactSoft_heavy_00{i}.ogg', ',lowpass=f=2500', -2)]
for i, n in enumerate([3, 4, 5, 7, 8, 9]):
    L.append((f'swish{i}', f'{W}/swish-{n}.wav', '', -8))
for i, n in enumerate(['3grunt1', '3grunt2', '3grunt3', '3grunt4', '3grunt5', '1yell1', '1yell2', '2yell1']):
    L.append((f'effort{i}', f'{Y}/{n}.wav', ',atrim=0:0.7,afade=t=out:st=0.5:d=0.2', -6))
for i, n in enumerate(['hurt_01_0', 'hurt_02', 'hurt_03', 'hurt_04', 'hurt_05', 'hurt_06']):
    L.append((f'douleur{i}', f'{S}/{n}.mp3', '', -5))
L += [('cri_ko', f'{Y}/3yell13.wav', ',atrim=0:2.5,afade=t=out:st=2:d=0.5', -3),
      ('cloche', f'{K}/impactBell_heavy_000.ogg', '', -2),
      ('foule', f'{S}/crowd_shouting.ogg', ',afade=t=in:d=1,afade=t=out:st=25:d=2', -12),
      ('applaudir', f'{S}/applause.wav', ',atrim=0:9,afade=t=in:d=0.5,afade=t=out:st=7:d=2', -6)]

tot = 0
for nom, src, extra, crete in L:
    f = (TRIM if nom not in ('foule', 'applaudir') else 'anull') + extra
    out = os.path.join(OUT, nom + '.ogg')
    # 1) mesure de la crête, 2) gain pour l'amener à `crete` dB
    r = subprocess.run([FF, '-hide_banner', '-i', src, '-af', f + ',volumedetect', '-f', 'null', '-'], capture_output=True, text=True)
    mx = float([l for l in r.stderr.splitlines() if 'max_volume' in l][0].split(':')[1].split()[0])
    subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error', '-i', src, '-af', f + f',volume={crete - mx}dB',
                    '-ac', '1', '-ar', '22050', '-c:a', 'libvorbis', '-q:a', '2', out], check=True)
    tot += os.path.getsize(out)
print(len(L), 'sons,', round(tot / 1e6, 2), 'Mo')
