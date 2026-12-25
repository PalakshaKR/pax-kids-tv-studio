"""Rig a Pax Kids TV kid (Paxy, Prag): simple bones, blinking eyelids, eye aim, swappable mouths.
Opens CHR_<Name>_v001.blend and saves CHR_<Name>_v002.blend. Usage: PAX_KID=Paxy python rig_chr_kid.py
Controls (custom properties on the armature object RIG_<Name>):
  blink 0..1, wink_L 0..1, wink_R 0..1, mouth 0 = big smile, 1 = closed smile, 2 = "oh"
Bones: root, hips, spine, chest, neck, head, eye.L/R, upper_arm.L/R, fore_arm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R
Numbers are sheet pixels, as in the build scripts (S metres per pixel).
"""
import bpy, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
STUDIO = os.environ.get('PAX_STUDIO', r"D:/blended")
KID = os.environ.get('PAX_KID', 'Paxy')
DIR = os.environ.get('PAX_DIR', STUDIO + '/assets/characters')
CFG = {'Paxy': dict(pre='PXY', S=1.15 / 970, mouth=(0, 603, 47),
                    chest=['Hood', 'HoodInside', 'Cords'], torso='Hoodie', bottom='Shorts'),
       # Prag's head is Paxy's head at 92 percent; her arms are bare below short sleeves and her hair has swing bones
       'Prag': dict(pre='PRG', S=1.15 / 970, hs=0.92, mouth=(0, 556, 43), rest_mouth=1, chest=[], torso='Shirt', bottom='Overalls',
                    spine=(250, 312, 376, 458, 500, 780), bands=((290, 335), (355, 405)), neckband=(456, 494), arms=True, armr=36,
                    head_extra=['Band', 'Bow'], swing=(470, 640),
                    trunk=((286, 330, 380, 420, 450, 480), (114, 112, 104, 92, 72, 40)),
                    joints=dict(shoulder=(82, 6, 432), elbow=(150, 0, 366), wrist=(220, -12, 304), tip=(284, -24, 236)))}
CFG.update(globals().get('EXTRA_CFG', {}))
c = CFG[KID]; pre, S, HS = c['pre'], c['S'], c.get('hs', 1.0)
bpy.ops.wm.open_mainfile(filepath=f'{DIR}/CHR_{KID}_v001.blend')
C = bpy.data.collections[f'CHR_{KID}']; O = {o.name[len(pre) + 1:]: o for o in C.objects}
P = lambda x, y, z: Vector((x, y, z)) * S
root = O.pop('Root')
for o in O.values():                       # clear the old parent, bake transforms
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
bpy.data.objects.remove(root)

# ---------- bones ----------
J = dict(shoulder=(88, 6, 474), elbow=(143, -1, 418), wrist=(200, -18, 347), tip=(236, -28, 268),
         hip=(66, 6, 246), knee=(71, 13, 166), ankle=(73, 20, 82), toe=(80, -96, 26))
J.update(c.get('joints', {}))
eye_o = {s: O[f'Eye_{s}'] for s in 'LR'}
eye_c = {s: sum((Vector(b) for b in eye_o[s].bound_box), Vector()) / 8 for s in 'LR'}
Z = c.get('spine', (250, 318, 400, 512, 562, 830))
bones = [('root', (0, 0, 0), (0, 0, 60), None)] + [(n, (0, 6, Z[i]), (0, 6, Z[i + 1]), ('root', 'hips', 'spine', 'chest', 'neck')[i])
                                                    for i, n in enumerate(('hips', 'spine', 'chest', 'neck', 'head'))]
if 'swing' in c:
    lo, hi = c['swing']
    bones += [('hair.L', (150, 40, hi), (225, 50, lo), 'head'), ('hair.R', (-150, 40, hi), (-225, 50, lo), 'head'), ('hair.back', (0, 175, hi), (0, 235, lo), 'head')]
