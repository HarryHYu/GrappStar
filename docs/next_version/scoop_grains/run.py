"""Helpers: write a config, run grains, keep what is done. Work files stay in DEM (not in git)."""
import os, subprocess, numpy as np, trimesh, sys
DEM = os.environ.get("DEM", "/tmp/claude-0/s/126527160113/scratchpad/dem"); EXE = os.environ.get("GRAINS", DEM + "/../grains"); os.makedirs(DEM, exist_ok=True)
def go(name, keep=True, **k):
    """runs once; a finished run is not repeated"""
    p = f"{DEM}/{name}"; txt = "".join(f"{a} {b}\n" for a, b in k.items())
    if keep and os.path.exists(p + ".done") and open(p + ".cfg").read() == txt: return read(name)
    open(p + ".cfg", "w").write(txt); r = subprocess.run([EXE, p + ".cfg", ], capture_output=True, text=True, cwd=DEM); print(name, r.stdout.strip().replace("\n", " | ")[-260:], r.stderr[-200:], flush=True)
    if r.returncode: raise SystemExit(f"{name} stopped with {r.returncode}")
    open(p + ".done", "w").write(r.stdout); return read(name)
def read(name): return np.genfromtxt(f"{DEM}/{name}.csv", delimiter=",", names=True)
def grains(f): return np.loadtxt(f"{DEM}/{f}", skiprows=1)
def bed(name, d, Lx, Ly, H, solid, mu0, perx=1, k=6e6, seed=1, rho=2600, spread=.1):
    """settle a block. mu0 small = dense, large = loose"""
    dt = step(d * (1 - spread), k, rho); go("bed_" + name, d=d, spread=spread, Lx=Lx, Ly=Ly, H=H, solid=solid, perx=perx, pery=1, mu=mu0, mur=0 if mu0 < .2 else .1, k=k, rho=rho, seed=seed, dt=dt, T=.5, visc=3, quiet=1e-6, every=.01, out=f"bed_{name}", save=f"bed_{name}.txt"); return f"bed_{name}.txt"
def step(d, k, rho=2600): return float("%.2g" % (np.pi * np.sqrt(rho * np.pi / 6 * d ** 3 / 2 / (k * d)) / 13))
def tile(src, dst, n, Lx, Ly):
    a = grains(src); b = np.vstack([a + [i * Lx, 0, 0, 0] for i in range(n)]); open(f"{DEM}/{dst}", "w").write(f"{len(b)} {n*Lx} {Ly}\n"); 
    with open(f"{DEM}/{dst}", "ab") as f: np.savetxt(f, b, fmt="%.6g")
    return dst
def plate(name, a, b, t, ang=0.):
    """plate a (along x) x b (y) x t (z) mm, turned by ang degrees about y: + = leading (+x) edge up"""
    m = trimesh.creation.box((a, b, t)); m.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(ang), [0, 1, 0])); m.export(f"{DEM}/{name}.stl"); return f"{DEM}/{name}.stl"
