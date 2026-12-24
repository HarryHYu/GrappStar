"""Ribs in 15 minutes without a printer: what does the wheel rule say?   python no_printer.py > no_printer.txt   (some seconds). Calculated, nothing tried.
Cart wheel 95 x 14 mm, 3 kg, loose dry sand, gentle slopes. Rule and range: ../ribs.py, fitted to 18 wheels measured by others."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ribs import *
D, KG = 95., 3.
# what, height it stands up (mm, guessed: ruler and memory), how many fit in 15 minutes for four wheels (guessed), width of the rib
THINGS = (("printed ring", 5., 24, 18.9), ("cord 4 mm, wound round the rim", 3., 24, 14), ("cable ties round the rim", 1.3, 24, 14), ("matches under strong tape", 2., 24, 14), ("cable ties, only 6 a wheel", 1.3, 6, 14))
if __name__ == "__main__":
    K = sorted(W.DIG)
    def help_(h, b): W.DIG[h/D] = tuple(float(np.interp(h/D, K, [W.DIG[q][i] for q in K])) for i in (0, 1)); a = [case(D, b, h/D, KG, c, f) for S_ in (C, NOLINE) for f, c in S_.items()]; m = case(D, b, h/D, KG, C["log"], "log"); return m[1], min(x[1] for x in a), max(x[1] for x in a), m[0]
    s = help_(0., 14); r = help_(5., 18.9); print(f"smooth: help in {s[0]:.0f} of 100 ({s[1]:.0f} to {s[2]:.0f}), push {s[3]:.2f} of the weight")
    for n, h, k, b in THINGS:
        x = help_(h, b); need = [round(ribs_needed(2*h/D, .25, q)) for q in (.2, .4, .6)]
        print(f"{n:34s} {h:.1f} mm: help in {x[0]:3.0f} ({x[1]:.0f} to {x[2]:.0f}), push {x[3]:.2f}, share of the printed ring's gain: help {100*(s[0]-x[0])/(s[0]-r[0]):.0f} %, push {100*(x[3]-s[3])/(r[3]-s[3]):.0f} %. Ribs wanted at 20/40/60 % slip: {need}, we have {k}")
    print("\nONLY FOUR SCREWS FOR FOUR RINGS? A ring is two halves with one screw at each of its two joints. Force that wants to open the free joint, wheel turned by the rover's push:")
    for P, w in ((5., "5 kg rover, standing push"), (29., "worst, two wheels, bump of 3")): print(f"  {w}: {P:.0f} N at the rim; one screw as a hinge, 7 mm between its middle and the wheel, half a ring as the lever (95 mm): {P*95/7:.0f} N at the screw, and nothing at all holds the free joint shut")