for n, s in (('L', 1), ('R', -1)):
    m = lambda k: (J[k][0] * s, J[k][1], J[k][2])
    e = eye_c[n] / S; ax = Matrix.Rotation(s * 0.24, 3, 'Z') @ Vector((0, 1, 0)); piv = e + ax * 52 * HS      # curvature centre of the flat eye, so the iris slides along it
    bones += [(f'upper_arm.{n}', m('shoulder'), m('elbow'), 'chest'), (f'fore_arm.{n}', m('elbow'), m('wrist'), f'upper_arm.{n}'),
              (f'hand.{n}', m('wrist'), m('tip'), f'fore_arm.{n}'), (f'thigh.{n}', m('hip'), m('knee'), 'hips'),
              (f'shin.{n}', m('knee'), m('ankle'), f'thigh.{n}'), (f'foot.{n}', m('ankle'), m('toe'), f'shin.{n}'),
              (f'eye.{n}', tuple(piv), tuple(piv - ax * 120), 'head')]
arm = bpy.data.objects.new(f'RIG_{KID}', bpy.data.armatures.new(f'RIG_{KID}')); C.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, h, t, p in bones:
    b = arm.data.edit_bones.new(n); b.head, b.tail = P(*h), P(*t); b.use_deform = n != 'root'
    if p: b.parent = arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
arm.show_in_front = True; arm.data.display_type = 'STICK'
for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
arm['pax_character'] = KID; arm['pax_version'] = 'v002'
for k, hi in (('blink', 1.0), ('wink_L', 1.0), ('wink_R', 1.0)):
    arm[k] = 0.0; arm.id_properties_ui(k).update(min=0.0, max=hi)
arm['mouth'] = c.get('rest_mouth', 0); arm.id_properties_ui('mouth').update(min=0, max=2)

# ---------- weights ----------
def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def coords(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3) / S


def smooth(o, w, it):
    e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    deg = np.bincount(e.ravel(), minlength=len(w))[:, None].clip(1)
    for _ in range(it):
        a = np.zeros_like(w); np.add.at(a, e[:, 0], w[e[:, 1]]); np.add.at(a, e[:, 1], w[e[:, 0]])
        w = 0.5 * w + 0.5 * a / deg
    return w


def assign(o, W, it=0):
    names = list(W); w = np.stack([np.broadcast_to(np.asarray(W[n], float), len(o.data.vertices)) for n in names], 1).copy()
    if it: w = smooth(o, w, it)
    w[w < 0.004] = 0; w /= w.sum(1, keepdims=True).clip(1e-9)
    for j, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for i in np.nonzero(w[:, j])[0]: g.add([int(i)], float(w[i, j]), 'REPLACE')
    o.parent = arm; o.modifiers.new('Armature', 'ARMATURE').object = arm


def spine_w(z): 
    u, v = c.get('bands', ((300, 350), (385, 440))); a, b = ss(z, *u), ss(z, *v); return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b}


def arm_w(p, out):
    """Split sleeve vertices from the trunk, then upper arm from forearm. Returns {bone: weight}, updates out (trunk share)."""
    W = {}
    for n, s in (('L', 1), ('R', -1)):
        q = p * [s, 1, 1]; a, b, d = (np.array(J[k], float) for k in ('shoulder', 'elbow', 'wrist'))
        def seg(u, v):
            t = np.clip(((q - u) @ (v - u)) / ((v - u) @ (v - u)), 0, 1); return np.linalg.norm(q - u - t[:, None] * (v - u), axis=1)
        da = np.minimum(seg(a, b), seg(b, d)) / c.get('armr', 48)
        tw = np.interp(q[:, 2], *c.get('trunk', ((286, 330, 380, 430, 480, 515, 535), (118, 124, 121, 111, 97, 76, 50))))
        dt = np.sqrt((q[:, 0] / tw) ** 2 + (q[:, 1] / (tw * .8)) ** 2)
        ax = (d - a) / np.linalg.norm(d - a); al = (q - a) @ ax
        w = ss(dt - da, -.35, .3) * ss(al, -34, 34) * (q[:, 0] > 20)
        el = ss(al, np.linalg.norm(b - a) - 24, np.linalg.norm(b - a) + 24)
        W[f'upper_arm.{n}'] = w * (1 - el); W[f'fore_arm.{n}'] = w * el; out -= w
    return W


o = O[c['torso']]; p = coords(o); rest = np.ones(len(p)); aw = arm_w(p, rest); rest = rest.clip(0)
assign(o, {**{k: v * rest for k, v in spine_w(p[:, 2]).items()}, **aw}, 6)
for n in c['chest']: assign(O[n], {'chest': 1.0})


def bottom_w(p):
    side = ss(p[:, 0], -16, 16); t = 1 - ss(p[:, 2], *c.get('hipband', (204, 262))); sp = spine_w(p[:, 2]); return {**{k: v * (1 - t) for k, v in sp.items()}, 'thigh.L': t * side, 'thigh.R': t * (1 - side)}


