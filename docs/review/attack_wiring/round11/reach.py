"""Can the soldering iron reach each joint of the dart, with the parts that are there at that step? -> reach.json
python reach.py KEDGE_DIR OUT       (e.g. .../kedge out39; needs trimesh, manifold3d)
Iron: point 0.8 wide, cone to 6 mm at 18 mm, barrel 6 mm to 45, handle 20 mm to 120. 146 directions over the pad's side, at most 75 deg from straight up. "free" = the
iron touches nothing but the board it solders. A second hand needs its own free way: two free directions at least 50 deg apart. Wires that already lie there are NOT modelled."""
import sys, os, json, math, re, numpy as np, manifold3d as m3, trimesh
KD, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.chdir(KD); J = json.load(open(f"{OUT}/parts.json")); PP = {p["name"]: p for p in J["parts"]}
src = open("wires37.py").read(); src = src[src.index("X = {k:"):src.index("# wire number -> its pads")]; P = J["P"]; exec(src); PAD = {k: np.array(v, float) for k, v in PAD.items()}
BOX = m3.Manifold.cube((180, 90, 80)).translate((10, -45, -30))
def part(n):
    z = np.load(f"{OUT}/{n}.npz"); v = np.asarray(z["v"], float); q = PP[n]
    while True:
        v = v + np.array(q["pos"], float)
        if not q.get("parent"): break
        q = PP[q["parent"]]
    t = trimesh.Trimesh(v, z["f"], process=True); L = []
    for c in t.split(only_watertight=False):
        M = m3.Manifold(m3.Mesh(c.vertices.astype(np.float32), c.faces.astype(np.uint32)))
        if M.status() == m3.Error.NoError and M.volume() > 0: L.append(M)
    return m3.Manifold.batch_boolean(L, m3.OpType.Add).simplify(.05) if L else m3.Manifold()
D1 = ["deck", "vtx", "ina219", "bno085"]; D2 = ["deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao"]
FR = ["frame", "bms_2s", "cell_1", "cell_2", "cell_pad_1", "cell_pad_2", "capacitor", "jst_loop", "jst_charge", "n20_leg", "leg_carrier", "n20_deploy", "contact_bridge"]
ARMS = [n for n in PP if re.match(r"drill_leg_[LR](_auger|_motor)?$", n)] + ["cap_L", "cap_R", "coupler_L", "coupler_R"]
STATE = dict(lower=D1, upper=D1 + D2, last=D1 + D2 + FR, drills2=D1 + D2 + FR + ARMS)      # the lid, the covers and the leg are not on yet; drills2 is also the state for a repair with those off
JOB = dict(lower=[k for k in PAD if k.split("_")[0] in ("ina", "bno", "vtx")], upper=[k for k in PAD if re.match(r"(mp|drv\d|x)_", k)],
           last=["mp_inp", "mp_inm", "drv1_a1", "drv1_a2", "drv1_b1", "drv1_b2", "x_5v", "x_gnd"], drills2=[k for k in PAD if re.match(r"(mp|drv\d|x)_", k)])
OWN = lambda k: {"ina": "ina219", "bno": "bno085", "vtx": "vtx", "mp": "mp1584", "drv1": "drv8833_1", "drv2": "drv8833_2", "x": "xiao"}[k.split("_")[0]]
def cone(r1, r2, a, b): return m3.Manifold.cylinder(b - a, r1, r2, 16).translate((0, 0, a))
IRON = cone(.4, 3, .6, 18) + cone(3, 3, 18, 45) + cone(10, 10, 45, 120)
DIRS = [np.array((math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t))) for t in np.radians((0, 15, 30, 45, 60, 75)) for f in np.linspace(0, 2 * math.pi, 1 if t == 0 else 29, endpoint=False)]
def aim(d):
    x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); return np.c_[x, np.cross(d, x), d]
AIMED = [IRON.transform(np.c_[aim(d), np.zeros(3)].tolist()) for d in DIRS]
if __name__ == "__main__":
    M = {n: part(n) for n in {n for L in STATE.values() for n in L}}; SOFT = {n: M[n] for n in ("cell_1", "cell_2", "cell_pad_1", "cell_pad_2")}; R = {}
    for st, names in STATE.items():
        for own in sorted({OWN(k) for k in JOB[st]}):
            ob = m3.Manifold.batch_boolean([M[n] for n in names if n != own], m3.OpType.Add); board = M[own]
            for k in [k for k in JOB[st] if OWN(k) == own]:
                p = PAD[k]; free = [d for d, I in zip(DIRS, AIMED) if (I.translate(p.tolist()) ^ ob).volume() < .05]
                two = max((math.degrees(math.acos(np.clip(a @ b, -1, 1))) for a in free for b in free), default=0)
                nb = sorted((round(float(np.linalg.norm(p - q)), 2), n) for n, q in PAD.items() if n != k and OWN(k) == (OWN(n) if re.match(r"(ina|bno|vtx|mp|drv\d|x)_", n) else None))[:1]
                s = m3.Manifold.sphere(.3, 12).translate(p.tolist()); hot = min(((round(s.min_gap(m, 30) + .3, 1), n) for n, m in SOFT.items()), default=None) if st in ("last", "drills2") else None
                R[f"{st} {k}"] = dict(free=len(free), of=len(DIRS), apart=round(two), next_pad_mm=nb[0] if nb else None, nearest_cell_or_clamp=hot)
    json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/reach.json", "w"), indent=1)
    for k, r in R.items():
        if r["free"] < 60 or r["apart"] < 60 or k.startswith("last"): print(k, r)
    print(len(R), "joints; worst", min((r["free"], k) for k, r in R.items()))
