"""Build CHR_Prag_v001.blend (Pax Kids TV channel host). Facing -Y, feet at z=0, about 1.05 m tall with the bow.
Modelled from characters/sheets/CHR_Prag_sheet_3D_v001.png. Shares head, face, shorts, legs, shoes and hands with
build_chr_paxy.py so the two kids match; hair, bow and clothes are her own. Same units: sheet pixels times S.
Run inside Blender: exec(open(r"D:/blended/scripts/build_chr_prag.py").read())
"""
import os
STUDIO = os.environ.get('PAX_STUDIO', r"D:/blended")
OUTFILE = os.environ.get('PAX_OUT', STUDIO + "/assets/characters/CHR_Prag_v001.blend")
SRC = open(STUDIO + '/scripts/build_chr_paxy.py').read().replace('PXY_', 'PRG_').replace('CHR_Paxy', 'CHR_Prag').replace("'Paxy'", "'Prag'")


def part(start, end, *swaps):
    """Take one marked section of Paxy's script, with Prag's changes."""
    s = SRC[SRC.index(start) if start else 0:SRC.index(end) if end else None]
    for a, b in swaps:
        if a not in s: raise ValueError('Paxy script changed, cannot find: ' + a)
        s = s.replace(a, b)
    return compile(s, 'build_chr_paxy.py ' + (start or 'top'), 'exec')


exec(part(None, '# ---------- head ----------', ("#4C78A8", "#8C6ED6"), ("#7FA5CC", "#A084E2"), ("'#CE2219', rough=0.65", "'#EC4A93', rough=0.65"),
          ("'#F8C013', rough=0.7", "'#FBF7F4', rough=0.8"), ("#8A4623", "#96582A"), ("#5A2812", "#6A3318")))
M_shirt = B('M_PRG_Shirt', '#EC4C9C', rough=0.9, sheen=0.2, spec=0.15)
M_trim = B('M_PRG_Trim', '#FBEFF4', rough=0.9)
M_bow = B('M_PRG_Bow', '#F565B2', rough=0.7, sheen=0.2, spec=0.2)
M_bowd = B('M_PRG_BowFold', '#D8428F', rough=0.8)
M_button = B('M_PRG_Button', '#F8C013', rough=0.45)
exec(part('# ---------- head ----------', '# ---------- hair ----------',
          ("9.5 * S, M_brow", "6.8 * S, M_brow"), ("    keep(lash)\n", """    fl = []
    for a, L in ((0.10, 13), (0.42, 14), (0.74, 12)):      # three little lashes at the outer corner
        a = a if s > 0 else math.pi - a; b = on(et, ex + 40 * math.cos(a), ez + 42 * math.sin(a), 0.5) / S
        fl.append(px.tube('fl', [b * S, P(b.x + math.cos(a + s * .35) * L * .6, b.y - 1, b.z + math.sin(a + s * .35) * L * .6),
                                 P(b.x + math.cos(a + s * .55) * L, b.y - 1, b.z + math.sin(a + s * .55) * L)], 3.2 * S, M_brow, taper=[1, .8, .2], res=3))
    lash = px.join([lash] + fl, f'PRG_Lash_{side}'); keep(lash)
""")))

# ---------- hair: smooth bob, parted on her left, swept across the forehead ----------
exec(part("HR = (155, 166, 152)", "exec(open(os.path.join"))
import numpy as np


def grid(name, rows, m, tipf, closed=True):
    n = len(rows[0]); v = [Vector(q) * S for r in rows for q in r]; f = []
    for j in range(len(rows) - 1):
        for i in range(n if closed else n - 1): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if closed: f += [tuple(range(n))[::-1], tuple(range((len(rows) - 1) * n, len(rows) * n))]
    ob = fix_normals(add_mesh(name, v, f, m))
    if tipf:
        ca = ob.data.color_attributes.new('Tip', 'FLOAT_COLOR', 'POINT')
        for i, q in enumerate(v): k = tipf(q / S); ca.data[i].color = (k, k, k, 1)
    return ob


