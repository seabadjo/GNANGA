# Rig automatique d'un combattant Hunyuan3D (A-pose, sans squelette) sur le squelette Mixamo.
#   blender -b --python rig_fighter.py -- entree.glb Y_Bot.fbx sortie.glb
# 1. normalise le maillage (1,79 m, regard vers -Y comme Mixamo)
# 2. trouve les articulations par tranches du maillage et y ajuste une copie du squelette Y Bot
# 3. poids automatiques, puis passage en pose T (directions et rolls identiques à Mixamo :
#    les animations Mixamo s'appliquent telles quelles)
# 4. zone « short » séparée (matériau à part, teinte indépendante de la peau)
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

src, ybot, dst = sys.argv[-3:]
TOP = 1.79

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- squelette de référence ----------
bpy.ops.import_scene.fbx(filepath=ybot)
for o in list(bpy.context.scene.objects):
    if o.type == 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
arm.name = 'Armature'
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.mode_set(mode='EDIT')
REF = {b.name: (b.head.copy(), b.tail.copy(), b.roll) for b in arm.data.edit_bones}
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- maillage ----------
bpy.ops.import_scene.gltf(filepath=src)
mesh = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
for o in list(bpy.context.scene.objects):
    if o.type == 'EMPTY':
        mesh.parent = None
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = mesh
mesh.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = mesh.data
# Hunyuan dédouble les sommets le long des coutures : sans fusion, la chaleur des os ne se propage pas
bm = bmesh.new(); bm.from_mesh(me)
n0 = len(bm.verts)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bm.to_mesh(me); bm.free()
print('sommets fusionnés', n0, '->', len(me.vertices))
V = lambda: [v.co for v in me.vertices]

def bbox():
    vs = V()
    return Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])

mn, mx = bbox()
s = TOP / (mx.z - mn.z)
c = (mn + mx) / 2
for v in me.vertices:
    v.co = Vector(((v.co.x - c.x) * s, (v.co.y - c.y) * s, (v.co.z - mn.z) * s))

def side_pts(z0, z1, side):
    return [v for v in V() if z0 <= v.z <= z1 and v.x * side > 0.01]

def centroid(pts):
    return sum(pts, Vector()) / len(pts)

# regard : les orteils dépassent devant la cheville. Mixamo regarde vers -Y.
low = [v for v in V() if v.z < 0.03]
ank = [v for v in V() if 0.08 < v.z < 0.12]
if centroid(low).y > centroid(ank).y:
    for v in me.vertices:
        v.co.x, v.co.y = -v.co.x, -v.co.y
    print('maillage tourné de 180 degrés')

def ctr_slice(z, h=0.02, side=0):
    pts = [v for v in V() if abs(v.z - z) < h and (side == 0 or v.x * side > 0.01)]
    if side == 0:
        pts = [v for v in pts if abs(v.x) < 0.2]
    return centroid(pts)

J = {}
INNER = {}
FACES = [[tuple(sorted(ek)) for ek in p.edge_keys] for p in me.polygons]
_cont = {}
def contours(z):
    # contours fermés de la coupe à la hauteur z : les points d'une même face sont reliés
    if z in _cont:
        return _cont[z]
    co = {}
    for f in FACES:
        for ek in f:
            if ek not in co:
                a, b = me.vertices[ek[0]].co, me.vertices[ek[1]].co
                co[ek] = a.lerp(b, (z - a.z) / (b.z - a.z)) if (a.z - z) * (b.z - z) < 0 else None
    parent = {}
    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]; k = parent[k]
        return k
    for f in FACES:
        hit = [ek for ek in f if co[ek] is not None]
        for k in hit[1:]:
            parent[find(k)] = find(hit[0])
    groupes = {}
    for ek, p in co.items():
        if p is not None:
            groupes.setdefault(find(ek), []).append(p)
    _cont[z] = list(groupes.values())
    return _cont[z]
