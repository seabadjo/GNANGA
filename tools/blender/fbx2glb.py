# Convertit un FBX binaire Mixamo (personnage avec squelette, et/ou animation) en GLB.
#   python fbx2glb.py entree.fbx sortie.glb [--anim-only] [--tex 2048]
# - maillage + peau (4 os par sommet) + squelette + texture de couleur (recompressée en JPEG)
# - animation : courbes T/R/S des os, rééchantillonnées à 30 images/s
import sys, struct, zlib, array, json, math, io, os

args = sys.argv[1:]
src, dst = args[0], args[1]
ANIM_ONLY = '--anim-only' in args
TEX = int(args[args.index('--tex') + 1]) if '--tex' in args else 2048
d = open(src, 'rb').read()
ver = struct.unpack_from('<I', d, 23)[0]
big = ver >= 7500


def parse(o):
    if big:
        end, np_, pl = struct.unpack_from('<QQQ', d, o); o += 24
    else:
        end, np_, pl = struct.unpack_from('<III', d, o); o += 12
    nl = d[o]; o += 1
    if end == 0:
        return None, o
    name = d[o:o + nl].decode('latin1'); o += nl
    props = []; p = o
    for _ in range(np_):
        t = chr(d[p]); p += 1
        if t in 'fdlib':
            ln, enc, cl = struct.unpack_from('<III', d, p); p += 12
            raw = d[p:p + cl]; p += cl
            if enc == 1:
                raw = zlib.decompress(raw)
            props.append(array.array({'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': 'b'}[t], raw))
        elif t in 'SR':
            ln = struct.unpack_from('<I', d, p)[0]; p += 4
            props.append(d[p:p + ln]); p += ln
        else:
            fmt = {'Y': '<h', 'C': '<?', 'I': '<i', 'F': '<f', 'D': '<d', 'L': '<q'}[t]
            props.append(struct.unpack_from(fmt, d, p)[0]); p += struct.calcsize(fmt)
    kids = []; q = o + pl; sentinel = 25 if big else 13
    while q < end - sentinel:
        k, q2 = parse(q)
        if k is None:
            break
        kids.append(k); q = q2
    return {'name': name, 'props': props, 'kids': kids}, end


top = []; o = 27
while o < len(d) - 200:
    n, o2 = parse(o)
    if n is None:
        break
    top.append(n); o = o2
T = {n['name']: n for n in top}


def kid(n, name):
    for k in n['kids']:
        if k['name'] == name:
            return k
    return None


def p70(n):
    out = {}
    pp = kid(n, 'Properties70')
    if pp:
        for P in pp['kids']:
            out[P['props'][0].decode('latin1')] = P['props'][4:]
    return out


def sname(b):
    return b.split(b'\x00\x01')[0].decode('latin1')


# unités : Mixamo exporte en centimètres
gs = p70(kid(T['GlobalSettings'], 'Properties70') and T['GlobalSettings'] or {'kids': []})
unit = (gs.get('UnitScaleFactor') or [1.0])[0]
SCALE = unit / 100.0

objs = {}
for n in T['Objects']['kids']:
    objs[n['props'][0]] = n
conns = []
for c in T['Connections']['kids']:
    pr = c['props']
    conns.append((pr[0], pr[1], pr[2], pr[3].decode('latin1') if len(pr) > 3 else None))
children = {}; parents = {}
for kind, c, p, prop in conns:
    children.setdefault(p, []).append((c, prop)); parents.setdefault(c, []).append((p, prop))


# ---- maths ----
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def qaxis(axis, deg):
    h = math.radians(deg) / 2; s = math.sin(h)
    return (s, 0, 0, math.cos(h)) if axis == 0 else (0, s, 0, math.cos(h)) if axis == 1 else (0, 0, s, math.cos(h))


def qeuler(r):     # FBX eEulerXYZ : X d'abord, puis Y, puis Z  ->  q = qz * qy * qx
    return qmul(qaxis(2, r[2]), qmul(qaxis(1, r[1]), qaxis(0, r[0])))


