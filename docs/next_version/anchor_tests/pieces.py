"""The nine printed test pieces for the garden pull test. Millimetres. Every upright piece is drawn the way it is printed: head on the bed, point up.
    cd <repo>; python -B -W ignore docs/next_version/anchor_tests/pieces.py      makes stl/, the plate file and checks.json (about a minute)
Fair comparison: six pieces show the soil the same front, 20 cm2 (thick stick, long screw, wide screw, plate, both ploughs). The dart's drill and the
thin stick show it the same smaller front, 8.4 cm2, at the same depth. The middle stick is exactly as thick as the CORE of the long screw: the control
that shows whether the thread or only the core counts. A stick has the outline of its screw, point included."""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np, manifold3d as m3, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
M, CS = m3.Manifold, m3.CrossSection
AREA = 2000.0                                             # mm2, the front of the six big pieces
GROUND = 21.5                                             # print height of the ground line: the head and the groove for the cord stay above it
CORD = 16.5                                               # print height of the cord: 5 mm above the ground
DEEP, SHORT = 80.0, 55.0                                 # depth of the long pieces, depth of the wide screw
DRILL_DEEP = 64.7                                         # the dart's drill, measured along itself, from the ground to its point (106.63 - 32 / sin 49.75)
NAIL = (3.4, 70.5)                                         # hole in the dart's drill for a nail 3 mm thick, 75 mm long (or cut to that)
WALLS, FILL = 4, 15                                       # printer: 4 walls, 15 % inside, grid
LAYER = 0.28
# name: outer width, core at the top, core at the point's start, depth, pitch, length of the point, thread height at the very point, limit in kg
UP = dict(thick_stick=dict(w=25., deep=DEEP, point=18., kg=15), long_screw=dict(w=25., c0=18., c1=18., deep=DEEP, pitch=10., point=18., tip_h=1.2, kg=15),
          middle_stick=dict(w=18., deep=DEEP, point=18., kg=15),
          wide_screw=dict(w=AREA / SHORT, c0=18., c1=18., deep=SHORT, pitch=15., point=18., tip_h=1.6, kg=15),
          thin_stick=dict(w=13., deep=DRILL_DEEP, point=14., kg=5), dart_drill=dict(w=13., c0=9.6, c1=6., deep=DRILL_DEEP, pitch=12., point=14., tip_h=1.2, kg=5))
NAME = dict(thick_stick="THICK", long_screw="LONG", middle_stick="MID", wide_screw="WIDE", thin_stick="THIN")      # in the end that lies on the bed
PLATE = dict(side=math.sqrt(AREA), t=4.0, hole=4.2, apart=10.0, kg=15)
FOOT = (9.0, 0.48)                                       # two layers under the folded plough, so that it stands: cut off after printing
PL = dict(width=40., straight=40., nose=20., t=4.0, fin=5.0, tow=(63.0, 32.0), hole=5.0, fold=30.0, kg=15)   # ploughs; tow = place of the rope hole from the back edge, height over the blade


def revolve(pts, n=96):
    c = CS([pts]); c = c if c.area() > 0 else CS([pts[::-1]]); return M.revolve(c, n)
def cyl(r, z0, z1, r1=None, n=96): return M.cylinder(z1 - z0, r, r if r1 is None else r1, n).translate((0, 0, z0))
def words(t, size):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    p = TextPath((0, 0), t, size=size, prop=FontProperties(family="Liberation Sans", weight="bold")); c = CS([np.asarray(q[:-1] if np.allclose(q[0], q[-1]) else q) for q in p.to_polygons()], m3.FillRule.EvenOdd)
    b = c.bounds(); return c.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))
def mark(s, t, size, at=(0, 0)):
    """letters 0.6 deep in the face that lies on the bed (mirrored in the file, readable on the finished piece)"""
    return s - words(t, size).scale((-1, 1)).translate(at).extrude(.7).translate((0, 0, -.1))