o = O[c['bottom']]; assign(o, bottom_w(coords(o)), 5)
o = O['Head']; z = coords(o)[:, 2]; k = ss(z, *c.get('neckband', (508, 552))); assign(o, {'neck': 1 - k, 'head': k})
for n in 'LR':
    o = O[f'Leg_{n}']; k = ss(coords(o)[:, 2], 146, 186); assign(o, {f'shin.{n}': 1 - k, f'thigh.{n}': k})
    o = O[f'Sock_{n}']; k = ss(coords(o)[:, 2], 72, 100); assign(o, {f'foot.{n}': 1 - k, f'shin.{n}': k})
    assign(O[f'Shoe_{n}'], {f'foot.{n}': 1.0})
    if f'Hand_{n}' in O: assign(O[f'Hand_{n}'], {f'hand.{n}': 1.0})
    assign(O[f'Iris_{n}'], {f'eye.{n}': 1.0}); assign(O[f'Eye_{n}'], {'head': 1.0}); assign(O[f'Brow_{n}'], {'head': 1.0})
if c.get('arms'):
    for n, s in (('L', 1), ('R', -1)):
        o = O[f'Arm_{n}']; a, b, d = (np.array(J[k], float) for k in ('shoulder', 'elbow', 'wrist')); L1 = np.linalg.norm(b - a); L2 = np.linalg.norm(d - a)
        al = (coords(o) * [s, 1, 1] - a) @ ((d - a) / L2); el, wr = ss(al, L1 - 26, L1 + 26), ss(al, L2 - 12, L2 + 14)
        assign(o, {f'upper_arm.{n}': 1 - el, f'fore_arm.{n}': el * (1 - wr), f'hand.{n}': el * wr})
o = O['Hair']
if 'swing' in c:
    p = coords(o); k = 1 - ss(p[:, 2], *c['swing']); k = k * ss(np.hypot(p[:, 0], p[:, 1]), 90, 150) * (p[:, 1] > -60)
    x = ss(np.abs(p[:, 0]), 60, 190); l = (p[:, 0] > 0)
    assign(o, {'head': 1 - k, 'hair.back': k * (1 - x), 'hair.L': k * x * l, 'hair.R': k * x * ~l})
else: assign(o, {'head': 1.0})
for n in c.get('head_extra', []): assign(O[n], {'head': 1.0})


# ---------- drivers ----------
def drive(owner, path, expr, props):
    d = owner.driver_add(path).driver; d.type = 'SCRIPTED'; d.expression = expr
    for v in props:
        x = d.variables.new(); x.name = v; x.targets[0].id = arm; x.targets[0].data_path = f'["{v}"]'


def blink_keys(ob, half, full, n):
    ob.shape_key_add(name='Basis')
    for nm, co in (('Half', half), ('Closed', full)):
        k = ob.shape_key_add(name=nm)
        for i, v in enumerate(co): k.data[i].co = v
    b = f'max(blink,wink_{n})'; kb = ob.data.shape_keys.key_blocks
    drive(kb['Half'], 'value', f'1-abs(2*min(1,{b})-1)', ['blink', f'wink_{n}'])
    drive(kb['Closed'], 'value', f'max(0,2*min(1,{b})-1)', ['blink', f'wink_{n}'])


