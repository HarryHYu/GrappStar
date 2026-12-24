"""Ribs on narrow wheels: what to print, what the rule says, can one evening see it?   python ribs.py > ribs.txt   (about 1 minute). Also writes the one test ring, ribs_ring_95mm_PLA.stl
Rule: wheels_first.py, fitted to 18 measurements of others. Ribs of 5 % of the diameter, dry sand, four wheels."""
from wheels_first import *
C = {f: fit(NEW, f) for f in FORM}; NOLINE = {f: fit([r for r in NEW if r[0] != "four in line" and r[1:3] != (116, 50)], f) for f in FORM}
W.DIG[.05] = (.036, .5)                                              # digs a little faster than with 3 %, between the two numbers of the first sum
def case(D, b, rib, kg, c, f, slope=6.):
    p = push(c, f, D, b, rib, kg * 9.81 / 4); a = float(np.dot(W.shape(rib), OLD[:3])); q = (a - p) / math.sqrt(W.load(D, b, kg * 9.81 / 4)); keep = W.fit; W.fit = lambda *_: (np.array([*OLD[:3], q]), None)
    try: return p, W.crossings(D, b, rib, kg, "dry sand", slope=slope)["help"]
    finally: W.fit = keep
def ribs_needed(h, z, slip):                                          # Skonieczny, Moreland, Wettergreen 2012, equation 4. h rib height, z sinkage, both divided by the radius
    return 2 * math.pi / ((math.sqrt((1 + h)**2 - (1 - z)**2) - math.sqrt(1 - (1 - z)**2)) / (1 - slip))
def ring(D=95., width=14., wall=1.6, n=24, play=.4, foot=2.4):
    """slides over a round smooth wheel of diameter D. Ribs 5 % of D, as wide as the ring. All in mm"""
    import trimesh; from shapely.geometry import Point, box; from shapely.affinity import rotate; from shapely.ops import unary_union
    r = D / 2 + play / 2; o = r + wall; h = round(.05 * D * 2) / 2; s = [rotate(box(o - .6, -foot / 2, o + h, foot / 2), 360 / n * i, origin=(0, 0)) for i in range(n)]
    m = trimesh.creation.extrude_polygon(unary_union([Point(0, 0).buffer(o, 128), *s]).difference(Point(0, 0).buffer(r, 128)), width); assert m.is_watertight; return m, h, 2 * (o + h)
if __name__ == "__main__":
    chk = [ribs_needed(h / 114, z, .2) for h, z in ((13, .10), (10, .08), (6, .08))]; assert all(abs(x / y - 1) < .1 for x, y in zip(chk, (24, 29, 42))); print("equation 4 against its own table (24, 29, 42):", [round(x) for x in chk], "\n")
    print("1. HOW MANY RIBS by equation 4, wheel sunk to a quarter of its radius"); [print(f"  ribs {100*h/2:.0f} % of the diameter: slip 20 / 40 / 60 %:", [round(ribs_needed(h, .25, s)) for s in (.2, .4, .6)]) for h in (.06, .10, .20)]
    print("\n2. HELP IN 100 CROSSINGS, dry sand, gentle (steeper). smooth -> ribs of 5 %. In brackets the lowest and highest of four fits"); out = {}
    for kg in (2, 3):
        for D in (60, 80, 100, 120, 150):
            for b in (15, 30, 50):
                v = {}
                for rib in (0., .05):
                    a = [case(D, b, rib, kg, c, f) for S in (C, NOLINE) for f, c in S.items()]; m = case(D, b, rib, kg, C["log"], "log"); v[rib] = (m[1], min(x[1] for x in a), max(x[1] for x in a), case(D, b, rib, kg, C["log"], "log", 10.)[1], m[0])
                s, r = v[0.], v[.05]; out[f"{kg} {D} {b}"] = v[0.] + v[.05]; print(f"  {kg} kg, {D:3d} x {b:2d} mm, load {W.load(D, b, kg*9.81/4):5.2f} | smooth {s[0]:3.0f} ({s[1]:.0f} to {s[2]:.0f}), steeper {s[3]:.0f} | ribs {r[0]:3.0f} ({r[1]:.0f} to {r[2]:.0f}), steeper {r[3]:.0f} | push {s[4]:.2f} -> {r[4]:.2f}")
    print("\n3. THE TABLE TEST: 4 cm wheel, 170 g on it, taped smooth against its 0.8 mm ribs (2 %)"); L = [push(C[f], f, 40, 18, rib, .17 * 9.81) for f in FORM for rib in (0., .02)]; L2 = [push(NOLINE[f], f, 40, 18, rib, .17 * 9.81) for f in FORM for rib in (0., .02)]; print("  push / weight smooth, ribs: root, log", np.round(L, 3), " without the narrow measured wheels", np.round(L2, 3))
    rng = np.random.default_rng(1); print("  true difference (share of the weight), runs that scatter by 0.03: chance of 6 of 6 rounds, of 5 or more of 6")
    for d in (0, .02, .04, .06, .08, .10): w = (d + .03 * rng.standard_normal((200000, 6)) - .03 * rng.standard_normal((200000, 6)) > 0).sum(1); print(f"   {d:.2f} = {170*d:4.1f} g   {100*(w == 6).mean():3.0f} %   {100*(w >= 5).mean():3.0f} %")
    m, h, od = ring(); m.export(H + "/ribs_ring_95mm_PLA.stl"); print(f"\n4. THE TEST RING for the printed cart wheel, 95 x 14 mm: ribs {h} mm, 24 of them, {od:.1f} mm over the ribs, {m.volume/1000*1.24:.1f} g PLA full, gap between ribs {math.pi*(95+3.6)/24-2.4:.1f} mm, watertight {m.is_watertight}")
    json.dump(out, open(H + "/ribs.json", "w"), indent=0)