def thread(z0, z1, pitch, r_body, r_out, load=45., lead=30., land=.6, n1=96, embed=.4, fade=.25, nroot=6):
    """the project's own thread (kedge_v37.py, buttress_flight), right-handed: turn it clockwise, seen from the head, to go in"""
    turns = (z1 - z0) / pitch; n = max(8, int(turns * n1)); tl, tc = math.tan(math.radians(load)), math.tan(math.radians(lead)); rings = []
    for i in range(n + 1):
        t = i / n; th = 2 * math.pi * turns * t; zc = z0 + (z1 - z0) * t; rc = r_body(zc) - embed; f = min(1., turns * t / fade, turns * (1 - t) / fade)
        ro = rc + .3 + max(0., r_out(zc) - rc - .3) * f; d = ro - rc; za, zb = zc - land / 2 - d * tl, zc + land / 2 + d * tc
        ra, rb = min(r_body(za) - embed, ro - .25), min(r_body(zb) - embed, ro - .25); c, s = math.cos(th), math.sin(th)
        root = [(min(r_body(q) - embed, ro - .25), q) for q in np.linspace(zb, za, nroot + 2)[1:-1]]
        rings.append([(max(r, .05) * c, max(r, .05) * s, z) for r, z in [(ra, za), (ro, zc - land / 2), (ro, zc + land / 2), (rb, zb)] + root])
    q = 4 + nroot; V = np.array([p for r in rings for p in r], float); F = []
    for i in range(n):
        a, b = q * i, q * (i + 1)
        for k in range(q): k2 = (k + 1) % q; F += [[a + k, b + k, b + k2], [a + k, b + k2, a + k2]]
    e = q * n
    for k in range(1, q - 1): F += [[0, k + 1, k], [e, e + k, e + k + 1]]
    t = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_winding(t); trimesh.repair.fix_normals(t)
    if t.volume < 0: t.invert()
    o = M(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); assert o.status() == m3.Error.NoError, o.status(); return o


def outline(n):
    """half width of a piece against the depth: the front it shows the soil"""
    p = UP[n]; r, L, a = p["w"] / 2, p["deep"], p["point"]; tip = .3 + p.get("tip_h", 1.2)
    return lambda z: r if z <= L - a else max(.3, r + (tip - r) * (z - L + a) / a)
def core(n):
    """radius of the solid middle against the depth"""
    p = UP[n]
    if "c0" not in p: return outline(n)
    L, a = p["deep"], p["point"]; r0, r1 = p["c0"] / 2, p["c1"] / 2
    return lambda z: r0 + (r1 - r0) * min(max(z, 0) / (L - a), 1) if z <= L - a else max(.3, r1 + (.3 - r1) * (z - L + a) / a)


def upright(n):
    p = UP[n]; rb, ro, L = core(n), outline(n), p["deep"]; screw = "c0" in p; head = (12. if p["w"] >= 16 else 10.) if screw else {25.: 11.5, 18.: 9., 13.: 7.5}[p["w"]]
    neck = min(10., rb(0) if screw else rb(0) - 1.5) if p["w"] >= 16 else min(5.5, max(rb(0), 4.8))                                             # the groove for the cord
    step = GROUND - 1 - (rb(0) - neck)                                                                               # 45 degree cone back to full width
    z = np.r_[0, np.linspace(L - p["point"], L, 13)]
    s = revolve([(0, 0), (head - .5, 0), (head, .5), (head, GROUND - 7.5), (head - .5, GROUND - 7), (neck, GROUND - 7), (neck, step), (rb(0), GROUND - 1)] + [(rb(q), GROUND + q) for q in z] + [(0, GROUND + L)])
    if screw:
        r = p["w"] / 2; h = r - rb(0); start = h + 1.0; r_out = lambda q: ro(q - GROUND)                             # the first full turn begins just under the ground
        lead = 30. if h < 4 else 10.; s = s + thread(GROUND + start, GROUND + L - 1.2, p["pitch"], lambda q: rb(q - GROUND), r_out, lead=lead)
    else:
        for q in ((0., SHORT) if n == "thick_stick" else (0.,)):                                                     # ring marks: the ground line (and 55 deep on the thick stick)
            s = s - (cyl(p["w"], GROUND + q - .6, GROUND + q + .6) - cyl(rb(0) - .6, GROUND + q - .7, GROUND + q, rb(0)) - cyl(rb(0), GROUND + q, GROUND + q + .7, rb(0) - .0))
    r = 4.5; drop = CS([[(r * math.cos(t), r * math.sin(t)) for t in np.linspace(math.radians(-225), math.radians(45), 40)] + [(0, r * math.sqrt(2))]])      # hole for a screwdriver or a pencil, pointed roof
    s = s - drop.extrude(60).translate((0, 0, -30)).rotate((90, 0, 0)).translate((0, 0, 7.))
    if n == "dart_drill":                                                                                            # room for a nail: the real drill has a steel shaft inside
        s = s - cyl(NAIL[0] / 2, -1, NAIL[1]) - cyl(NAIL[0] / 2, NAIL[1] - .01, NAIL[1] + NAIL[0] / 2, .05); return mark(mark(s, "5 KG", 4.2, (0, 5.2)), "NAIL", 4.2, (0, -5.2))
    z, y = (4.8, 3.3) if head > 11 else (4.4, 3.0) if head > 8.5 else (3.8, 2.6)                                      # its name and its stop number, so that nobody mixes them up
    return mark(mark(s, NAME[n], z, (0, y)), f"{p['kg']} KG", z, (0, -y))