def qinv(q):
    return (-q[0], -q[1], -q[2], q[3])


def mat_from(t, q, s):
    x, y, z, w = q
    m = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[m[0][0] * s[0], m[0][1] * s[1], m[0][2] * s[2], t[0]],
            [m[1][0] * s[0], m[1][1] * s[1], m[1][2] * s[2], t[1]],
            [m[2][0] * s[0], m[2][1] * s[1], m[2][2] * s[2], t[2]], [0, 0, 0, 1]]


def mmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def minv(m):
    a = [row[:] + [1 if i == j else 0 for j in range(4)] for i, row in enumerate(m)]
    for c in range(4):
        piv = max(range(c, 4), key=lambda r: abs(a[r][c])); a[c], a[piv] = a[piv], a[c]
        pv = a[c][c]; a[c] = [v / pv for v in a[c]]
        for r in range(4):
            if r != c:
                f = a[r][c]; a[r] = [a[r][j] - f * a[c][j] for j in range(8)]
    return [row[4:] for row in a]


# ---- squelette (Models) ----
models = {i: n for i, n in objs.items() if n['name'] == 'Model'}


def model_trs(n):
    P = p70(n)
    t = tuple(P.get('Lcl Translation', [0, 0, 0])[:3])
    r = tuple(P.get('Lcl Rotation', [0, 0, 0])[:3])
    s = tuple(P.get('Lcl Scaling', [1, 1, 1])[:3])
    pre = tuple(P.get('PreRotation', [0, 0, 0])[:3])
    post = tuple(P.get('PostRotation', [0, 0, 0])[:3])
    return t, r, s, pre, post


def node_q(r, pre, post):
    return qmul(qmul(qeuler(pre), qeuler(r)), qinv(qeuler(post)))


limbs = {i: n for i, n in models.items() if n['props'][2] in (b'LimbNode', b'Root', b'Null') or sname(n['props'][1]).startswith('mixamorig')}
meshes = {i: n for i, n in models.items() if n['props'][2] == b'Mesh'}
mparent = {}
for i in models:
    for p, prop in parents.get(i, []):
        if p in models:
            mparent[i] = p
# racines du squelette : os dont le parent n'est pas un os
order = []
def visit(i):
    order.append(i)
    for c, _ in children.get(i, []):
        if c in limbs:
            visit(c)
roots = [i for i in limbs if mparent.get(i) not in limbs]
for r in roots:
    visit(r)

gltf = {'asset': {'version': '2.0', 'generator': 'Kweni Studio fbx2glb'}, 'scene': 0, 'scenes': [{'nodes': []}],
        'nodes': [], 'buffers': [], 'bufferViews': [], 'accessors': []}
bin_ = bytearray()


def add_view(data, target=None):
    while len(bin_) % 4:
        bin_.append(0)
    off = len(bin_); bin_.extend(data)
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target:
        v['target'] = target
    gltf['bufferViews'].append(v); return len(gltf['bufferViews']) - 1


def add_acc(arr, ctype, typ, count, mn=None, mx=None, target=None, normalized=False):
    view = add_view(arr.tobytes(), target)
    a = {'bufferView': view, 'componentType': ctype, 'count': count, 'type': typ}
    if mn is not None:
        a['min'] = mn; a['max'] = mx
    if normalized:
        a['normalized'] = True
    gltf['accessors'].append(a); return len(gltf['accessors']) - 1


# nœud racine qui ramène les centimètres en mètres
gltf['nodes'].append({'name': 'root', 'scale': [SCALE, SCALE, SCALE], 'children': []})
gltf['scenes'][0]['nodes'].append(0)
nidx = {}
for i in order:
    t, r, s, pre, post = model_trs(models[i])
    q = node_q(r, pre, post)
    nidx[i] = len(gltf['nodes'])
    gltf['nodes'].append({'name': sname(models[i]['props'][1]), 'translation': list(t), 'rotation': list(q), 'scale': list(s)})
