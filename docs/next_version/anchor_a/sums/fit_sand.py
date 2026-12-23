"""Finer grid. Keeps every set of (N_up, N_wall, N_bear) for which BOTH published dry sand tests come out right:
ship anchor model 20 to 35 N (measured 22 dense, 25 to 27 looser), plough 58 to 90 N (measured range). python fit_sand.py part"""
import sys, itertools
from dragsim import *; from check_drag import ac14, plough, sand
p = int(sys.argv[1])
for i, n in enumerate(itertools.product((2, 2.5, 3, 3.5, 4), (3, 4, 5, 6), (16, 20, 25, 30, 35))):
    if i % 4 != p: continue
    s = sand(*n); a = run(ac14, s, .6, .002)[-30:, 1].mean()
    if not 20 <= a <= 35: continue
    b = run(plough, s, 1.2, .002)[:, 1].max()
    if 58 <= b <= 90: print(n, round(a, 1), round(b, 1), flush=True)
