"""The wedge formula against its paper, and what our cut-off costs.   python wedge_check.py > wedge_check.txt   (about 3 minutes)
1. McKyes and Ali 1977 (closed, only its record was read). Its equations are printed in an open thesis (tel-00563690, 2.2, 2.3, 2.7a, 2.7b, page 15 and 16), and six forces worked out
   by its procedure stand in figures 8 and 9 of Chi and Kushwaha 1989 (c 10 kPa, friction 30 deg, 15 kN/m3, smooth blade, 50 mm wide). Read off the picture: good to about 10 N and 30 N.
2. soil.wedge() looks for the slip angle b only up to b + friction = 89 deg. The paper has no such limit. any_slip() has none either."""
import math, sys, numpy as np
import soil, dart_hold as D, ranges
from multiprocessing import Pool
R = math.radians; B = np.radians(np.arange(5, 90.01, .25)); FIG = ((.1, 90, 700), (.1, 60, 290), (.1, 45, 137), (.2, 90, 2490), (.2, 60, 1020), (.2, 45, 450))


def any_slip(d, w, alpha, phi, delta, c, g, rule="total"):
    """the thesis' equations as printed; rule "gravity" = the paper's way to choose the slip angle (least N_gamma), "total" = the least force"""
    a, p, e = R(alpha), R(phi), R(delta); s = d * np.sqrt(np.maximum(0, 1 / np.tan(B) ** 2 + 2 / np.tan(a) / np.tan(B))); r = d * (1 / np.tan(a) + 1 / np.tan(B))
    den = np.cos(a + e) + np.sin(a + e) / np.tan(B + p); ok = den > 1e-6
    ng = r / (2 * d) * (1 + 2 * s / (3 * w)) / den; nc = np.cos(p) / (np.sin(B) * np.sin(B + p)) * (1 + s / w) / den
    h = (g * d * d * ng + c * d * nc) * w * np.sin(a + e); k = np.where(ok & (h > 0), ng if rule == "gravity" else h, 9e99); i = int(np.argmin(k))
    return float(h[i]), 0., 0., math.degrees(B[i])


def one(a):
    cl, new = a; D.wedge = any_slip if new else soil.wedge
    return a, ranges.dist(cl, n=200)


if __name__ == "__main__":
    print("1. AGAINST THE PRINTED FORCES, N\n   depth  blade   figure   equations, paper's rule        least force              soil.wedge()")
    for d, a, f in FIG:
        q = (d, .05, a, 30, 0, 1e4, 15e3); x, y, z = any_slip(*q, rule="gravity"), any_slip(*q), soil.wedge(*q)
        print(f"   {d*1000:3.0f} mm {a:3d} deg {f:6d}   {x[0]:5.0f} at {x[3]:2.0f} deg ({100*(x[0]/f-1):+.0f} %)   {y[0]:5.0f} at {y[3]:2.0f} deg ({100*(y[0]/f-1):+.0f} %)   {z[0]:5.0f} at {z[3]:2.0f} deg ({100*(z[0]/f-1):+.0f} %)")
    print("\n2. ONE DRILL ALL THE WAY IN (46 mm deep, 16 mm wide, 49.75 deg), c 5 kPa, friction 28 deg, 16 kN/m3: soil.wedge() / any slip angle")
    for de in (0, 5, 10, 19): q = (.046, .016, 49.75, 28, de, 5e3, 16e3); print(f"   friction on the drill {de:2d} deg: {soil.wedge(*q)[0]:.1f} / {any_slip(*q)[0]:.1f} N")
    with Pool() as p: r = dict(p.map(one, [(c, n) for c in ranges.CL for n in (0, 1)], chunksize=1))
    print("\n3. THE WHOLE DART, 200 random soils of each kind, N: 10 / 50 / 90 %, as published | any slip angle | how many of 200 soils move by more than 5 %")
    for c in ranges.CL:
        a, b = r[c, 0], r[c, 1]; f = lambda v: " / ".join(f"{x:5.1f}" for x in np.percentile(v, (10, 50, 90))); print(f"   {c:20s} {f(a)} | {f(b)} | {int((abs(b / np.maximum(a, 1e-9) - 1) > .05).sum())}")
