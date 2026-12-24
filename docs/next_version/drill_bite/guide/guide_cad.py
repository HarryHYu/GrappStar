"""Printed guide for the drill test by hand: stand and turning rod. The weight is a half litre bottle, upside down, its cap screwed on the rod. Fits the drills of kedge/pack_v37 as printed, nothing glued.
Drill's own frame: axis z, point at 0 touching the ground, back of the hub at 93.93, upper edge of the tube at 84: the number level with it is the depth of the point in mm (at the start 10 mm of the hub still show).
Run: python guide_cad.py   -> stl/, DRILL_GUIDE_PLA.3mf, checks.json (about half a minute)"""
import json, math, os, sys
import numpy as np, manifold3d as m3, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../../..")); sys.path[:0] = [os.path.join(ROOT, "docs/next_version/anchor_tests"), os.path.join(ROOT, "kedge")]
import pieces as Q
M, CS = m3.Manifold, m3.CrossSection
HUB_BACK, EDGE = 93.93, 84.0
P = dict(rt=9.65, wall=2.5, t0=56., rod=9.25, scale=66., foot=62., pivot=20., front=70., leg=3.4, pen=8.4, pen_z=76.5, pen_x=18.8, pen_up=18.)
def hexa(af, h): return CS.circle(af / math.sqrt(3), 6).extrude(h)
def sph(r, p): return M.sphere(r, 32).translate(p)
def stand():
    rt, ro = P["rt"], P["rt"] + P["wall"]; o = Q.cyl(ro, P["t0"], EDGE)
    F = [(P["foot"], -P["pivot"] + 2.5, 0), (-P["foot"], -P["pivot"] + 2.5, 0), (0, P["front"], 0)]
    for x, y, z in F:                                           # legs: thick rods, flat foot
        n = math.hypot(x, y); a = (x / n * (rt + 2), y / n * (rt + 2)); r = P["leg"]; o = o + M.hull(Q.cyl(r, 60, 68).translate((*a, 0)) + Q.cyl(r, 0, 2).translate((x, y, 0)))
    o = o + M.cube((13.0, 13, 14)).translate((P["pen_x"] - 6.5, -13, 70)) + M.cube((8, 13, 14)).translate((6, -13, 70))           # block for the pencil, beside the tube
    o = o - Q.cyl(rt, P["t0"] - 14, EDGE + 1) - Q.cyl(rt, EDGE - .6, EDGE + .01, rt + .6)
    tear = CS.circle(P["pen"] / 2, 48) + CS([[(-P["pen"] / 2 * .707, -P["pen"] / 2 * .707), (0, -P["pen"] / 2 * 1.414), (P["pen"] / 2 * .707, -P["pen"] / 2 * .707)]])
    o = o - tear.extrude(120, ).translate((0, 0, -60)).rotate((90 - P["pen_up"], 0, 0)).translate((P["pen_x"], -5.5, P["pen_z"]))      # printed upside down: the pointed roof of the hole looks down here
    o = o - Q.cyl(1.35, 0, 12, n=32).rotate((0, 90, 0)).translate((P["pen_x"] + 2, -5.5, P["pen_z"]))      # M3 x 8 cuts its own thread here (2.5 mm of wall) and presses on the pencil
    big = 400; half = M.cube((big, big, big)).translate((-big / 2, 0, -big / 2)).rotate((45, 0, 0)).translate((0, -P["pivot"], 0))
    return (o ^ M.cube((big, big, 200)).translate((-big / 2, -big / 2, 0))) ^ half             # second floor: the plane it stands on when it leans 45 degrees
def digits(t, size):
    c = Q.words(t, size)[0] if isinstance(Q.words(t, size), tuple) else Q.words(t, size); b = c.bounds(); return c.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))