# The two long test screws of the fork idea (docs/next_version/anchor_b: thread 16, core 8, pitch 12, 95 of thread, point 12). Theirs stand on a six sided end
# 7 mm wide and 205 high: nothing to stand on, nothing to hold. Same screw here, with a head to stand on and to turn, and a hole for a 4 mm steel rod.
LONG = dict(d=16., core=8., pitch=12., point=12., thread=95., deep=170., rod=4.3, rod_deep=150.)
def long_test_screw(left=False):
    p = LONG; r, L = p["core"] / 2, p["deep"]; T = 23. + L                                                        # T = the point
    s = revolve([(0, 0), (11.5, 0), (12, .5), (12, 13), (r + 1, 20), (r, 21), (r, T - p["point"]), (.6, T), (0, T)])
    a, b = T - p["point"] - p["thread"], T - p["point"] + .0; rb = lambda z: r if z < T - p["point"] else max(.6, r - (z - b) * .28)
    s = s + thread(a, b, p["pitch"], rb, lambda z: p["d"] / 2 if z < b - 12 else r + .4 + (p["d"] / 2 - r - .4) * max(0, (b - z) / 12), load=40., lead=10., land=1.2)
    drop = CS([[(4.5 * math.cos(t), 4.5 * math.sin(t)) for t in np.linspace(math.radians(-225), math.radians(45), 40)] + [(0, 4.5 * math.sqrt(2))]]); s = s - drop.extrude(60).translate((0, 0, -30)).rotate((90, 0, 0)).translate((0, 0, 6.5))
    h = 23. + p["rod_deep"]; s = s - cyl(p["rod"] / 2, -1, h, n=48) - cyl(p["rod"] / 2, h - .01, h + p["rod"] / 2, .05, 48)
    if left: s = s.mirror((1, 0, 0))
    return mark(mark(s, "LEFT" if left else "RIGHT", 4., (0, 5.6)), "1.5 KG", 4., (0, -5.6))


def plate():
    a, t = PLATE["side"], PLATE["t"]; s = CS.square((a - 4, a - 4), True).offset(2, m3.JoinType.Round, 2, 32).extrude(t)
    for x in (-1, 1): s = s - cyl(PLATE["hole"] / 2, -1, t + 1).translate((x * PLATE["apart"] / 2, 0, 0)) - cyl(PLATE["hole"] / 2, t - .8, t + .01, PLATE["hole"] / 2 + .8).translate((x * PLATE["apart"] / 2, 0, 0))
    return mark(s, "15 KG", 7, (0, -13))


def blade_shape():
    w, a, n = PL["width"] / 2, PL["straight"], PL["nose"]; return CS([[(-w, 0), (w, 0), (w, a), (0, a + n), (-w, a)]])
def rope_hole(r):
    """round, with a point toward the end and one upward: prints without a ceiling both ways"""
    q = r * math.sqrt(2); return CS.circle(r, 32) + CS([[(0, 0), (q, 0), (r * .7071, r * .7071)]]) + CS([[(0, 0), (r * .7071, r * .7071), (0, q)]]) + CS([[(0, 0), (-r * .7071, r * .7071), (0, q)][::-1]]) + CS([[(0, 0), (r * .7071, -r * .7071), (q, 0)]])
def fin(t, base=0., front=0.):
    """the arm with the rope hole, in the middle plane: u along the blade, h over it"""
    u, h = PL["tow"]; c = CS([[(6, base), (57, base), (57, 2 + front), (u + 7, h - 4), (u + 7, h + 4), (u + 4, h + 7), (u - 4, h + 7), (10, 4)]])
    c = c - rope_hole(PL["hole"] / 2).translate((u, h))
    return c.extrude(t).translate((0, 0, -t / 2)).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))                               # x across, y along, z over the blade
