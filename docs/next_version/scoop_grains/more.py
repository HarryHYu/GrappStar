"""Pushing down again: other packings, a finer picture of the plate, a deeper and a wider box, the tilted bed. python more.py seeds|fine|deep|wide|tilt"""
from run import *; from validate import A, BB, TT, k
from concurrent.futures import ThreadPoolExecutor
def down(n, b, Lx, Ly, v=.1, far=.0584, **m):
    a = grains(b); top = np.percentile(a[:, 2], 99.5) + .0016; vf = (np.pi / 6 * 8 * a[:, 3] ** 3).sum() / (Lx * Ly * top); r = go(n, **{"in": b}, Lx=Lx, Ly=Ly, pery=1, perx=1, mu=.1, mur=0, mu_body=.27, k=k, dt=step(.0032 * .94, k), every=.01, stl=plate("p0", A, BB, TT), bx=Lx / 2, bz=top + TT / 2e3 + .001, vz=-v, T=far / v, out=n, **m); z = (top - (r["z"] - TT / 2e3)) * 100; q = (z > 2.5) & (z < 5.6); s = (r["Fz"][q] / (A * BB / 100) / z[q]).mean(); print(f"{n}: {len(a)} balls, packed {vf:.3f}, down {s:.3f}, measured 0.293", flush=True); return s
B = lambda n, seed, Lx=.12, Ly=.13, H=.10, solid=.63, mu0=.02: bed(n, .0032, Lx, Ly, H, solid, mu0, seed=seed, spread=.06, k=k)
def seed(s): return down(f"seed_{s}", B(f"cp3.2_{s}", s), .12, .13)
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "seeds":
        os.environ["OMP_NUM_THREADS"] = "1"
        with ThreadPoolExecutor(4) as ex: S = list(ex.map(seed, (2, 3, 4, 5))); print("four packings:", " ".join(f"{x:.3f}" for x in S), f"spread {100*np.std(S, ddof=1)/np.mean(S):.0f} %")
    if w == "fine": down("fine", "bed_cp3.2_1.txt", .12, .13, sdf=.0005)
    if w == "deep": down("deep", B("deep", 1, H=.15), .12, .13)                                                   # 15 cm deep as in the experiment
    if w == "wide":                                                                                                # four finished beds side by side: 24 x 26 cm
        a = grains(tile("bed_cp3.2_1.txt", "wide2.txt", 2, .12, .13)); b = np.vstack([a, a + [0, .13, 0, 0]]); np.savetxt(f"{DEM}/wide4.txt", b, fmt="%.6g", header=f"{len(b)} .24 .26", comments=""); down("wide", "wide4.txt", .24, .26)
    if w == "tilt":
        os.environ["OMP_NUM_THREADS"] = "1"; from repose import angle; s = angle(.1, 0, solid=.63, mu0=.02); print(f"tilted, friction 0.10, closely packed: runs from {s[0]:.1f}, slows down again below {s[1]:.1f} degrees")