for i in order:
    p = mparent.get(i)
    host = gltf['nodes'][nidx[p]] if p in nidx else gltf['nodes'][0]
    host.setdefault('children', []).append(nidx[i])

# ---- maillage + peau ----
if not ANIM_ONLY:
    geos = {i: n for i, n in objs.items() if n['name'] == 'Geometry' and kid(n, 'Vertices')}
    gid = max(geos, key=lambda g: len(kid(geos[g], 'Vertices')['props'][0]))
    G = geos[gid]
    V = kid(G, 'Vertices')['props'][0]; PI = kid(G, 'PolygonVertexIndex')['props'][0]

    def layer(name, data, idxname):
        L = kid(G, name)
        if not L:
            return None
        mp = kid(L, 'MappingInformationType')['props'][0]; rf = kid(L, 'ReferenceInformationType')['props'][0]
        arr = kid(L, data)['props'][0]; ix = kid(L, idxname)['props'][0] if kid(L, idxname) else None
        return mp, rf, arr, ix
    NL = layer('LayerElementNormal', 'Normals', 'NormalsIndex')
    UL = layer('LayerElementUV', 'UV', 'UVIndex')

    def fetch(Lr, vi, pv, comps):
        mp, rf, arr, ix = Lr
        k = vi if (mp.startswith(b'ByVertic') or mp.startswith(b'ByControl')) else pv
        if rf.startswith(b'IndexToDirect') and ix is not None:
            k = ix[k]
        return tuple(arr[k * comps:k * comps + comps])

    # poids de peau par sommet de contrôle
    nv = len(V) // 3
    infl = [[] for _ in range(nv)]
    joints = []; ibms = []
    skin = None
    for c, _ in children.get(gid, []):
        if objs.get(c, {}).get('name') == 'Deformer' and objs[c]['props'][2] == b'Skin':
            skin = c
    if skin:
        for c, _ in children.get(skin, []):
            cl = objs.get(c)
            if not cl or cl['props'][2] != b'Cluster':
                continue
            bone = next((x for x, _ in children.get(c, []) if x in nidx), None)
            if bone is None:
                continue
            ji = len(joints); joints.append(nidx[bone])
            Ix = kid(cl, 'Indexes'); W = kid(cl, 'Weights')
            if Ix and W:
                for a, w in zip(Ix['props'][0], W['props'][0]):
                    infl[a].append((ji, w))
            Tm = list(kid(cl, 'Transform')['props'][0]); TL = list(kid(cl, 'TransformLink')['props'][0])
            Mt = [[Tm[c2 * 4 + r2] for c2 in range(4)] for r2 in range(4)]      # FBX : colonnes
            Ml = [[TL[c2 * 4 + r2] for c2 in range(4)] for r2 in range(4)]
            # Selon l'exportateur, « Transform » est la position du maillage au moment du collage
            # (cas général : IBM = TL^-1 * T) ou déjà l'inverse de l'os (Mixamo : T * TL = identité).
            prod = mmul(Mt, Ml)
            ident = all(abs(prod[r2][c2] - (1 if r2 == c2 else 0)) < 1e-3 for r2 in range(4) for c2 in range(4))
            ibm = Mt if ident else mmul(minv(Ml), Mt)
            ibms.append(ibm)
    # sommets déroulés (position, normale, uv, os, poids)
    key = {}; P = []; N = []; UV = []; J = []; Wt = []; IDX = []
    poly = []; pv = 0
    for raw in PI:
        last = raw < 0; vi = ~raw if last else raw
        n_ = fetch(NL, vi, pv, 3) if NL else (0, 1, 0)
        uv = fetch(UL, vi, pv, 2) if UL else (0, 0)
        k = (vi, n_, uv)
        if k not in key:
            key[k] = len(P)
            P.append(tuple(V[vi * 3:vi * 3 + 3])); N.append(n_); UV.append((uv[0], 1 - uv[1]))
            w = sorted(infl[vi], key=lambda x: -x[1])[:4]
            tot = sum(x[1] for x in w) or 1
            w = w + [(0, 0)] * (4 - len(w))
            J.append(tuple(x[0] for x in w)); Wt.append(tuple(x[1] / tot for x in w))
        poly.append(key[k]); pv += 1
        if last:
            for i in range(1, len(poly) - 1):
                IDX.extend((poly[0], poly[i], poly[i + 1]))
            poly = []
    nvert = len(P)
    hgt = max(p[1] for p in P) - min(p[1] for p in P)
    if hgt > 0:
        SCALE = 1.78 / hgt
        gltf['nodes'][0]['scale'] = [SCALE, SCALE, SCALE]
    pos = array.array('f', [c for p in P for c in p])
    mn = [min(p[i] for p in P) for i in range(3)]; mx = [max(p[i] for p in P) for i in range(3)]
    attrs = {'POSITION': add_acc(pos, 5126, 'VEC3', nvert, mn, mx, 34962)}
    nrm = []
    for n_ in N:
        l = math.sqrt(sum(c * c for c in n_)) or 1; nrm.extend(c / l for c in n_)
    attrs['NORMAL'] = add_acc(array.array('f', nrm), 5126, 'VEC3', nvert, target=34962)
    attrs['TEXCOORD_0'] = add_acc(array.array('f', [c for u in UV for c in u]), 5126, 'VEC2', nvert, target=34962)
    if joints:
        attrs['JOINTS_0'] = add_acc(array.array('H', [c for j in J for c in j]), 5123, 'VEC4', nvert, target=34962)
        attrs['WEIGHTS_0'] = add_acc(array.array('f', [c for w in Wt for c in w]), 5126, 'VEC4', nvert, target=34962)
    ind = array.array('I', IDX)
    prim = {'attributes': attrs, 'indices': add_acc(ind, 5125, 'SCALAR', len(IDX), target=34963)}
    # texture de couleur
    vids = [n for n in objs.values() if n['name'] == 'Video' and kid(n, 'Content') and isinstance(kid(n, 'Content')['props'][0], (bytes, bytearray)) and len(kid(n, 'Content')['props'][0]) > 100]
    base = None
    print('textures intégrées', [(kid(v, 'RelativeFilename') or kid(v, 'Filename'))['props'][0][-40:] for v in vids])
    for v in vids:
        fn = (kid(v, 'RelativeFilename') or kid(v, 'Filename'))['props'][0].decode('latin1').lower()
        if not any(s in fn for s in ('normal', 'rough', 'metal', 'ao', 'occl')):
            base = kid(v, 'Content')['props'][0]; break
    gltf['materials'] = [{'name': 'avatar', 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 0.85}}]
    if base:
        try:
            from PIL import Image
            im = Image.open(io.BytesIO(base)).convert('RGB')
            if max(im.size) > TEX:
                im = im.resize((TEX, TEX), Image.LANCZOS)
            buf = io.BytesIO(); im.save(buf, 'JPEG', quality=90); base = buf.getvalue(); mime = 'image/jpeg'
        except Exception:
            mime = 'image/png'
        gltf['images'] = [{'bufferView': add_view(base), 'mimeType': mime}]
        gltf['samplers'] = [{'magFilter': 9729, 'minFilter': 9987}]
        gltf['textures'] = [{'source': 0, 'sampler': 0}]
        gltf['materials'][0]['pbrMetallicRoughness']['baseColorTexture'] = {'index': 0}
    prim['material'] = 0
    gltf['meshes'] = [{'name': 'avatar', 'primitives': [prim]}]
    mesh_node = {'name': 'avatar', 'mesh': 0}
    if joints:
        ib = array.array('f', [ibm[r][c] for ibm in ibms for c in range(4) for r in range(4)])
        gltf['skins'] = [{'joints': joints, 'inverseBindMatrices': add_acc(ib, 5126, 'MAT4', len(joints)), 'skeleton': nidx[roots[0]]}]
        mesh_node['skin'] = 0
    gltf['nodes'].append(mesh_node)
    gltf['nodes'][0]['children'].append(len(gltf['nodes']) - 1)

