"""Does anything hit anything, through the whole movement? True solid overlap in mm3 (manifold3d) of every pair that can meet.
python check_collisions.py [cache folder]   Parts that touch on purpose (bearing in its seat, teeth of the gears) are listed as CONTACT and may overlap a little."""
import sys, os, json, math, itertools, time, numpy as np, trimesh, manifold3d as mf
from concurrent.futures import ProcessPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from params import *; from poses import *
CACHE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", ".cache")
INFO = json.load(open(os.path.join(CACHE, "info.json"))); M = {}
SOFT = {"fingers"}; LIM = 3.0
def load(k):
    if k not in M:
        t = trimesh.load(os.path.join(CACHE, k + ".stl")); t.merge_vertices()
        M[k] = mf.Manifold(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
        assert M[k].volume() > 0, k
    return M[k]
def put(k, m): return load(k).transform(m[:3, :4])
def lap(a, b): return (a ^ b).volume()
def box(x0, x1, y0, y1, z0, z1): return mf.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def robot(drive=0.):
    b = box(ROB_X0, ROB_X0+ROB_LEN, -ROB_W/2, ROB_W/2, ROB_Z0, ROB_Z1)
    for ax in (AXLE, AXLE+WB):
        for s in (1, -1): b += mf.Manifold.cylinder(W_WHEEL, R_WHEEL, R_WHEEL, 48, True).rotate([90, 0, 0]).translate([ax, s*WHEEL_Y, R_WHEEL])
    return b.translate([drive, 0, 0])
def keys(g): return [k for k, v in INFO.items() if v["group"] == g and v["name"] not in SOFT]
def scene(groups, **kw): return {k: put(k, pose(INFO[k]["name"], INFO[k]["group"], **kw)) for g in groups for k in keys(g)}
def pairs(A, B):
    o = []
    for (a, ma), (b, mb) in itertools.product(A.items(), B.items()):
        v = lap(ma, mb)
        if v > LIM: o.append((a, b, round(v, 1)))
    return o
# ---- 1 parts at rest, inside each group and between the groups that never move against each other
def rest(_):
    A = scene(("carriage", "slide", "winch", "fixed", "screw")); k = list(A); o = []
    for a, b in itertools.combinations(k, 2):
        v = lap(A[a], A[b])
        if v > LIM: o.append((a, b, round(v, 1)))
    return "1 all parts at rest, every pair", len(k)*(len(k)-1)//2, o
# ---- 2 carriage and screw, whole way down, screw turning
def down(rng):
    B = scene(("slide", "winch", "fixed")); o = []; n = 0; R = robot()
    for i in rng:
        s = SEAT_HIGH - i*4; A = scene(("carriage", "screw"), seat=max(s, SEAT_LOW), turn=(SEAT_HIGH - s)/PITCH*360 % 360); n += 1
        if s < SEAT_DOCK - .1: A = {k: v for k, v in A.items() if INFO[k]["group"] == "carriage"}
        o += [(s,) + p for p in pairs(A, B) + pairs(A, dict(robot=R))]
    return "2 carriage + screw down to the ground, 4 mm steps", n, o
# ---- 3 side slide
def side(_):
    o = []; n = 0
    for seat in (SEAT_LOW, 300, SEAT_HIGH):
        for d in np.linspace(-SLIDE, SLIDE, 17):
            n += 1; A = scene(("carriage", "slide", "winch"), seat=seat, slide=d); B = scene(("fixed",)); B["robot"] = robot(); o += [(seat, round(d, 1)) + p for p in pairs(A, B)]
    return "3 side slide +-42 mm, three heights", n, o
# ---- 4 release and drive away
def leave(_):
    B = scene(("screw",), screw="ground"); o = []; n = 0
    for s in np.arange(SEAT_DOCK, 260, 2): n += 1; o += [("lift", s) + p for p in pairs(scene(("carriage", "slide"), seat=s, turn=-8), B)]
    for d in range(0, 260, 4): n += 1; A = scene(("carriage", "slide", "winch", "fixed"), seat=SEAT_HIGH, drive=d); A["robot"] = robot(d); o += [("drive", d) + p for p in pairs(A, B)]
    return "4 lift off the screw, drive away", n, o
# ---- 5 gears turn, cup turns
def turn(_):
    o = []; n = 0
    for a in np.arange(0, 360, 7.):
        n += 1; A = scene(("carriage",), turn=a); C = {k: v for k, v in A.items() if INFO[k]["name"] in CUP_PARTS + ("gear_small",)}; o += [(a,) + p for p in pairs({k: v for k, v in C.items() if "gear_small" not in k}, {k: v for k, v in A.items() if k not in C or "gear_small" in k})]
        o += [(a,) + p for p in pairs({k: v for k, v in C.items() if "gear_small" in k}, {k: v for k, v in A.items() if k not in C and "gearbox" not in k})]
    for a in np.arange(0, 360, 5.):
        n += 1; A = scene(("winch", "slide"), drum=a, pawl=22.); D = {k: v for k, v in A.items() if INFO[k]["name"] in ("drum", "line_on_drum")}; o += [("drum", a) + p for p in pairs(D, {k: v for k, v in A.items() if k not in D and "gearbox" not in k})]
    return "5 cup, gears and drum turn", n, o
# ---- 6 the line (1 mm, drawn 2 mm thick) and the two flat springs
def string(P, r=1.):
    b = []
    for p, q in zip(P[:-1], P[1:]):
        p, q = np.array([p[0], 0, p[1]], float), np.array([q[0], 0, q[1]], float); b.append(mf.Manifold.hull_points(np.vstack([c + r*np.array(d) for c in (p, q) for d in itertools.product((-.6, .6), repeat=3)])))
    return b
def line(_):
    from linepath import mast_points, over_ring
    o = []; n = 0
    for seat in list(np.arange(SEAT_LOW, SEAT_HIGH, 12)) + [SEAT_HIGH]:
        for full in (0, 1):
            n += 1; A = scene(("carriage", "slide", "winch", "fixed"), seat=seat); A = {k: v for k, v in A.items() if "line_on_drum" not in k and "__drum" not in k}
            L = {f"line_{i}": m.transform(MAST[:3, :4]) for i, m in enumerate(string(mast_points(seat, full) + [(0, seat - 20)]))}
            if seat == SEAT_LOW: L.update({f"line_out_{i}": m.transform(MAST[:3, :4]) for i, m in enumerate(string(over_ring(seat) + [(-600, 20)]))})
            L.update({f"flat_spring_{q}": box(51.75, 52.0, q*20 - 4.3, q*20 + 4.3, seat + 83, 612).transform(MAST[:3, :4]) for q in (1, -1)}); o += [(round(float(seat)),) + p for p in pairs(L, A)]
    return "6 the line and the flat springs, all heights", n, o
def job(j): return globals()[j[0]](j[1])
if __name__ == "__main__":
    t = time.time(); N = int((SEAT_HIGH - SEAT_LOW)/4) + 1
    J = [("rest", 0), ("down", range(0, N, 2)), ("down", range(1, N, 2)), ("side", 0), ("leave", 0), ("turn", 0), ("line", 0)]; bad = 0
    with ProcessPoolExecutor(4) as ex:
        for name, n, o in ex.map(job, J):
            seen = {}
            for p in o: seen.setdefault(p[-3:-1], []).append((p[-1],) + p[:-3])
            print(f"{name}: {n} checks, {len(seen)} pairs overlap by more than {LIM} mm3")
            for k, v in seen.items(): m = max(v); print("   ", *k, "worst", m[0], "mm3 at", m[1:], "in", len(v), "positions"); bad += 1
    print("PAIRS:", bad, round(time.time() - t), "s")
