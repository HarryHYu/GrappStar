"""first_tests/RULES.md, sum A and sum B. Whole arrays of rovers; `check` compares with the scalar second program."""
import csv, math, sys, time
from multiprocessing import Pool
import numpy as np
import importlib.util as _u, os as _o; _H = _o.path.dirname(_o.path.abspath(__file__)); _s = _u.spec_from_file_location("sp", _H+"/../system/second_program.py"); sp = _u.module_from_spec(_s); import sys as _y; _y.modules["sp"] = sp; _s.loader.exec_module(sp)
from sp import K5, K10
G, T35, MASS = 9.81, math.tan(math.radians(35)), (5, 7, 10)

def spr(a, lo, hi, z): return np.where(z > 0, a*(hi/a)**(z/1.645), a*(a/lo)**(z/1.645))
def curve(a, b, d):
    return np.maximum(a, np.where(d <= 1, a+(b-a)*(np.minimum(np.maximum(d-.3, 0), .7)/.7)**1.5, b*(1+(d-1)/.5)))
def lin(v, d):
    return np.maximum(0, np.where(d <= .8, v[0]+(v[1]-v[0])*(d-.4)/.4, v[1]+(v[2]-v[1])*(d-.8)/.2))

def shares(c, M, d):
    """((X, B, S) of set 1, (X, B, S) of set 2)"""
    s = (5/M)**.15
    S1, D1 = curve(c["s0"], c["s1"]*s, d), curve(c["d0"], c["d1"], d)
    w, e = math.log(M/5)/math.log(2), np.minimum(d, 1)
    S, F, X = (lin(a, e)*(1-w)+lin(b, e)*w for a, b in zip(K5, K10))
    o, bel = 1+np.maximum(0, d-1)/.5, c["belly"]*np.maximum(0, d-.8)/.7
    D2, T2 = F*c["f"]*o+bel, F-X+c["dT"]
    return (D1-c["T"], c["k"]*D1-c["T"], S1), (D2-T2, c["k"]*D2-T2, S*c["f"]*o+bel)

def draws(r, n, dead, down, dk):
    z = r.standard_normal((3, n)); u = r.random((9, n))
    b = np.radians(np.where(u[0] < .5, 2*u[1], 2+18*u[1]))*np.where(u[2] < down, -1, 1)
    return dict(d=.3+1.2*u[3], b=b, dead=u[4] < dead, k=.6+.5*u[5]+dk, s0=spr(.72, .5, .97, z[0]), s1=spr(1.3, .5, 2.3, z[0]),
                d1=spr(.65, .3, 1.2, z[1]), d0=.05+.15*u[6], T=.09+.26*u[7], f=spr(1., .7, 1.4, z[2]),
                dT=-.13+.26*u[8], belly=.1+.3*r.random(n))

STD = dict(alarm=.6, uhi=1., dk=0., sits=.6, holds=1., whole=.8, line=.9, tip=2/3, dead=.15, down=.5)

def after(c, M, mix, w):
    """bool arrays (backs out, freed by the anchor). mix(set1, set2) -> (X, B, S)."""
    b = c["b"]; cb, sb = np.cos(b), np.sin(b)
    d = np.where((c["ia"] < w["alarm"]) & ~c["dead"], .3+(c["d"]-.3)*c["iu"]*w["uhi"], c["d"])
    X, B, S = mix(*shares(c, M, d))
    back = ~c["dead"] & (B*cb-sb <= 0)
    off = S*cb+sb; on = np.where(c["dead"], off, np.minimum(off, X*cb+sb))
    W = (M+.95+.3*c["im"])*G; N = W*np.maximum(.1, on)
    L, sink = .3*(M/5)**(1/3), d*.06*(M/5)**.29
    tip = W*(.5*L*cb+.35*L*sb)/(np.maximum(.15*(M/5)**(1/3)+.03-sink, 0)+.6*sink)*w["tip"]
    p = np.clip(w["sits"]+.2*c["zp"], .02, .98)
    hold = np.where(c["is"] < p, 47*w["holds"]*np.exp(.35*c["z1"]+.42*c["z2"]), 5.)*(1-np.maximum(0, np.tan(b))/T35)
    flies = (c["il"] < w["line"]) & (c["iw"] < w["whole"]) & (3*c["re"]-spr(.6, .3, 1.2, c["zd"])-.5 >= .6)
    return back, ~back & flies & (np.minimum(np.minimum(hold, 80), tip) >= N)

def late(r, n):
    u = r.random((7, n)); z = r.standard_normal((4, n))
    return dict(ia=u[0], iu=u[1], im=u[2], il=u[3], iw=u[4], re=.7+.4*u[5], zp=z[0], z1=z[1], z2=z[2], zd=z[3], **{"is": u[6]})

def world(r, n, mix, w):
    """n stuck rovers of each mass -> per cent backs out, anchor."""
    tot = np.zeros(2)
    for M in MASS:
        got = 0
        while got < n:
            c = draws(r, 2*n, w["dead"], w["down"], w["dk"])
            X = mix(*shares(c, M, c["d"]))[0]
            keep = np.flatnonzero(c["dead"] | (X*np.cos(c["b"])+np.sin(c["b"]) > 0))[:n-got]
            c = {k: v[keep] for k, v in c.items()}; c.update(late(r, len(keep)))
            tot += [a.sum() for a in after(c, M, mix, w)]; got += len(keep)
    return 100*tot/(3*n)

