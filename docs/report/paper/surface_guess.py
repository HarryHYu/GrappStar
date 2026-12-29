"""The push test's four surface guesses again, but with the drill sum's OWN spread of hardness (not one value at 5 cm), and with three pulls on the rope.
python docs/report/paper/surface_guess.py > docs/report/paper/surface_guess.txt   (needs numpy, scipy; a few minutes). CALCULATED, nothing tested."""
import sys, numpy as np
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../next_version/drill_bite/turning")); sys.dont_write_bytecode = True
import expect, turned
from multiprocessing import Pool
_s = expect.soils
def one(job):
    g, top, sec, pull = job
    expect.soils = lambda nm, **kw: _s(nm, **kw, top=top) if top is not None else _s(nm, **kw)
    r = expect.dart(("dart", g, sec, pull, True))[1]
    return job, (round(r["past20"]), round(r["full"]))
if __name__ == "__main__":
    print({g: expect.BOOKS[g] for g in ("settled loam", "dug bed")})
    J = [(g, t, s, p) for g in ("settled loam", "dug bed") for t in (None, 1.0, 0.5, 0.02, 1.5) for s in (0, 1) for p in (0, 1, 3)]
    with Pool(maxtasksperchild=1) as P: res = dict(P.map(one, J, chunksize=1))
    for g in ("settled loam", "dug bed"):
        for t in (None, 1.0, 0.5, 0.02, 1.5):
            print(f"{g:13s} top={t}", " | ".join(f"rope {p}N: past2 {res[g,t,0,p][0]}/{res[g,t,1,p][0]} allin {res[g,t,0,p][1]}/{res[g,t,1,p][1]}" for p in (0, 1, 3)))