EDGES = [(me.vertices[e.vertices[0]].co.copy(), me.vertices[e.vertices[1]].co.copy()) for e in me.edges]
for side, L in ((1, 'Left'), (-1, 'Right')):
    knee = ctr_slice(0.525, 0.03, side)
    ankle = ctr_slice(0.105, 0.02, side)
    thigh = ctr_slice(0.80, 0.03, side)
    foot = [v for v in V() if v.z < 0.06 and v.x * side > 0.01]
    toe = min(foot, key=lambda v: v.y)
    # Bras : on le suit tranche par tranche (groupe de sommets le plus extérieur de chaque coupe).
    # Les mains Hunyuan pendent le long des cuisses, doigts vers l'avant : le bout des doigts est le
    # point le plus bas de ce groupe, pas le plus extérieur.
    def outer(z, h=0.012):
        # vraie coupe : intersection des arêtes avec le plan z (le maillage low poly a de longues faces)
        sl = []
        for a, b in EDGES:
            if (a.z - z) * (b.z - z) < 0:
                p = a.lerp(b, (z - a.z) / (b.z - a.z))
                if p.x * side > 0:
                    sl.append(p)
        sl.sort(key=lambda v: v.x * side)
        if not sl:
            return []
        grp = [sl[-1]]
        outer.separe = True               # le bras est-il détaché du flanc à cette hauteur ?
        for v in reversed(sl[:-1]):
            # groupe connexe le plus extérieur, limité à l'épaisseur d'un bras (10 cm)
            if grp[-1].x * side - v.x * side > 0.02:
                break
            if sl[-1].x * side - v.x * side > 0.10:
                outer.separe = False
                break
            grp.append(v)
        return grp
    sh_z = REF['mixamorig:LeftArm'][0].z - 0.03
    top = outer(sh_z)
    shoulder = Vector(((max(v.x * side for v in top) - 0.05) * side, centroid(top).y, sh_z))
    arm_pts = []
    inner = {}                            # bord intérieur du bras à chaque hauteur (cm)
    z = sh_z
    prev = top[0].xy
    miss = 0
    while z > 0.5 and miss < 4:
        g = outer(z)
        # on reste sur le bras : le point le plus extérieur doit prolonger celui de la coupe précédente
        if g and (g[0].xy - prev).length < 0.09:
            arm_pts += g; prev = g[0].xy; miss = 0
            if outer.separe:
                inner[round(z, 2)] = min(p.x * side for p in g)
        else:
            miss += 1
        z -= 0.01
    print(L, 'bras suivi :', len(arm_pts), 'sommets, z', round(min(v.z for v in arm_pts), 3), '..', round(max(v.z for v in arm_pts), 3),
          '| épaule', tuple(round(x, 3) for x in shoulder))
    tip = min(arm_pts, key=lambda v: v.z)
    tip = centroid([v for v in arm_pts if v.z < tip.z + 0.02])
    wz = tip.z + 0.19                     # longueur main + doigts Mixamo
    wrist = centroid([v for v in arm_pts if abs(v.z - wz) < 0.015])
    ez = (shoulder.z + wz) / 2
    elbow = centroid([v for v in arm_pts if abs(v.z - ez) < 0.015])
    J[L] = dict(thigh=Vector((thigh.x, thigh.y, REF['mixamorig:LeftUpLeg'][0].z)), knee=knee, ankle=ankle, toe=toe,
                shoulder=shoulder, elbow=elbow, wrist=wrist, tip=tip)
    print(L, {k: tuple(round(x, 3) for x in p) for k, p in J[L].items()})
    # aisselle : plus haute coupe, en remontant depuis le coude sans interruption, où le bras est détaché
    zz = round(elbow.z, 2)
    while round(zz + 0.01, 2) in inner:
        zz = round(zz + 0.01, 2)
    # largeur du torse (flanc) à chaque hauteur, du coude à l'aisselle : groupe connexe central de la coupe.
    # Là où le bras touche le flanc, la coupe s'élargit d'un coup : on garde la largeur précédente.
    tw, prevw = {}, None
    z = 0.95
    while z < sh_z - 0.01:
        w = None
        for loop in contours(z):
            # le contour du torse est celui qui passe par le milieu du corps (x ~ 0)
            if min(abs(v.x) for v in loop) < 0.03 and max(v.x for v in loop) > 0.03 and min(v.x for v in loop) < -0.03:
                w = max(v.x * side for v in loop)
                break
        if w is not None and prevw is not None and w > prevw + 0.025:
            w = prevw + 0.004                 # le bras touche le flanc ici : on garde la largeur précédente
        if w is not None:
            tw[round(z, 2)] = prevw = w
        z = round(z + 0.01, 2)
    INNER[L] = (inner, zz, tw, sh_z)
    print(L, 'largeur du torse', {k: round(v, 3) for k, v in tw.items() if int(round(k * 100)) % 5 == 0})
    print(L, 'bras détaché du flanc jusqu\'à z', zz)

