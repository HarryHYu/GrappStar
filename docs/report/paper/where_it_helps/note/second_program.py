"""Saved by ONE thrown anchor against the height of the line exit. One rover at a time; draws and sets 1, 2 from my second program."""
import csv, math, sys
from multiprocessing import Pool
import numpy as np
import importlib.util as _u, os as _o; _H = _o.path.dirname(_o.path.abspath(__file__)); _s = _u.spec_from_file_location("sp", _H+"/../system/second_program.py"); sp = _u.module_from_spec(_s); sys.modules["sp"] = sp; _s.loader.exec_module(sp)
from sp import draw, ground, spread, curve, G, T35
CASES = [(f"{h} cm", dict(h=h/100)) for h in (55, 28, 18, 11, 8)]+[("18 cm, p .6", dict(p=.6)), ("18 cm, p .6, 110 N", dict(p=.6, H=110)),
         ("18 cm, p .6, wheels still", dict(p=.6, turn=False)), ("18 cm, p .6, no alarm", dict(p=.6, alarm=False))]

def e(x): return 0. if x <= 0 else math.tan(.5*math.acos(1-x)) if x <= 1 else 1+2*(x-1)

def pulls(c, d):
    """forward, back, blocked, as shares of the weight"""
    if c["set"] < 3:
        S, D, T = ground(c, d); return D-T, c["k"]*D-T, S
    Fw = c["s"]*e(d)
    return Fw-c["T"], max(c["s"]*e(d-c["t"]), .05)-c["T"], max(curve(c["s0"], c["s1"], d), Fw)

def rover(r, M, which):
    if which < 3: return draw(r, M, which)
    while True:
        c = dict(set=3, M=M, d=r.uniform(.3, 1.5), dead=r.random() < .15)
        c["b"] = math.radians(r.uniform(0, 2) if r.random() < .5 else r.uniform(2, 20))*(1 if r.random() < .5 else -1)
        z = r.normal(); c["s0"], c["s1"] = spread(.72, .5, .97, z), spread(1.3, .5, 2.3, z)*(5/M)**.15
        c["s"], c["T"], c["t"] = spread(1., .75, 1.33, r.normal()), r.uniform(.20, .45), r.uniform(.1, .3)
        if c["dead"] or pulls(c, c["d"])[0]*math.cos(c["b"])+math.sin(c["b"]) > 0: break
    c.update(intime=r.random() < .60, u=r.random(), z1=r.normal(), zp=r.normal())
    c["tries"] = [(r.random(), r.random(), r.random(), r.normal(), r.uniform(.7, 1.1), r.normal())]
    return c

def play(c, h=.18, p=.9, H=55, turn=True, alarm=True, talk=False):
    M, b = c["M"], c["b"]; cb, sb = math.cos(b), math.sin(b)
    d = .3+(c["d"]-.3)*c["u"] if alarm and c["intime"] and not c["dead"] else c["d"]
    X, B, S = pulls(c, d)
    if not c["dead"] and B*cb-sb <= 0: return "back"
    off = S*cb+sb; on = min(off, X*cb+sb) if turn and not c["dead"] else off
    W, L, sink = (M+1)*G, .3*(M/5)**(1/3), d*.06*(M/5)**.29
    N = W*max(.1, on); tip = W*(.5*L*cb+.35*L*sb)/(max(h-sink, 0)+.6*sink)*2/3
    li, wh, us, z2, reach, zd = c["tries"][0][:6]
    hold = (H*math.exp(.35*c["z1"]+.42*z2) if us < min(.98, max(.02, p+.2*c["zp"])) else 5.)*(1-max(0, math.tan(b))/T35)
    if talk: print(f"d={d:.3f} X={X:.4f} B={B:.4f} S={S:.4f} N={N:.2f} tip={tip:.2f} hold={hold:.2f}")
    if li >= .9 or wh >= .8 or 3*reach-spread(.6, .3, 1.2, zd)-.5 < .6: return "throw fails"
    if tip < N: return "tips"
    return "saved" if min(hold, 80) >= N else "winch" if N > 80 else "hold"

def run(job):
    which, M, n = job; r = np.random.default_rng([55, which, M])
    out = {k: {} for k, _ in CASES}; got = stuck = dead = 0
    while got < n:
        c = rover(r, M, which); stuck += 1
        if not c["dead"] and pulls(c, c["d"])[1]*math.cos(c["b"])-math.sin(c["b"]) <= 0: continue
        got += 1; dead += c["dead"]
        for k, a in CASES: q = play(c, **a); out[k][q] = out[k].get(q, 0)+1
    return which, M, out, got/stuck, dead/n

if __name__ == "__main__":
    base = dict(set=3, M=5, d=1., b=0., dead=False, s0=.72, s1=1.3, s=1., T=.3, t=.2, intime=False, u=0, z1=0, zp=0, tries=[(0, 0, 0, 0, .9, 0)])
    print(play(base, talk=True)); print(play(base, h=.55, talk=True))
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    with Pool(2) as p: res = p.map(run, [(w, M, n) for w in (1, 2, 3) for M in (5, 7, 10)], chunksize=1)
    f = csv.writer(open(_H+"/second_program.csv", "w", newline="")); f.writerow("set,case,saved,saved_5kg,saved_7kg,saved_10kg,reversed,tips,winch,hold,throw_fails".split(","))
    for w in (1, 2, 3):
        q = [x for x in res if x[0] == w]
        print("set", w, "share of stuck that belongs to this crowd", [round(x[3], 3) for x in q], "dead", [round(x[4], 3) for x in q])
        for k, _ in CASES:
            g = lambda s: 100*sum(x[2][k].get(s, 0) for x in q)/(3*n)
            v = [g("saved")]+[100*x[2][k].get("saved", 0)/n for x in q]+[g(s) for s in ("back", "tips", "winch", "hold", "throw fails")]
            f.writerow([w, k]+["%.2f" % x for x in v]); print("  %-26s" % k, *("%.1f" % x for x in v))
