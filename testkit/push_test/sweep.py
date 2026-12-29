"""The project's newest drill sum (docs/next_version/drill_bite/turning), run again with four shapes of hardness over depth. Writes curves.json.
python sweep.py [path to a checkout with docs/next_version]   (needs numpy, scipy; a few minutes). CALCULATED, nothing of ours was tested."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../.."))
sys.path.insert(0, os.path.join(ROOT, "docs/next_version/drill_bite/turning")); sys.dont_write_bytecode = True
import expect
from multiprocessing import Pool

# share of the hardness at 5 cm that is already there right at the surface
SHAPES = {"full": 1.0, "half": 0.5, "zero": 0.02, "crust": 1.5}
Q = (0.05, 0.1, 0.2, 0.4, 0.7, 1.2, 2.0, 3.5)                    # hardness at 5 cm depth, MPa
_soils = expect.soils

def one(job):
    ground, shape, q, sec = job
    sand = "sand" in ground
    top = SHAPES[shape]
    qq = 2 * q if sand else q                                     # in sand the sum wants the value 10 cm down, growing from zero
    expect.BOOKS[ground] = (qq, qq * 1.0001)
    expect.soils = lambda nm, **kw: _soils(nm, **kw, top=top)
    r = expect.dart(("dart", ground, sec, 1, True))[1]            # printed dart, rope 1 N, 90 s
    return job, (round(r["past20"]), round(r["full"]))

if __name__ == "__main__":
    jobs = [(g, s, q, sec) for g in ("settled loam", "dug bed", "firm lawn") for s in SHAPES for q in Q for sec in (0, 1)]
    jobs += [(g, "zero", q, sec) for g in ("dry sand", "damp sand") for q in Q for sec in (0, 1)]
    out = {}
    with Pool(maxtasksperchild=1) as p:
        for (g, s, q, sec), v in p.imap_unordered(one, jobs, chunksize=1):
            out.setdefault(g, {}).setdefault(s, {}).setdefault(str(q), [None, None])[sec] = v
    json.dump(dict(q=Q, shapes=SHAPES, table=out), open(os.path.join(HERE, "curves.json"), "w"), sort_keys=True, separators=(",", ":"))
    for g in out:
        for s in out[g]:
            print(f"{g:13s} {s:6s}", "  ".join(f"{q}:{out[g][s][str(q)][0][0]}/{out[g][s][str(q)][1][0]}" for q in Q))