def flat_plough():
    t = PL["t"]; b = blade_shape(); s = M.hull(b.extrude(.8).translate((0, 0, 0)) + b.offset(-.0).extrude(.01).translate((0, 0, .8)))
    s = s + (b.extrude(t) - edge_cut(t)) + fin(PL["fin"], base=.8 - t).translate((0, 0, t)); return mark(s, "15 KG", 7, (0, 20))
def edge_cut(t):
    """the two front edges sharpened from above, 45 degrees"""
    w, a, n = PL["width"] / 2, PL["straight"], PL["nose"]; o = []
    d = np.array([-w, n]) / math.hypot(w, n); k = np.array([n, w]) / math.hypot(w, n)
    for sg in (1, -1):
        P = [np.array([w, a]) - d * 20, np.array([0, a + n]) + d * 20]; pts = []
        for q in P:
            for off, z in ((-(t - .8), t + .01), (.0, .8), (9, .8), (9, t + .01)): v = q + k * off; pts.append((sg * v[0], v[1], z))
        o.append(M.hull_points(np.array(pts)))
    return o[0] + o[1]
def folded_plough(t=3.1):
    """the same outline seen from the front, folded 30 degrees up on both sides: a scoop with a keel. Printed standing on its back edge"""
    w = PL["width"] / 2; g = math.radians(PL["fold"]); k = math.tan(g); v = t / math.cos(g)
    sec = CS([[(0, 0), (w, w * k), (w, w * k + v), (0, v), (-w, w * k + v), (-w, w * k)]]); L = PL["straight"] + PL["nose"]
    s = sec.extrude(L).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)) ^ blade_shape().extrude(80).translate((0, 0, -10))
    s = s + fin(PL["fin"], base=v * .5)
    for sg in (1, -1):                                                                                               # the stop number on both sides of the arm, upright in the printer
        s = s - words("15 KG", 6).extrude(1.).transform(np.array([[0, 0, sg, sg * (PL["fin"] / 2 - .5)], [sg, 0, 0, 44.], [0, 1, 0, 15.]], float))
    return s
def stand_up(s): return s.transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float) * np.array([[1], [-1], [1]]))       # along the blade = up in the printer
SAME = .87                                               # plastic of the folded plough / plastic of the flat one, so that both weigh the same once sliced
def even_folded():
    """blade thickness of the folded plough so that both ploughs have the same mass"""
    want = SAME * flat_plough().volume(); lo, hi = 2.0, 4.5
    for _ in range(25): x = (lo + hi) / 2; lo, hi = (x, hi) if folded_plough(x).volume() < want else (lo, x)
    return round(x, 2)


def make():
    P = {n: upright(n) for n in UP}; P["plate"] = plate(); P["flat_plough"] = flat_plough(); f = stand_up(folded_plough(even_folded()))
    f = f.translate((0, 0, -f.bounding_box()[2])); P["folded_plough"] = f + f.slice(.3).hull().offset(FOOT[0], m3.JoinType.Round, 2, 48).extrude(FOOT[1])      # a thin foot to tear or cut off
    return {n: s.translate((0, 0, -s.bounding_box()[2])) for n, s in P.items()}
def tm(s):
    """mesh for the files: points rounded to 0.0001 mm and joined, so that it is still whole after a file has rounded it again"""
    q = s.simplify(.002).to_mesh(); v = np.asarray(q.vert_properties, np.float64)[:, :3]; f = np.asarray(q.tri_verts).astype(np.int64); v, k = np.unique(np.round(v, 4), axis=0, return_inverse=True); f = k.reshape(-1)[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; t = trimesh.Trimesh(v, f, process=False); t.remove_unreferenced_vertices(); return t
def bad_edges(fn):
    """edges in a finished file that do not belong to exactly two faces, points joined at 0.001 mm as strict programs do"""
    from collections import Counter
    m = trimesh.load(fn, force="mesh"); _, k = np.unique(np.round(m.vertices, 3), axis=0, return_inverse=True); f = k.reshape(-1)[m.faces]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); return sum(n != 2 for n in Counter(map(tuple, e)).values())


