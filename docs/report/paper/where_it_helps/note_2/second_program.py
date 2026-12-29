"""note_2/RULES.md, second program: note/second_program.py (mine) + climbing factor + sloping line. One rover at a time."""
import csv, math, sys, time, os
from multiprocessing import Pool
import numpy as np
import importlib.util as _u
REPO = os.path.dirname(os.path.abspath(__file__))+"/../system/second_program.py"
if not os.path.exists(REPO): REPO = "/home/user/GrappStar/docs/report/paper/where_it_helps/system/second_program.py"
_s = _u.spec_from_file_location("sp", REPO); sp = _u.module_from_spec(_s); sys.modules["sp"] = sp; _s.loader.exec_module(sp)
from sp import draw, ground, spread, curve, G, T35
HERE = os.path.dirname(os.path.abspath(__file__))
ALLH, FOUR = (55, 45, 35, 28, 22, 18, 14, 11, 8), (55, 28, 18, 8)
MAIN = [(f"g{h}"+x, dict(h=h, p=.6, H=H)) for h in ALLH for x, H in (("", 55), ("x2", 110))]
MAIN += [(f"{n}{h}", dict(h=h, p=.9, H=55, line=n)) for n in ("slo", "half", "front", "loss") for h in FOUR]
WEAK = (6, 10, 15, 20)
REPAIR = [(f"w{H}_{h}_{pv}", dict(h=h, p=.6, H=H, pivot=pv)) for pv in ("old", "axle") for H in sorted({*WEAK, *(2*x for x in WEAK)}) for h in (55, 8)]
REPAIR += [(f"axle{h}", dict(h=h, p=.6, H=55, pivot="axle")) for h in (55, 18, 8)]
REPAIR += [(f"rear{h}", dict(h=h, p=.9, H=55, rear=True)) for h in (18, 8)]+[(f"front90_{h}", dict(h=h, p=.9, H=55)) for h in (18, 8)]
REPAIR += [(f"{n}{h}", dict(h=h, p=.6, H=55, count=k)) for h in (55, 8) for n, k in (("need", 1.), ("needall", 1.5))]
CLIMB = [(f"climbing_good_{h}", dict(h=h, p=.9, H=55)) for h in FOUR]
HARD = [(f"1.8_good_{h}", dict(h=h, p=.9, H=55)) for h in FOUR]
OPT = dict(floor=False)     # floor: factor never under 1.13 (else the line goes on, never under 1)

def e(x): return 0. if x <= 0 else math.tan(.5*math.acos(1-x)) if x <= 1 else 1+2*(x-1)

def factor(mode, x):
    if mode in ("none", "repair"): return 1.     # repair cases: the drag of set 3 as it is, no climbing factor
    if mode == "hard": return 1.8
    return min(1.8, max(1.13 if OPT["floor"] else 1., 1.3+(x-.4)*.5/.6))

def pulls(c, d, mode):
    """forward, back, blocked, as shares of the load"""
    if c["set"] < 3:
        S, D, T = ground(c, d); return D-T, c["k"]*D-T, S
    Fw = c["s"]*e(d)*factor(mode, d); bd = d-c["t"]
    return Fw-c["T"], max(c["s"]*e(bd)*factor(mode, bd), .05)-c["T"], max(curve(c["s0"], c["s1"], d), Fw)

def rover(r, M, which, mode):
    if which < 3: return draw(r, M, which)
    while True:
        c = dict(set=3, M=M, d=r.uniform(.3, 1.5), dead=r.random() < .15)
        c["b"] = math.radians(r.uniform(0, 2) if r.random() < .5 else r.uniform(2, 20))*(1 if r.random() < .5 else -1)
        z = r.normal(); c["s0"], c["s1"] = spread(.72, .5, .97, z), spread(1.3, .5, 2.3, z)*(5/M)**.15
        c["s"], c["T"], c["t"] = spread(1., .75, 1.33, r.normal()), r.uniform(.20, .45), r.uniform(.1, .3)
        if c["dead"] or pulls(c, c["d"], mode)[0]*math.cos(c["b"])+math.sin(c["b"]) > 0: break
    c.update(intime=r.random() < .60, u=r.random(), z1=r.normal(), zp=r.normal())
    c["tries"] = [(r.random(), r.random(), r.random(), r.normal(), r.uniform(.7, 1.1), r.normal())]
    return c

