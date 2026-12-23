"""Drop test: five spikes, body for coins, two bars that hold the strings. Millimetres, drawn as printed. Makes stl/, the plate, checks.json; slices for real."""
import json, math, os, re, subprocess, sys, tempfile
os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); sys.path[:0] = [os.path.join(ROOT, "docs/next_version/anchor_tests"), os.path.join(ROOT, "kedge"), os.path.join(ROOT, "base")]
import numpy as np, manifold3d as m3, pieces as pc
M, CS = m3.Manifold, m3.CrossSection; cyl = pc.cyl; LAYER, WALLS, FILL = .3, 4, 30
LEN, ROOT_L, ROOT_W, SOCK = 85., 20., 20., 14.4; EAR = 31.
def rect(x0, y0, x1, y1): return CS.square((x1 - x0, y1 - y0), False).translate((x0, y0))
def rootpiece(t): return (rect(-ROOT_W / 2, -ROOT_L, ROOT_W / 2, 0) - rect(-ROOT_W / 2 - 1, -11.8, -5.5, -8.2) - rect(5.5, -11.8, ROOT_W / 2 + 1, -8.2)).extrude(t)
def spike(d, tip, barbs=False):
    """eight-sided, lies on a flat side; the point is a wedge between two upright faces, so nothing hangs in the air and the layers run along the spike"""
    k = d * (1 - 1 / math.sqrt(2)) / 1; c = d / (2 + math.sqrt(2)); sec = CS([[(-d / 2 + c, 0), (d / 2 - c, 0), (d / 2, c), (d / 2, d - c), (d / 2 - c, d), (-d / 2 + c, d), (-d / 2, d - c), (-d / 2, c)]])
    b = sec.extrude(LEN).rotate((90, 0, 0)).translate((0, LEN, 0)); plan = CS([[(-d / 2, 0), (d / 2, 0), (d / 2, LEN - tip), (.5, LEN), (-.5, LEN), (-d / 2, LEN - tip)]]); b = b ^ plan.extrude(d)
    if barbs:
        for i in range(4):
            y = LEN - 22 - 12 * i
            for s in (-1, 1): b = b + barb(s, y, d)
    return b + rootpiece(d)
def barb(s, y, d):
    """4 mm thick at the middle height, its underside slopes 45 degrees down to the spike"""
    z = d / 2; P = [(s * (d / 2 - 1), y, z), (s * (d / 2 - 1), y - 9, z - 5), (s * (d / 2 - 1), y - 9, z + 2), (s * 8, y - 9, z - 1), (s * 8, y - 9, z + 2)]; return M.hull_points(np.array(P))
def blade(w=26., t=4.4, tip=24.):
    p = CS([[(-10, 0), (10, 0), (w / 2, 6), (w / 2, LEN - tip), (1, LEN), (-1, LEN), (-w / 2, LEN - tip), (-w / 2, 6)]]); return p.extrude(t) + rootpiece(t)
def shim(t): return (rect(-ROOT_W / 2, 0, ROOT_W / 2, 19) - rect(-ROOT_W / 2 - 1, 8.2, -5.5, 11.8) - rect(5.5, 8.2, ROOT_W / 2 + 1, 11.8)).extrude(t)
def body():
    H = 90.; b = cyl(19.8, 25, H, n=128) + cyl(17.6, 0, 22.8, n=128) + cyl(17.6, 22.8, 25, 19.8, n=128) - cyl(18.2, 25, H + 1, n=128) - rect(-ROOT_W / 2 - .2, -SOCK / 2, ROOT_W / 2 + .2, SOCK / 2).extrude(20.2)
    for x in (-1, 1): b = b - M.cylinder(30, 1.35, 1.35, 24).rotate((0, 90, 0)).translate((0 if x > 0 else -30, 0, 10))
    for x in (-1, 1):                                       # ears with a 5 mm hole for the string, low and high, undersides at 45 degrees
        for z1 in (41., H):                                 # z1 = top of the ear. The low one starts 31 mm up, so it never hits the frame
            fin = CS([[(16.8, max(z1 - 10 - 19.2, 0)), (EAR + 4.6 - (0 if z1 > 40 else 10), z1 - 10 if z1 > 40 else 0), (EAR + 4.6, z1 - 10 if z1 > 40 else 10), (EAR + 4.6, z1), (16.8, z1)]]).extrude(10).rotate((90, 0, 0)).translate((0, 5, 0))
            keep = (CS.square((EAR - 16, 3.4), True).translate(((EAR + 16) / 2, 0)) + CS.circle(4.6, 48).translate((EAR, 0))).extrude(H + 2)
            e = (fin ^ keep) - cyl(2.5, -5, H + 5, n=32).translate((EAR, 0, 0)); b = b + (e if x > 0 else e.mirror((1, 0, 0)))
    return b - cyl(18.2, 25, H + 1, n=128)
