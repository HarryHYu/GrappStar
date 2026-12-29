"""Runs heads in sand. python run.py LIST.json [jobs]   LIST: [{name, shape, pose, soil, d, seed...}]  -> runs/*.csv"""
import json, os, sys, subprocess, math, numpy as np, trimesh as tm
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); J = lambda: json.load(open(H + "/stl/shapes.json"))
SOIL = dict(dry=dict(mu=.5, mur=.25, bond=0), moist=dict(mu=.5, mur=.25, bond=.13))
def R(roll, pitch, yaw):
    r, p, y = np.radians([roll, pitch, yaw]); X = np.array([[1, 0, 0], [0, np.cos(r), -np.sin(r)], [0, np.sin(r), np.cos(r)]]); Y = np.array([[np.cos(p), 0, np.sin(p)], [0, 1, 0], [-np.sin(p), 0, np.cos(p)]]); Z = np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1]]); return Z @ Y @ X
def top(bed):
    a = np.loadtxt(bed, skiprows=1); k = (np.abs(a[:, 0] - a[:, 0].max() / 2) < .3) & (np.abs(a[:, 1] - np.median(a[:, 1])) < .15); return float(np.quantile(a[k, 2] + a[k, 3], .993))
def rest(sh, roll, bite=True):
    """pitch at which the balance point lies lowest while the eye end and the lowest other point both touch the ground"""
    v = tm.load(f"{H}/stl/{sh}.stl").vertices * 1e-3; best = None; e = np.array(J()[sh]["eye"])
    for p in np.arange(-60, 60.1, .5):
        w = v @ R(roll, p, 0).T; z = w[:, 2].min(); ez = (R(roll, p, 0) @ e)[2]; s = -z      # height of the balance point when it touches
        if best is None or s < best[0]: best = (s, p)
    return best[1]
def bite(sh, roll):
    """working pose: the eye end and the points of the blades both touch the ground"""
    v = tm.load(f"{H}/stl/{sh}.stl").vertices * 1e-3; xe = J()[sh]["eye"][0]; a, b = v[v[:, 0] > xe - .004], v[v[:, 0] < xe - .03]; P = np.arange(-40, 60, .25); return float(P[np.argmin([abs((a @ R(roll, p, 0).T)[:, 2].min() - (b @ R(roll, p, 0).T)[:, 2].min()) for p in P])])
def case(c, G):
    q = J(); sh = c["shape"]; s = q[sh]; bed = c.get("bed", "bed8.txt"); zt = G[bed]; Ly = float(open(f"{H}/{bed}").readline().split()[2]); po = c.get("pose", "up"); B = []; v = tm.load(f"{H}/stl/{sh}.stl").vertices * 1e-3
    def lay(roll, x, y, pitch=None):
        p = (rest if c.get('thrown') else bite)(sh, roll) if pitch is None else pitch; z = zt - (v @ R(roll, p, 0).T)[:, 2].min() + .0003; return dict(x=x, y=y, z=z - c.get('deep', 0), roll=roll, pitch=p)
    if po == "drilled":      # (a) (b): already in the ground
        if sh.startswith("a_"): zb = 0.0; B = [dict(x=.22, y=Ly / 2, z=zt + .001 + s["com"][2], roll=0, pitch=0)]
        else: p = c.get("pitch", -20); e = R(0, p, 0) @ np.array(s["eye"]); B = [dict(x=.22, y=Ly / 2, z=zt + .012 - e[2], roll=0, pitch=p)]
    elif po == "pushed": B = [dict(x=.22, y=Ly / 2, z=zt - c.get("deep", .09), roll=0, pitch=c.get("pitch", 45))]
    elif po == "three": B = [lay(c.get("roll", 0), .20 + .10 * (k == 1), Ly / 2 + (k - 1) * .11) for k in range(3)]
    else: B = [lay(c.get("roll", 0), c.get('x', .22), Ly / 2, c.get("pitch"))]
    f = dict(k=3e5, dt=c.get("dt", 6e-5), beta=.3, pery=0, perx=0, mu_body=c.get("mu_body", .4), d=c.get("d", .008), T=2.6, travel=c.get("travel", .30), hv=c.get("hv", .25), rope=c.get("rope", 7), wait=.15, ahead=.25, behind=.16, every=.005, sdf=.0015, **{"in": bed}, bodies=len(B), out=f"runs/{c['name']}", **SOIL[c.get("soil", "dry")]); f.update(c.get("set", {}))
    if c.get("snap"): f["snap"] = c["snap"]
    for i, b in enumerate(B): f.update({f"b{i}_stl": f"stl/{sh}.stl", f"b{i}_mass": s["mass"], f"b{i}_inertia": ",".join("%.6g" % k for k in s["inertia"]), f"b{i}_eye": ",".join("%.6g" % k for k in s["eye"])}); f.update({f"b{i}_{k}": "%.6g" % x for k, x in b.items()})
    p = f"{H}/runs/{c['name']}.txt"; open(p, "w").write("\n".join(f"{k} {x}" for k, x in f.items())); return p
def one(a):
    c, G, th = a; p = case(c, G); r = subprocess.run([H + "/heads", p], cwd=H, env={**os.environ, "OMP_NUM_THREADS": str(th)}, capture_output=True, text=True); open(f"{H}/runs/{c['name']}.done", "w").write("1"); print(c["name"], "|", r.stdout.strip().replace("\n", " "), r.stderr[-200:], "|", summary(c["name"]), flush=True)
def summary(n):
    a = np.genfromtxt(f"{H}/runs/{n}.csv", delimiter=",", names=True); k = sum(q.startswith("line") for q in a.dtype.names); F = sum(a[f"line{i}"] for i in range(k)); x = sum(a[f"x{i}"] for i in range(k)) / k; z = sum(a[f"z{i}"] for i in range(k)) / k; w = np.ones(9) / 9; F = np.convolve(F, w, "same"); g = x - x[0]
    if len(a) < 20: return "short"
    q = lambda lo, hi: F[(g >= lo) & (g < hi)]; m = lambda b, f: float(f(b)) if len(b) else float("nan"); return dict(peak=round(float(F.max()), 1), at=round(float(g[F.argmax()]), 3), early=round(m(q(.005, .05), np.mean), 1), end=round(m(q(.20, .30), np.mean), 1), deeper_mm=round(float(z[0] - z[-10:].mean()) * 1e3, 1), pitch=round(float(a["pitch0"][-1]), 0), roll=round(float(a["roll0"][-1]), 0), way=round(float(g[-1]), 3))
if __name__ == "__main__":
    L = json.load(open(sys.argv[1])); jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 4; os.makedirs(H + "/runs", exist_ok=True); G = {b: top(f"{H}/{b}") for b in {c.get("bed", "bed8.txt") for c in L}}; print("ground", {k: round(v, 4) for k, v in G.items()}, flush=True)
    L = [c for c in L if c.get("again") or not os.path.exists(f"{H}/runs/{c['name']}.done")]
    with ThreadPoolExecutor(jobs) as X: list(X.map(one, [(c, G, max(1, 4 // jobs)) for c in L]))
