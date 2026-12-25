"""Build CHR_Paxy_v001.blend (Pax Kids TV channel host). Facing -Y, feet at z=0, about 1.15 m tall with hair.
Modelled from characters/sheets/CHR_Paxy_sheet_3D_v001.png. All numbers below are sheet pixels (front view,
x from the body centre, z up from the sole, y depth), scaled to metres by S.
Run inside Blender: exec(open(r"D:/blended/scripts/build_chr_paxy.py").read())
Pieces stay separate where the rig and face need them (eyes, irises, brows, mouth, hair, clothes).
"""
import sys, os, math
STUDIO = os.environ.get('PAX_STUDIO', r"D:/blended")
sys.path.insert(0, STUDIO + "/scripts")
import importlib, pax_lib; importlib.reload(pax_lib)
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
px = pax_lib

OUT = os.environ.get('PAX_OUT', STUDIO + "/assets/characters/CHR_Paxy_v001.blend")
S = 1.15 / 970
sc = px.new_empty_file(); sc.name = 'CHR_Paxy'
C = px.coll('CHR_Paxy')


def P(x, y, z): return Vector((x * S, y * S, z * S))


# ---------- materials ----------
B = px.mat_basic
M_skin = B('M_PXY_Skin', '#FFB682', rough=0.6, spec=0.25)
M_hair = B('M_PXY_Hair', '#6E351B', rough=0.55, spec=0.35)
M_brow = B('M_PXY_Brow', '#40200F', rough=0.8)
M_hood = B('M_PXY_Hoodie', '#CF2A1C', rough=0.9, sheen=0.25, spec=0.15)
M_hoodin = B('M_PXY_HoodieInside', '#8E1912', rough=0.95, spec=0.1)
M_hoodline = B('M_PXY_HoodieSeam', '#A51E15', rough=0.95, spec=0.1)
M_cord = B('M_PXY_Cord', '#F8C013', rough=0.7)
M_denim = B('M_PXY_Denim', '#4C78A8', rough=0.9, spec=0.15)
M_cuff = B('M_PXY_DenimCuff', '#7FA5CC', rough=0.9, spec=0.15)
M_sock = B('M_PXY_Sock', '#F6F4F0', rough=0.9)
M_shoe = B('M_PXY_Shoe', '#CE2219', rough=0.65)
M_rub = B('M_PXY_Rubber', '#F7F3EE', rough=0.5)
M_white = B('M_PXY_EyeWhite', '#FFFFFF', rough=0.25, spec=0.5)
M_iris = B('M_PXY_Iris', '#3E7D2C', rough=0.3, spec=0.5)
M_irisd = B('M_PXY_IrisRim', '#1C4216', rough=0.3, spec=0.5)
M_pupil = B('M_PXY_Pupil', '#0C0A0A', rough=0.15, spec=0.6)
M_hi = B('M_PXY_Highlight', '#FFFFFF', rough=0.3, emission=('#FFFFFF', 1.5))
M_mouth = B('M_PXY_Mouth', '#5A1210', rough=0.7)
M_tongue = B('M_PXY_Tongue', '#EE6058', rough=0.6)
M_teeth = B('M_PXY_Teeth', '#FFFDF8', rough=0.35)

# skin uses a painted colour layer for cheeks, nose and ears
nt = M_skin.node_tree
att = nt.nodes.new('ShaderNodeVertexColor'); att.layer_name = 'Blush'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
mx.inputs[6].default_value = px.srgb('#FFB682'); mx.inputs[7].default_value = px.srgb('#F4604F')
bs = nt.nodes['Principled BSDF']
nt.links.new(att.outputs['Color'], mx.inputs['Factor']); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
bs.inputs['Subsurface Weight'].default_value = 0.12
bs.inputs['Subsurface Radius'].default_value = (0.02, 0.008, 0.005)
bs.inputs['Subsurface Scale'].default_value = 0.6
# hair goes from dark roots to warm tips
nt = M_hair.node_tree
att = nt.nodes.new('ShaderNodeVertexColor'); att.layer_name = 'Tip'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
mx.inputs[6].default_value = px.srgb('#5A2812'); mx.inputs[7].default_value = px.srgb('#8A4623')
nt.links.new(att.outputs['Color'], mx.inputs['Factor'])
nt.links.new(mx.outputs[2], nt.nodes['Principled BSDF'].inputs['Base Color'])


