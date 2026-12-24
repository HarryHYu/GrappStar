"""SHOW_IT: the finished plastic dart (kedge/out37, no motors, no battery) in a stranger's hand. What gives way first, at how much? python show_it.py > show_it.txt
Shapes MEASURED in the drawing. Strength GUESSED: PLA 40 N/mm2 along the lines, 15 across the layers (the dart team's own values, kedge/phys37, round11/checks). Hand sums: bending = force x lever / section."""
import json, math, os, sys
import manifold3d as m3, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(H, "..", "..", "..", "kedge", "out37"); PP = {p["name"]: p for p in json.load(open(K + "/parts.json"))["parts"]}
ALONG, ACROSS, E, RHO = 40., 15., 3300., 1.24e-3
def raw(n): z = np.load(f"{K}/{n}.npz"); return np.asarray(z["v"], float), np.asarray(z["f"], np.int64)
def world(n):
    v, f = raw(n); at, q = np.zeros(3), PP[n]
    while q: at += np.array(q["pos"], float); q = PP.get(q.get("parent"))
    return v + at, f
def M(n): v, f = world(n); return m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
def section(s, ax, at):
    """area and the smaller bending section (I / farthest edge) of a cut across an axis"""
    r = {0: (0, 90, 0), 1: (90, 0, 0), 2: (0, 0, 0)}[ax]; s = s.rotate(r); z = {0: -at, 1: at, 2: at}[ax]; P = [np.asarray(p) for p in s.slice(z).to_polygons()]
    if not P: return 0., 0.
    A = Sx = Sy = Ix = Iy = 0.
    for p in P:
        x, y = p[:, 0], p[:, 1]; x1, y1 = np.roll(x, -1), np.roll(y, -1); c = x * y1 - x1 * y; A += c.sum() / 2; Sx += ((y + y1) * c).sum() / 6; Sy += ((x + x1) * c).sum() / 6; Ix += ((y * y + y * y1 + y1 * y1) * c).sum() / 12; Iy += ((x * x + x * x1 + x1 * x1) * c).sum() / 12
    cx, cy = Sy / A, Sx / A; q = np.vstack(P); return A, min((Ix - A * cy * cy) / np.abs(q[:, 1] - cy).max(), (Iy - A * cx * cx) / np.abs(q[:, 0] - cx).max())
if __name__ == "__main__":
    PR = [n for n in PP if PP[n].get("printable") and n not in ("cell_pad_1", "cell_pad_2")]; g = {n: M(n).volume() * RHO for n in PR}; m = sum(g.values()); print(f"weight of the printed pieces with the soft nose: {m:.0f} g"); print("  ", {k: round(v, 1) for k, v in sorted(g.items(), key=lambda a: -a[1])[:8]})
    a = M("drill_leg_L_auger"); arm = M("drill_leg_L"); b, c = a.bounding_box(), arm.bounding_box(); print("drill box", np.round(b, 1), "arm box", np.round(c, 1)); piv = PP["drill_leg_L"]["pos"]; print("arm turns about", piv, PP["drill_leg_L"].get("axis"))
    tip, root = (b[3], b[0]) if abs(b[3] - piv[0]) > abs(b[0] - piv[0]) else (b[0], b[3]); L = abs(tip - piv[0]); print(f"DRILL: tip {L:.0f} mm from the pivot")
    print("  bent sideways by a finger at the tip (layers across the drill, 15 N/mm2):"); w = []
    for d in (3, 5, 8, 12, 20, 30, 40, 50, 60, 70):
        A, W = section(a, 0, tip - math.copysign(d, tip - root)); w.append((ACROSS * W / d, d, A)); print(f"    {d:3d} mm from the tip: {A:5.1f} mm2, section {W:6.1f} mm3, breaks at {ACROSS * W / d:5.1f} N")
    r, t = 9.05, .61; W = math.pi * r * r * t; l = abs(tip - root) - 8; print(f"  thin sleeve over the paperclip: ring r {r}, wall {t}: section {W:.0f} mm3, {l:.0f} mm from the tip: {ACROSS * W / l:.0f} N, with the notch of the groove (factor 1.5 to 2, GUESSED) {ACROSS * W / l / 2:.0f} to {ACROSS * W / l / 1.5:.0f} N")
    sN = 198 * ALONG / 28.9; print(f"  arm pushed on past its stop: stop horn reaches {ALONG:.0f} N/mm2 at {sN:.0f} N on the stop, 14.6 mm from the pivot: {sN * 14.62 / L:.0f} N at the tip")
    s = M("righting_leg"); b = s.bounding_box(); p = PP["righting_leg"]["pos"]; print("LEG box", np.round(b, 1), "turns about", p); far = b[3]; w = []
    for x in np.arange(p[0] + 8, far - 4, 2.):
        A, W = section(s, 0, float(x)); w.append((ALONG * W / (far - x), x, A, W))
    for q in sorted(w)[:4]: print(f"  cut at {q[1] - p[0]:.0f} mm from the hinge: {q[2]:.1f} mm2, {q[3]:.1f} mm3: held at the hinge stop, pushed at the wide end: {q[0]:.1f} N")
    h, v = 1.0, math.sqrt(2 * 9.81); e = m * 1e-3 * 9.81 * h; print(f"FALL 1 m: {v:.1f} m/s, {e:.2f} J with {m:.0f} g")
    for n, stop in (("soft nose, 5 mm of give (G)", 5.), ("edge of the body, 1 mm of give (G)", 1.), ("on a folded towel, 15 mm of give (G)", 15.)): print(f"  {n}: about {2 * e / stop * 1000:.0f} N at the peak")
    vol = lambda n: M(n).volume(); u = ALONG ** 2 / 2 / E; print(f"  bending can hold at most {u * 1000:.0f} mJ per cm3 / 9 of the volume (bar with one end held): leg {u * vol('righting_leg') / 9:.0f} mJ, one drill {ACROSS ** 2 / 2 / E * vol('drill_leg_L_auger') / 9:.0f} mJ of the {e * 1000:.0f} mJ")
    print("ROPE POST in PLA 93 N (attack_dart11/evidence/loads.py), the sheets allow 40 N")
