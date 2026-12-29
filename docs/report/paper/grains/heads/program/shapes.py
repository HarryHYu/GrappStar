"""The anchor heads as solids, all scaled to the same weight. Body axes: x towards the pull, z up, y sideways; millimetres. python shapes.py -> stl/*.stl + shapes.json (weight, balance point, inertia, eye)"""
import json, os, sys, numpy as np, trimesh as tm
from trimesh.transformations import rotation_matrix as RM
RHO = 1.24e-3; GOAL = 80.0; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl"); os.makedirs(OUT, exist_ok=True)      # g per mm3 (PLA, full), g
def rot(m, ax, deg, at=(0, 0, 0)): m = m.copy(); m.apply_transform(RM(np.radians(deg), ax, at)); return m
def box(a, b, c, at=(0, 0, 0)): m = tm.creation.box((a, b, c)); m.apply_translation(at); return m
def rod(p, q, r, n=14): return tm.creation.cylinder(radius=r, segment=(p, q), sections=n)
def plate(poly, t):
    """flat outline in x, y with thickness t round z = 0 (convex)"""
    P = np.array(poly, float); return tm.convex.convex_hull(np.vstack([np.c_[P, np.full(len(P), -t / 2)], np.c_[P, np.full(len(P), t / 2)]]))
def join(*m): return tm.boolean.union(list(m), engine="manifold")
def screw(L, core, D, pitch, t, a=0.0, b=None, n=28):
    """a shaft along -z from 0 with a helical blade of outside diameter D between the depths a and b, point at the end"""
    b = L if b is None else b; s = tm.creation.cylinder(radius=core / 2, height=L, sections=16); s.apply_translation((0, 0, -L / 2)); p = tm.creation.cone(radius=core / 2, height=core, sections=16); p.apply_transform(RM(np.pi, (1, 0, 0))); p.apply_translation((0, 0, -L)); q = []; k = int((b - a) / pitch * n); an = 2 * np.pi / n
    for i in range(k):
        v = []
        for j in (0, 1): w = an * (i + j * 1.04); z = -a - pitch * (i + j * 1.04) / n; v += [(r * np.cos(w), r * np.sin(w), z + h) for r in (core * .35, D / 2) for h in (-t / 2, t / 2)]
        q.append(tm.convex.convex_hull(np.array(v)))
    return join(s, p, *q)
def scoop(ang=30, L=105, W=100, t=3.0, arm=165, ah=12, aw=9, rear=.2, nose=.15, back=22, keel=0, side=0, eye_up=0):
    """a blade that points down and forward under a straight arm. ang: between blade and arm. Outline: broad at the rear, narrow at the nose. side: height of low side walls"""
    b = plate([(-back, -W / 2), (-back + rear * L, -W / 2), (L - back, -W * nose / 2), (L - back, W * nose / 2), (-back + rear * L, W / 2), (-back, W / 2)], t); parts = [rot(b, (0, 1, 0), ang)]
    if side: parts += [rot(box(rear * L + 25, 3, side, (-back + (rear * L + 25) / 2, s * (W / 2 - 1.5), side / 2)), (0, 1, 0), ang) for s in (1, -1)]
    if keel: parts.append(rot(box(L * .7, 3, keel, (L * .30, 0, -keel / 2)), (0, 1, 0), ang))
    parts.append(tm.convex.convex_hull(np.vstack([box(1, aw, ah, (-4, 0, 0)).vertices, box(1, aw * .8, ah * .6, (arm, 0, eye_up)).vertices]))); return join(*parts), (arm, 0, eye_up)
def dart(L=61, D=16, lean=40, gap=60):
    """(a) the present dart, simple: body box on the ground, two screws that point down and towards the pull, 46 mm deep; thread as on the drawing: 16 mm outside"""
    s = [rot(screw(L, 8, D, 9, 2.0, 6), (0, 1, 0), -lean + 0) for _ in (0, 1)]; [m.apply_translation((-45, y, 0)) for m, y in zip(s, (gap / 2, -gap / 2))]; return tm.util.concatenate([box(150, 44, 26, (0, 0, 13)), rod((-45, -gap / 2 - 4, 4), (-45, gap / 2 + 4, 4), 5)] + s), (75, 0, 13)
def big_screw(L=165, core=13, D=70, pitch=24, t=4.5, low=36): m = screw(L, core, D, pitch, t, L - low, L - 6); return join(m, rod((0, -10, 0), (0, 10, 0), 6)), (0, 0, 0)
def toggle(L=130, W=62, t=6.0, up=28):
    """(d) a long plate, the line fixed in its middle on a short web on one face (+z)"""
    p = plate([(-L / 2, -W / 2), (L / 2 - 18, -W / 2), (L / 2, -W * .2), (L / 2, W * .2), (L / 2 - 18, W / 2), (-L / 2, W / 2)], t); w = tm.convex.convex_hull(np.vstack([box(50, 5, 1, (0, 0, t / 2)).vertices, box(10, 5, 1, (6, 0, up)).vertices])); return join(p, w), (6, 0, up)
def bring(make, goal=GOAL, mass=None, **k):
    """scales the thicknesses' solid evenly in all directions until it weighs the goal"""
    m, eye = make(**k); s = 1.0
    if mass is None: s = (goal / (abs(m.volume) * RHO)) ** (1 / 3); m.apply_scale(s); mass = goal
    return m, np.array(eye) * s, mass, s
def save(name, m, eye, mass, s):
    m = m.copy(); c = m.center_mass; I = m.moment_inertia * (mass / abs(m.volume)); m.apply_translation(-c); m.export(f"{OUT}/{name}.stl"); lo, hi = m.bounds; return dict(mass=mass * 1e-3, eye=((eye - c) * 1e-3).tolist(), inertia=(I * 1e-9).ravel().tolist(), com=(c * 1e-3).tolist(), size=[round(float(q), 1) for q in hi - lo], scale=round(float(s), 3), low=float(lo[2]) * 1e-3, solid=bool(m.is_volume))
SET = dict(a_dart=(dart, dict(mass=80.0)), b_screw=(big_screw, {}), c_scoop=(scoop, {}), d_toggle=(toggle, {}), e_claw=(scoop, dict(goal=GOAL / 3)))
if __name__ == "__main__":
    J = {n: save(n, *bring(f, **k)) for n, (f, k) in SET.items()}; json.dump(J, open(os.path.join(OUT, "shapes.json"), "w"), indent=1)
    for n, q in J.items(): print(n, q["mass"], "size", q["size"], "scale", q["scale"], "solid", q["solid"], "eye", np.round(np.array(q["eye"]) * 1e3).tolist())