# ---------- helpers ----------
def E(n, loc, scl, m, segs=32, rings=20, rot=(0, 0, 0)):
    return px.ellipsoid(n, P(*loc), tuple(v * S for v in scl), m, segs, rings, rot)


def T(n, pts, r, m, taper=None, res=8):
    return px.tube(n, [P(*p) for p in pts], r * S, m, taper=taper, res=res)


def add_mesh(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = smooth
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob


def fix_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); return ob


def loft(name, rings, m, n=48, exp=2.0, rib=0, rib_d=0, caps=True, tilt=None):
    """rings: (cx, cy, z, rx, ry). exp>2 squares the section, rib adds knitted ribs."""
    v, f = [], []
    for cx, cy, z, rx, ry in rings:
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
            k = 1 + (rib_d if rib and (i * rib // n) % 2 else 0)
            x = math.copysign(abs(c) ** (2 / exp), c) * rx * k
            y = math.copysign(abs(s) ** (2 / exp), s) * ry * k
            v.append(P(cx + x, cy + y, z))
    R = len(rings)
    for j in range(R - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if caps:
        f += [tuple(range(n))[::-1], tuple(range((R - 1) * n, R * n))]
    ob = fix_normals(add_mesh(name, v, f, m))
    if tilt: 
        ob.data.transform(tilt)
    return ob


def band(name, a, b, r0, r1, thick, m, n=48, ribs=0):
    """Rounded ring (cuff, sock top) from point a to point b, radii r0 to r1."""
    a, b = P(*a), P(*b); d = (b - a); q = d.to_track_quat('Z', 'Y').to_matrix()
    L = d.length; prof = []
    K = 8
    for i in range(K + 1):
        t = i / K; bulge = math.sqrt(max(0, 1 - (2 * t - 1) ** 4))
        prof.append((t * L, (r0 + (r1 - r0) * t - thick * (1 - bulge)) * S))
    v, f = [], []
    for h, r in prof:
        for i in range(n):
            an = 2 * math.pi * i / n; k = 1 - (0.035 if ribs and (i * ribs * 2 // n) % 2 else 0)
            v.append(a + q @ Vector((math.cos(an) * r * k, math.sin(an) * r * k, h)))
    for j in range(K):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f += [tuple(range(n))[::-1], tuple(range(K * n, (K + 1) * n))]
    return fix_normals(add_mesh(name, v, f, m))


def keep(ob, name=None):
    if name: ob.name = name; ob.data.name = name
    px.link(ob, C); return ob


def bvh(ob):
    bpy.context.view_layer.update()
    mw = ob.matrix_world
    return BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])


def on(tree, x, z, lift=0.0, yfrom=-600):
    loc, nrm, _, _ = tree.ray_cast(P(x, yfrom, z), Vector((0, 1, 0)))
    if loc is None:
        loc, nrm, _, _ = tree.find_nearest(P(x, -200, z))
    if nrm.y > 0: nrm = -nrm
    return loc + nrm * lift * S


def patch(name, outline, tree, m, lift=1.0, dome=0.0, rings=10):
    """Fill a 2D outline (x, z) with a grid that hugs the surface under it."""
    cx = sum(p[0] for p in outline) / len(outline); cz = sum(p[1] for p in outline) / len(outline)
    n = len(outline); v = [on(tree, cx, cz, lift + dome)]; f = []
    for r in range(1, rings + 1):
        t = r / rings
        for x, z in outline:
            v.append(on(tree, cx + (x - cx) * t, cz + (z - cz) * t, lift * (1 if r < rings else -0.5) + dome * (1 - t * t)))
    for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(rings - 1):
        for i in range(n):
            a = 1 + r * n + i; b = 1 + r * n + (i + 1) % n
            f.append((a, a + n, b + n, b))
    ob = fix_normals(add_mesh(name, v, f, m))
    ob.data.update()
    if sum(p.normal.y * p.area for p in ob.data.polygons) > 0: ob.data.flip_normals()
    return ob


def ell(cx, cz, rx, rz, n=48, rot=0.0):
    c, s = math.cos(rot), math.sin(rot); o = []
    for i in range(n):
        a = 2 * math.pi * i / n; x, z = rx * math.cos(a), rz * math.sin(a)
        o.append((cx + x * c - z * s, cz + x * s + z * c))
    return o


def paint(ob, layer, fn):
    ca = ob.data.color_attributes.new(layer, 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(ob.data.vertices):
        k = max(0.0, min(1.0, fn(v.co / S))); ca.data[i].color = (k, k, k, 1)


# ---------- head ----------
HC = (0, 0, 682)
parts = [E('sk', HC, (152, 160, 150), M_skin), E('jaw', (0, -30, 606), (138, 128, 84), M_skin),
         E('chin', (0, -74, 560), (72, 66, 38), M_skin)]
for s in (1, -1): parts.append(E('chk', (s * 74, -70, 600), (70, 68, 58), M_skin))
head = px.remesh(px.join(parts, 'PXY_Head'), 6 * S, smooth_iter=34)
tree = bvh(head)
extra = []
for s in (1, -1):
    # ears flare outwards and face half forward; the dish is scooped out along the ear's own direction
    fn = Vector((s * math.cos(0.85), -math.sin(0.85), 0)); ec = Vector((s * 166, 12, 616))
    ear = E('ear', ec, (21, 42, 48), M_skin, rot=(0, 0, s * -0.85)); px.apply_xform(ear)
    dish = E('dish', ec + fn * 22 + Vector((0, 0, 2)), (24, 29, 35), M_skin, rot=(0, 0, s * -0.85)); px.apply_xform(dish)
    md = ear.modifiers.new('b', 'BOOLEAN'); md.object = dish; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    px._bake_modifiers(ear); bpy.data.objects.remove(dish)
    extra.append(px.remesh(ear, 3 * S, smooth_iter=6))
nose_c = on(tree, 0, 634) / S
extra.append(E('nose', (0, nose_c.y - 5, 634), (17, 16, 14), M_skin))
extra.append(T('neck', [(0, 14, 480), (0, 10, 560)], 40, M_skin))
head = px.join([head] + extra, 'PXY_Head')


def blush(p):
    k = 0
    for s in (1, -1):
        d = math.hypot((p.x - s * 104) / 40, (p.z - 600) / 26)
        if p.y < 0: k = max(k, 0.62 * math.exp(-d * d * 1.1))
        d = math.sqrt(((p.x - s * 170) / 17) ** 2 + ((p.y - 6) / 20) ** 2 + ((p.z - 616) / 30) ** 2)
        k = max(k, 0.95 * math.exp(-d ** 3))
    d = math.sqrt((p.x / 20) ** 2 + ((p.y - nose_c.y + 10) / 22) ** 2 + ((p.z - 634) / 18) ** 2)
    return max(k, 0.42 * math.exp(-d * d))


paint(head, 'Blush', blush); keep(head)

# ---------- face ----------
for side, s in (('L', 1), ('R', -1)):
    ex, ez = s * 75, 668
    c = on(tree, ex, ez) / S
    eye = E(f'PXY_Eye_{side}', (ex, c.y + 13, ez), (44, 25, 46), M_white, 40, 28, rot=(0, 0, s * 0.24))
    px.apply_xform(eye); et = bvh(eye)
    ix, iz = ex - s * 4, ez - 2
    ir = [patch('i0', ell(ix, iz, 32, 35), et, M_irisd, 0.8), patch('i1', ell(ix, iz, 29.5, 32.5), et, M_iris, 1.3),
          patch('i2', ell(ix, iz + 4, 21, 24), et, M_pupil, 1.9),
          patch('i3', ell(ix + 9, iz + 15, 8, 8.5, 24), et, M_hi, 2.7, 0.6, 4),
          patch('i4', ell(ix - 10, iz - 15, 3.6, 3.6, 16), et, M_hi, 2.4, 0.3, 3)]
    keep(eye); iris = px.join(ir, f'PXY_Iris_{side}'); px.set_origin(iris, P(ix, c.y + 13, iz)); keep(iris)
    lash = [on(et, ex + 40.5 * math.cos(a), ez + 43 * math.sin(a), 0.5)
            for a in [math.pi * (0.03 + 0.94 * i / 10) for i in range(11)]]
    lash = px.tube(f'PXY_Lash_{side}', lash, 4.6 * S, M_brow, taper=[.5, .8, 1, 1.1, 1.2, 1.2, 1.2, 1.1, 1, .8, .5], res=4)
    keep(lash)
    br = [on(tree, s * (44 + 66 * t), 738 + 17 * math.sin(math.pi * (0.16 + 0.74 * t)), 2.5) for t in (0, .33, .66, 1)]
    brow = px.tube(f'PXY_Brow_{side}', br, 9.5 * S, M_brow, taper=[.6, 1.15, 1, .4], res=8)
    px.set_origin(brow, br[1]); keep(brow)

# open smile: dark mouth, top teeth, tongue. Each hugs the face, so other mouth shapes can be swapped in later
W, top, dep = 47, 603, 50
def lip(t): return top + 7 * (2 * t - 1) ** 2      # t 0..1 left to right
def low(t): return top - dep * (max(0, 1 - abs(2 * t - 1) ** 2.3)) ** 0.62 + 7 * (2 * t - 1) ** 2
N = 24
out = [(-W + 2 * W * i / N, lip(i / N)) for i in range(N + 1)] + [(W - 2 * W * i / N, low(1 - i / N)) for i in range(1, N)]
mouth = patch('PXY_Mouth_Smile', out, tree, M_mouth, 2.0, 0, 16)
rim = px.tube('rim', [on(tree, x, z, 0.6) for x, z in out] + [on(tree, *out[0], 0.6)], 3.2 * S, M_mouth, res=2)
corners = [px.ellipsoid('corner', on(tree, *out[i], 0.6), (4 * S,) * 3, M_mouth, 14, 10) for i in (0, N, N + 1, -1)]
te = [(-W * .8 + 1.6 * W * i / N, lip(.1 + .8 * i / N) - 1) for i in range(N + 1)] + \
     [(W * .8 - 1.6 * W * i / N, top - 14 * (1 - abs(1 - 2 * i / N) ** 4) ** .5 + 3) for i in range(1, N)]
teeth = patch('teeth', te, tree, M_teeth, 3.2, 0.8, 8)
to = [(x, z) for x, z in ell(0, top - 47, 29, 21, 40)]
to = [(x, max(z, low((x + W) / (2 * W)) + 3)) for x, z in to]
tongue = patch('tongue', to, tree, M_tongue, 2.8, 1.2, 8)
mouth = px.join([mouth, rim, teeth, tongue] + corners, 'PXY_Mouth_Smile'); px.set_origin(mouth, on(tree, 0, top - 20)); keep(mouth)

# ---------- hair ----------
HR = (155, 166, 152); HO = Vector((0, 4, 686))


def sph(az, el, r):
    a, e = math.radians(az), math.radians(el)
    return HO + Vector((math.sin(a) * math.cos(e) * HR[0], -math.cos(a) * math.cos(e) * HR[1], math.sin(e) * HR[2])) * r


def catmull(p, k=7):
    q = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; o = []
    for i in range(1, len(q) - 2):
        for j in range(k):
            t = j / k
            o.append(0.5 * ((2 * q[i]) + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t
                            + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return o + [p[-1]]


def clump(pts, w, th=0.5, n=24):
    """Chunky lock of hair: fat at the root, pointed at the tip, flattened against the head."""
    c = catmull([sph(*p) for p in pts]); M = len(c); v, f, tip = [], [], []
    for j, p in enumerate(c):
        t = j / (M - 1)
        d = (c[min(j + 1, M - 1)] - c[max(j - 1, 0)]).normalized()
        nrm = (p - HO); nrm = (nrm - d * nrm.dot(d)).normalized(); sd = d.cross(nrm)
        r = w * min(1, 0.62 + 1.25 * t) * (1 - t ** 2.4) ** 0.85 + 0.6
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r * (1 + 0.07 * math.cos(6 * a + 0.6) * math.sin(math.pi * min(1, t * 1.15)))   # soft strand grooves
            v.append((p + sd * math.cos(a) * q + nrm * math.sin(a) * q * th) * S); tip.append(t)
    for j in range(M - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f += [tuple(range(n)), tuple(range((M - 1) * n, M * n))[::-1]]
    ob = fix_normals(add_mesh('cl', v, f, M_hair))
    ca = ob.data.color_attributes.new('Tip', 'FLOAT_COLOR', 'POINT')
    for i, t in enumerate(tip): ca.data[i].color = (t, t, t, 1)
    return ob


exec(open(os.path.join(STUDIO, 'scripts', 'paxy_hair.py')).read())

# ---------- clothes ----------
hoodie = [loft('torso', [(0, 2, 306, 116, 88), (0, 0, 330, 126, 98), (0, 0, 380, 122, 97), (0, 0, 430, 112, 90),
                         (0, 2, 480, 98, 78), (0, 6, 515, 76, 64), (0, 8, 535, 50, 50)], M_hood, exp=2.4)]
for s in (1, -1):
    hoodie.append(T('arm', [(s * 74, 6, 486), (s * 118, 4, 446), (s * 160, -4, 398), (s * 186, -12, 366)], 46, M_hood,
                    taper=[.95, 1.0, 1.04, .92]))
    hoodie.append(E('sh', (s * 82, 6, 478), (48, 52, 44), M_hood))
hoodie = px.remesh(px.join(hoodie, 'PXY_Hoodie'), 5 * S, smooth_iter=10)
ht = bvh(hoodie)
hp = [hoodie, loft('hem', [(0, 2, 286, 112, 85), (0, 2, 289, 117, 90), (0, 2, 300, 120, 92), (0, 2, 311, 119, 92), (0, 2, 316, 113, 86)],
                   M_hood, n=240, exp=2.4, rib=120, rib_d=0.018)]
for s in (1, -1):
    hp.append(band('cuff', (s * 176, -9, 380), (s * 199, -17, 350), 41, 38, 9, M_hood, n=120, ribs=30))
# kangaroo pocket, slightly raised, with a stitched edge
pk = [(-44, 392), (44, 392), (56, 378), (76, 330), (72, 322), (-72, 322), (-76, 330), (-56, 378)]
def dens(o, k=6): return [(o[i][0] + (o[(i + 1) % len(o)][0] - o[i][0]) * j / k, o[i][1] + (o[(i + 1) % len(o)][1] - o[i][1]) * j / k)
                          for i in range(len(o)) for j in range(k)]
pk = dens(pk)
hp.append(patch('pocket', pk, ht, M_hood, 5, 3, 10))
hp.append(px.tube('pkline', [on(ht, x, z, 1.0) for x, z in pk[::2]] + [on(ht, *pk[0], 1.0)], 1.8 * S, M_hoodline, res=2))
hoodie = px.join(hp, 'PXY_Hoodie'); keep(hoodie)

# hood: collar roll around the neck plus the folded hood hanging on the back
roll = []
for i in range(25):
    a = math.radians(-90 + 17 + (326) * i / 24)      # opening at the front
    k = (1 - math.sin(a)) / 2                         # 1 front, 0 back
    roll.append((math.cos(a) * 84, 18 + math.sin(a) * 78, 534 - 26 * k))
hood = [T('roll', roll, 30, M_hood, taper=[.55] + [.8] * 2 + [1] * 19 + [.8] * 2 + [.55], res=3)]
hood += [E('hb1', (0, 96, 500), (104, 46, 54), M_hood, rot=(0.35, 0, 0)), E('hb3', (0, 106, 478), (92, 40, 54), M_hood, rot=(0.3, 0, 0)), E('hb4', (0, 110, 460), (76, 35, 52), M_hood, rot=(0.25, 0, 0)),
         E('hb2', (0, 110, 446), (54, 30, 50), M_hood, rot=(0.2, 0, 0))]
hood = px.remesh(px.join(hood, 'PXY_Hood'), 4.5 * S, smooth_iter=16); keep(hood)
inner = E('PXY_HoodInside', (0, 8, 520), (74, 68, 26), M_hoodin); keep(inner)
hdt = bvh(px.join([hoodie.copy(), hood.copy()], 'tmp')); 
cords = []
for s in (1, -1):
    x = s * 40
    pts = [on(hdt, x * .92, 506, 3), on(hdt, x, 480, 6), on(hdt, x * 1.02, 455, 6), on(hdt, x, 432, 6)]
    cords.append(px.tube('cord', pts, 6.2 * S, M_cord, res=6))
    k = pts[-1] / S
    cords.append(E('knot', k, (12, 11, 9), M_cord, 20, 12))
    for d in (-1, 1): cords.append(T('end', [k, k + Vector((d * 5, -1, -12)), k + Vector((d * 7, 0, -20))], 5, M_cord, res=4))
cords = px.join(cords, 'PXY_Cords'); keep(cords)
bpy.data.objects.remove(bpy.data.objects['tmp'])

sh = [loft('waist', [(0, 0, 200, 62, 66), (0, 0, 232, 108, 76), (0, 0, 262, 112, 80), (0, 0, 300, 108, 80)], M_denim, exp=2.4)]
for s in (1, -1):
    sh.append(loft('lg', [(s * 66, 0, 176, 54, 66), (s * 63, 0, 220, 54, 70), (s * 58, 0, 262, 50, 72)], M_denim, exp=2.3))
sh = [px.remesh(px.join(sh, 'PXY_Shorts'), 4 * S, smooth_iter=5)]
st = bvh(sh[0])
for s in (1, -1):
    sh.append(loft('cf', [(s * 67, 0, 172, 52, 64), (s * 67, 0, 173, 60, 72), (s * 67, 0, 180, 62, 75), (s * 66, 0, 204, 62, 75),
                          (s * 66, 0, 211, 60, 73), (s * 66, 0, 212, 50, 62)], M_cuff, exp=2.3))
    sh.append(px.tube('pline', [on(st, s * 62, 284, .5), on(st, s * 72, 262, .5), on(st, s * 90, 254, .5)], 1.6 * S, M_cuff, res=4))
sh.append(px.tube('fly', [on(st, 3, 286, .5), on(st, 3, 262, .5), on(st, 0, 236, .5)], 1.6 * S, M_cuff, res=4))
for s in (1, -1):   # back pockets
    q = [(-24, 262), (24, 262), (24, 236), (0, 222), (-24, 236), (-24, 262)]
    pts = []
    for a, b in q:
        loc = st.ray_cast(P(s * 54 + a, 600, b), Vector((0, -1, 0)))[0]
        if loc is not None: pts.append(loc)
    sh.append(px.tube('bp', pts, 1.6 * S, M_cuff, res=1))
shorts = px.join(sh, 'PXY_Shorts'); keep(shorts)

# ---------- legs, socks, shoes ----------
for side, s in (('L', 1), ('R', -1)):
    X = s * 72
    leg = [T('leg', [(X - s * 4, 6, 220), (X, 14, 160), (X + s * 2, 20, 110)], 40, M_skin, taper=[1.08, .98, .84])]
    leg = px.join(leg, f'PXY_Leg_{side}'); paint(leg, 'Blush', lambda p: 0.0); keep(leg)
    sock = px.join([band('s1', (X + s * 2, 21, 74), (X + s * 1, 20, 128), 34, 37, 3, M_sock, 96, 0),
                    band('s2', (X + s * 1, 20, 118), (X + s * 1, 18, 140), 40, 40, 7, M_sock, 96, 24)], f'PXY_Sock_{side}'); keep(sock)
    # shoe is built pointing straight ahead at the origin, then turned out a little
    q = []
    up = px.remesh(px.join([E('a', (0, 34, 52), (45, 46, 46), M_shoe), E('b', (0, -30, 42), (52, 62, 38), M_shoe),
                            E('c', (0, -70, 34), (54, 48, 30), M_shoe), E('d', (0, 26, 78), (42, 38, 20), M_shoe)], 'up'), 3.2 * S, 8)
    ut = bvh(up); q.append(up)
    cap = px.remesh(px.join([E('cap', (0, -92, 32), (54, 37, 30), M_rub)], 'cap'), 3 * S, 2); q.append(cap)
    outl = []
    for i in range(56):
        a = 2 * math.pi * i / 56; y = math.sin(a); wd = 58 + (6 if y < 0 else -6) * abs(y) ** .5
        outl.append((math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * wd, -26 + math.copysign(abs(y) ** .85, y) * 106))
    v, f = [], []; lv = [(0, .93), (3, .98), (8, 1), (20, 1), (25, .985), (27, .94)]; n = len(outl)
    for z, k in lv:
        for x, y in outl: v.append(P(x * k, -26 + (y + 26) * k, z))
    for j in range(len(lv) - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f += [tuple(range(n))[::-1], tuple(range((len(lv) - 1) * n, len(lv) * n))]
    q.append(fix_normals(add_mesh('sole', v, f, M_rub)))
    q.append(E('tongue', (0, -32, 83), (27, 8, 30), M_shoe, rot=(-0.55, 0, 0)))
    def dn(x, y, lift=0):
        h = ut.ray_cast(P(x, y, 300), Vector((0, 0, -1))); return h[0] + Vector((0, 0, lift * S))
    for i in range(4):
        y0 = -62 + 11 * i; w0 = 30 - i * 1.5
        for d in ((1, -1) if i < 3 else (1,)):
            a, b = (y0, y0 + 9) if d > 0 else (y0 + 9, y0)
            q.append(px.tube('lace', [dn(-w0, a, 1), dn(-w0 * .5, a * .7 + b * .3, 5), dn(w0 * .5, a * .3 + b * .7, 5), dn(w0, b, 1)], 4.4 * S, M_cord, res=5))
    for d in (1, -1):
        b0 = dn(0, -30, 10) / S
        q.append(T('bow', [b0, b0 + Vector((d * 18, -7, 6)), b0 + Vector((d * 31, -14, -5)), b0 + Vector((d * 16, -15, -7)), b0], 3.8, M_cord, res=5))
    shoe = px.join(q, f'PXY_Shoe_{side}')
    shoe.data.transform(Matrix.Translation(P(X + s * 4, 4, 0)) @ Matrix.Rotation(s * 0.22, 4, 'Z')); keep(shoe)

# ---------- hands: relaxed, five fingers ----------
for side, s in (('L', 1), ('R', -1)):
    d = Vector((0.42, -0.12, -0.9)).normalized()          # hand direction (left side, mirrored for the right)
    o = Vector((206, -20, 340)); fw = Vector((0, -1, 0)); fw = (fw - d * fw.dot(d)).normalized(); nn = d.cross(fw)
    H = lambda a, b, c: tuple(o + d * a + fw * b + nn * c)
    h = [T('wr', [H(-22, 0, 0), H(14, 0, 0)], 26, M_skin), T('pm', [H(16, 0, 0), H(46, 0, 0)], 29, M_skin),
         E('p1', H(34, 12, 0), (24, 24, 26), M_skin), E('p2', H(34, -12, 0), (24, 24, 26), M_skin)]
    for b, L in ((25, 41), (8.5, 49), (-8.5, 47), (-24.5, 37)):
        h.append(T('fg', [H(46, b, 0), H(46 + L * .55, b * 1.2, 3), H(46 + L, b * 1.28, 10)], 9.2, M_skin, taper=[1.05, 1, .82]))
        h.append(E('ft', H(46 + L, b * 1.28, 10), (8, 8, 8), M_skin, 14, 10))
    h.append(T('th', [H(12, 20, 4), H(34, 38, 9), H(56, 44, 14)], 11.5, M_skin, taper=[1.2, 1, .85]))
    h.append(E('tt', H(57, 44, 14), (10, 10, 10), M_skin, 14, 10))
    hand = px.remesh(px.join(h, f'PXY_Hand_{side}'), 2.0 * S, smooth_iter=4)
    if s < 0: hand.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); hand.data.flip_normals()
    paint(hand, 'Blush', lambda p: 0.10); keep(hand)

# ---------- keep it light for the laptop ----------
def lighten(ob, ratio):
    """Like px.decimate, but keeps each face's material (px.decimate resets them all to the first slot)."""
    ob.modifiers.new('dec', 'DECIMATE').ratio = ratio
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear(); ob.data = me; me.name = ob.name
    for p in me.polygons: p.use_smooth = True


for n, k in (('PXY_Head', .5), ('PXY_Hoodie', .55), ('PXY_Hood', .5), ('PXY_Shorts', .55), ('PXY_Shoe_L', .5), ('PXY_Shoe_R', .5),
             ('PXY_Hand_L', .7), ('PXY_Hand_R', .7)):
    lighten(bpy.data.objects[n], k)

# ---------- root ----------
root = bpy.data.objects.new('PXY_Root', None); root.empty_display_type = 'CIRCLE'; root.empty_display_size = 0.4
C.objects.link(root)
for ob in list(C.objects):
    if ob is not root: ob.parent = root
root['pax_character'] = 'Paxy'; root['pax_version'] = 'v001'; root['height_m'] = 1.15
try: bpy.data.orphans_purge(do_recursive=True)
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
result = dict(saved=OUT, faces=px.face_count(C.objects), objects=len(C.objects))
print(result)
