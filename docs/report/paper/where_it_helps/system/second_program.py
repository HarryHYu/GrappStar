"""Second program, rules after the attack (RULES.md last part, RULES2.md). One rover at a time."""
import csv, math, sys
from collections import Counter
from multiprocessing import Pool
import numpy as np

def spread(a, lo, hi, z):
    return a*(hi/a)**(z/1.645) if z > 0 else a*(a/lo)**(z/1.645)

def curve(a, b, d):
    v = a+(b-a)*((d-.3)/.7)**1.5 if d <= 1 else b*(1+(d-1)/.5)
    return max(v, a)

G, T35 = 9.81, math.tan(math.radians(35))
# set kg, winch, rope, side, middle hold, p, whole, tries, tested, there, works
F, B = "front", "behind"
MACH = {"today, alarm + back out": ((6.26, 6.26), 40, 55, F, 6, None, .9, 1, False, 1, 1),
        "today, without both": ((6.26, 6.26), 40, 55, F, 6, None, .9, 1, False, 1, 1),
        "launcher cocks itself (B2, 3 throws)": ((.95, 1.25), 80, 3, F, 47, .60, .8, 3, True, 1, 1),
        "launcher cocked by hand (B2, 1, no test)": ((.95, 1.25), 80, 3, F, 47, .60, .8, 1, False, 1, 1),
        "arm every 4 m (0.9)": ((1.5, 1.9), 80, 3, B, 50, .60, 1, 3, True, .9, .85),
        "arm, camera chooses (0.35)": ((1.5, 1.9), 80, 3, B, 50, .60, 1, 3, True, .35, .85),
        "lever (0.9, 3 tries)": ((.9, 1.1), 80, 3, B, 50, .60, 1, 3, True, .9, .85),
        "person (0.9)": ((.4, .7), 80, 3, B, 50, .85, 1, 3, True, .9, 1)}
XTRA = {"lever, 1 try": (*MACH["lever (0.9, 3 tries)"][:7], 1, *MACH["lever (0.9, 3 tries)"][8:]),
        "lever, 0.35": (*MACH["lever (0.9, 3 tries)"][:9], .35, .85)}
BASE = dict(stay_first=True, armfail_stays=False, T2=False)
ALT = {"base": {}, "stay counted after backing": dict(stay_first=False), "broken arm = stays out": dict(armfail_stays=True)}
# set 2: S, F, X at d = .4, .8, 1
K10 = ((1.05, 1.45, 1.62), (.55, .79, 1.21), (.12, .49, .70))
K5 = tuple((a, a+(b-a)*(q[1]-q[0])/(q[2]-q[0]), b) for (a, b), q in zip(((1.13, 2.31), (.61, 1.36), (.26, .83)), K10))

def line(v, d):
    if d <= .8: y = v[0]+(v[1]-v[0])*(d-.4)/.4
    else: y = v[1]+(v[2]-v[1])*(d-.8)/.2
    return max(0., y)

def ground(c, d, o=BASE):
    """S, D, T at depth d."""
    if c["set"] == 1: return curve(c["s0"], c["s1"], d), curve(c["d0"], c["d1"], d), c["T"]
    w = math.log(c["M"]/5)/math.log(2)
    S, Fr, X = (line(a, min(d, 1))*(1-w)+line(b, min(d, 1))*w for a, b in zip(K5, K10))
    over = 1+max(0, d-1)/.5
    belly = c["belly"]*max(0, d-.8)/.7
    return S*c["f"]*over+belly, Fr*c["f"]*over+belly, (Fr-X)*(over if o["T2"] else 1)+c["dT"]

def draw(r, M, which, o=BASE):
    while True:
        c = dict(set=which, M=M, d=r.uniform(.3, 1.5), dead=r.random() < .15)
        c["b"] = math.radians(r.uniform(0, 2) if r.random() < .5 else r.uniform(2, 20))*(1 if r.random() < .5 else -1)
        if which == 1:
            z = r.normal()
            c["s0"], c["s1"] = spread(.72, .5, .97, z), spread(1.3, .5, 2.3, z)*(5/M)**.15
            c["d0"], c["d1"], c["T"] = r.uniform(.05, .2), spread(.65, .3, 1.2, r.normal()), r.uniform(.09, .35)
        else:
            c["f"], c["dT"], c["belly"] = spread(1., .7, 1.4, r.normal()), r.uniform(-.13, .13), r.uniform(.1, .4)
        S, D, T = ground(c, c["d"], o)
        if c["dead"] or (D-T)*math.cos(c["b"])+math.sin(c["b"]) > 0: break
    c.update(k=r.uniform(.6, 1.1), intime=r.random() < .60, u=r.random(), um=r.random(), z1=r.normal(), zp=r.normal(),
             there=r.random(), works=r.random(), line=r.random())
    # line, whole, sits, z2, reach, drag, "2nd/3rd works", bad anchor passes
    c["tries"] = [(r.random(), r.random(), r.random(), r.normal(), r.uniform(.7, 1.1), r.normal(), r.random(), r.random()) for _ in range(3)]
    return c