def mid_y(z):
    return ctr_slice(z, 0.02).y

# ---------- ajustement du squelette (A-pose du maillage) ----------
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
P = lambda n: 'mixamorig:' + n

def setb(n, h, t):
    b = eb[P(n)]
    b.head, b.tail = h, t

# Tronc, cou, tête, clavicules : position prise sur le maillage, mais direction et longueur
# exactement celles de Mixamo. Ces os n'ont alors pas à tourner pour la pose T (aucune déformation
# du visage), et les animations les retrouvent tels qu'elles les attendent.
dy = mid_y(REF[P('Spine1')][0].z) - REF[P('Spine1')][0].y
for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'):
    h = REF[P(n)][0]
    print('TORSE', n, 'z', round(h.z, 3), '| os y', round(h.y + dy, 3), '| centre maillage y', round(mid_y(h.z), 3))
for b in eb:
    b.use_connect = False
for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End'):
    h, t, _ = REF[P(n)]
    nh = Vector((0, h.y + dy, h.z))
    # cou et tête : Hunyuan les porte plus en avant que Mixamo ; le pivot suit le maillage
    if n == 'Neck':
        nh.y = mid_y(h.z)
    elif n in ('Head', 'HeadTop_End'):
        nh.y = mid_y(REF[P('Head')][0].z) + 0.02
    setb(n, nh, nh + (t - h))
for side, L in ((1, 'Left'), (-1, 'Right')):
    j = J[L]
    h, t, _ = REF[P(L + 'Shoulder')]
    nh = Vector((h.x, h.y + dy, h.z))
    setb(L + 'Shoulder', nh, j['shoulder'])
    setb(L + 'Arm', j['shoulder'], j['elbow'])
    setb(L + 'ForeArm', j['elbow'], j['wrist'])
    hand_dir = (j['tip'] - j['wrist']).normalized()
    hand_len = (REF[P(L + 'Hand')][1] - REF[P(L + 'Hand')][0]).length
    old_h, old_t, _ = REF[P(L + 'Hand')]
    setb(L + 'Hand', j['wrist'], j['wrist'] + hand_dir * hand_len)
    # doigts : même transformation rigide que la main (rotation de l'ancien axe vers le nouveau)
    R = (old_t - old_h).normalized().rotation_difference(hand_dir).to_matrix()
    for b in eb:
        if b.name.startswith(P(L + 'Hand')) and b.name != P(L + 'Hand'):
            oh, ot, _ = REF[b.name]
            b.head = j['wrist'] + R @ (oh - old_h)
            b.tail = j['wrist'] + R @ (ot - old_h)
    setb(L + 'UpLeg', j['thigh'], j['knee'])
    setb(L + 'Leg', j['knee'], j['ankle'])
    ball = j['ankle'].lerp(j['toe'], 0.62); ball.z = 0.033
    setb(L + 'Foot', j['ankle'], ball)
    setb(L + 'ToeBase', ball, Vector((j['toe'].x, j['toe'].y, 0.03)))
    te = eb[P(L + 'Toe_End')]
    te.head = eb[P(L + 'ToeBase')].tail
    te.tail = te.head + Vector((0, -0.05, 0))
# os terminaux sans influence, comme chez Mixamo
for b in eb:
    b.use_deform = not b.name.endswith(('_End', '4'))
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- séparation main / cuisse avant les poids ----------
# Hunyuan soude les mains aux cuisses. On supprime, en pose A, les faces qui relient un sommet
# « avant-bras / main » à un sommet « jambe / bassin » : la chaleur des os ne passe plus par là.
def dseg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length