tipz = lambda q: max(0, min(1, (660 - q.z) / 210)) ** 1.3
groove = lambda a: abs(math.sin(a * 9 + .6)) ** .55 * .7 + abs(math.sin(a * 21)) ** .6 * .3      # soft strands around the head
# cap: follows the skull, higher over the forehead, down to the ears at the sides
cap = []
NA = 144
for j in range(23):
    r = []
    for i in range(NA):
        az = 360 * i / NA; d = abs((az + 180) % 360 - 180)
        low_ = 40 - 40 * max(0, min(1, (d - 28) / 52)) ** 1.6 if d < 80 else -8
        t = min(1, j / 20); el = 89 - (89 - low_) * t
        k = 1.19 + .018 * groove(math.radians(az)) * min(1, t * 2) if j <= 20 else (1.12, .98)[j - 21]
        r.append(sph(az, el - (j - 20) * 1.0 if j > 20 else el, k))
    cap.append(r)
hair = [grid('cap', cap, M_hair, tipz)]
# curtain: a thick C-shaped wall behind the ears that flares out and tucks in at the ends
prof = [(800, .90, .90), (760, 1.09, 1.09), (720, 1.185, 1.185), (680, 1.215, 1.22), (640, 1.26, 1.30), (600, 1.37, 1.40), (565, 1.51, 1.52), (535, 1.60, 1.60), (510, 1.60, 1.60),
        (490, 1.52, 1.53), (478, 1.40, 1.42)]
rows = []
for j, (z, kx, ky) in enumerate(prof):
    r = []; K = 110
    th = (62 if z > 610 else 100) if j < len(prof) - 1 else 50
    a0 = 106 - 21 * max(0, min(1, (585 - z) / 50))      # behind the ears, then forward beside the neck
    for i in range(K):
        a = math.radians(a0 + (360 - 2 * a0) * i / (K - 1)); g = groove(a); e = min(1, i / 5, (K - 1 - i) / 5) ** .5
        q = Vector((math.sin(a) * HR[0] * kx, 4 - math.cos(a) * HR[1] * ky, 0)); u = q.normalized()
        q -= u * (th * .5 * (1 - e)); q += u * (g - .6) * 9 * min(1, j / 5)
        q.z = z - (12 * g if j > 7 else 0); r.append(q)
    for i in range(K - 1, -1, -2):
        a = math.radians(a0 + (360 - 2 * a0) * i / (K - 1)); e = min(1, i / 5, (K - 1 - i) / 5) ** .5
        q = Vector((math.sin(a) * HR[0] * kx, 4 - math.cos(a) * HR[1] * ky, 0)); u = q.normalized()
        q -= u * (th * (.5 + .5 * e)); q.z = z + (10 if j > 7 else 0); r.append(q)
    rows.append(r)
hair.append(grid('curtain', rows, M_hair, tipz))


def lock(pts, w, th=.42, w0=.5, n=20):
    """Lock through points (x, y, z) in head pixels, lying flat against the head."""
    c = catmull([Vector(p) for p in pts], 8); M = len(c); rows = []
    for j, p in enumerate(c):
        t = j / (M - 1); d = (c[min(j + 1, M - 1)] - c[max(j - 1, 0)]).normalized()
        nr = Vector((p.x, p.y - 4, max(0, p.z - 686))); nr = (nr - d * nr.dot(d)).normalized(); sd = d.cross(nr)
        r = w * min(1, w0 + (1 - w0) * t * 2.2) * (1 - t ** 3) ** .7 + .7
        rows.append([p + sd * math.cos(2 * math.pi * i / n) * r + nr * math.sin(2 * math.pi * i / n) * r * th for i in range(n)])
    return grid('lock', rows, M_hair, tipz)


def L(*p): return [tuple(sph(*q)) for q in p]