def rod():
    r = P["rod"]; z0 = HUB_BACK; top = z0 + P["scale"]; o = Q.cyl(r, z0, top - .6, n=128) + Q.cyl(r, top - .6, top, r - .6, n=128)
    o = o - Q.revolve([(0, z0 + 1.5), (r - 2.5, z0 + 1.5 + r - 2.5), (r - 2.5, top - 8.2), (0, top - 8.2)])      # hollow inside, 2.5 mm wall; the end near the drill is a pointed roof as printed
    o = o + Q.revolve([(0, z0 - 36.4), (0, z0 + .5), (7.85, z0 + .5), (7.85, z0 - 5), (4.6, z0 - 8.3), (4.6, z0 - 29.6), (2.6, z0 - 31.7), (2.6, z0 - 36.4)][::-1], 96) + hexa(5.5, 5.2).translate((0, 0, z0 - 36.5))
    o = o - Q.cyl(2.0, top - 6, top + 3, n=48)
    for d in range(10, 90, 10):
        if EDGE + d > top - 2: break
        big = d in (10, 20, 40, 70); w, dp = (1.2, .7) if big else (.6, .5); o = o - (Q.cyl(r + 1, EDGE + d - w / 2, EDGE + d + w / 2, n=128) - Q.cyl(r - dp, EDGE + d - 2, EDGE + d + 2, n=128))
        if big:
            q = digits(str(d), 5.6).extrude(4).rotate((90, 0, 0)).translate((0, -r + .7, EDGE + d + (4.9 if d < 70 else -4.9)))
            for a in (0, 180): o = o - q.rotate((0, 0, a))
    return o
def bottle(ml):
    """stand-in for a half litre bottle upside down: cap 30 x 14, neck, round shoulder, water"""
    top = HUB_BACK + P["scale"]; return Q.cyl(15, top, top + 14) + Q.revolve([(0, top + 13), (12, top + 13), (13, top + 24), (32.5, top + 62), (32.5, top + 200), (0, top + 200)])
def water_height(ml):
    v = 0; z = 13.; m = 0
    while v < ml * 1e3: r = np.interp(z, [13, 24, 62], [12, 13, 32.5]); v += math.pi * r * r * .5; m += math.pi * r * r * .5 * z; z += .5
    return m / max(v, 1) if v else 60.
def drill(s, where="pack_v37"):
    t = trimesh.load(f"{ROOT}/kedge/{where}/drill_leg_{s}_auger.stl"); t.merge_vertices()
    if where != "pack_v37": t.apply_transform(np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, -8.7], [0, 0, 0, 1.]]))
    else: t.apply_translation([-9.35, -9.35, 0])
    s_ = M(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); assert s_.status() == m3.Error.NoError; return s_.rotate((180, 0, 0)).translate((0, 0, HUB_BACK))
def pencil_end():
    """where the pencil's lower edge meets the ground when it leans: (y, z) of its middle there"""
    u = math.radians(P["pen_up"]); L = 0.
    while tilt((0, -5.5 - L * math.cos(u) - 3.7 * math.sin(u) * 0, P["pen_z"] + L * math.sin(u)))[2] > 3.7 * math.cos(math.radians(45) - u): L += .1
    return L
