"""The strict sum with the edge that really comes out, and with a worn one.   python blunt.py > blunt.txt   (about a minute)   Slides in x of 100 dry sands (never 5 N in 66 cm); edge meets 1 / 0.7 / 0.5 of the hardness (bite.py: the measured plough speaks for about 0.4)"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../scoop_checked"); sys.dont_write_bytecode = True
import numpy as np; from bite import w, var, slides; from multiprocessing import Pool
if __name__ == "__main__":
    w.one((w.SC["light 104 g"], w.soils("dry sand", 1)[0], w.BASE, False, .01)); S = w.soils("dry sand", 100); l, m = list(w.SC)[:2]
    with Pool(4) as p:
        for nm in (l, m):
            for e in (.25, .3, .32, .33, .37, .4, .45, .5, .6, .7): q = [slides(p, var(nm, e), S, k) for k in (1., .7, .5)]; print(f"{nm:13s} edge {e:.2f} mm: " + "   ".join(f"{a:3d} ({b:.0f} N)" for a, b in q), flush=True)
