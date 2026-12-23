"""Depth of the 10 mm spike, upright, in garden soil -> hardness of the ground (MPa). python hardness.py [energy share, default 0.85]   CALCULATED."""
import sys, numpy as np, hammer as h
S = h.shapes()["spike 10 mm"]; g = "settled soil, 1.0 MPa"
def hardness(mm, eff=.85, **k):
    lo, hi = .05, 20.
    for _ in range(40):
        q = (lo * hi) ** .5; lo, hi = (q, hi) if h.depth(g, q, S, eff * h.M * h.G * h.H, h.M, **k) > mm / 1e3 else (lo, q)
    return q
if __name__ == "__main__":
    e = float(sys.argv[1]) if len(sys.argv) > 1 else .85
    for mm in (30, 40, 50, 60, 70, 80): print("%d mm: %.1f MPa (%.1f to %.1f)" % (mm, hardness(mm, e), hardness(mm, .75, rate=.2, side=.05), hardness(mm, .95, rate=.05, side=.01)))
