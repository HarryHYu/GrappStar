"""The loose key (branch helper/launcher-fix): does it go in, does it hold, can it go wrong, can it be seen? Shapes from fix.pkl, grown or shrunk layer by layer as printed (all standing on the axis)."""
import sys, pickle, numpy as np, math
from manifold3d import Manifold, Mesh, OpType
r = pickle.load(open(sys.argv[1], "rb")); M = lambda k: Manifold(Mesh(np.asarray(r[k][0], np.float32), np.asarray(r[k][1], np.uint32)))
def fat(s, d, dz=.2, z=None):
    b = s.bounding_box(); a, e = z or (b[2], b[5]); n = int(math.ceil((e - a) / dz)); out = []
    for i in range(n):
        c = s.slice(a + (i + .5) * dz); c = c.offset(d) if d else c
        if not c.is_empty(): out.append(c.extrude(dz * 1.0005).translate((0, 0, a + i * dz)))
    return Manifold.batch_boolean(out, OpType.Add)
def ring(w, od=47.0, z=0.0, turn=0.0):
    s = Manifold.cylinder(14, od / 2, od / 2, 256) - Manifold.cylinder(16, 10, 10, 128).translate((0, 0, -1)) - Manifold.cube((3, w, 16)).translate((od / 2 - 1.5, -w / 2, -1))
    return s.rotate((0, 0, turn)).translate((0, 0, z))
for g, y0, y1 in (("big", -8.5, 5.5), ("drive", 2.5, 16.5)):
    seat = M(g) ^ Manifold.cube((80, 80, y1 - y0 + 4)).translate((-40, -40, y0 - 3.5))
    key0 = M("key"); zc = y1 - .3 - 13.6
    turned = key0.translate((-24.95, 0, 0)).rotate((0, 0, 180)).translate((24.95, 0, 0))
    print(f"\n{g} gear"); 
    for d in (-.2, 0, .1, .15):
        G = fat(seat, d); row = []
        for nm, k0, w in (("3 mm slot, narrow nose", key0, 3.0), ("6 mm slot, wide nose", turned, 6.0), ("6 mm slot, NARROW nose", key0, 6.0), ("3 mm slot, WIDE nose", turned, 3.0)):
            K = fat(k0, d).translate((0, 0, zc)); B = ring(w, z=y0 - .15)
            v = min((K.translate((x, 0, 0)) ^ G).volume() + (K.translate((x, 0, 0)) ^ B).volume() for x in (0, .1, .2, .3, .4))
            row.append(f"{nm}: {v:5.1f}")
        row.append("big 47.1 ring in the seat: %.1f" % (G ^ ring(3.0, 47.1, z=y0 - .15) - fat(key0, d).translate((0, 0, zc))).volume())
        print(f"  d {d:+.2f}  overlap mm3  " + " | ".join(row))
    # seen from the open side: how much of key can be seen past the ring?
    lip = M(g).slice(y0 - 1.2); hole = [p for p in lip.to_polygons()]; inner = min(np.linalg.norm(p, axis=1).min() for p in hole); ang = np.radians(np.arange(-12, 12.1, 2))
    from shapely.geometry import Polygon, Point; import shapely
    P = Polygon()
    for p in hole: P = P.symmetric_difference(Polygon(p).buffer(0))
    print("  lip over the key: first plastic from the axis at r", [round(next((x for x in np.arange(20, 32, .05) if shapely.contains_xy(P, x * math.cos(a), x * math.sin(a))), 99), 2) for a in ang], "(the steel ring ends at 23.5)")
