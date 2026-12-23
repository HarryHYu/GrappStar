"""Landings of team C's large scoop, same method as land_sim.py (hard ground, random spin, then a slow pull): as drawn with its horn,
with a weight at the eye, with my hoop instead of the horn. Needs their folder: ../../anchor_c or the variable ANCHOR_C.
python land_c.py throws seed what:friction[:middle] ...     what = horn, horn+16, hoop, hoop+16, none"""
import sys, os, importlib.util, math, numpy as np, trimesh, mujoco
C = os.environ.get("ANCHOR_C", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "anchor_c"))
sp = importlib.util.spec_from_file_location("cad_c", os.path.join(C, "cad.py")); cc = importlib.util.module_from_spec(sp); sp.loader.exec_module(cc)
from land_sim import trial; from shapely.geometry import box, LineString; from anchor_cad import P, hoop, RHO_CF
def model(what, mu, size="large"):
    """their frame: x to the nose, y up from the blade, z sideways -> mine: x to the rover, y sideways, z up"""
    p = cc.SIZES[size]; s = p["s"]; b, a, g, e = cc.assembled(p); T = trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]); flat = lambda q: np.array(q.exterior.coords)
    # their blade() has z sideways as second axis already (x, side, up); arm: x, up, thickness
    cut = 70.0*s; up = 45*s; horn = g.intersection(box(-50, up, cut, 400)); low = g.difference(box(-50, up, cut, 400)); pieces = []
    def slab(q): m = trimesh.creation.extrude_polygon(q, p["ta"]); m.apply_transform(T); m.apply_translation((0, p["ta"]/2, 0)); return m
    xs = [-60, 60*s, 110*s, 170*s, 400]
    armp = [slab(low.intersection(box(u, -60, v, 400)).convex_hull) for u, v in zip(xs, xs[1:]) if low.intersection(box(u, -60, v, 400)).area > 1]
    hornp = [slab(horn.convex_hull)] if horn.area > 1 else []
    M = [(b.volume*cc.RHO, b.center_mass, b.moment_inertia*cc.RHO)]; am = slab(low); M.append((am.volume*cc.RHO, am.center_mass, am.moment_inertia*cc.RHO)); parts = [b.convex_hull] + armp
    if what.startswith("horn"): h = slab(horn); M.append((h.volume*cc.RHO, h.center_mass, h.moment_inertia*cc.RHO)); parts += hornp
    if what.startswith("hoop"):
        h = hoop(P(hoop_w=150, hoop_h=115)); h.apply_transform(np.array([[0, 0, 1, 4.], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])); M.append((h.volume*RHO_CF, h.center_mass, h.moment_inertia*RHO_CF)); q = np.linspace(-76, 76, 9)
        for i in range(8):
            s = h.vertices[(h.vertices[:, 1] >= q[i]-2.5) & (h.vertices[:, 1] <= q[i+1]+2.5)]
            if len(s) > 4: parts.append(trimesh.convex.convex_hull(s))
    M.append((20.0*s**3, np.array([.86*p["L"], 0, 2.]), np.zeros((3, 3))))
    if "+" in what: M.append((float(what.split("+")[1]), np.array([e[0]-8, 0, e[1]-4]), np.zeros((3, 3))))
    m = sum(q[0] for q in M); c = sum(q[0]*np.asarray(q[1]) for q in M)/m; I = sum(q[2]+q[0]*(np.dot(q[1]-c, q[1]-c)*np.eye(3)-np.outer(q[1]-c, q[1]-c)) for q in M)*1e-9
    # turn so that the arm line is x (as in land_sim: "right way up" and the eye/point tests are the same)
    th = math.radians(p["ang"]); R = trimesh.transformations.rotation_matrix(th, [0, 1, 0]); r3 = R[:3, :3]
    for q in parts: q.apply_transform(R)
    c = r3@c; I = r3@I@r3.T; eye = r3@np.array([e[0], 0, e[1]]); tip = r3@np.array([p["L"], 0, -p["tc"]])
    ms = "".join(f'<mesh name="m{i}" scale=".001 .001 .001" vertex="{" ".join(f"{v:.3f}" for v in q.vertices.ravel())}"/>' for i, q in enumerate(parts))
    ge = "".join(f'<geom type="mesh" mesh="m{i}" friction="{mu} .005 .0005" mass="0" solref=".004 1" condim="4"/>' for i in range(len(parts)))
    return mujoco.MjModel.from_xml_string(f'''<mujoco><compiler balanceinertia="true"/><option timestep=".0005" integrator="implicitfast"/><asset>{ms}</asset><worldbody><geom type="plane" size="20 20 .1" friction="{mu} .005 .0005" solref=".004 1"/>
    <body name="a" pos="0 0 .5"><freejoint/><inertial pos="{c[0]/1e3} {c[1]/1e3} {c[2]/1e3}" mass="{m/1e3}" fullinertia="{I[0,0]} {I[1,1]} {I[2,2]} {I[0,1]} {I[0,2]} {I[1,2]}"/>{ge}
    <site name="eye" pos="{eye[0]/1e3} 0 {eye[2]/1e3}"/><site name="tip" pos="{tip[0]/1e3} 0 {tip[2]/1e3}"/></body></worldbody></mujoco>'''), m, parts
if __name__ == "__main__":
    for spec in sys.argv[3:]:
        w, mu, *sz = spec.split(":"); sz = sz[0] if sz else "large"; m, g, _ = model(w, float(mu), sz); rng = np.random.default_rng(int(sys.argv[2])); r = np.array([trial(m, rng) for _ in range(int(sys.argv[1]))]); k = r[:, 0] > 0
        print(f"team C {sz:6} {w:8} {g:4.0f} g friction {mu}: lands right way up {np.mean(r[:,1]>.3)*100:3.0f} %, stands on nose and eye within 45 cm {np.mean(k)*100:3.0f} % (n={len(r)}), others end at {dict(zip(*[x.tolist() for x in np.unique(np.round(r[~k,2],1), return_counts=True)]))}", flush=True)
