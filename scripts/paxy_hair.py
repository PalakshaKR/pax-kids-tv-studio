# Paxy's hair: locks as (azimuth, elevation, radius) points on the skull. 0 = front, +90 = his left. Read by build_chr_paxy.py
def hairline(az):
    a = abs((az + 180) % 360 - 180)
    return 34 if a < 50 else 34 - (a - 50) * 1.1 if a < 80 else 1 - (a - 80) * .9 if a < 125 else -40
cap = px.ellipsoid('cap', HO * S, tuple(v * 1.05 * S for v in HR), M_hair, 64, 40); px.apply_xform(cap)
bm = bmesh.new(); bm.from_mesh(cap.data)
def _low(v):
    p = v.co / S - HO; q = Vector((p.x / HR[0], p.y / HR[1], p.z / HR[2]))
    return math.degrees(math.asin(max(-1, min(1, q.z / q.length)))) < hairline(math.degrees(math.atan2(q.x, -q.y)))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if _low(v)], context='VERTS'); bm.to_mesh(cap.data); bm.free()
ca = cap.data.color_attributes.new('Tip', 'FLOAT_COLOR', 'POINT')
for c_ in ca.data: c_.color = (0.1, 0.1, 0.1, 1)
L = [cap]
# lower back, two overlapping rows
for i, az in enumerate(range(108, 253, 18)):
    e = -46 - (6 if i % 2 else 0); L.append(clump([(az, 35, 1.05), (az, 5, 1.12), (az + 2, -25, 1.08), (az + 4, e, .98)], 40, .42))
for i, az in enumerate(range(100, 261, 23)):
    L.append(clump([(az - 8, 66, 1.05), (az - 4, 38, 1.17), (az, 8, 1.19), (az + 6, -16 - 6 * (i % 2), 1.14)], 50, .42))
# upper back, swirling out of the crown
for i, az in enumerate(range(112, 262, 30)):
    L.append(clump([(az - 34, 84, 1.05), (az - 14, 66, 1.18), (az, 42, 1.24), (az + 12, 20, 1.27)], 52, .45))
# sideburns
for s in (1, -1):
    L.append(clump([(s * 60, 48, 1.05), (s * 66, 22, 1.10), (s * 72, 0, 1.07), (s * 71, -17, 1.03)], 26, .4))
    L.append(clump([(s * 84, 48, 1.05), (s * 88, 24, 1.14), (s * 92, 6, 1.16), (s * 98, -6, 1.2)], 40, .45))
# side spikes, pointing out and a little down
for s in (1, -1):
    L.append(clump([(s * 78, 58, 1.05), (s * 84, 40, 1.26), (s * 88, 25, 1.44), (s * 90, 16, 1.58)], 36, .55))
    L.append(clump([(s * 98, 50, 1.05), (s * 104, 26, 1.22), (s * 104, 8, 1.36), (s * 102, -4, 1.46)], 36, .55))
    L.append(clump([(s * 66, 64, 1.05), (s * 72, 52, 1.28), (s * 80, 42, 1.5), (s * 86, 38, 1.68)], 34, .55))
# fringe
L.append(clump([(-84, 62, 1.08), (-62, 52, 1.22), (-50, 36, 1.22), (-52, 18, 1.15), (-60, 6, 1.12)], 36, .5))
L.append(clump([(-95, 74, 1.05), (-52, 66, 1.24), (-20, 52, 1.27), (4, 36, 1.22), (10, 24, 1.15), (3, 19, 1.13)], 52, .5))
L.append(clump([(-40, 76, 1.10), (8, 66, 1.28), (36, 50, 1.28), (52, 32, 1.2), (57, 16, 1.13)], 50, .5))
L.append(clump([(20, 72, 1.10), (52, 58, 1.28), (66, 42, 1.28), (72, 24, 1.24), (70, 10, 1.22)], 38, .5))
# top spikes, brushed up and to his left
for p, w in (([(-120, 60, 1.0), (-100, 66, 1.25), (-92, 64, 1.45), (-84, 58, 1.66)], 30),
             ([(-90, 70, 1.05), (-60, 76, 1.32), (-10, 82, 1.55), (40, 80, 1.80)], 46),
             ([(180, 66, 1.05), (150, 76, 1.32), (110, 74, 1.55), (92, 66, 1.80)], 42),
             ([(10, 66, 1.10), (40, 66, 1.34), (66, 58, 1.5), (80, 50, 1.70)], 38),
             ([(-20, 66, 1.12), (0, 72, 1.36), (30, 74, 1.5), (64, 72, 1.62)], 40),
             ([(-140, 84, 1.05), (-150, 72, 1.28), (-156, 58, 1.42), (-160, 47, 1.52)], 40),
             ([(165, 82, 1.05), (172, 68, 1.28), (178, 54, 1.42), (184, 42, 1.5)], 38)):
    L.append(clump(p, w, .55))
hair = px.join(L, 'PXY_Hair'); keep(hair)
