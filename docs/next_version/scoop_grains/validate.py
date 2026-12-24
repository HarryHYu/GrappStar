"""Validation 1: plate 38.1 x 25.4 x 6.4 mm in 3.2 mm glass balls, packed closely (0.63), against measured forces: Li, Zhang, Goldman 2013, data table S5 (N/cm3 = stress for each cm of depth).
python validate.py NAME mu mur [mu_plate] [d in mm] [norot]"""
from run import *
MEAS = {"down": (.293, 0), "drag upright": (.006, .069), "drag 30 nose up": (.099, .073), "drag 30 nose down": (-.022, .033)}
A, BB, TT = 38.1, 25.4, 6.4; k = 4e6; Lx, Ly, H, Z = .12, .13, .10, .0508
def all_(tag, mu, mr, mp=.3, d=.0032, v=.1, seed=1, **more):
    dt = step(d * .94, k); b = bed(f"cp{d*1e3:.1f}_{seed}", d, Lx, Ly, H, .63, .02, seed=seed, spread=.06, k=k); a = grains(b); top = np.percentile(a[:, 2], 99.5) + d / 2; vf = (np.pi / 6 * 8 * a[:, 3] ** 3).sum() / (Lx * Ly * top); t2 = tile(b, f"cp2{d*1e3:.1f}_{seed}.txt", 2, Lx, Ly); print(f"{tag}: grains {len(a)}, solid {vf:.3f}, top {top*1e3:.0f} mm", flush=True); out = {}
    base = dict(Ly=Ly, pery=1, perx=1, mu=mu, mur=mr, mu_body=mp, k=k, dt=dt, every=.01, **more)
    n = f"{tag}_down"; r = go(n, **{"in": b}, Lx=Lx, **base, stl=plate("p0", A, BB, TT), bx=Lx / 2, bz=top + TT / 2e3 + .001, vz=-v, T=.066 / v, out=n); z = (top - (r["z"] - TT / 2e3)) * 100; q = (z > 2.5) & (z < 5.6); F = np.polyfit(z[q], r["Fz"][q] / (A * BB / 100), 1); out["down"] = (float((r["Fz"][q] / (A * BB / 100) / z[q]).mean()), 0.)
    print(f"  down: {out['down'][0]:.3f} N/cm3 (slope alone {F[0]:.3f}), measured 0.293", flush=True)
    for nm, ang in (("drag upright", 90), ("drag 30 nose up", 30), ("drag 30 nose down", -30)):
        n = f"{tag}_{ang}"; r = go(n, **{"in": f"cp2{d*1e3:.1f}_{seed}.txt"}, Lx=2 * Lx, **base, stl=plate(f"p{ang}", A, BB, TT, ang), carve=1, bx=.05, bz=top - Z, vx=v, T=.075 / v, ahead=.09, behind=.06, out=n); s = (r["x"] - .05) * 100; q = s > 3.5; f = A * BB / 100 * Z * 100; out[nm] = (float(r["Fz"][q].mean() / f), float(-r["Fx"][q].mean() / f))
        print(f"  {nm}: up {out[nm][0]:+.3f} back {out[nm][1]:.3f}, measured {MEAS[nm][0]:+.3f} and {MEAS[nm][1]:.3f}", flush=True)
    return out
if __name__ == "__main__": a = sys.argv; all_(a[1], float(a[2]), float(a[3]), float(a[4]) if len(a) > 4 else .3, float(a[5]) / 1e3 if len(a) > 5 else .0032, **({"norot": 1} if "norot" in a else {}))
