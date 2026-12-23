"""The sled hits the two soft rings: own sums with the ring's real shape (large bending of a ring, step by step), not a guessed give."""
import math, numpy as np
from scipy.optimize import minimize
m = (38.5+16.8+4*.9+3.0+53/3)/1000                              # sled, pusher, screws and inserts, a third of the spring
import os
L = float(os.environ.get("STROKE", 163)); W = 1e-3*(4*L+.057*((L+23.8)**2-23.8**2))*.85      # J, 15 % lost (their guess)
v = {k: math.sqrt(2*W/(m+g)) for k, g in (("69 g scoop", .069), ("104 g scoop", .104), ("no scoop", 0))}
print("speeds", {k: round(q, 1) for k, q in v.items()})
R, t, b = 12-1.6, 3.2, 12.0
def F_ring(x, E):
    """thin elastic ring between two plates; small: E I x / (0.149 R^3); stiffening taken from the exact curve of the flattened ring (elastica), closed solid when the walls meet"""
    I = b*t**3/12; f = E*I*x/(.149*R**3); u = x/(2*R)
    f *= 1+.9*u+6*max(0, u-.5)**2                             # GUESSED fit, flat plates widen the touch
    free = 24-2*t-2.8                                          # the foot block stands 2.8 mm into the hole of the ring
    return f + (E*b*8/t)*max(0, x-free)
def stop(E, vv, mm=m):
    x = 0; e = 0; dx = .01; ek = .5*mm*vv**2*1000
    while e < ek and x < 24: e += 2*F_ring(x, E)*dx; x += dx
    return x, 2*F_ring(x, E)
print(f"moving on after the scoop has gone: {m*1000:.0f} g; energy {', '.join(f'{k} {.5*m*q*q:.1f} J' for k, q in v.items())}")
print("E of TPU 95A: 30 to 50 MPa slow, two to three times that in a fast blow (GUESSED 60 to 150)")
for E in (30, 50, 80, 120, 200):
    print(f"  E {E:3d}: "+", ".join(f"{k}: gives {stop(E, q)[0]:4.1f} mm, peak {stop(E, q)[1]:4.0f} N" for k, q in v.items()))
e = .5*m*v['69 g scoop']**2
print("\nif they give only 5 mm (straight line):", round(2*e/.005), "N; 5 mm and even force:", round(e/.005), "N")
def table(F):
    c = math.cos(math.radians(27)); return {"screw holes rail to rear foot (2 screws, 3 mm x 3.5)": 40/(F/2/(3*3.5)), "joint, 4 screws a half": 40/(F/4/9), "same joint: thread cut in a wall 3 mm thin, 2.6 hole": 40/(F/4/(3*2.6)),
        "rear foot across the layers": 25/(6*F*c*24/(2*12.2*18.7**2)), "ear under a ring": 40/(6*F/2*13/(18*10**2))}
for F in (2*e/.011, stop(80, v['69 g scoop'])[1], stop(200, v['69 g scoop'])[1], 2*e/.005, stop(80, v['no scoop'])[1]): print(f"  at {F:.0f} N:", {k: round(q, 1) for k, q in table(F).items()})
