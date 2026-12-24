"""One drill by hand, pulled where it stopped: what to expect, and does the plastic hold? Writes pull.json. Run: python pull.py > pull.txt (about a minute)
Hold: one drill as a short stick that may turn over (kedge/soil/stick.py x 1.1, thread 0.85, checked with 44 cases of others), upright depth = depth along the drill x sin 45, cord 6 mm above the ground, top 0 to 20 mm loose (GUESSED).
Depth: ../turning (150 g, 45 degrees, 40 turns), same drawn soil. Strength: real cross sections of the printed drill."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../turning"), os.path.join(HERE, "../../../../kedge/soil")]
import turned as t, life, numpy as np, math, json, trimesh
from turned import *
from expect import draws
from stick import press, _p
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(HERE, "../../../../kedge/out37/"); DEEP = (10, 20, 30, 50, 60); S45 = math.sin(math.radians(45))
def width(L):
    """thickness of the thread at each depth z (m, straight down) when the drill is L mm in"""
    return lambda z: np.interp(L - z * 1e3 / S45, S, np.maximum(np.maximum(D9["o"], D9["c"]), .6)) / 1e3
def pull(so, L, top=0., n=40):
    """level pull (N) and the largest bending moment in the drill (N m)"""
    H = L * S45 / 1e3 - top / 1e3
    if H < .001: return 0., 0.
    z = (np.arange(n) + .5) * H / n; w = width(L); e = (6 + top) / 1e3; p = np.array([press(a, float(w(a + top / 1e3)), so["c"], so["phi"], so["g"], "hansen") for a in z]) * H / n * 1.1 * .85 * (1.2 if so["c"] < 400 else 1)
    P = np.r_[0, np.cumsum(p)]; M = np.r_[0, np.cumsum(p * (z + e))]; i = int(np.searchsorted(M, M[-1] / 2)); F = max(0., 2 * P[i] - P[-1]); zz = np.r_[0, z]; q = np.r_[0, np.where(np.arange(n) < i, p, -p)]
    B = [F * (a + e) - (q[:k + 1] * (a - zz[:k + 1])).sum() for k, a in enumerate(zz)]; return F, max(B)
def job(a):
    g, sec = a; life.ANG[:] = 45.; t.ANG[:] = 45.; at, got, arm = [], [], []; r2 = np.random.default_rng(4)
    for so, kind, c, k, mu, rng in draws(g, sec, 20, 40):
        F = tab(so, kind, sec, c, k); G = prep(so, kind, sec, rng)[2]; L = 0.; tp = 20 * r2.random()
        for n in range(400): i = min(int(L), len(LG) - 2); w = L - i; ok = np.nonzero(F[i] * (1 - w) + F[i + 1] * w <= .150 * 9.81 + np.interp(L, LG, G))[0]; L = min(60.7, L + (.1 * math.pi / X[ok[0]] if len(ok) else 0))
        at.append([[pull(so, d, tp)[0] for d in DEEP], [pull(so, d)[0] for d in DEEP]]); f, m = zip(*[pull(so, d) for d in DEEP]); arm.append(np.array(m) / np.maximum(f, 1e-9)); got.append((L, pull(so, L, tp)[0], pull(so, L)[0]))
    return a, np.array(at), np.array(got), np.array(arm)
def section():
    """weakest bending strength W (mm3) of the printed drill, steel shaft NOT counted, at each distance from the point (axis = x, point at 102.6)"""
    m = trimesh.load(K + "drill_leg_R_auger.stl"); o = []
    for s in range(2, 62, 2):
        q = m.section(plane_origin=[m.bounds[1][0] - s, 0, 0], plane_normal=[1, 0, 0]); P = q.to_2D()[0] if hasattr(q, "to_2D") else q.to_planar()[0]; W = 1e9
        g = [x for x in P.polygons_full]; A = sum(x.area for x in g); c = sum(np.array(x.centroid.coords[0]) * x.area for x in g) / A; tri = []
        for x in g:
            v, f = trimesh.creation.triangulate_polygon(x); tri.append(v[f] - c)
        T = np.concatenate(tri); a = .5 * abs((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0])); mid = (T + np.roll(T, -1, axis=1)) / 2
        for d in np.arange(0, math.pi, math.pi / 12): n = np.array([math.cos(d), math.sin(d)]); W = min(W, float((a[:, None] * (mid @ n) ** 2 / 3).sum()) / abs((T @ n)).max())
        o.append((s, A, W))
    return np.array(o)
def crack(so, L, Z, F0):
    """MPa in the plastic when F0 N pull at the ground: soil presses in front above the turning point, behind below it, shape as at the largest pull"""
    n = 400; H = L * S45 / 1e3; z = (np.arange(n) + .5) * H / n; w = width(L); p = np.array([press(a, float(w(a)), so["c"], so["phi"], so["g"], "hansen") for a in z]); lo, hi = 0., H
    side = lambda t: p * np.clip((t - z) / (H / n) * 2, -1, 1)
    for _ in range(60): t = (lo + hi) / 2; q = side(t); lo, hi = (t, hi) if (q * (z + .006)).sum() < 0 else (lo, t)
    q = side(t); F = q.sum(); B = np.array([(q[k:] * (z[k:] - a)).sum() for k, a in enumerate(z)]); s = L - z * 1e3 / S45; k = s > 2; y = abs(B[k]) / F * F0 * 1e3 / np.interp(s[k], Z[:, 0], Z[:, 2]); j = int(np.argmax(y)); return float(y[j]), float(s[k][j])
if __name__ == "__main__":
    Z = section(); print("printed drill (shaft not counted): mm from the point, area mm2, bending W mm3\n " + " | ".join(f"{a:.0f}: {b:.0f}, {c:.0f}" for a, b, c in Z[::3])); so = dict(c=11e3, phi=30., g=16e3); J = dict(stress={})
    for kg in (1, 2, 3, 5): J["stress"][kg] = {L: crack(so, L, Z, kg * 9.81) for L in (20, 30, 50, 60)}; print(f"{kg} kg level at the ground, MPa across the layers (where, mm from the point): " + ", ".join(f"{L} mm deep {v[0]:.0f} ({v[1]:.0f})" for L, v in J["stress"][kg].items()) + (f"" if kg == 5 else ""))
    with Pool() as p: R = {a: x for a, *x in p.map(job, [(g, s) for g in GROUND for s in (0, 1)], chunksize=1)}
    kg = lambda v: [round(float(x) / 9.81, 2) for x in np.percentile(v, (10, 50, 90))]; f = lambda v: "%.2f (%.2f to %.2f)" % (lambda b: (b[1], b[0], b[2]))(kg(v))
    for g in GROUND:
        for s in (0, 1):
            at, got, _ = R[g, s]; J[f"{g}|{s}"] = dict(loose=[kg(at[:, 0, k]) for k in range(5)], firm=[kg(at[:, 1, k]) for k in range(5)], mm=[round(float(x)) for x in np.percentile(got[:, 0], (10, 50, 90))], got=kg(got[:, 1]), gotfirm=kg(got[:, 2]), over3=float(100 * np.mean(got[:, 1] >= 29.4)))
            print(f"{g:13s} {'second' if s else 'first '} kg at {DEEP} mm, loose top: " + " | ".join(f(at[:, 0, k]) for k in range(5)) + "\n" + " " * 21 + "firm top: " + " | ".join(f(at[:, 1, k]) for k in range(5)) + f"\n" + " " * 21 + f"after 40 turns at 150 g: {J[f'{g}|{s}']['mm']} mm, holds {f(got[:, 1])} kg, firm top {f(got[:, 2])}, 3 kg or more in {J[f'{g}|{s}']['over3']:.0f} %")
    json.dump(J, open(HERE + "/pull.json", "w"), indent=0)
