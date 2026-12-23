"""The light launcher: two carbon tubes above the shank (they run through the hoop), front block with the spring hooks, guide ring, sled,
rear block with winch motor and gate, spool, catch, fold down foot. A first layout to weigh and to try the fit, NOT a finished drawing.
mm. x = 0 is the eye of the loaded anchor, shank line z = 0. python launcher_cad.py writes STL and tests for collisions along the shot."""
from anchor_cad import *
GAP, D, ZT, DRAW, FREE = 34, 8.15, 21, 165, 165           # tube distance, hole, height above the shank, draw of the springs, length of a slack spring
RING, FRONT = DRAW+14, DRAW+FREE+20; X0, X1 = -58, FRONT+14; LEN = X1-X0
def bx(x0, x1, y0, y1, z0, z1): m = trimesh.creation.box((x1-x0, y1-y0, z1-z0)); m.apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); return m
def cx(r, x0, x1, y=0, z=0): m = trimesh.creation.cylinder(r, x1-x0, sections=48); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 1, 0])); m.apply_translation(((x0+x1)/2, y, z)); return m
def cy(r, y0, y1, x=0, z=0): m = trimesh.creation.cylinder(r, y1-y0, sections=48); m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0])); m.apply_translation((x, (y0+y1)/2, z)); return m
tubes = lambda x0, x1, r=D/2: [cx(r, x0, x1, s*GAP/2, ZT) for s in (-1, 1)]
def front():
    """joins the tube ends, two hook bars for the springs on top"""
    m = uni(*[cx(7, FRONT, FRONT+14, s*GAP/2, ZT) for s in (-1, 1)], bx(FRONT, FRONT+14, -GAP/2, GAP/2, ZT-5, ZT+5), bx(FRONT, FRONT+14, -14, 14, ZT, ZT+16))
    return sub(m, *tubes(FRONT-1, FRONT+13), bx(FRONT-1, FRONT+8, -11, 11, ZT+7, ZT+20), cy(1.7, -20, 20, FRONT+4, ZT+11.5))
def ring():
    """leads the eye home, wide mouth to the front; slot in the floor for the web of the shank. The loaded anchor is held by the sled pocket"""
    x = RING; m = uni(*[cx(7, x, x+14, s*GAP/2, ZT) for s in (-1, 1)], bx(x, x+14, -GAP/2-4, GAP/2+4, ZT-6, ZT+4), bx(x, x+14, -14, 14, -16, ZT))
    fl = trimesh.convex.convex_hull(np.array([(x+4, a*7.6, b) for a in (-1, 1) for b in (-13, 8.5)] + [(x+14.2, a*12.5, b) for a in (-1, 1) for b in (-15, 13)]))
    return sub(m, *tubes(x-1, x+15), bx(x-1, x+6, -7.6, 7.6, -13, 8.5), fl, bx(x-1, x+15, -3.3, 3.3, -17, 0))
def sled(x=0):
    """slides on the tubes, pocket below takes the eye end of the shank, tooth on top is held by the catch, bar for the spring hooks"""
    m = uni(*[cx(7, -13, 13, s*GAP/2, ZT) for s in (-1, 1)], bx(-13, 13, -GAP/2, GAP/2, ZT-6, ZT+3), bx(-13, 8, -10, 10, -8.5, ZT-4), bx(-13, 6, -14, 14, ZT, ZT+16))
    m = sub(m, *tubes(-14, 14, 4.35), bx(-8, 9, -7.7, 7.7, -9, 7), cx(1.6, -14, 0), bx(-4, 7, -11, 11, ZT+7, ZT+20), cy(1.7, -20, 20, 1, ZT+11.5)); m.apply_translation((x, 0, 0)); return m