# ---- animation ----
TICK = 46186158000
curves_by_model = {}
for cn_id, cn in objs.items():
    if cn['name'] != 'AnimationCurveNode':
        continue
    target = next(((p, prop) for p, prop in parents.get(cn_id, []) if p in models), None)
    if not target:
        continue
    chans = {}
    for c, prop in children.get(cn_id, []):
        cv = objs.get(c)
        if cv and cv['name'] == 'AnimationCurve':
            kt = kid(cv, 'KeyTime')['props'][0]; kv = kid(cv, 'KeyValueFloat')['props'][0]
            chans[prop] = (list(kt), list(kv))
    curves_by_model.setdefault(target[0], {})[target[1]] = chans


def sample(ch, t, default):
    if not ch:
        return default
    kt, kv = ch
    if t <= kt[0]:
        return kv[0]
    if t >= kt[-1]:
        return kv[-1]
    lo, hi = 0, len(kt) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if kt[mid] <= t:
            lo = mid
        else:
            hi = mid
    f = (t - kt[lo]) / (kt[hi] - kt[lo])
    return kv[lo] + (kv[hi] - kv[lo]) * f


if curves_by_model:
    allt = [t for m in curves_by_model.values() for ch in m.values() for kt, _ in ch.values() for t in kt]
    t0, t1 = min(allt), max(allt)
    n = max(2, int(round((t1 - t0) / TICK * 30)) + 1)
    times = [i / 30 for i in range(n)]
    samplers = []; channels = []
    tacc = add_acc(array.array('f', times), 5126, 'SCALAR', n, [0.0], [times[-1]])
    for mid, props in curves_by_model.items():
        if mid not in nidx:
            continue
        tr, r0, s0, pre, post = model_trs(models[mid])
        if 'Lcl Rotation' in props:
            ch = props['Lcl Rotation']; out = []
            prev = None
            for i in range(n):
                tt = t0 + i * (t1 - t0) / (n - 1)
                e = (sample(ch.get('d|X'), tt, r0[0]), sample(ch.get('d|Y'), tt, r0[1]), sample(ch.get('d|Z'), tt, r0[2]))
                q = node_q(e, pre, post)
                if prev and sum(a * b for a, b in zip(prev, q)) < 0:
                    q = tuple(-c for c in q)
                out.extend(q); prev = q
            samplers.append({'input': tacc, 'output': add_acc(array.array('f', out), 5126, 'VEC4', n), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': nidx[mid], 'path': 'rotation'}})
        if 'Lcl Translation' in props:
            ch = props['Lcl Translation']; out = []
            for i in range(n):
                tt = t0 + i * (t1 - t0) / (n - 1)
                out.extend((sample(ch.get('d|X'), tt, tr[0]), sample(ch.get('d|Y'), tt, tr[1]), sample(ch.get('d|Z'), tt, tr[2])))
            samplers.append({'input': tacc, 'output': add_acc(array.array('f', out), 5126, 'VEC3', n), 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': nidx[mid], 'path': 'translation'}})
    if channels:
        gltf['animations'] = [{'name': os.path.splitext(os.path.basename(dst))[0], 'samplers': samplers, 'channels': channels}]

while len(bin_) % 4:
    bin_.append(0)
gltf['buffers'] = [{'byteLength': len(bin_)}]
js = json.dumps(gltf, separators=(',', ':')).encode()
while len(js) % 4:
    js += b' '
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bin_
open(dst, 'wb').write(out)
print('ok', dst, len(out) // 1024, 'Ko', 'os', len(order), 'maillage', 0 if ANIM_ONLY else len(gltf['meshes'][0]['primitives'][0]['attributes']),
      'animation', len(gltf.get('animations', [{}])[0].get('channels', [])) if gltf.get('animations') else 0, 'echelle', SCALE)