def play(c, h, p, H, mode="none", line=None, talk=False, extra=None, pivot="old", rear=False, count=0):
    M, b = c["M"], c["b"]; cb, sb = math.cos(b), math.sin(b)
    d = .3+(c["d"]-.3)*c["u"] if c["intime"] and not c["dead"] else c["d"]
    X, B, S = pulls(c, d, mode)
    if not c["dead"] and B*cb-sb <= 0: return "back"
    li, wh, us, z2, reach, zd = c["tries"][0][:6]
    q = 3*reach-spread(.6, .3, 1.2, zd)-.5
    if not count and (li >= .9 or wh >= .8 or q < .6): return "throw fails"
    v = -1 if rear else 1                                  # rear: pulled back, so the slope changes its sign everywhere
    x = S if c["dead"] else min(S, B if rear else X)                      # share of the load the line has to overcome
    W, L, R = (M+1)*G, .3*(M/5)**(1/3), .06*(M/5)**.29; sink = d*R
    N = W*max(.1, x*cb+v*sb); g = max(h/100-sink, 0)
    hold = (H*math.exp(.35*c["z1"]+.42*z2) if us < min(.98, max(.02, p+.2*c["zp"])) else min(5., H))*(1-max(0, v*math.tan(b))/T35)
    lever, P, t = g+.6*sink, N, 0.
    if (extra == "axle" or pivot == "axle") and not c["dead"]: lever = max(h/100-R, .01)        # side look: free wheel, pivot = axle
    if line:
        a = {"half": L/2, "front": -.10}.get(line, 0.)     # exit behind the front axle
        qq = q-extra if isinstance(extra, float) else q    # side look: rover already pulled forward by this much
        t = math.atan2(g+.05, max(qq+a, .05))
        lever = max(lever*math.cos(t)-a*math.sin(t), .01)
        k = math.cos(t)-x*math.sin(t)
        if k <= .05: return "jams"
        P = N/k
        if line == "loss": hold *= max(0, 1-math.degrees(t)/40)
    tip = W*(.5*L*cb+v*.35*L*sb)/lever*2/3
    if talk: print(f"  d={d:.3f} x={x:.4f} q={q:.3f} g={g:.4f} t={math.degrees(t):.2f} deg lever={lever:.4f} N={N:.2f} P={P:.2f} tip={tip:.2f} hold={hold:.2f}")
    if count: return "saved" if P > tip*count else "no"      # "saved" = counted
    if tip < P: return "tips"
    return "saved" if min(hold, 80) >= P else "winch" if P > 80 else "hold"

def run(job):
    which, M, n, mode, side = job
    r = np.random.default_rng([55, which, M]); OPT["floor"] = side == "floor"
    cases = dict(none=MAIN, climb=CLIMB, hard=HARD, repair=REPAIR)[mode]
    if side in ("axle", .3): cases = [(k, {**a, "extra": side}) for k, a in cases if (side == "axle" and "line" not in a) or (side == .3 and k[:3] in ("slo", "los"))]
    out = {k: {} for k, _ in cases}; got = stuck = 0
    while got < n:
        c = rover(r, M, which, mode); stuck += 1
        if not c["dead"] and pulls(c, c["d"], mode)[1]*math.cos(c["b"])-math.sin(c["b"]) <= 0: continue
        got += 1
        for k, a in cases: v = play(c, mode=mode, **a); out[k][v] = out[k].get(v, 0)+1
    return which, mode, side, out, got/stuck, n

def hand():
    c = dict(set=3, M=5, d=.6, b=0., dead=False, s0=.72, s1=1.3, s=1., T=.3, t=.2, intime=False, u=0, z1=0, zp=0, tries=[(0, 0, 0, 0, .9, 0)])
    for l in (None, "slo", "half", "front", "loss"): print(l, play(c, 55, .9, 55, line=l, talk=True))
    print("climb", play(c, 18, .9, 55, mode="climb", talk=True))

if __name__ == "__main__":
    t0 = time.time(); hand(); n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    J = [(w, M, n, m, s) for w, m, s in ((1, "repair", 0), (2, "repair", 0), (3, "repair", 0), (1, "none", 0), (2, "none", 0), (3, "none", 0), (3, "climb", 0), (3, "hard", 0), (3, "climb", "floor"),
         (1, "none", "axle"), (2, "none", "axle"), (3, "none", "axle"), (1, "none", .3), (2, "none", .3), (3, "none", .3)) for M in (5, 7, 10)]
    with Pool(2) as p: res = p.map(run, J, chunksize=1)
    f = csv.writer(open(HERE+"/second_program.csv", "w", newline="")); f.writerow(["set", "case", "saved"])
    for key in sorted(dict.fromkeys((x[0], x[1], x[2]) for x in res), key=lambda k: k[1] == "repair"):
        q = [x for x in res if x[:3] == key]; print("== set, drag, side look", key, "crowd/stuck", [round(x[4], 3) for x in q])
        for k in q[0][3]:
            v = {s: 100*sum(x[3][k].get(s, 0) for x in q)/(3*n) for s in ("saved", "back", "tips", "winch", "hold", "jams", "throw fails")}
            if key[2] == 0 and key[1] != "repair": f.writerow([key[0], k, "%.3f" % v["saved"]])
            print("  %-18s" % k, *("%s %.1f |" % y for y in v.items()))
        if key[1] == "repair":
            z = {k: 100*sum(x[3][k].get("saved", 0) for x in q)/(3*n) for k in q[0][3]}
            rows = []
            for pv in ("old", "axle"):
                for H in WEAK:
                    b = z[f"w{H}_55_{pv}"]; a = "" if pv == "old" else "side_axle_"
                    rows += [(f"{a}weak{H}_two", z[f"w{2*H}_55_{pv}"]-b), (f"{a}weak{H}_line", z[f"w{H}_8_{pv}"]-b)]
            rows += [(k, z[k]) for k in ("axle55", "axle18", "axle8", "need55", "need8", "needall55", "needall8", "rear18", "rear8")]
            for k, y in rows:
                if "side" not in k: f.writerow([key[0], k, "%.3f" % y])
                print("   >>", k, "%.3f" % y)
    print("seconds %.1f" % (time.time()-t0))