def PEN(L=175): out = pencil_end(); return Q.cyl(3.7, -out, L - out, n=24).rotate((-90 - P["pen_up"], 0, 0)).translate((P["pen_x"], -5.5, P["pen_z"]))
def tilt(v): v = np.asarray(v, float); y, z = v[1] + P["pivot"], v[2]; c = math.sqrt(.5); return np.array([v[0], c * (y - z), c * (y + z)])   # to the frame of the ground when it leans: y to the uphill side, z up
if __name__ == "__main__":
    from cleanmesh import write_3mf
    S, R_ = stand(), rod(); o = dict(pieces={}); C = {}
    for n, s in dict(stand=S, rod=R_).items(): assert s.status() == m3.Error.NoError and sum(c.volume() > 0 for c in s.decompose()) == 1, n; o["pieces"][n] = dict(cm3=round(s.volume() / 1e3, 1), g=round(s.volume() * 1.24e-3, 1), size=[round(b - a, 1) for a, b in zip(s.bounding_box()[:3], s.bounding_box()[3:])])
    worst = {}
    def hit(k, a, b): worst[k] = max(worst.get(k, 0), round((a ^ b).volume(), 2))
    for s in "LR":
        dr = drill(s); best = min(((R_.rotate((0, 0, a)) ^ dr).volume(), a) for a in range(0, 60, 2)); hit(f"rod in drill {s}", R_.rotate((0, 0, best[1])), dr); o[f"rod in drill {s}, free turn before the flats touch, deg"] = sum((R_.rotate((0, 0, best[1] + a)) ^ dr).volume() < .02 for a in np.arange(-15, 15, .5)) * .5
        for d in range(0, 71, 10):
            for a in (0, 40, 80): g_ = dr.rotate((0, 0, a)).translate((0, 0, -d)); hit(f"drill {s} in stand", g_, S)
    for d in range(0, 72, 10): hit("rod in stand", R_.translate((0, 0, -d)), S); hit("bottle and cap on stand", bottle(0).translate((0, 0, -d)), S)
    hit("pencil in stand", PEN(), S); hit("pencil, drill and rod", PEN(), Q.cyl(9.4, 0, 200))
    new = drill("R", "out38"); hit("rod in the newest drill (round 10)", R_.rotate((0, 0, best[1])), new); o["overlap_mm3"] = worst
    o["lowest point upright"] = round(S.bounding_box()[2], 3); v = np.asarray(S.to_mesh().vert_properties)[:, :3]; tv = np.array([tilt(q) for q in v]); o["lowest point leaning"] = round(float(tv[:, 2].min()), 3); o["tube end above the ground, leaning"] = round(float(tv[(np.hypot(v[:, 0], v[:, 1]) < 12.6) & (v[:, 2] < P['t0'] + 1)][:, 2].min()), 1)
    out = pencil_end(); u = math.radians(P["pen_up"]); Yp, Zp = 5.5 + out * math.cos(u), P["pen_z"] + out * math.sin(u); o["pencil sticks out of the block, mm"] = round(out - 7.5 / math.cos(u), 1)
    pv = np.asarray(PEN().to_mesh().vert_properties)[:, :3]; o["pencil's lowest point above the ground, leaning"] = round(float(min(tilt(q)[2] for q in pv)), 2)
    com = lambda s: np.array(Q.tm(s).center_mass); parts = [(S, 0), (R_, 1), (drill("R"), 1)]; moving = (R_.volume() + drill("R").volume()) * 1.24e-3 + 1; o["rod + drill + screw, g"] = round(moving, 1)
    def bal(total, d, lean):
        """how far the weight stands inside the feet (mm): behind side = line of the two side feet, falling side = pencil foot"""
        g = [s.volume() * 1.24e-3 for s, _ in parts] + [18, max(0, total - moving - 18)]; c = [com(s) - [0, 0, d * k] for s, k in parts] + [np.array([0, 0, HUB_BACK + P["scale"] + 90 - d]), np.array([0, 0, HUB_BACK + P["scale"] + water_height(max(1, total - moving - 18)) - d])]
        q = sum(a * b for a, b in zip(g, c)) / sum(g); return q[1] + P["pivot"] if not lean else -tilt((0, -Yp, Zp))[1] + tilt(q)[1]
    for t in (150, 300, 600): o[f"upright, {t} g: weight inside the line of the side feet by mm"] = round(bal(t, 0, False), 1)
    for t in (212, 424): o[f"leaning, {t} g: weight inside the pencil foot by mm, at 0 / 40 mm depth"] = [round(bal(t, d, True), 1) for d in (0, 40)]
    flip = lambda s: s.rotate((180, 0, 0)).translate((0, 0, EDGE)); top = HUB_BACK + P["scale"]
    C["stand"] = flip(S).translate((110, 120, 0)); C["rod"] = R_.rotate((180, 0, 0)).translate((160, 170, top))
    N = list(C); o["least room between parts on the plate"] = round(min(C[a].min_gap(C[b], 60) for i, a in enumerate(N) for b in N[:i]), 1); bb = np.array([C[n].bounding_box() for n in N]); o["plate uses"] = [round(float(x), 0) for x in (*bb[:, :3].min(0), *bb[:, 3:].max(0))]
    for n in N: s = C[n]; b = s.bounding_box(); Q.tm(s.translate((-b[0], -b[1], -b[2]))).export(f"{HERE}/stl/{n}.stl")
    q = R_.rotate((0, 0, best[1])) ^ drill("R"); o["where rod and drill overlap"] = [round(float(x), 1) for x in q.bounding_box()] if q.volume() > .02 else "nowhere"
    f = f"{HERE}/DRILL_GUIDE_PLA.3mf"; write_3mf({n: Q.tm(s) for n, s in C.items()}, f); o["bad edges"] = Q.bad_edges(f); o["slicer"] = Q.slice_it(f, brim=5, fill=100); json.dump(o, open(f"{HERE}/checks.json", "w"), indent=1); print(json.dumps(o, indent=1))
    sys.path.insert(0, os.path.abspath(f"{HERE}/../../faster_print")); from settings_inside import add; add(f, layer=.28, brim=5)      # last: every setting inside the file
