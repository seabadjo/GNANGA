# Écrit deux instruments SFZ à partir des échantillons VSCO 2 CE (CC0) :
#  GnangaKit.sfz   : percussions de guerre / afro (touches GM, couches de vélocité, round robin)
#  TalkingDrum.sfz : tumba accordée sur le clavier, pitch bend ±12 demi-tons pour les glissés
import os, re, glob
R = r'C:\Users\Yao\Documents\Gnanga_sons\vsco2'
P = os.path.join(R, 'Percussion')

def couches(motif):
    """fichiers du motif groupés par couche de vélocité (v1, v2...) puis round robin"""
    fs = sorted(glob.glob(os.path.join(P, motif)))
    par_v = {}
    for f in fs:
        m = re.search(r'_v(\d+)', os.path.basename(f))
        par_v.setdefault(int(m.group(1)) if m else 1, []).append(f)
    return [par_v[k] for k in sorted(par_v)]

def regions(cle, motif, vol=0, one_shot=True, tune=0):
    cs = couches(motif)
    if not cs: print('absent :', motif); return ''
    out = []
    n = len(cs)
    for i, rr in enumerate(cs):
        lo = 1 + i * 127 // n; hi = (i + 1) * 127 // n
        for j, f in enumerate(rr):
            rel = os.path.relpath(f, R).replace('\\', '/')
            seq = f' seq_length={len(rr)} seq_position={j + 1}' if len(rr) > 1 else ''
            out.append(f'<region> sample={rel} key={cle} lovel={lo} hivel={hi}{seq} volume={vol} tune={tune}'
                       + (' loop_mode=one_shot' if one_shot else ''))
    return '\n'.join(out)

KIT = [(35, 'bassdrum_rub*_v1.wav', 3), (36, 'BDrumNewhit_v*_Sum.wav', 2), (38, 'Snare2-HitSN_v*_Sum.wav', -2),
       (40, 'Snare2-rollSN_v*_Sum.wav', -4), (41, 'LogDrumLo_MedM_v*_Sum.wav', 0), (43, 'LogDrumHi_MedM_v*_Sum.wav', 0),
       (45, 'Tumba-HitN_v*_Sum.wav', 0), (47, 'Conga-HitN_v*_Sum.wav', 0), (48, 'Quinto-HitN_v*_Sum.wav', 0),
       (49, 'cymbal-crash1_*_rr*.wav', -6), (51, 'susCymb1-cresc-Long_v1.wav', -4), (52, 'gongHit_f*.wav', -2),
       (54, 'Tamb1-Hit_v*_Sum.wav', -8), (56, 'Tamb1-Shake_v*_Sum.wav', -8), (57, 'timpsnaretenor_f*.wav', 0),
       (58, 'Anvil_Hit1_v*_Sum.wav', -10), (60, 'Claves1_Hit_v*_Sum.wav', -6)]
with open(os.path.join(R, 'GnangaKit.sfz'), 'w') as f:
    f.write('// Gnanga - kit de percussions (VSCO 2 CE, CC0)\n<global> ampeg_release=0.6\n')
    for k, m, v in KIT: f.write(regions(k, m, v) + '\n')

# talking drum : la tumba (frappe ouverte, 3 vélocités) répartie sur 36-72, centre 52
with open(os.path.join(R, 'TalkingDrum.sfz'), 'w') as f:
    f.write('// Gnanga - talking drum (tumba VSCO 2 CE accordée, CC0)\n<global> bend_up=1200 bend_down=-1200 ampeg_release=0.25 loop_mode=one_shot\n')
    for i, rr in enumerate(couches('Tumba-HitN_v*_Sum.wav')):
        lo = 1 + i * 127 // 3; hi = (i + 1) * 127 // 3
        for j, s in enumerate(rr):
            rel = os.path.relpath(s, R).replace('\\', '/')
            f.write(f'<region> sample={rel} lokey=36 hikey=72 pitch_keycenter=52 lovel={lo} hivel={hi} seq_length={len(rr)} seq_position={j + 1}\n')
print('ok')