# fringe: big sweep to her right, small sweep to her left, both from the parting
hair += [lock(L((18, 78, 1.14), (8, 58, 1.20), (-14, 42, 1.22), (-40, 27, 1.21), (-62, 10, 1.17), (-76, -6, 1.13)), 40, .36),
         lock(L((14, 82, 1.14), (-14, 64, 1.21), (-42, 46, 1.23), (-64, 26, 1.22), (-82, 4, 1.19), (-94, -14, 1.2)), 44, .36),
         lock(L((20, 72, 1.12), (12, 52, 1.18), (-4, 38, 1.19), (-24, 27, 1.17), (-44, 17, 1.13)), 27, .4),
         lock(L((18, 78, 1.12), (30, 60, 1.18), (44, 42, 1.20), (60, 24, 1.18), (74, 4, 1.15), (84, -10, 1.13)), 34, .36),
         lock(L((12, 84, 1.14), (40, 66, 1.20), (62, 46, 1.22), (78, 22, 1.21), (92, -6, 1.2)), 40, .36)]
# loose ends along the bottom of the bob
def cur(a, z, dr=0):
    a = math.radians(a); kx = np.interp(-z, [-q[0] for q in prof], [q[1] for q in prof]); ky = np.interp(-z, [-q[0] for q in prof], [q[2] for q in prof])
    q = Vector((math.sin(a) * HR[0] * kx, 4 - math.cos(a) * HR[1] * ky, 0)); q += q.normalized() * dr; q.z = z; return tuple(q)
for i, a in enumerate((91, 104, 118, 135, 152, 170, 188, 205, 222, 242, 256, 269)):
    m = 1 if a < 180 else -1; k = (i % 3) * 5
    hair.append(lock([tuple(sph(180 + (a - 180) * .9, 66, 1.17)), tuple(sph(180 + (a - 180) * .84, 36, 1.19)), cur(max(116, min(244, a)), 690, -5), cur(max(118, min(242, a)), 635, -6), cur(max(110, min(250, a - m * 2)), 578, -4), cur(a - m * 1, 518 - k, 5), cur(a - m * 1, 486 - k, 6), cur(a + m * 3, 462 - k, 0)], 33, .32, .6))
for s in (1, -1):      # full, rounded front ends beside the neck
    hair.append(lock([cur(s * 126, 650, -16), cur(s * 121, 595, -18), cur(s * 101, 540, -10), cur(s * 88, 505, -14), cur(s * 90, 468, -34)], 46, .85, .5))
    hair.append(lock([cur(s * 126, 640, -50), cur(s * 116, 580, -60), cur(s * 92, 522, -66), cur(s * 84, 474, -84)], 44, .8, .5))
hair = px.join(hair, 'PRG_Hair'); keep(hair)

# headband and bow
bnd = []
for i in range(49):
    a = math.radians(-12 + 204 * i / 48); c0 = Vector((math.cos(a) * HR[0] * 1.232, 0, 686 + math.sin(a) * HR[2] * 1.232)); u = Vector((math.cos(a), 0, math.sin(a)))
    bnd.append([c0 + Vector((0, math.cos(t) * 17 - 2 + 8 * (1 - math.sin(max(0, a))), 0)) + u * math.sin(t) * 7 for t in [2 * math.pi * j / 16 for j in range(16)]])
band_ = grid('PRG_Band', bnd, M_bow, None); keep(band_)
bz, bow = 899, []
for s in (1, -1):
    rows = []
    for j in range(25):
        t = j / 24; e = math.sqrt(max(0, 1 - max(0, (t - .72) / .28) ** 2)); h = (20 + 42 * math.sin(math.pi / 2 * min(1, t / .8))) * (.18 + .82 * e); d = (15 + 22 * math.sin(math.pi * min(1, t * .9) ** .8)) * (.2 + .8 * e)
        rows.append([Vector((s * (6 + 134 * t), -4 + math.copysign(abs(math.cos(q)) ** .8, math.cos(q)) * d,
                             bz + 8 * t + math.copysign(abs(math.sin(q)) ** .8, math.sin(q)) * h)) for q in [2 * math.pi * i / 32 for i in range(32)]])
    lp = grid('loop', rows, M_bow, None); lt = bvh(lp); bow.append(lp)
    for z0, z1 in ((10, 22), (-6, -14)):      # pinched folds next to the knot
        bow.append(px.tube('fold', [on(lt, s * 20, bz + z0 * .7, .4), on(lt, s * 44, bz + z0, .4), on(lt, s * 74, bz + z1, .4)], 2.6 * S, M_bowd, taper=[1.2, 1, .2], res=5))