def play(c, name, mach, hard, o=BASE, talk=False):
    ms, winch, rope, side, mid, p, whole, n, tested, there, works = mach
    M, b, dead = c["M"], c["b"], c["dead"]
    cb, sb, sg = math.cos(b), math.sin(b), (1 if side == F else -1)
    bare = "without" in name
    d = c["d"] if dead or bare or not c["intime"] else .3+(c["d"]-.3)*c["u"]
    S, D, T = ground(c, d, o)
    back = not dead and not bare and c["k"]*D*cb-T*cb-sb <= 0
    # need, limits
    W, L = (M+ms[0]+(ms[1]-ms[0])*c["um"])*G, .3*(M/5)**(1/3)
    off = S*cb+sg*sb
    on = off if dead else min(off, (D-T)*cb+sb if side == F else c["k"]*D*cb-T*cb-sb)
    N, Noff = W*max(.1, on), W*max(.1, off)
    sink = d*.06*(M/5)**.29
    lever = max((.55 if rope == 55 else .15*(M/5)**(1/3)+rope/100)-sink, 0)+.6*sink
    tip = W*(.5*L*cb+sg*.35*L*sb)/lever*2/3
    slope = 1-max(0, sg*math.tan(b))/T35
    test = min(1.5*N, winch, tip, Noff) if hard else 5*M
    # the anchor
    state, hold = "ok", 0.
    if side == B and c["there"] >= there: state = "lost: none set"
    elif c["works"] >= works: state = "stay" if o["armfail_stays"] else "lost: arm broken"
    else:
        pp = 1 if p is None else min(.98, max(.02, p+.2*c["zp"]))
        passed = False
        for i, (li, wh, us, z2, reach, zd, again, bad) in enumerate(c["tries"][:n]):
            hold = 0.
            if side == F:
                if i and again >= .6: continue
                if li >= .9: continue
                if wh >= whole: state = "lost: blade broken"; break
                if p is not None and 3.0*reach-spread(.6, .3, 1.2, zd)-.5 < .6: continue
            hold = (mid*math.exp(.35*c["z1"]+.42*z2) if us < pp else 5.)*slope
            if tested and (hold >= test or (not hard and bad < .05)): passed = True; break
        if tested and not passed and state == "ok":
            if side == B: state = "stay"
            elif hard: state = "lost: gives up"
        if side == B and state == "ok" and c["line"] >= .9: state = "lost: line"
    if talk: print(f"  S={S:.4f} D={D:.4f} T={T:.4f} W={W:.2f} N={N:.2f} hold={hold:.2f} tip={tip:.2f} test={test:.2f} back={back} {state}")
    if state == "stay" and o["stay_first"]: return "stay"
    if back: return "back"
    if state != "ok": return state
    if min(hold, winch, tip) >= N: return "anchor"
    return "lost: winch" if N > winch else "lost: tips" if tip < N else "lost: hold"

def run(job):
    which, M, n, T2 = job
    r = np.random.default_rng([822, which, M])
    out = Counter()
    for _ in range(n):
        c = draw(r, M, which, {**BASE, "T2": T2})
        for name, m in {**MACH, **XTRA}.items():
            for hard in (False, True):
                for a, ch in ALT.items():
                    if a != "base" and (T2 or m[3] == F): continue
                    out[which, T2, a, name, hard, play(c, name, m, hard, {**BASE, "T2": T2, **ch})] += 1
        if not c["dead"] and not T2:   # back out without any alarm
            S, D, T = ground(c, c["d"]); cb = math.cos(c["b"])
            out[which, "noalarm"] += c["k"]*D*cb-T*cb-math.sin(c["b"]) <= 0
        out[which, T2, "dead"] += c["dead"]; out[which, T2, "deep"] += c["d"]
    return out

if __name__ == "__main__":
    for M in (5, 7, 10):
        print(M, [[round(v, 3) for v in ground(dict(set=2, M=M, f=1, dT=0, belly=.25), d)] for d in (.3, .4, .8, 1, 1.5)])
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    with Pool(2) as p:
        t = sum(p.map(run, [(w, M, n//3+(i < n % 3), T2) for w, T2 in ((1, False), (2, False), (2, True)) for i, M in enumerate((5, 7, 10))], chunksize=1), Counter())
    rows = {}
    for k, v in t.items():
        if len(k) == 6: rows.setdefault(k[:5], Counter())[k[5]] += v
        else: print(k, round(v/n, 4))
    with open("second_program.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("set,T_doubles,reading,machine,test,backs_out,anchor,stayed_out,lost".split(","))
        for k, c in sorted(rows.items(), key=lambda q: (q[0][0], q[0][1], q[0][2] != "base", q[0][2], q[0][4])):
            v = [100*sum(y for x, y in c.items() if x.startswith(s))/n for s in ("back", "anchor", "stay", "lost")]
            assert abs(sum(v)-100) < 1e-6
            w.writerow([*k[:4], "hard" if k[4] else "5 N/kg", *("%.2f" % x for x in v)])
            print(k[0], "T2" if k[1] else "", k[2], "|", k[3], "|", "hard" if k[4] else "5N/kg", *("%.1f" % x for x in v),
                  {x[6:]: round(100*y/n, 1) for x, y in c.items() if x.startswith("lost")} if k[2] == "base" and not k[1] else "")
