"""The published plough (Schepelmann and others, ICRA 2025), rebuilt as far as the paper allows. python plough.py [width_mm] [angle]
From the text: 250 g in all, 36 cm long in all, rod 6.4 mm aluminium, blade 22 degrees to the rod, weighted tip. Read off their figure 2 to scale: blade about 150 mm long, front point below the rod about 6 cm, a keel (V) about 3.5 cm deep. GUESSED: the width (100 mm; not seen in the figure), the thickness, where the weight sits."""
import sys, json, numpy as np, trimesh as tm
from shapes import *
def plough(W=100., ang=22., L=150., keel=32., t=4.0, total=360.):
    # blade frame: u forwards along the keel (0 = rear), v sideways, h up. Two wings that rise from the keel; pointed in front
    def wing(s): o = [(0, 0, 0), (L, 0, 0), (0, s * W / 2, keel), (.45 * L, s * W / 2, keel), (L * .97, s * 3, 4)]; P = np.array(o, float); return tm.convex.convex_hull(np.vstack([P, P + [0, 0, t]]))
    blade = [wing(1), wing(-1)]; T = RM(np.radians(ang), (0, 1, 0)); [b.apply_transform(T) for b in blade]; rear = -total      # eye at x = 0; the keel starts at the rear end on the line of the rod
    [b.apply_translation((rear, 0, 0)) for b in blade]; r = rod((rear + 120, 0, 0), (0, 0, 0), 3.2, 12); m = np.array([rear + 65 * np.cos(np.radians(ang)), 0, -65 * np.sin(np.radians(ang))]); br = tm.convex.convex_hull(np.vstack([box(60, 5, 4, tuple(m + [0, 0, 6])).vertices, box(40, 5, 8, (rear + 115, 0, 0)).vertices]))
    solid = join(*blade, r, br); tip = np.array([rear + 125 * np.cos(np.radians(ang)), 0, -125 * np.sin(np.radians(ang)) + 7]); lump = box(34, 12, 12); lump.apply_transform(T); lump.apply_translation(tip); solid = join(solid, lump)
    parts = [(b, 1.14e-3 * abs(b.volume)) for b in blade] + [(r, 2.7e-3 * abs(r.volume)), (br, 4.0e-3 * abs(br.volume))]; rest = 250. - sum(q for _, q in parts); parts.append((lump, rest)); M = sum(q for _, q in parts); c = sum(p.center_mass * q for p, q in parts) / M; I = np.zeros((3, 3))
    for p, q in parts: d = p.center_mass - c; I += p.moment_inertia * q / abs(p.volume) + q * ((d @ d) * np.eye(3) - np.outer(d, d))
    print("weights, g:", [round(q) for _, q in parts], "balance point behind the eye", c.round(1)); return solid, c, I, M
def put(name, **k):
    m, c, I, M = plough(**k); m.apply_translation(-c); m.export(f"{OUT}/{name}.stl"); J = json.load(open(OUT + "/shapes.json")); lo, hi = m.bounds; J[name] = dict(mass=M * 1e-3, eye=(-c * 1e-3).tolist(), inertia=(I * 1e-9).ravel().tolist(), com=(c * 1e-3).tolist(), size=[round(float(q), 1) for q in hi - lo], scale=1.0, low=float(lo[2]) * 1e-3, solid=bool(m.is_volume)); json.dump(J, open(OUT + "/shapes.json", "w"), indent=1); print(name, J[name]["size"], "solid", J[name]["solid"])
if __name__ == "__main__": put("r_plough"); put("r_plough_narrow", W=75.); put("r_plough_wide", W=130.)
