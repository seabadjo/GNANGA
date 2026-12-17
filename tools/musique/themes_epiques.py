# Cinq thèmes épiques de Gnanga (~3 min chacun), écrits à la suite dans un seul MIDI (tempo par thème),
# joués dans FL Studio avec VS Chamber Orchestra 2 (CC0) via sforzando, puis découpés en 5 fichiers.
#  1 « Désert de guerre » 72 BPM  ré phrygien — chant de guerre (esprit Dune), tambours lourds, cuivres graves
#  2 « Le Trône »         96 BPM  mi mineur   — talking drum qui dit GNAN-GA, fanfare royale (esprit Wakanda)
#  3 « Fierté »          104 BPM  sol majeur  — thème héroïque de champion (esprit K'Santé), chœur tribal
#  4 « L'Arène »         132 BPM  do mineur   — musique de combat : ostinato de cordes, tambours, cuivres
#  5 « Héritage »         84 BPM  la mineur   — thème de menu, montée lente vers le majeur
import struct, os, json

PPQ = 480
PISTES = ['Percussions', 'Talking drum', 'Timbales', 'Cors', 'Trombones', 'Tuba',
          'Violons', 'Violoncelles', 'Contrebasses', 'Choeur']
CANAL = {p: (i if i < 9 else 10) for i, p in enumerate(PISTES)}
EV = {p: [] for p in PISTES}
tempos, reperes, FIN = [], [], [0]
BASE = 0

def vlq(n):
    out = [n & 0x7F]; n >>= 7
    while n: out.append((n & 0x7F) | 0x80); n >>= 7
    return bytes(reversed(out))

def note(p, t, l, h, v):
    if not 0 < h < 128: return
    a = BASE + int(t * PPQ); b = BASE + int((t + l) * PPQ) - 4
    EV[p].append((a, 2, bytes([0x90 | CANAL[p], h, max(1, min(127, int(v)))])))
    EV[p].append((b, 0, bytes([0x80 | CANAL[p], h, 0])))

def bend(p, t, val):
    v = int(8192 + max(-1, min(1, val)) * 8191)
    EV[p].append((BASE + int(t * PPQ), 1, bytes([0xE0 | CANAL[p], v & 0x7F, v >> 7])))

def accord(p, t, l, hs, v):
    for h in hs: note(p, t, l, h, v)

# kit (GnangaKit.sfz)
BD, BIG, SN, ROLL, LOGL, LOGH, TUMBA, CONGA, QUINTO, CRASH, SWELL, GONG, TAMB, SHAKE, TENOR, ANVIL, CLAVE = \
    35 + 1, 35, 38, 40, 41, 43, 45, 47, 48, 49, 51, 52, 54, 56, 57, 58, 60

def gnanga(t, h=52, v=110):
    """le talking drum dit GNAN-GA : syllabe qui monte, puis syllabe grave qui retombe"""
    note('Talking drum', t, 0.75, h, v); bend('Talking drum', t, 0)
    bend('Talking drum', t + 0.25, 0.12); bend('Talking drum', t + 0.5, 0.22)
    note('Talking drum', t + 0.75, 1, h - 5, v - 10); bend('Talking drum', t + 0.75, 0)
    bend('Talking drum', t + 1.2, -0.12); bend('Talking drum', t + 1.6, -0.25); bend('Talking drum', t + 1.74, 0)

def nouveau(nom, bpm, mesures):
    global BASE
    BASE = FIN[0]
    tempos.append((BASE, bpm))
    reperes.append([nom, BASE, BASE + mesures * 4 * PPQ])
    FIN[0] = BASE + (mesures + 3) * 4 * PPQ          # 3 mesures de queue de réverbération

def plan(bpm, parts):
    """découpe ~3 min en sections : parts = [(nom, poids)] → [(nom, début, nb mesures)]"""
    total = round(180 * bpm / 240)
    tot_p = sum(p for _, p in parts); out, m = [], 0
    for i, (n, p) in enumerate(parts):
        nb = total - m if i == len(parts) - 1 else max(2, round(total * p / tot_p / 2) * 2)
        out.append((n, m, nb)); m += nb
    return out, total