def frame():
    """lies on the ground, strings tied at the two small holes; the spike goes through the window; bricks or pegs hold the two ends"""
    p = CS.square((190, 88), True).offset(-6).offset(6, m3.JoinType.Round, 2, 32) - CS.square((48, 72), True) - CS.square((60, 72), True).translate((60, 0)) - CS.square((60, 72), True).translate((-60, 0))
    for x in (-1, 1): p = p + CS.circle(6, 32).translate((x * EAR, 0)) - CS.circle(1.6, 24).translate((x * EAR, 0))
    return p.extrude(2.1)
def top_bar(): return (CS.square((76, 14), True).offset(-3).offset(3, m3.JoinType.Round, 2, 32) - CS.circle(2, 24).translate((EAR, 0)) - CS.circle(2, 24).translate((-EAR, 0)) - CS.circle(3, 32) - CS.circle(3, 32).translate((16, 0)) - CS.circle(3, 32).translate((-16, 0))).extrude(5)
PARTS = dict(spike_8=lambda: spike(8., 14.), spike_10=lambda: spike(10., 17.), spike_14=lambda: spike(14., 24.), spike_barbs=lambda: spike(10., 17., True), blade=blade, shim_8=lambda: shim(3.1), shim_10=lambda: shim(2.1), shim_blade=lambda: shim(4.9), body=body, frame=frame, top_bar=top_bar)
AT = [("frame", 110, 55), ("body", 60, 147), ("top_bar", 172, 117), ("spike_8", 128, 185), ("spike_10", 153, 185), ("spike_barbs", 178, 185), ("spike_14", 203, 185), ("blade", 231, 185)] + [("shim_8", 25, 185), ("shim_8b", 25, 209), ("shim_10", 50, 185), ("shim_10b", 50, 209), ("shim_blade", 75, 185), ("shim_bladeb", 75, 209)]
def slice_it(fn, brim=0):
    from tools.stage_kit import SLICE_CFG, MATERIAL
    cfg = dict(SLICE_CFG, **MATERIAL["PLA"]); cfg.update(perimeters=WALLS, fill_density=f"{FILL}%", fill_pattern="grid", layer_height=LAYER, support_material=0, brim_width=brim, brim_type="outer_only" if brim else "no_brim")
    with tempfile.TemporaryDirectory() as d:
        open(d + "/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n"); r = subprocess.run(["prusa-slicer", "-g", "--load", d + "/c.ini", "--dont-arrange", "--output", d + "/o.gcode", fn], capture_output=True, text=True, timeout=300); log = r.stdout + r.stderr
        assert os.path.exists(d + "/o.gcode"), log[-1500:]; g = open(d + "/o.gcode").read()
    w = re.search(r"(stability issues:.*?)\n\s*Consider", log, re.S)
    return dict(time=re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1), grams=max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", g)), supports="Support material" in g, warnings=[x.strip() for x in w.group(1).splitlines() if x.strip()] if w else [], errors=[x for x in log.splitlines() if re.search(r"error|empty layer|outside", x, re.I)])
FILE = "DROP_TEST_plate_PLA.3mf"
def main():
    from cleanmesh import write_3mf
    for x in os.listdir(HERE + '/stl'): os.remove(HERE + '/stl/' + x)
    P = {n: (lambda s: s.translate((0, 0, -s.bounding_box()[2])))(f()) for n, f in PARTS.items()}; o = dict(parts={}); put = {}
    for n, s in P.items(): pc.tm(s).export(f"{HERE}/stl/{n}.stl"); o["parts"][n] = dict(pc.one(s, LAYER), solid_g=round(s.volume() * 1.24e-3, 1)); print(n, o["parts"][n])
    for n, x, y in AT: q = P.get(n) or P[n[:-1]]; b = q.bounding_box(); put[n] = q.translate((x - (b[0] + b[3]) / 2, y - (b[1] + b[4]) / 2, 0))
    N = list(put); gaps = {(a, b): put[a].min_gap(put[b], 40) for i, a in enumerate(N) for b in N[:i]}; o["least_room_mm"] = round(min(gaps.values()), 1); print(min(gaps, key=gaps.get), o["least_room_mm"]); bb = np.array([s.bounding_box() for s in put.values()]); assert o["least_room_mm"] > 3 and bb[:, :2].min() > 5 and bb[:, 3:5].max() < 251
    fn = f"{HERE}/{FILE}"; write_3mf({n: pc.tm(s) for n, s in put.items()}, fn); o["slicer"] = slice_it(fn, 2); print(o["slicer"]); json.dump(o, open(f"{HERE}/checks.json", "w"), indent=1)
if __name__ == "__main__":
    main(); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "faster_print"))); from settings_inside import add; add(f"{HERE}/{FILE}", layer=.3, walls=4, infill=30, brim=2, sparse_infill_pattern="grid")      # last: every setting inside the file