bow.append(E('knot', (0, -6, bz), (21, 27, 25), M_bow)); bow = px.join(bow, 'PRG_Bow'); keep(bow)

# the whole head is Paxy's at 92 percent, lowered onto her shorter body
M = Matrix.Translation(P(0, 0, 616 - 668 * .92)) @ Matrix.Scale(.92, 4)
bpy.context.view_layer.update()
for ob in list(C.objects): ob.matrix_world = M @ ob.matrix_world
bpy.context.view_layer.update()
for ob in list(C.objects): px.apply_xform(ob)

# ---------- T-shirt and arms ----------
sh = [loft('torso', [(0, 2, 296, 104, 78), (0, 0, 340, 106, 80), (0, 0, 380, 99, 76), (0, 2, 420, 86, 68), (0, 5, 446, 68, 57), (0, 8, 466, 47, 45)], M_shirt, exp=2.4)]
for s in (1, -1):
    sh.append(T('slv', [(s * 62, 6, 436), (s * 96, 4, 416), (s * 134, 1, 381)], 39, M_shirt, taper=[.95, 1.02, .98])); sh.append(E('sd', (s * 72, 6, 428), (38, 42, 34), M_shirt))
sh = [px.remesh(px.join(sh, 'PRG_Shirt'), 4.5 * S, smooth_iter=8)]
sht = bvh(sh[0])
for s in (1, -1): sh.append(band('cuff', (s * 121, 2, 393), (s * 139, 1, 376), 41, 41, 6, M_trim, n=64))
sh.append(T('collar', [(math.cos(a) * 49, 7 + math.sin(a) * 47, 462 + 6 * math.sin(a)) for a in [2 * math.pi * i / 32 for i in range(33)]], 8.5, M_trim, res=1))
shirt = px.join(sh, 'PRG_Shirt'); keep(shirt)
for side, s in (('L', 1), ('R', -1)):
    a = T(f'PRG_Arm_{side}', [(s * 92, 5, 422), (s * 122, 2, 392), (s * 152, 0, 364), (s * 188, -5, 332), (s * 224, -12, 300)], 28, M_skin, taper=[1, 1.02, .96, .86, .78], res=8)
    a = px.join([a], f'PRG_Arm_{side}'); paint(a, 'Blush', lambda p: 0.04); keep(a)

# ---------- overalls: Paxy's shorts, plus waist, bib, straps and buttons ----------
exec(part("sh = [loft('waist'", '# ---------- legs, socks, shoes', ("(0, 0, 300, 108, 80)]", "(0, 0, 300, 114, 86), (0, 1, 318, 113, 86), (0, 2, 326, 108, 82)]")))


def on2(tree, x, z, lift, back=False):
    d = Vector((0, -1 if back else 1, 0)); h = tree.ray_cast(P(x, 600 if back else -600, z), d)
    n = h[1] if h[1].dot(d) < 0 else -h[1]; return h[0] + n * lift * S


def dens(o, k=6):
    return [(o[i][0] + (o[(i + 1) % len(o)][0] - o[i][0]) * j / k, o[i][1] + (o[(i + 1) % len(o)][1] - o[i][1]) * j / k) for i in range(len(o)) for j in range(k)]