# ---------- eyelids: a skin shell that rolls down over the eye ----------
skin = bpy.data.materials[f'M_{pre}_Skin']; NU, NV = 28, 14
for n, s in (('L', 1), ('R', -1)):
    rot = Matrix.Rotation(s * 0.24, 3, 'Z'); e = eye_c[n] / S
    def shell(u, th, off=5.0):
        r = math.sqrt(max(0, 1 - u * u))
        return (e + rot @ Vector(((44 * HS + off) * u, -(25 * HS + off) * r * math.cos(th), (46 * HS + off) * r * math.sin(th)))) * S
    def lid(edge):
        o_ = []
        for j in range(NV + 1):
            th = math.radians(112 + (edge - 112) * j / NV)
            for i in range(NU + 1): o_.append(shell(math.sin(math.pi / 2 * (2 * i / NU - 1)) * .999, th))
        return o_
    me = bpy.data.meshes.new('Lid'); w = NU + 1
    me.from_pydata(lid(104), [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(NV) for i in range(NU)])
    me.materials.append(skin); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update()
    ca = me.color_attributes.new('Blush', 'FLOAT_COLOR', 'POINT')
    for d in ca.data: d.color = (0, 0, 0, 1)
    if sum(f.normal.y for f in me.polygons) > 0: me.flip_normals()
    ob = bpy.data.objects.new(f'{pre}_Lid_{n}', me); C.objects.link(ob)
    blink_keys(ob, lid(40), lid(-78), n); assign(ob, {'head': 1.0})
    # the lash line rides on the lid edge and ends as a happy downward curve
    la = O[f'Lash_{n}']; half, full = [], []
    for v in la.data.vertices:
        q = rot.transposed() @ (v.co / S - e); u = max(-.97, min(.97, q.x / (46 * HS))); r = math.sqrt(1 - u * u)
        lift = max(-6, min(18, q.z - 43 * HS * r)); out_ = q.x - 44.5 * HS * u      # lift keeps the tube round, out_ keeps side lashes
        for co, th in ((half, 40), (full, -26)):
            pt = shell(u, math.radians(th), 6.0) / S; co.append((pt + rot @ Vector((out_, 0, lift))) * S)
    # keep the tube's thickness front to back
    blink_keys(la, half, full, n); assign(la, {'head': 1.0})

# ---------- mouths ----------
hb = O['Head']; tree = BVHTree.FromPolygons([v.co for v in hb.data.vertices], [tuple(f.vertices) for f in hb.data.polygons])
def on(x, z, lift):
    h = tree.ray_cast(P(x, -600, z), Vector((0, 1, 0))); n_ = h[1] if h[1].y < 0 else -h[1]; return h[0] + n_ * lift * S
def tube(name, pts, rad, mat):
    v, f, K = [], [], 10
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a)
        for j in range(K): v.append(q + (a * math.cos(2 * math.pi * j / K) + b * math.sin(2 * math.pi * j / K)) * rad[i] * S)
    for i in range(len(pts) - 1): f += [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for j in range(K)]
    f += [tuple(range(K))[::-1], tuple(range((len(pts) - 1) * K, len(pts) * K))]
    return v, f, [0] * len(f)
def disc(cx, cz, rx, rz, lift, slot, R=8, K=40):
    v, f = [on(cx, cz, lift)], []
    for r in range(1, R + 1): v += [on(cx + rx * r / R * math.cos(2 * math.pi * k / K), cz + rz * r / R * math.sin(2 * math.pi * k / K), lift if r < R else -.5) for k in range(K)]
    f = [(0, 1 + k, 1 + (k + 1) % K) for k in range(K)] + [(1 + r * K + k, 1 + (r + 1) * K + k, 1 + (r + 1) * K + (k + 1) % K, 1 + r * K + (k + 1) % K) for r in range(R - 1) for k in range(K)]
    return v, f, [slot] * len(f)
def build(name, parts):
    V, F, M = [], [], []
    for v, f, m in parts: F += [tuple(i + len(V) for i in q) for q in f]; V += v; M += m
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for k in ('Mouth', 'Tongue'): me.materials.append(bpy.data.materials[f'M_{pre}_{k}'])
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True] * len(F))
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'{pre}_{name}', me); C.objects.link(ob); return ob
mx, top, hw = c['mouth']
line = [on(mx + hw * .86 * t, top - 22 + 17 * t * t, 1.2) for t in np.linspace(-1, 1, 25)]
closed = build('Mouth_Closed', [tube('l', line, [1.6 + 2.2 * (1 - abs(t) ** 3) for t in np.linspace(-1, 1, 25)], 0)])
oh = build('Mouth_Oh', [disc(mx, top - 22 * HS, 19 * HS, 23 * HS, 2.0, 0), disc(mx, top - 34 * HS, 12 * HS, 9 * HS, 3.0, 1, 5, 28)])
for i, ob in enumerate((O['Mouth_Smile'], closed, oh)):
    assign(ob, {'head': 1.0})
    for path in ('hide_viewport', 'hide_render'): drive(ob, path, f'int(mouth)!={i}', ['mouth'])

out = f'{DIR}/CHR_{KID}_v002.blend'
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(dict(saved=out, bones=len(arm.data.bones), objects=len(C.objects), faces=sum(len(o.data.polygons) for o in C.objects if o.type == 'MESH')))