# ---------- motifs de tambours selon le style et l'intensité (0 à 4) ----------
def tambours(b, m, i, style):
    if i <= 0: return
    if style == 'guerre':
        for d, v in [(0, 120), (1.5, 95), (2, 110), (3, 100), (3.5, 90)][: 2 + i]: note('Percussions', b + d, 0.5, BD, v)
        note('Percussions', b, 1, BIG, 127 if m % 2 == 0 else 105)
        if i >= 2:
            for d in (1, 3): note('Percussions', b + d, 0.5, TENOR, 100)
        if i >= 3:
            for k in range(8): note('Percussions', b + k * 0.5, 0.25, LOGL if k % 2 else LOGH, 70 + 30 * (k % 4 == 0))
        if i >= 4:
            for k in range(16): note('Percussions', b + k * 0.25, 0.2, SN, 55 + 35 * (k % 4 == 0))
    elif style == 'afro':
        for d, h, v in [(0, TUMBA, 105), (0.75, CONGA, 80), (1.5, QUINTO, 90), (2, TUMBA, 100), (2.75, CONGA, 85), (3.25, QUINTO, 75), (3.5, CONGA, 90)]:
            note('Percussions', b + d, 0.25, h, v)
        if i >= 2:
            for d in (0, 2.5): note('Percussions', b + d, 0.5, BD, 115)
            note('Percussions', b + 1, 0.5, TENOR, 95); note('Percussions', b + 3, 0.5, SN, 105)
        if i >= 3:
            for k in range(8): note('Percussions', b + k * 0.5, 0.25, SHAKE, 60 + 25 * (k % 2 == 0))
        if i >= 4: note('Percussions', b, 1, BIG, 115)
    elif style == 'marche':
        for d, v in [(0, 122), (0.75, 95), (1.5, 110), (2, 118), (3, 105), (3.5, 95)][: 2 + i]: note('Percussions', b + d, 0.5, BD, v)
        if i >= 2: note('Percussions', b + 1, 0.5, TENOR, 105); note('Percussions', b + 3, 0.5, SN, 108)
        if i >= 3:
            for d, h in [(0, CLAVE), (0.75, CLAVE), (1.5, CLAVE), (2.5, CLAVE), (3, CLAVE)]: note('Percussions', b + d, 0.25, h, 80)
            for d, h, v in [(0.5, CONGA, 85), (1.25, QUINTO, 80), (2.5, TUMBA, 95), (3.25, CONGA, 80)]: note('Percussions', b + d, 0.25, h, v)
        if i >= 4: note('Percussions', b, 1, BIG, 120 if m % 2 == 0 else 100)
    elif style == 'action':
        for d in ([0, 2] if i < 3 else [0, 0.75, 1.5, 2, 2.75, 3.5]): note('Percussions', b + d, 0.5, BD, 120)
        if i >= 2:
            for d in (1, 3): note('Percussions', b + d, 0.5, SN, 112)
        if i >= 3:
            for k in range(16): note('Percussions', b + k * 0.25, 0.2, LOGH if k % 2 else LOGL, 60 + 40 * (k % 4 == 0))
        if i >= 4:
            note('Percussions', b, 1, BIG, 125); note('Percussions', b + 2, 1, BIG, 110)
            for k in range(4): note('Percussions', b + k + 0.5, 0.25, ANVIL, 70)
    if m % 8 == 0 and i >= 2: note('Percussions', b, 4, CRASH, 105 + 5 * i)
    if m % 8 == 7 and i >= 2: note('Percussions', b + 2, 2, ROLL, 100 + 5 * i)