# ---------- sum A
def mixA(own, fixed, how):
    def mix(a, b):
        me = (a, b)[own]; f = (a, b, tuple((x+y)/2 for x, y in zip(a, b)))[how]
        return tuple(f[i] if q in fixed else me[i] for i, q in enumerate("XBS"))
    return mix
FIX = {"nothing": "", "X": "X", "B": "B", "F": "", "S": "S", "X and B": "XB", "X and B and S": "XBS"}
def jobA(j):
    name, how, own, n = j
    v = np.zeros(2); parts = 20
    r = np.random.default_rng([7, 1])       # same stream in every world: common draws as far as the sieve allows
    for _ in range(parts): v += world(r, n//(3*parts), mixA(own, FIX[name], how), STD)
    return j[:3], v/parts

# ---------- sum B
SPAN = dict(m=(0, 1), alarm=(.35, .90), uhi=(.6, 1.), dk=(-.2, .2), sits=(.35, .80), holds=(.6, 1.5), whole=(.62, .98),
            line=(.7, 1.), tip=(.5, 1.), dead=(.05, .30), down=(.3, .7))
def jobB(j):
    held, at, nw, n = j
    q = np.random.default_rng([13, 0]).random((nw, len(SPAN)))   # same worlds for every held number
    r = np.random.default_rng([17, list(SPAN).index(held) if held else 99, int(at*10)])
    out = []
    for row in q:
        w = {k: lo+(hi-lo)*(at if k == held else x) for (k, (lo, hi)), x in zip(SPAN.items(), row)}
        m = w.pop("m")
        out.append(world(r, n//3, lambda a, b: tuple((1-m)*x+m*y for x, y in zip(a, b)), w).sum())
    a, b = np.percentile(out, (5, 95))
    return held, at, b-a, a, b, float(np.mean(out)), float(np.std(out))

def check():
    import sp
    r = np.random.default_rng(5); mach = ((.95, 1.25), 80, 3, "front", 47, .6, .8, 1, False, 1, 1)
    bad = tot = 0
    for M in MASS:
        c = {**draws(r, 20000, .15, .5, 0), **late(r, 20000)}
        for s in (0, 1):
            sh = shares(c, M, c["d"])[s]; st = c["dead"] | (sh[0]*np.cos(c["b"])+np.sin(c["b"]) > 0)
            bk, an = after(c, M, mixA(s, "", 0), STD)
            for i in np.flatnonzero(st):
                e = {k: v[i] for k, v in c.items()}
                e.update(set=s+1, M=M, s1=e["s1"]*(5/M)**.15, intime=e["ia"] < .6, u=e["iu"], um=e["im"], there=0, works=0, line=0,
                         tries=[(e["il"], e["iw"], e["is"], e["z2"], e["re"], e["zd"], 0, 1)])
                a = sp.play(e, "x", mach, False); tot += 1
                bad += (a == "back") != bk[i] or (a == "anchor") != an[i]
    print("check against the scalar program:", tot, "rovers,", bad, "differ")

if __name__ == "__main__":
    t = time.time()
    if sys.argv[1] == "check": check()
    if sys.argv[1] == "A":
        n = int(sys.argv[2])
        jobs = [(k, h, o, n) for k in FIX for h in ((0,) if k in ("nothing",) else (0, 1, 2)) for o in (0, 1)]
        with Pool(2) as p: res = dict(p.map(jobA, jobs, chunksize=1))
        with open(_H+"/second_program_gap.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("fixed,to,R_set1,R_set2,gap_signed,back1,back2,anchor1,anchor2".split(","))
            for k in FIX:
                g = []
                for h in range(3):
                    if (k, h, 0) not in res: continue
                    a, b = res[k, h, 0], res[k, h, 1]; g.append(a.sum()-b.sum())
                    row = [k, ("set 1", "set 2", "half")[h], *(round(float(x), 2) for x in (a.sum(), b.sum(), g[-1], a[0], b[0], a[1], b[1]))]
                    w.writerow(row); print(row)
                print(f"   == {k}: gap left {np.mean(np.abs(g)):.2f}  (signed mean {np.mean(g):.2f})")
    if sys.argv[1] == "B":
        nw, n = int(sys.argv[2]), int(sys.argv[3])
        jobs = [(None, 0, nw, n)]+[(k, a, nw, n) for k in SPAN for a in (.1, .3, .5, .7, .9)]
        with Pool(2) as p: res = p.map(jobB, jobs, chunksize=1)
        b0 = res[0]; print("nothing held: range %.1f, from %.1f to %.1f, mean %.1f, sd %.2f" % b0[2:])
        with open(_H+"/second_program_range.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("held,range_mean,smaller_by,means_at_0.1_to_0.9".split(",")); w.writerow(["nothing", round(b0[2], 2), 0, round(b0[5], 2)])
            for k in SPAN:
                q = [x for x in res if x[0] == k]; g = np.mean([x[2] for x in q])
                w.writerow([k, round(g, 2), round(b0[2]-g, 2), " ".join("%.1f" % x[5] for x in q)])
                print(f"{k:6s} range {g:.1f} smaller by {b0[2]-g:.1f} | ranges", ["%.1f" % x[2] for x in q], "| mean R", ["%.1f" % x[5] for x in q])
    print("seconds", round(time.time()-t))
