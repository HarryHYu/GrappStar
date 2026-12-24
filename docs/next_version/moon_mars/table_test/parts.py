"""Printed parts of the table test, millimetres, drawn the way they are printed. Makes stl/, the plate and checks.json; slices for real.
    python -B parts.py      (manifold3d, trimesh, matplotlib, lib3mf, prusa-slicer; about a minute)"""
import json, math, os, sys
import numpy as np, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, *[".."] * 4); sys.path.insert(0, os.path.join(HERE, "..", "..", "anchor_tests")); sys.path.insert(0, HERE)
import pieces as pc; from table_test import WIDE, SIZES
M, CS = m3.Manifold, m3.CrossSection; cyl = pc.cyl; LAYER = .12
SPOT = {4: 1.4, 6: 1.0, 8: .84}                          # blade thickness

def plough(k):
    """the flat plough of the garden test (../../anchor_tests), made small: same outline, same place of the line"""
    w = WIDE / k; f = w / 40; t = SPOT[k]; b = CS([[(-w / 2, 0), (w / 2, 0), (w / 2, 40 * f), (0, 60 * f), (-w / 2, 40 * f)]]); ft = max(1.0, 2.2 * f)
    u, h = 63 * f, 32 * f; r = .75; e = r + 1.3
    c = CS([[(6 * f, 0), (57 * f, 0), (57 * f, t), (u + e, h - e), (u + e, h + e), (u - e, h + e), (10 * f, t + 2 * f)]]) - pc.rope_hole(r).translate((u, h))
    return b.extrude(t) + c.extrude(ft).translate((0, 0, -ft / 2)).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
def screw():
    """45 mm thread and 300 mm depth divided by 6: 7.5 and 50. Head on the bed, turned in by hand, clockwise"""
    d, L, g = 7.5, 50., 9.; body = lambda z: 2.2 if z < g + L - 7 else max(.3, 2.2 - 1.9 * (z - g - L + 7) / 7); out = lambda z: d / 2 if z < g + L - 7 else max(.7, d / 2 - 3.05 * (z - g - L + 7) / 7)
    head = CS.circle(7, 48) - sum((CS.circle(1.6, 16).translate((8 * math.cos(a), 8 * math.sin(a))) for a in np.arange(8) * math.pi / 4), CS()); z = np.linspace(g, g + L, 40)
    s = head.extrude(4) + pc.revolve([(0, 0), (5.2, 0), (5.2, 4), (2.2, 7), (2.2, g)] + [(body(q), q) for q in z] + [(0, g + L)])      # groove for the thread between head and ground
    return s + pc.thread(g + 2, g + L - .8, 5., body, out, land=.5, embed=.3)
def dart():
    """today's dart divided by 6, belly up: 26 long, 7 wide, two pegs as thick as the drills, 50 degrees. Smooth pegs, not threads"""
    k = 6; L, w, h = 160 / k, 46 / k + 2.7, 5.2; b = CS.square((L, w), True).offset(-1).offset(1, m3.JoinType.Round, 2, 16).extrude(h).translate((L / 2, 0, 0))
    a = math.radians(49.75); lg = 102.6 / k; r = 16 / k / 2                                               # x runs toward the rover (tail), the points lean back that way
    p0 = np.array([50 / k, 0, 32 / k]); T = lambda v: v                                                  # belly up: height over the ground -> h - z ; ground = top face
    for s in (-1, 1):
        peg = M.cylinder(lg - 1.6, r, r, 32) + M.cylinder(1.6, r, .5, 32).translate((0, 0, lg - 1.6)); b = b + (peg.rotate((0, 90 - 49.75, 0)).translate((p0[0], s * 23 / k, h - p0[2])) ^ M.cube((60, 30, 40)).translate((0, -15, 0)))
    b = b - CS.square((6, 7), True).offset(.5).extrude(30).translate((18, 0, -5))                          # a window, to come nearer to the right weight (1.1 g)
    return b - pc.rope_hole(.75).extrude(30).translate((0, 0, -15)).rotate((90, 0, 0)).translate((L - 2.3, 0, h - 18 / k))
def cheeks(poly, gap, t, base, holes=(), slot=None):
    c = CS([poly])
    for x, z, r in holes: c = c - CS.circle(r, 32).translate((x, z))
    if slot: x, z, r = slot; c = c - CS.circle(r, 48).translate((x, z)) - CS.square((2 * r, 60), False).translate((x - r, z))
    one = c.extrude(t).rotate((90, 0, 0)); s = one.translate((0, -gap / 2, 0)) + one.translate((0, gap / 2 + t, 0)); x0, x1, w = base
    return s + CS.square((x1 - x0, w), False).offset(-3).offset(3, m3.JoinType.Round, 2, 32).translate((x0, -w / 2)).extrude(3)
def wheel_stand():
    """stands at the table edge (x = 0), the wheel hangs over it. Books hold the plate behind"""
    s = cheeks([(-32, 0), (0, 0), (22, 22), (22, 48), (0, 48), (-32, 16)], 12, 3.6, (-80, 0, 56), holes=[(12, 38, 1.35)]); return s
def wheel():
    """38 mm wheel, groove for the thread, turns on two M3 x 8 screws"""
    return pc.revolve([(1.7, 0), (19, 0), (16, 3.1), (19, 6.2), (6, 6.2), (6, 10.8), (1.7, 10.8)]) - sum((cyl(4, -1, 12, n=32).translate((11 * math.cos(q), 11 * math.sin(q), 0)) for q in np.arange(4) * math.pi / 2), M())