# ---------- un thème complet ----------
def theme(nom, bpm, gamme, grille, phrase, reponse, style, parts, talking=False, chant=None):
    """gamme : liste de hauteurs MIDI (degrés) ; grille : [(basse, [accord])] par mesure, cyclique ;
    phrase / reponse : 4 mesures [(temps, durée, degré)] ; parts : sections de plan()"""
    sections, total = plan(bpm, parts)
    nouveau(nom, bpm, total)
    deg = lambda d, tr=0: gamme[d % len(gamme)] + 12 * (d // len(gamme)) + tr
    INT = {'intro': 1, 'A': 2, 'B': 3, 'pont': 1, 'A2': 4, 'final': 4, 'outro': 0}
    for sec, debut, nb in sections:
        i = INT[sec]; tr = 2 if sec == 'final' else 0            # modulation d'un ton au final
        for k in range(nb):
            m = debut + k; b = m * 4
            basse, acc = grille[m % len(grille)]
            basse += tr; acc = [h + tr for h in acc]
            # cordes graves : tenue (intro/pont/outro) ou ostinato en croches
            note('Contrebasses', b, 4, basse, 70 + 12 * i)
            if sec in ('intro', 'pont', 'outro'):
                note('Violoncelles', b, 4, basse + 12, 60 + 10 * k % 40)
                accord('Choeur', b, 4, acc, 50 + 6 * k if sec != 'outro' else 70 - 6 * k)
            else:
                pas = 0.25 if style == 'action' else 0.5
                for j in range(int(4 / pas)):
                    note('Violoncelles', b + j * pas, pas * 0.8, basse + 12 + (7 if j % 4 == 2 else 12 if j % 8 == 5 else 0), 80 + 25 * (j % 4 == 0))
            # tenues aiguës et cuivres graves
            if i >= 2: accord('Violons', b, 4, [h + 12 for h in acc], 60 + 10 * i)
            if i >= 3: note('Tuba', b, 4, basse, 85 + 8 * i)
            if i >= 3 and style in ('guerre', 'action'):
                accord('Trombones', b, 1.5, [basse + 12, basse + 19], 100); accord('Trombones', b + 2.5, 1.5, [basse + 13, basse + 20], 95)
            # timbales
            if i >= 2: note('Timbales', b, 1, basse + 12 if basse < 40 else basse, 95 + 7 * i)
            if sec == 'pont' and k >= nb - 2:
                for j in range(16): note('Timbales', b + j * 0.25, 0.25, basse + 12 if basse < 40 else basse, 60 + 4 * j + 30 * (k - nb + 2))
            tambours(b, m, i, style)
            # talking drum
            if talking and (sec in ('intro', 'pont') or (i >= 2 and m % 2 == 0)):
                gnanga(b, 52 + tr, 100 + 5 * i); gnanga(b + 2, 55 + tr, 95)
            # chant d'appel / réponse du chœur
            if chant and i >= 2 and sec != 'pont':
                for t, l, d, v in chant: note('Choeur', b + t, l, deg(d, tr), v)
        # mélodie : phrase puis réponse, par blocs de 4 mesures
        if sec in ('A', 'B', 'A2', 'final'):
            for blk in range(0, nb - nb % 4, 4):
                motif = phrase if (blk // 4) % 2 == 0 else reponse
                bb = (debut + blk) * 4
                for t, l, d in motif:
                    h = deg(d, tr)
                    note('Cors', bb + t, l, h, 100 + 5 * i)
                    if sec in ('B', 'A2', 'final'): note('Violons', bb + t, l, h + 12, 90 + 5 * i)
                    if sec in ('A2', 'final'): note('Trombones', bb + t, l, h - 12, 105); note('Choeur', bb + t, l, h, 100)
                    if sec == 'final': note('Choeur', bb + t, l, h + 12, 95)
        if sec == 'intro': note('Percussions', debut * 4, 8, GONG, 100)
        if sec == 'pont': note('Percussions', (debut + nb - 1) * 4, 4, SWELL, 105)
        if sec == 'outro':
            b = debut * 4
            basse, acc = grille[debut % len(grille)]
            accord('Cors', b, 6, acc, 115); accord('Trombones', b, 6, [h - 12 for h in acc], 115)
            note('Tuba', b, 6, basse, 115); note('Timbales', b, 4, basse + 12 if basse < 40 else basse, 127)
            note('Percussions', b, 8, GONG, 127); note('Percussions', b, 2, BIG, 127)

PARTS = [('intro', 1), ('A', 2), ('B', 2), ('pont', 1), ('A2', 2), ('final', 2), ('outro', 0.6)]

# 1 « Désert de guerre » — ré phrygien
theme('desert', 72, [50, 51, 53, 55, 57, 58, 60],
      [(38, [50, 57, 62]), (38, [50, 57, 62]), (39, [51, 55, 58]), (36, [48, 55, 60])],
      [(0, 1, 7), (1, 0.5, 9), (1.5, 0.5, 8), (2, 2, 7), (4, 1, 6), (5, 0.5, 7), (5.5, 0.5, 8), (6, 1.5, 9), (7.5, 0.5, 8),
       (8, 1, 7), (9, 1, 11), (10, 0.5, 9), (10.5, 0.5, 8), (11, 1, 7), (12, 1.5, 6), (13.5, 0.5, 5), (14, 2, 7)],
      [(0, 1.5, 11), (1.5, 0.5, 10), (2, 2, 9), (4, 1, 8), (5, 1, 9), (6, 2, 7),
       (8, 1, 9), (9, 1, 8), (10, 1, 7), (11, 1, 6), (12, 4, 7)],
      'guerre', PARTS,
      chant=[(0, 1, 0, 105), (1.5, 0.5, 0, 95), (2, 1, 2, 100)])

# 2 « Le Trône » — mi mineur, talking drum royal
theme('trone', 96, [52, 54, 55, 57, 59, 60, 62],
      [(40, [52, 55, 59]), (40, [52, 55, 59]), (36, [48, 52, 55]), (38, [50, 55, 59]), (35, [47, 54, 59])],
      [(0, 0.5, 7), (0.5, 0.5, 9), (1, 1, 11), (2, 0.5, 10), (2.5, 0.5, 9), (3, 1, 7),
       (4, 1, 11), (5, 1, 12), (6, 2, 11), (8, 0.5, 9), (8.5, 0.5, 10), (9, 1, 11), (10, 1, 9), (11, 1, 8), (12, 4, 7)],
      [(0, 1, 11), (1, 0.5, 12), (1.5, 0.5, 11), (2, 2, 9), (4, 1, 10), (5, 1, 9), (6, 2, 8),
       (8, 1, 9), (9, 1, 11), (10, 2, 12), (12, 1, 11), (13, 1, 9), (14, 2, 7)],
      'afro', PARTS, talking=True)

# 3 « Fierté » — sol majeur, chœur tribal en appel/réponse
theme('fierte', 104, [55, 57, 59, 60, 62, 64, 66],
      [(43, [55, 59, 62]), (40, [52, 55, 59]), (36, [48, 52, 55]), (38, [50, 54, 57])],
      [(0, 1, 7), (1, 0.5, 9), (1.5, 0.5, 11), (2, 1.5, 12), (3.5, 0.5, 11), (4, 1, 10), (5, 0.5, 9), (5.5, 0.5, 8), (6, 2, 9),
       (8, 1, 7), (9, 0.5, 9), (9.5, 0.5, 11), (10, 1.5, 14), (11.5, 0.5, 13), (12, 1, 12), (13, 0.5, 11), (13.5, 0.5, 10), (14, 2, 11)],
      [(0, 2, 12), (2, 1, 11), (3, 1, 9), (4, 2, 10), (6, 2, 8), (8, 1, 9), (9, 1, 11), (10, 1, 12), (11, 1, 14), (12, 4, 14)],
      'marche', PARTS,
      chant=[(0, 0.5, 0, 110), (0.5, 1, 0, 110), (2, 0.5, 4, 100), (2.5, 1, 2, 100)])

# 4 « L'Arène » — do mineur, combat
theme('arene', 132, [48, 50, 51, 53, 55, 56, 58],
      [(36, [48, 51, 55]), (32, [44, 48, 51]), (39, [51, 55, 58]), (34, [46, 50, 53])],
      [(0, 0.5, 7), (0.5, 0.5, 7), (1, 1, 9), (2, 0.5, 8), (2.5, 0.5, 7), (3, 1, 6), (4, 2, 7), (6, 1, 4), (7, 1, 6),
       (8, 0.5, 7), (8.5, 0.5, 7), (9, 1, 10), (10, 0.5, 9), (10.5, 0.5, 8), (11, 1, 9), (12, 3, 7), (15, 1, 6)],
      [(0, 1, 11), (1, 1, 10), (2, 2, 9), (4, 1, 8), (5, 1, 9), (6, 2, 7), (8, 1, 6), (9, 1, 7), (10, 1, 8), (11, 1, 9), (12, 4, 10)],
      'action', PARTS, talking=False)

# 5 « Héritage » — la mineur, menu
theme('heritage', 84, [57, 59, 60, 62, 64, 65, 67],
      [(45, [57, 60, 64]), (41, [53, 57, 60]), (36, [48, 52, 55]), (43, [55, 59, 62])],
      [(0, 2, 7), (2, 1, 9), (3, 1, 8), (4, 3, 7), (7, 1, 6), (8, 2, 5), (10, 1, 6), (11, 1, 7), (12, 4, 4)],
      [(0, 2, 9), (2, 1, 10), (3, 1, 11), (4, 3, 12), (7, 1, 11), (8, 2, 9), (10, 2, 8), (12, 4, 7)],
      'afro', [('intro', 1.5), ('A', 2), ('B', 2), ('pont', 1), ('A2', 2), ('final', 2), ('outro', 0.6)], talking=True)

# ---------- écriture ----------
def piste(nom, evs):
    evs = sorted(evs, key=lambda e: (e[0], e[1]))
    data = b'\x00\xFF\x03' + vlq(len(nom.encode())) + nom.encode(); t = 0
    for tt, _, m in evs: data += vlq(tt - t) + m; t = tt
    data += b'\x00\xFF\x2F\x00'
    return b'MTrk' + struct.pack('>I', len(data)) + data

def piste_tempo():
    data, t = b'', 0
    for tt, bpm in tempos: data += vlq(tt - t) + b'\xFF\x51\x03' + (60_000_000 // bpm).to_bytes(3, 'big'); t = tt
    data += vlq(FIN[0] - t) + b'\xFF\x2F\x00'
    return b'MTrk' + struct.pack('>I', len(data)) + data

def t2s(tk):
    s, last, bpm = 0.0, 0, tempos[0][1]
    for t, bp in tempos:
        if t > tk: break
        s += (t - last) / PPQ * 60 / bpm; last, bpm = t, bp
    return s + (tk - last) / PPQ * 60 / bpm

ici = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ici, 'themes_epiques.mid'), 'wb') as f:
    f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(PISTES) + 1, PPQ) + piste_tempo() + b''.join(piste(p, EV[p]) for p in PISTES))
