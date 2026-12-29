import sys, os, json, numpy as np, fe
W = fe.WORK
def peak(v, part, h, case, combos, mat, norm=None):
    fe.WORK = f"{W}/{v}" if v else W
    if norm: fe.NORMAL[part] = norm
    m = fe.Model(part, h); got = [fe.get(f"{part}_{n}", m) for n, _ in combos]; skip = np.unique(np.concatenate([g[1] for g in got])); best = None
    for sg in (1, -1):
        p = fe.combine([g[0] for g in got], [sg * w for _, w in combos]).peak(skip)
        s = (fe.MAT[mat][2] / p["along"], fe.MAT[mat][3] / p["across"])
        if best is None or min(s) < min(best[1]): best = (p, s)
    return best
def row(tag, *a):
    p, s = peak(*a); print(f"{tag:55s} along {p['along']:6.1f} across {p['across']:6.1f}  SF {s[0]:.2f} / {s[1]:.2f}  at {p['along_at']} {p['across_at']}  vol {0}", flush=True); return dict(tag=tag, along=p["along"], across=p["across"], sf_along=s[0], sf_across=s[1])
exec(open(sys.argv[1]).read())