def winch_stand(): return cheeks([(-26, 0), (26, 0), (12, 40), (-12, 40)], 26, 5, (-60, 26, 70), slot=(0, 30, 4.3))
def crank():
    """disk with 4 marks and the drum in one piece; one turn = 38 mm of string"""
    s = CS.circle(26, 96).extrude(4) - sum((cyl(1.5, -1, 5, n=16).translate((23 * math.cos(q), 23 * math.sin(q), 0)) for q in np.arange(4) * math.pi / 2), M()) - cyl(1.35, -1, 5, n=24).translate((17, 0, 0))
    z = 4.; s = s + pc.revolve([(0, 0), (6.5, 0), (6.5, 5), (4, 7), (4, 13.5), (9, 18.5), (9, 19.5), (6.05, 22.4), (6.05, 31), (9, 34), (9, 35), (4, 35.01), (4, 43), (0, 43)])
    return s - pc.rope_hole(.9).extrude(30).translate((0, 0, -15)).rotate((90, 0, 0)).translate((0, 0, 26.5))
def knob(): return pc.revolve([(1.75, 0), (5, 0), (4.4, 3), (4.4, 4.6), (1.75, 4.6)])
def slice_it(fn, brim):
    """the project's own PrusaSlicer settings, but solid: 100 %, straight lines, no supports"""
    import re, subprocess, tempfile
    from tools.stage_kit import SLICE_CFG, MATERIAL
    cfg = dict(SLICE_CFG, **MATERIAL["PLA"]); cfg.update(perimeters=3, fill_density="100%", fill_pattern="rectilinear", layer_height=LAYER, support_material=0, brim_width=brim, brim_type="outer_only" if brim else "no_brim")
    with tempfile.TemporaryDirectory() as d:
        open(d + "/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
        r = subprocess.run(["prusa-slicer", "-g", "--load", d + "/c.ini", "--dont-arrange", "--output", d + "/o.gcode", fn], capture_output=True, text=True, timeout=300); log = r.stdout + r.stderr
        assert os.path.exists(d + "/o.gcode"), log[-1500:]; g = open(d + "/o.gcode").read()
    w = re.search(r"(stability issues:.*?)\n\s*Consider", log, re.S)
    return dict(time=re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1), grams=max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", g)), supports="Support material" in g,
                warnings=[x.strip() for x in w.group(1).splitlines()] if w else [], errors=[x for x in log.splitlines() if re.search(r"error|empty layer|outside", x, re.I)])
PARTS = dict(plough_4=lambda: plough(4), plough_6=lambda: plough(6), plough_8=lambda: plough(8), screw=screw, mini_dart=dart, wheel=wheel, wheel_stand=wheel_stand, winch_stand=winch_stand, crank=crank, knob=knob)
AT = [("wheel_stand", 95, 32), ("winch_stand", 180, 40), ("crank", 40, 100), ("wheel", 95, 92), ("knob", 130, 86), ("screw", 155, 100), ("mini_dart", 190, 100), ("plough_4", 40, 160), ("plough_6", 85, 135), ("plough_8", 118, 125), ("plough_6b", 150, 135), ("plough_8b", 180, 130)]
FILE = "TABLE_TEST_plate_PLA.3mf"
def main():
    from concurrent.futures import ThreadPoolExecutor
    os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); sys.path[:0] = [os.path.join(ROOT, "kedge"), os.path.join(ROOT, "base")]; from cleanmesh import write_3mf; import tempfile
    P = {n: (lambda s: s.translate((0, 0, -s.bounding_box()[2])))(f()) for n, f in PARTS.items()}; o = dict(parts={}); put = {}
    for n, s in P.items(): pc.tm(s).export(f"{HERE}/stl/{n}.stl"); o["parts"][n] = pc.one(s, LAYER)
    for n, x, y in AT: q = P[n.rstrip("b")] if n[-1] == "b" and n[:-1] in P else P[n]; b = q.bounding_box(); put[n] = q.translate((x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, 0))
    N = list(put); gaps = {(a, b): put[a].min_gap(put[b], 40) for i, a in enumerate(N) for b in N[:i]}; o["least_room_mm"] = round(min(gaps.values()), 1); assert o["least_room_mm"] > 7, min(gaps, key=gaps.get)
    fn = f"{HERE}/{FILE}"; write_3mf({n: pc.tm(s) for n, s in put.items()}, fn)
    with tempfile.TemporaryDirectory() as d:
        J = {"whole plate": (fn, 3)}
        for n in ("plough_4", "plough_6", "plough_8", "mini_dart", "screw"): f = f"{d}/{n}.3mf"; write_3mf({n: pc.tm(P[n].translate((120, 120, 0)))}, f); J[n] = (f, 0)
        with ThreadPoolExecutor(3) as ex: R = dict(zip(J, ex.map(lambda q: slice_it(*q), J.values())))
    o["slicer"] = R.pop("whole plate"); o["cm3_x_1.24_g"] = {n: round(P[n].volume() / 1e3 * 1.24, 2) for n in R}; o["slicer_g"] = {n: r["grams"] for n, r in R.items()}
    json.dump(o, open(f"{HERE}/checks.json", "w"), indent=1)
    for n, q in o["parts"].items(): print(n, q)
    print({k: v for k, v in o.items() if k != "parts"})
if __name__ == "__main__":
    main(); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../..", "faster_print"))); from settings_inside import add; add(f"{HERE}/{FILE}", layer=.12, walls=3, brim=3)      # last: every setting inside the file