rep = [{'nom': n, 'debut': round(t2s(a), 3), 'fin_musique': round(t2s(b), 3), 'fin_queue': round(t2s(b + 12 * PPQ), 3)} for n, a, b in reperes]
json.dump(rep, open(os.path.join(ici, 'themes_epiques.json'), 'w'), indent=1)
for r in rep: print(f"{r['nom']:9} {r['debut']:7.1f}s → {r['fin_musique']:7.1f}s  ({r['fin_musique'] - r['debut']:.0f} s)")

# ---------- version à tempo fixe (FL ignore la carte de tempo) : une piste par fichier, 120 BPM, temps réel conservé ----------
FIXE = 72   # = tempo du projet FL après import
def fixe(tk): return tk   # FL garde la carte de tempo du 1er import : on garde les ticks d'origine
os.makedirs(os.path.join(ici, 'pistes'), exist_ok=True)
for i, p in enumerate(PISTES):
    evs = [(fixe(t), o, m) for t, o, m in EV[p]]
    tempo = b'\x00\xFF\x51\x03' + (60_000_000 // FIXE).to_bytes(3, 'big')
    trk = piste(p, evs)
    data = trk[8:]
    trk = b'MTrk' + struct.pack('>I', len(tempo + data)) + tempo + data
    with open(os.path.join(ici, 'pistes', f'{i + 1:02d}_{p}.mid'), 'wb') as f:
        f.write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, PPQ) + trk)
print('pistes à', FIXE, 'BPM écrites')
