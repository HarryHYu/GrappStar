"""How strong is the rim, what does a stone do, what do 20 throws take off?   python lip.py > lip.txt"""
import numpy as np; from scipy.optimize import brentq
OLD, NEW = (.50, .78), (.32, .61)                                   # mm: thickness at the rim, 1 mm behind (slice_edge.py, 140 g scoop)
for nm, (t0, t1) in (("old, 0.5", OLD), ("new, 0.32", NEW)):
    a = t1 - t0; F = 25 * 2 * t1**2 / 6; print(f"{nm}: a push square to the blade right at the rim breaks off 1 mm at about {F:.1f} N (25 MPa across the layers, 2 mm wide)")
    for m in (.0053, .104, .14):
        V = m * 9.81 * 1000 / 60; d = brentq(lambda x: t0 * x**2 + a * x**3 / 3 - V, 0, 50); print(f"   {1000*m:5.1f} g falls from 1 m, rim first, on the corner of a stone: {m*9.81:.2f} J, dent about {d:.1f} mm deep (plastic gives way at 60 MPa, all of the energy goes into the rim)")
print("\nWear in clean sand, 20 throws of 0.66 m = 13 m, 266 mm of rim, edge pressure 0.1 to 0.25 MPa. How fast sand takes PLA off is GUESSED, 0.0001 to 0.1 mm3 for each N and m")
for k in (1e-4, 1e-2, 1e-1):
    F = .18 * .35 * 266; h = k * F * 13.2 / (266 * .35); print(f"   {k:g}: rim goes back {h:.4f} mm, thickness {NEW[0]:.2f} -> {NEW[0] + h * (NEW[1] - NEW[0]):.2f} mm")