def classe(co):
    # sous le coude, le contour du bras suivi tranche par tranche décide : ce qui est au-delà
    # de son bord intérieur est le bras, le reste est le corps. Au-dessus, rien n'est imposé.
    side, L = (1, 'Left') if co.x > 0 else (-1, 'Right')
    inner, ez, tw, shz = INNER[L]
    if co.z > ez:
        # du coude à l'aisselle : en dedans du flanc = corps, au-delà = bras
        w = tw.get(round(co.z, 2))
        if w is None or co.z > shz - 0.04:
            return 'libre'
        return 'corps' if co.x * side <= w + 0.004 else 'main'
        return 'libre'
    lim = inner.get(round(co.z, 2))
    if lim is None:                       # sous la main ou hors du bras suivi : corps
        return 'corps'
    return 'main' if co.x * side >= lim - 0.008 else 'corps'
cls = [classe(v.co) for v in me.vertices]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
ponts = [f for f in bm.faces if {cls[v.index] for v in f.verts} >= {'main', 'corps'}]
bmesh.ops.delete(bm, geom=ponts, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free()
cls = [classe(v.co) for v in me.vertices]       # indices changés par la suppression
print('ponts main-cuisse coupés', len(ponts), '| sommets bras sous le coude', cls.count('main'))

# ---------- poids automatiques ----------
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
unweighted = sum(1 for v in me.vertices if not v.groups)
print('poids auto : sommets sans poids', unweighted, '/', len(me.vertices))

# Nettoyage par zone : en A-pose les mains frôlent les cuisses, la chaleur des os déborde.
# Chaque sommet est rangé dans la zone de son os le plus proche ; il ne garde que les os permis.
def dseg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length

SEG = [(b.name, arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones if b.use_deform]
def chain(L, parts):
    return {n for n, _, _ in SEG if any(n.startswith(P(L + p)) for p in parts)}
ZONES = {}
for L in ('Left', 'Right'):
    ZONES[L + 'Hand'] = chain(L, ['Hand', 'ForeArm'])
    ZONES[L + 'ForeArm'] = chain(L, ['Hand', 'ForeArm', 'Arm'])
    ZONES[L + 'Arm'] = chain(L, ['ForeArm', 'Arm', 'Shoulder']) | {P('Spine2')}
    ZONES[L + 'Shoulder'] = chain(L, ['Arm', 'Shoulder']) | {P('Spine2'), P('Spine1'), P('Neck')}
    ZONES[L + 'Leg'] = chain(L, ['UpLeg', 'Leg', 'Foot', 'ToeBase'])
    ZONES[L + 'Foot'] = chain(L, ['Leg', 'Foot', 'ToeBase'])
    ZONES[L + 'UpLeg'] = chain(L, ['UpLeg', 'Leg']) | {P('Hips'), P('Spine')}
arm_like = {n for n, _, _ in SEG if 'Hand' in n or n.endswith(('Arm', 'ForeArm'))}
gname = {g.index: g.name for g in mesh.vertex_groups}
fixed = 0
for v in me.vertices:
    near = min(SEG, key=lambda s: dseg(v.co, s[1], s[2]))[0]
    key = next((k for k in ZONES if near.startswith(P(k))), None)
    allowed = ZONES[key] if key else None
    c = cls[v.index]
    if c == 'main':                         # bras sous le coude : seulement la chaîne du bras
        L = 'Left' if v.co.x > 0 else 'Right'
        allowed = chain(L, ['Hand', 'ForeArm', 'Arm'])
        if near not in allowed:
            near = P(L + 'ForeArm')
    elif c == 'corps' and (key is None or 'Hand' in key or 'Arm' in key):
        allowed = None                      # corps collé au bras : aucun os du bras
        if near in arm_like:
            near = min((s for s in SEG if s[0] not in arm_like), key=lambda s: dseg(v.co, s[1], s[2]))[0]
    if allowed is None:
        # tronc, cou, tête : ni bras, ni avant-bras, ni main. Sinon, garde levée, l'os du bras
        # tire la peau du dos (bosse) et écrase les pectoraux. La clavicule reste permise.
        bad = [g.group for g in v.groups if gname[g.group] in arm_like]
    else:
        bad = [g.group for g in v.groups if gname[g.group] not in allowed]
    if bad and len(bad) < len(v.groups):
        for gi in bad:
            mesh.vertex_groups[gi].remove([v.index])
        fixed += 1
    elif bad:                               # plus aucun os permis : on suit l'os le plus proche
        for gi in bad:
            mesh.vertex_groups[gi].remove([v.index])
        mesh.vertex_groups[near].add([v.index], 1.0, 'REPLACE')
        fixed += 1
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
# adoucit la frontière créée par le nettoyage (aisselles, épaules) pour éviter un pli net
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=3)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
print('poids nettoyés sur', fixed, 'sommets')
if unweighted > len(me.vertices) * 0.01:
    # Secours : chaque sommet suit ses 2 os les plus proches (distance au segment, puissance 4).
    # On ignore les os terminaux (_End, 4e phalange), qui n'ont pas d'influence chez Mixamo.
    segs = [(b.name, arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones
            if not b.name.endswith(('_End', '4'))]
    for g in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(g)
    groups = {n: mesh.vertex_groups.new(name=n) for n, _, _ in segs}

    def dseg(p, a, b):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        return (p - (a + ab * t)).length

    for v in me.vertices:
        ds = sorted((dseg(v.co, a, b), n) for n, a, b in segs)[:2]
        w = [1.0 / max(d, 0.004) ** 4 for d, _ in ds]
        tot = sum(w)
        for (d, n), wi in zip(ds, w):
            groups[n].add([v.index], wi / tot, 'REPLACE')
    print('poids de secours appliqués (2 os les plus proches)')

# ---------- passage en pose T ----------
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')

def depth(b):
    d = 0
    while b.parent:
        b = b.parent; d += 1
    return d

for pb in sorted(arm.pose.bones, key=lambda b: depth(b.bone)):
    rh, rt, _ = REF[pb.name]
    want = (rt - rh).normalized()
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(want)
    if q.angle < 1e-4:
        continue
    h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode='OBJECT')

bpy.context.view_layer.objects.active = mesh
mod = [m for m in mesh.modifiers if m.type == 'ARMATURE'][0]
# diagnostic : où est le poignet du maillage par rapport à l'os, avant et après la pose T
wA = J['Left']['wrist']
near_ids = [v.index for v in sorted(me.vertices, key=lambda v: (v.co - wA).length)[:30]]
print('DIAG distance mini au poignet', round((me.vertices[near_ids[0]].co - wA).length, 3), '| sommets', len(me.vertices))
print('DIAG poignet A-pose (os)', tuple(round(x, 3) for x in wA), '| sommets proches', len(near_ids),
      '| centre', tuple(round(x, 3) for x in centroid([me.vertices[i].co for i in near_ids])))
gn = {g.index: g.name.replace('mixamorig:', '') for g in mesh.vertex_groups}
wsum = {}
for i in near_ids:
    for g in me.vertices[i].groups:
        wsum[gn[g.group]] = wsum.get(gn[g.group], 0) + g.weight
print('DIAG poids autour du poignet', sorted(((round(w, 1), n) for n, w in wsum.items()), reverse=True)[:6])
bpy.ops.object.modifier_apply(modifier=mod.name)
print('DIAG poignet pose T (os)', tuple(round(x, 3) for x in arm.pose.bones[P('LeftHand')].head),
      '| centre maillage', tuple(round(x, 3) for x in centroid([me.vertices[i].co for i in near_ids])))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones:
    b.roll = REF[b.name][2]
bpy.ops.object.mode_set(mode='OBJECT')
m2 = mesh.modifiers.new('Armature', 'ARMATURE'); m2.object = arm

# ---------- ponts main-cuisse ----------
# Hunyuan soude les mains aux cuisses (A-pose, bras le long du corps) : ces faces sont étirées
# entre bras et hanche après la pose T. On les retire, ainsi que les sommets isolés qui restent.
bm = bmesh.new(); bm.from_mesh(me)
longues = [f for f in bm.faces if max(e.calc_length() for e in f.edges) > 0.12]
bmesh.ops.delete(bm, geom=longues, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# petits îlots détachés (restes de doigts collés à la cuisse) : supprimés
seen, islands = set(), []
for v in bm.verts:
    if v in seen:
        continue
    stack, isl = [v], []
    seen.add(v)
    while stack:
        a = stack.pop(); isl.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen:
                seen.add(b); stack.append(b)
    islands.append(isl)
islands.sort(key=len, reverse=True)
petits = [v for isl in islands[1:] if len(isl) < 200 for v in isl]
bmesh.ops.delete(bm, geom=petits, context='VERTS')
# trous laissés sur le flanc : rebouchés avec les sommets existants (ils gardent leurs poids)
bord = [e for e in bm.edges if e.is_boundary]
res = bmesh.ops.holes_fill(bm, edges=bord, sides=80)
bmesh.ops.triangulate(bm, faces=res['faces'])
bm.to_mesh(me); bm.free()
print('faces étirées retirées', len(longues), '| îlots retirés', len(petits), 'sommets | trous bouchés', len(res['faces']))

# ---------- matériaux : peau + short (bords nets : on coupe le maillage par deux plans) ----------
peau = bpy.data.materials.new('peau'); peau.diffuse_color = (0.35, 0.2, 0.12, 1)
short = bpy.data.materials.new('short'); short.diffuse_color = (0.05, 0.05, 0.05, 1)
me.materials.clear(); me.materials.append(peau); me.materials.append(short)
Z0, Z1 = 0.50, 1.02
bm = bmesh.new(); bm.from_mesh(me)
for z in (Z0, Z1):
    # en pose T, ces deux hauteurs ne traversent que la taille et les cuisses ;
    # la coupe interpole les poids des nouveaux sommets
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
bm.to_mesh(me); bm.free()
n_short = 0
for p in me.polygons:
    if Z0 < p.center.z < Z1 and abs(p.center.x) < 0.30:
        p.material_index = 1; n_short += 1
    else:
        p.material_index = 0
print('faces short', n_short, '/', len(me.polygons), '| sommets sans poids', sum(1 for v in me.vertices if not v.groups))

# ---------- gants MMA à la place des mains ----------
# Les doigts Hunyuan sont soudés : ils ne peuvent pas se fermer. On retire la main au-delà du
# poignet et on pose un gant (poing + manchette) lié à 100 % à l'os de la main.
gants = bpy.data.materials.new('gants'); gants.diffuse_color = (0.03, 0.03, 0.03, 1)
me.materials.append(gants)
bones = arm.data.bones
bm = bmesh.new(); bm.from_mesh(me)
for side, L in ((1, 'Left'), (-1, 'Right')):
    wrist = arm.matrix_world @ bones[P(L + 'Hand')].head_local
    kill = [v for v in bm.verts if v.co.x * side > wrist.x * side + 0.01 and abs(v.co.z - wrist.z) < 0.2]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
bm.to_mesh(me); bm.free()
for side, L in ((1, 'Left'), (-1, 'Right')):
    # le gant se pose sur le vrai bout de l'avant-bras du maillage (centre de la dernière coupe)
    wx = (arm.matrix_world @ bones[P(L + 'Hand')].head_local).x
    end = [v.co for v in me.vertices if abs(v.co.x - wx) < 0.03 and v.co.x * side > 0.3]
    wrist = centroid(end)
    wrist.x = wx
    print(L, 'bout avant-bras', tuple(round(x, 3) for x in wrist))
    parts = []
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=9, radius=1, location=wrist + Vector((side * 0.06, 0, 0)))
    fist = bpy.context.active_object; fist.scale = (0.062, 0.05, 0.046); parts.append(fist)
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.043, depth=0.07, location=wrist + Vector((side * 0.002, 0, 0)), rotation=(0, math.pi / 2, 0))
    parts.append(bpy.context.active_object)
    for o in parts:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.shade_smooth()
        o.data.materials.append(gants)
        vg = o.vertex_groups.new(name=P(L + 'Hand')); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.join()
me = mesh.data
print('gants posés | sommets', len(me.vertices), '| matériaux', [m.name for m in me.materials])

# ---------- UV : nécessaires pour peindre tatouages et logos dans le créateur ----------
# Dépliage automatique en pose T ; la densité reste à peu près égale partout (pinceau homogène).
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
print('UV dépliés |', len(me.uv_layers), 'couche(s)')

mn, mx = bbox()
print('BBOX', tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format='GLB', export_skins=True,
                          export_animations=False, export_apply=False, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=dst.replace('.glb', '.blend'))
print('EXPORT', dst)
