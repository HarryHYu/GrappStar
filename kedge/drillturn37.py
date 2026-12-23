"""Does a drill touch the body while its arm swings out? The other checks move the arm but never turn the drill; its thread is not round, so it has to be turned.
.venv/bin/python drillturn37.py OUT [--filed]      18 turns x 0..13 degrees (after that the point is clear of the body), both sides. Exit 1 if anything touches.
--filed: the body with its two rear corners filed to a slope, as KEDGE_v37_after_the_print.pdf shows it (3 mm at the front edge, running out over 7 mm)."""
import sys
import numpy as np, manifold3d as m3
OUT, FILED = sys.argv[1], "--filed" in sys.argv
def man(n): z = np.load(f"{OUT}/{n}.npz"); return m3.Manifold(m3.Mesh(vert_properties=np.asarray(z["v"], np.float32), tri_verts=np.asarray(z["f"], np.uint32)))
def slope(s, d=3.0, L=7.0, x0=146.0):
    p = [[x0 - 6, 21.0 - d], [x0, 21.0 - d], [x0 + L, 21.0], [x0 + L, 24], [x0 - 6, 24]]
    return m3.Manifold.extrude(m3.CrossSection([p if s > 0 else [[a, -b] for a, b in p][::-1]]), 13).translate((0, 0, -4))
zone = m3.Manifold.cube((22, 60, 40)).translate((134, -30, -15))                 # only the rear end can be reached by the point
P = {n: man(n) ^ zone for n in ("frame", "cover_belly", "cover_top", "tail_plate")}
if FILED: P["frame"] = P["frame"] - slope(1) - slope(-1)
bad = 0
for s, y in (("L", 23.0), ("R", -23.0)):
    A = man(f"drill_leg_{s}_auger"); hit = 0; worst = (0.0, "", 0, 0)
    for turn in range(0, 360, 20):
        t = False
        for dep in range(0, 14):
            a = A.rotate((turn, 0, 0)).rotate((0, dep, 0)).translate((50, y, 11))
            for n, f in P.items():
                v = (a ^ f).volume()
                if v > 0.02: t = True; worst = max(worst, (round(v, 2), n, turn, dep))
        hit += t
    print(f"{s}: touches in {hit} of 18 turns" + (f"; worst {worst[0]} mm3 on {worst[1]}, drill turned {worst[2]}, arm {worst[3]} degrees out" if hit else "")); bad += hit
sys.exit(1 if bad else 0)