def panel(name, outline, m, lift, back=False, R=12):
    """Raised cloth panel that hugs the shirt."""
    cx = sum(q[0] for q in outline) / len(outline); cz = sum(q[1] for q in outline) / len(outline); n = len(outline); v = [on2(sht, cx, cz, lift, back)]; f = []
    for r in range(1, R + 1):
        for x, z in outline: k = r / R; v.append(on2(sht, cx + (x - cx) * k, cz + (z - cz) * k, lift if r < R else -1, back))
    for i in range(n): f.append((0, 1 + i, 1 + (i + 1) % n))
    for r in range(R - 1):
        for i in range(n): a, b = 1 + r * n + i, 1 + r * n + (i + 1) % n; f.append((a, a + n, b + n, b))
    return fix_normals(add_mesh(name, v, f, m))


ov = [shorts, panel('bib', dens([(-54, 404), (54, 404), (62, 394), (72, 322), (-72, 322), (-62, 394)], 8), M_denim, 6),
      panel('bibb', dens([(-46, 420), (46, 420), (56, 410), (84, 322), (-84, 322), (-56, 410)], 8), M_denim, 6, True)]
pk = dens([(-38, 380), (38, 380), (38, 346), (28, 334), (-28, 334), (-38, 346)], 5)
ov += [panel('pk', pk, M_denim, 9), px.tube('pkl', [on2(sht, x, z, 7) for x, z in pk + pk[:1]], 1.6 * S, M_cuff, res=2)]
for s in (1, -1):
    top_ = [on2(sht, s * 50, z, 4) for z in (392, 410, 428)] + [sht.find_nearest(P(s * 56, y, 470))[0] + Vector((0, 0, 3 * S)) for y in (-24, 6, 34)] + [on2(sht, s * 48, z, 4, True) for z in (428, 406)]
    c_ = [q / S for q in top_]; rows = []
    for j, q in enumerate(catmull(c_, 6)): rows.append(q)
    st_rows = []
    for j, q in enumerate(rows):
        d = (rows[min(j + 1, len(rows) - 1)] - rows[max(j - 1, 0)]).normalized(); sd = Vector((1, 0, 0)); sd = (sd - d * sd.dot(d)).normalized(); nr = d.cross(sd)
        st_rows.append([q + sd * math.cos(t) * 13 + nr * math.sin(t) * 5 for t in [2 * math.pi * i / 16 for i in range(16)]])
    ov.append(grid('strap', st_rows, M_denim, None))
    b = on2(sht, s * 50, 398, 11) / S; ov.append(E('btn', b, (14, 7, 14), M_button, 24, 14))
overalls = px.join(ov, 'PRG_Overalls'); keep(overalls)

exec(part('# ---------- legs, socks, shoes', '# ---------- keep it light'  , ("Vector((0.42, -0.12, -0.9))", "Vector((0.66, -0.12, -0.74))"), ("Vector((206, -20, 340))", "Vector((226, -13, 298))"),
          ("(X, 14, 160), (X + s * 2, 20, 110)], 40", "(X, 14, 160), (X + s * 2, 20, 110)], 38")))
for side in 'LR':      # one smooth arm from sleeve to fingertips
    a = bpy.data.objects[f'PRG_Arm_{side}']; h = bpy.data.objects[f'PRG_Hand_{side}']
    a = px.remesh(px.join([a, h], f'PRG_Arm_{side}'), 2.2 * S, smooth_iter=5); paint(a, 'Blush', lambda p: 0.06); keep(a)
exec(part('# ---------- keep it light', '# ---------- root', ("('PRG_Hand_L', .7), ('PRG_Hand_R', .7)", "('PRG_Arm_L', .45), ('PRG_Arm_R', .45)"),
          ("('PRG_Hoodie', .55), ('PRG_Hood', .5), ('PRG_Shorts', .55)", "('PRG_Shirt', .6), ('PRG_Overalls', .6)")))
OUT = OUTFILE
exec(part('# ---------- root', None, ("= 1.15\n", "= 1.05\n")))