def rear():
    """holds the tubes; 20 mm gear motor behind, its axis in line with the line; slot across for the gate pin; pocket for the servo on top"""
    m = uni(bx(-77, -15, -24, 24, -12, 27)); 
    return sub(m, *tubes(-59, -14), cx(10.3, -78, -60), bx(-78, -60, -10.3, 10.3, 0, 30), cx(9.5, -57, -20), bx(-57, -20, -9.5, 9.5, -13, 0), cx(4.2, -61, -14), *[cx(1.6, -61, -56, y) for y in (-6.5, 6.5)],
               cy(2.1, -30, 30, -26, 6.5), bx(-48, -24, -6.2, 6.2, 12, 28), *[bx(-76, -61, s*17.2-4.7, s*17.2+4.7, -13, 28) for s in (-1, 1)], *[bx(-56, -18, s*16.8-5, s*16.8+5, -13, 13) for s in (-1, 1)], cy(1.7, -30, 30, -58.5, -9))
def spool():
    m = uni(cx(4.6, 0, 32), cx(8.2, 30, 32.5)); return sub(m, sub(cx(2.05, 14, 40), bx(13, 41, 1.55, 5, -5, 5)))
def catch():
    """on the servo: first draws the gate pin (the line is slack and free), then lifts off the sled tooth"""
    return sub(uni(ext(LineString([(0, 0), (30, 0), (34, 6)]).buffer(3), 5), ext(Point(0, 0).buffer(6), 5)), cyl(1.7, 20, (0, 0, 0)), cyl(1.0, 20, (16, 0, 0)))
def foot():
    """plate on the rover with the hinge; a rubber band props the launcher up at 40 degrees, the towing line folds it flat"""
    m = uni(bx(0, 50, -30, 30, 0, 3), bx(6, 18, -29.5, -25, 0, 24), bx(6, 18, 25, 29.5, 0, 24)); return sub(m, cy(1.7, -40, 40, 12, 18), *[cyl(1.7, 20, (u, v, 0)) for u in (28, 44) for v in (-22, 22)])
PARTS = dict(front=front, ring=ring, sled=sled, rear=rear, spool=spool, catch=catch, foot=foot)
def loaded(kind, x):
    """anchor with its eye end in the sled pocket, sled at x"""
    p = head(kind); o = assemble(p); T = np.array([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]); r = {}
    for k, (m, _) in o.items(): m.apply_transform(T); m.apply_translation((p.S-8+x, 0, 0)); r[k] = m           # flies towards +x, eye behind
    return r
def fixed(): return dict(front=front(), ring=ring(), rear=rear(), tubes=trimesh.util.concatenate(tubes(X0, X1, 4)))
def collide():
    f = fixed(); bad = []
    for h in ("wide", "firm"):
        for x in list(range(0, 166, 11))+[200, 250, 300, 360, 420]:
            for k, m in loaded(h, x).items():
                parts = {**f, "sled": sled(min(x, DRAW))}
                for n, q in parts.items():
                    if np.any(m.bounds[0] > q.bounds[1]) or np.any(m.bounds[1] < q.bounds[0]): continue
                    pcs = q.split() if n == "tubes" else [q]
                    v = sum(abs(trimesh.boolean.intersection([a, b], engine="manifold").volume) for a in m.split() for b in pcs)
                    if v > 2: bad.append((h, x, k, n, round(v)))
    return bad
if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl"); d = {}
    for k, f in PARTS.items():
        m = f(); assert m.is_watertight and len(m.split()) == 1, k; d[k] = round(float(m.volume)*RHO_CF, 1); m.apply_translation(-m.bounds[0]); m.export(f"{out}/launcher_{k}.stl"); print(k, d[k], "g", m.extents.round())
    d["two carbon tubes"] = round(2*math.pi*(16-9)*LEN*1.6e-3, 1); json.dump(d, open(f"{out}/masses_launcher.json", "w"), indent=1); print("tube length", LEN, d, "sum", sum(d.values()))
    b = collide(); print("collisions:", len(b)); [print("  ", q) for q in b[:40]]