def one(s, layer=.2):
    """is it closed, one body, does anything start in the air, does a layer hang over more than about 45 degrees (area over 1 mm2, wider than 0.35 mm)"""
    m = tm(s); b = s.bounding_box(); prev, over, air = None, [], 0
    for k in range(int((b[5] - b[2]) / layer + .5)):
        c = s.slice((k + .5) * layer).simplify(.01)
        if prev is not None:
            for d in (c - prev.offset(layer * 1.1, m3.JoinType.Round, 2, 16)).decompose():
                per = sum(np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum() for p in d.to_polygons())
                if d.area() > 1 and 2 * d.area() / per > .35: over.append([round((k + .5) * layer, 1), round(d.area(), 1)])
            air += sum(1 for d in c.decompose() if d.area() > .05 and (d ^ prev).area() < 1e-3)
        prev = c
    return dict(closed=bool(m.is_watertight and m.is_winding_consistent), bodies=len(s.decompose()), size=[round(b[i + 3] - b[i], 1) for i in range(3)], cm3=round(s.volume() / 1e3, 2), bed_mm2=round(s.slice(.75).area()),
                starts_in_the_air=air, hangs_over=len(over), worst=max(over, key=lambda q: q[1], default=None))


PLACE = dict(thick_stick=(70, 170), long_screw=(108, 170), wide_screw=(151, 170), middle_stick=(191, 168), dart_drill=(80, 133), thin_stick=(112, 133), plate=(153, 118), flat_plough=(91, 38), folded_plough=(156, 50))
FILE2 = "do_not_print/LONG_SCREW_TEST_plate_PLA.3mf"          # too tall and thin to come out straight (faster_print/attack/push.py)
FILE = "GARDEN_PULL_TEST_plate_PLA.3mf"
def slice_it(fn, brim=5, walls=WALLS, fill=FILL):
    """PrusaSlicer with the project's own settings: hours, grams, warnings, supports"""
    os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); sys.path.insert(0, os.path.join(ROOT, "base")); from tools.stage_kit import SLICE_CFG, MATERIAL
    cfg = dict(SLICE_CFG, **MATERIAL["PLA"]); cfg.update(perimeters=walls, fill_density=f"{fill}%", fill_pattern="grid" if fill < 100 else "rectilinear", layer_height=LAYER, support_material=0, brim_width=brim, brim_type="outer_only" if brim else "no_brim")
    with tempfile.TemporaryDirectory() as d:
        open(d + "/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
        r = subprocess.run(["prusa-slicer", "-g", "--load", d + "/c.ini", "--dont-arrange", "--output", d + "/o.gcode", fn], capture_output=True, text=True, timeout=600); log = r.stdout + r.stderr
        assert os.path.exists(d + "/o.gcode"), log[-1500:]; G = open(d + "/o.gcode").read()
    t = re.search(r"estimated printing time \(normal mode\) = (.*)", G).group(1); h = sum(float(a) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for a, u in re.findall(r"(\d+)([dhms])", t))
    w = re.search(r"(stability issues:.*?)\n\s*Consider", log, re.S)
    return dict(hours=round(h, 2), grams=round(max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", G)), 1), supports="Support material" in G, warnings=[x.strip() for x in w.group(1).splitlines()] if w else [],
                errors=[x for x in log.splitlines() if re.search(r"error|empty layer|outside", x, re.I)], not_closed=subprocess.run(["prusa-slicer", "--info", fn], capture_output=True, text=True).stdout.count("manifold = no"))


def main():
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0, os.path.join(ROOT, "kedge")); from cleanmesh import write_3mf
    P = make(); o = dict(pieces={}); put = {}
    for n, s in P.items(): tm(s).export(f"{HERE}/stl/{n}.stl"); o["pieces"][n] = one(s); put[n] = s.translate((*PLACE[n], 0)); print(n, o["pieces"][n], flush=True)
    N = list(put); o["least_room_mm"] = round(min(put[a].min_gap(put[b], 40) for i, a in enumerate(N) for b in N[:i]), 1); assert o["least_room_mm"] > 11, o["least_room_mm"]      # two brims of 5
    two = {"long_screw_right": long_test_screw().translate((105, 128, 0)), "long_screw_left": long_test_screw(True).translate((151, 128, 0))}; o["long_screws"] = {n: one(s) for n, s in two.items()}
    for n, s in two.items(): tm(s.translate((-105 if "right" in n else -151, -128, 0))).export(f"{HERE}/stl/{n}.stl"); print(n, o["long_screws"][n])
    write_3mf({n: tm(s) for n, s in two.items()}, f"{HERE}/{FILE2}")
    b = np.array([s.bounding_box() for s in put.values()]); o["on_the_bed"] = [round(float(x), 1) for x in (b[:, 0].min(), b[:, 1].min(), b[:, 3].max(), b[:, 4].max())]; assert b[:, :2].min() > 8 and b[:, 3:5].max() < 248
    fn = f"{HERE}/{FILE}"; write_3mf({n: tm(s) for n, s in put.items()}, fn)
    with tempfile.TemporaryDirectory() as d:
        J = {"whole plate": fn, "two": f"{HERE}/{FILE2}"}
        for n, s in put.items():                          # each alone, without brim and foot: what it weighs in the hand
            if n == "folded_plough": s = s.trim_by_plane((0, 0, 1), FOOT[1]).translate((0, 0, -FOOT[1]))
            J[n] = f"{d}/{n}.3mf"; write_3mf({n: tm(s)}, J[n])
        with ThreadPoolExecutor(4) as ex: 
            jobs = {n: (f, {"whole plate": 5, "two": 8}.get(n, 0), FILL) for n, f in J.items()}; jobs.update({n + " solid": (f, b, 100) for n, (f, b, _) in list(jobs.items())})
            R = dict(zip(jobs, ex.map(lambda q: slice_it(q[0], q[1], fill=q[2]), jobs.values())))
    o["slicer"] = R["whole plate"]; o["slicer_long_screws"] = R["two"]; print(R["two"])
    for n in P: o["pieces"][n]["grams"] = R[n]["grams"]; o["pieces"][n]["slicer_warnings"] = R[n]["warnings"]
    o["bad_edges_in_the_files"] = {os.path.basename(f): bad_edges(f) for f in sorted(__import__("glob").glob(HERE + "/stl/*.stl")) + [fn, f"{HERE}/{FILE2}"]}; print(o["bad_edges_in_the_files"])
    for n in P: o["pieces"][n]["grams_solid"] = R[n + " solid"]["grams"]
    o["slicer_solid"], o["slicer_long_screws_solid"] = R["whole plate solid"], R["two solid"]; print("SOLID", o["slicer_solid"], o["slicer_long_screws_solid"], {n: R[n + " solid"]["grams"] for n in P})
    print(json.dumps(o["slicer"], indent=1)); print({n: q["grams"] for n, q in o["pieces"].items()}, o["least_room_mm"], o["on_the_bed"]); json.dump(o, open(f"{HERE}/checks.json", "w"), indent=1)
    sys.path.insert(0, os.path.join(ROOT, "docs/next_version/faster_print")); from settings_inside import add; add(fn, layer=LAYER, walls=WALLS, brim=5); add(f"{HERE}/{FILE2}", layer=LAYER, walls=WALLS, brim=8)      # last: solid, and every setting inside the files
def bambu():
    """the finished file through the real Bambu Studio (BAMBU_HOME, BAMBU_WORK, BAMBU_STUDIO as in base/tools/bambu_x2d/bambu_studio.sh): minutes, grams, names; written into checks.json"""
    import hashlib, shutil, zipfile
    W = tempfile.mkdtemp(dir=os.environ["BAMBU_WORK"]); shutil.copy(f"{HERE}/{FILE}", W + "/g.3mf"); r = subprocess.run(["bash", os.environ["BAMBU_STUDIO"], "run", "--slice", "0", "--outputdir", W, "--export-3mf", "out.3mf", W + "/g.3mf"], capture_output=True, text=True, timeout=600)
    assert os.path.exists(W + "/out.3mf"), (r.stdout + r.stderr)[-1500:]; x = zipfile.ZipFile(W + "/out.3mf").read("Metadata/slice_info.config").decode(); shutil.rmtree(W); v = lambda k: re.search(rf'key="{k}" value="([^"]*)"', x).group(1)
    o = json.load(open(HERE + "/checks.json")); o["bambu_studio"] = dict(version=v("X-BBL-Client-Version"), hours=round(float(v("prediction")) / 3600, 2), grams=float(v("weight")), outside=v("outside") == "true", supports=v("support_used") == "true", warnings=re.findall(r"<warning[^>]*>", x),
        pieces=re.findall(r'<object identify_id="\d+" name="([^"]+)" skipped="false"', x), sha256=hashlib.sha256(open(f"{HERE}/{FILE}", "rb").read()).hexdigest())
    json.dump(o, open(HERE + "/checks.json", "w"), indent=1); print(o["bambu_studio"])
if __name__ == "__main__":
    if sys.argv[1:] != ["bambu"]: main()
    if os.environ.get("BAMBU_STUDIO"): bambu()
    else: print("BAMBU_STUDIO is not set: the time in the guide is not checked with the real program, run  python pieces.py bambu  later")
