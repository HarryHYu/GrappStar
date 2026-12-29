"""What must one thrown anchor hold? One rover at a time. Uses my own ground()/draw() of sp.py (second program)."""
import csv, math, sys
from multiprocessing import Pool
import numpy as np
import importlib.util as _u, os as _o; _H = _o.path.dirname(_o.path.abspath(__file__)); _s = _u.spec_from_file_location("sp", _H+"/../system/second_program.py"); sp = _u.module_from_spec(_s); import sys as _y; _y.modules["sp"] = sp; _s.loader.exec_module(sp)
from sp import draw, ground, spread, G, T35
KITS, PS = (.5, 1., 2.), (.6, .8, .9)

def box(job):
    which, M, n = job
    r = np.random.default_rng([91, which, M])
    need = {(m, p): [] for m in KITS for p in PS if m <= M/3}   # smallest H that saves this rover (inf = none, 0 = any)
    got = left = dead = over = forward = 0
    L, R = .3*(M/5)**(1/3), .06*(M/5)**.29
    while got < n:
        c = draw(r, M, which)
        cb, sb = math.cos(c["b"]), math.sin(c["b"])
        def back(d):
            _, D, T = ground(c, d); return c["k"]*D*cb-T*cb-sb <= 0
        if not c["dead"] and back(c["d"]): continue
        got += 1; dead += c["dead"]
        d = .3+(c["d"]-.3)*c["u"] if c["intime"] and not c["dead"] else c["d"]
        if not c["dead"] and back(d): left += 1; [v.append(math.inf) for v in need.values()]; continue
        S, D, T = ground(c, d)
        on = S*cb+sb if c["dead"] else min(S*cb+sb, (D-T)*cb+sb)
        line, whole, us, z2, reach, zd, _, _ = c["tries"][0]
        flies = line < .9 and whole < .8 and 3*reach-spread(.6, .3, 1.2, zd)-.5 >= .6
        slope = 1-max(0, math.tan(c["b"]))/T35
        lever = max(.15*(M/5)**(1/3)+.03-d*R, 0)+.6*d*R
        for (m, p), v in need.items():
            W = (M+m)*G; N = W*max(.1, on)
            tip = W*(.5*L*cb+.35*L*sb)/lever*2/3
            if m == 1 and p == .6: over += N > 200
            if not flies or tip < N or N > 200: v.append(math.inf)
            elif us < min(.98, max(.02, p+.2*c["zp"])): v.append(N/(math.exp(.35*c["z1"]+.42*z2)*slope))
            else: v.append(0. if 5*slope >= N else math.inf)
    out = []
    for (m, p), v in need.items():
        a = np.sort(v)
        def H(s):
            i = math.ceil(s/100*n)-1; e = math.ceil(2*math.sqrt(s*(100-s)/n)/100*n)
            f = lambda j: a[min(j, n-1)]
            return f(i), f(i-e), f(i+e)
        save = lambda h: 100*np.searchsorted(a, h, "right")/n
        out.append((which, M, m, p, H(10), H(20), save(50), save(1e9)))
    return out, (which, M, 100*left/n, 100*dead/n, 100*over/n)

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
    with Pool(2) as p: res = p.map(box, [(w, M, n) for w in (1, 2) for M in (5, 7, 10)], chunksize=1)
    with open(_H+"/second_program.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("set,rover_kg,kit_kg,p,H_save10,H_save20,saved_H50,saved_H_endless".split(","))
        for o, info in res:
            print("set %d, %d kg: alarm lets %.1f reverse, dead %.1f, need over 200 N %.2f" % info)
            for s, M, m, p, h1, h2, s50, smax in o:
                w.writerow([s, M, m, p, "%.1f" % h1[0], "%.1f" % h2[0], "%.2f" % s50, "%.2f" % smax])
                print("  kit %.1f p %.1f | save10 H=%.1f (%.1f-%.1f) | save20 H=%.1f (%.1f-%.1f) | H50 saves %.1f | endless %.1f" % (m, p, *h1, *h2, s50, smax))
