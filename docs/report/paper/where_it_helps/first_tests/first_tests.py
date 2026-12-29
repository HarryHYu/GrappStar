"""Which measurement narrows the answer most? Rules: RULES.md. CALCULATED FROM GUESSES.  python first_tests.py [a|b] -> gap.csv / range.csv, first_tests.txt"""
import csv, os, sys, numpy as np; from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../system"); from chain import grain, span, grow, S1, D1, PUSH, G, play, pc, good, rovers, M, P
BASE = dict(mix=None, alarm=.6, stop=1., k=0., sits=.6, hold=1., whole=.8, line=.9, tip=2/3, dead=.15, down=.5); SPAN = dict(mix=(0, 1), alarm=(.35, .9), stop=(.6, 1.), k=(-.2, .2), sits=(.35, .8), hold=(.6, 1.5), whole=(.62, .98), line=(.7, 1.), tip=(.5, 1.), dead=(.05, .3), down=(.3, .7))


def draws(n, seed):
    r = np.random.default_rng(seed); kg = r.choice([5., 7., 10.], n); u = lambda a=0., b=1.: r.uniform(a, b, n); z = lambda: r.standard_normal(n)
    return dict(kg=kg, d=u(.3, 1.5), b0=np.radians(np.where(u() < .5, u(0, 2), u(2, 20))), ud=u(), udead=u(), zs=z(), z1=z(), d0=u(.05, .2), T=u(.09, .35), zg=z(), dT=u(-.13, .13), belly=u(.1, .4), k=u(.6, 1.1), ua=u(), us=u(), um=u(), za=z(), zb=z(), zp=z(), usit=u(), ul=u(), uw=u(), ut=u(.7, 1.1), zd=z())


def shares(w, d, k):
    """X, B, F, S at depth d in set 1 and in set 2"""
    s0 = span((.72, .5, .97), w["zs"]); a = np.maximum(grow(d, s0, (5/w["kg"])**.15*span(S1, w["zs"]), 2), s0); D = grow(d, w["d0"], span(D1, w["z1"]), 2); one = (D-w["T"], k*D-w["T"], D, a)
    S, F, X = grain(w["kg"], d); f = span((1., .7, 1.4), w["zg"]); Y = w["belly"]*np.clip((d-.8)/.7, 0, None); D = F*f+Y; T = F-X+w["dT"]; return one, (D-T, k*D-T, D, S*f+Y)


def world(w, mix, q):
    """mix: for X, B, F, S the share of set 2. -> rovers out of 100 stuck, by reversing, by the anchor"""
    kg = w["kg"]; b = w["b0"]*np.where(w["ud"] < q["down"], -1, 1); c, s = np.cos(b), np.sin(b); dead = w["udead"] < q["dead"]; k = w["k"]+q["k"]
    def at(d): one, two = shares(w, d, k); return [(1-m)*x+m*y for m, x, y in zip(mix, one, two)]
    X0 = at(w["d"])[0]; stuck = dead | (X0*c+s > 0); d = np.where((w["ua"] < q["alarm"]) & ~dead, .3+(w["d"]-.3)*w["us"]*q["stop"], w["d"]); X, B, F, S = at(d); back = stuck & ~dead & (B*c-s <= 0)
    W = (kg+.95+.3*w["um"])*G; off = W*(S*c+s); N = np.maximum(np.where(dead, off, np.minimum(off, W*(X*c+s))), .1*W); L = .3*(kg/5)**(1/3); sunk = d*.06*(kg/5)**.29; lever = np.maximum(L/2+.03-sunk, 0)+.6*sunk; tip = W*(.5*L*c+.35*L*s)/lever*q["tip"]
    sits = w["usit"] < np.clip(q["sits"]+.2*w["zp"], .02, .98); hold = np.where(sits, 47*q["hold"]*np.exp(.35*w["za"]+.42*w["zb"]), 5.)*(1-np.tan(np.maximum(b, 0))/np.tan(np.radians(35))); fly = 3*w["ut"]-span((.6, .3, 1.2), w["zd"])-.5 >= .6
    pull = stuck & ~back & (w["ul"] < q["line"]) & (w["uw"] < q["whole"]) & fly & (np.minimum(np.minimum(hold, 80), tip) >= N); n = stuck.sum(); return 100*(back.sum()+pull.sum())/n, 100*back.sum()/n, 100*pull.sum()/n


def gap(fixed, w, what=0):
    out = []
    for truth in (0., 1., .5): r = [world(w, [truth if n in fixed else own for n in "XBFS"], BASE)[what] for own in (0., 1.)]; out.append(r)
    return out


def one(a):
    fix, val, seed, n = a; r = np.random.default_rng(seed); q = {k: r.uniform(*v) for k, v in SPAN.items()}
    for f in (fix or "").split("+") if fix else (): q[f] = SPAN[f][0]+val*(SPAN[f][1]-SPAN[f][0])
    return world(draws(n, seed+10**6), [q["mix"]]*4, q)


if __name__ == "__main__":
    o = []; part = sys.argv[1] if len(sys.argv) > 1 else "ab"
    if "a" in part:
        w = draws(200000, 1); o.append("CALCULATED FROM GUESSES. Check against chain.py: "+", ".join(f"set {t+1} {world(w, [t]*4, BASE)[0]:.1f} / {good(pc(play(rovers(40000, 1, P, two=bool(t)), P, **M['light launcher, cocked by hand']))):.1f}" for t in (0, 1)))
        o.append("SUM A: rovers out of 100, set 1 / set 2, if the scale shows set 1's, set 2's, half of both | gap left | the same for reversing alone, for the anchor alone"); R = []
        for fixed in ("", "X", "B", "F", "S", "XB", "XS", "BS", "XBS"):
            g = [gap(fixed, w, i) for i in (0, 1, 2)]; m = [np.mean([abs(a-b) for a, b in x]) for x in g]; R.append([fixed or "nothing"]+[round(float(v), 1) for p in g[0] for v in p]+[round(float(v), 1) for v in m]); o.append(f"  {fixed or 'nothing':8s} "+"   ".join(f"{a:4.1f} / {b:4.1f}" for a, b in g[0])+f" | {m[0]:4.1f} | {m[1]:4.1f} | {m[2]:4.1f}")
        c = csv.writer(open(HERE+"/gap.csv", "w", newline="")); c.writerow("fixed,s1_if1,s2_if1,s1_if2,s2_if2,s1_ifhalf,s2_ifhalf,gap_all,gap_reversing,gap_anchor".split(",")); c.writerows(R)
    if "b" in part:
        N, n = 700, 4000; jobs = [(None, 0, 10**7+i, n) for i in range(3500)]+[(k, v, 10**7+i, n) for k in SPAN for v in (.1, .3, .5, .7, .9) for i in range(N)]
        with Pool() as p: r = np.array(p.map(one, jobs, chunksize=50))
        wid = lambda x: np.percentile(x, 95)-np.percentile(x, 5); a = r[:3500, 0]; full = wid(a); o.append(f"SUM B: all worlds, rovers out of 100: middle {np.median(a):.0f}, 5th to 95th {np.percentile(a, 5):.0f} to {np.percentile(a, 95):.0f}, width {full:.1f}. Width if one number is known, and how much narrower"); R = []
        for j, k in enumerate(SPAN): x = r[3500+j*5*N:3500+(j+1)*5*N, 0].reshape(5, N); m = np.mean([wid(y) for y in x]); R.append([k, round(float(m), 1), round(float(full-m), 1), round(float(100*(full-m)/full))])
        R.sort(key=lambda t: t[1]); [o.append(f"  {t[0]:8s} {t[1]:5.1f}   -{t[2]:4.1f}   {t[3]:3.0f} %") for t in R]; c = csv.writer(open(HERE+"/range.csv", "w", newline="")); c.writerow("known,width,narrower,percent".split(",")); c.writerow(["nothing", round(float(full), 1), 0, 0]); c.writerows(R)
    if "c" in part:
        KNOWN = {"pulls on the car, forward and back": "mix+k", "blade laid by hand and dragged": "sits+hold", "tipping pull": "tip", "line pulled out of sand": "line", "alarm on the real rover (no kitchen test)": "alarm+stop", "pulls, then the blade": "mix+k+sits+hold", "pulls, then tipping": "mix+k+tip", "pulls, then the line": "mix+k+line", "pulls, blade, tipping": "mix+k+sits+hold+tip", "pulls, blade, line": "mix+k+sits+hold+line"}
        N, n, A = 1500, 4000, 12000; jobs = [(None, 0, 10**7+i, n) for i in range(A)]+[(k, v, 10**7+i, n) for k in KNOWN.values() for v in (.1, .3, .5, .7, .9) for i in range(N)]
        with Pool() as p: r = np.array(p.map(one, jobs, chunksize=50))[:, 0]
        wid = lambda x: np.percentile(x, 95)-np.percentile(x, 5); full = wid(r[:A]); o.append(f"SUM C: width with nothing known {full:.1f} ({np.percentile(r[:A], 5):.0f} to {np.percentile(r[:A], 95):.0f}). Width if a test tells its numbers, and how much narrower"); R = [["nothing", round(float(full), 1), 0, 0]]
        for j, k in enumerate(KNOWN): m = np.mean([wid(y) for y in r[A+j*5*N:A+(j+1)*5*N].reshape(5, N)]); R.append([k, round(float(m), 1), round(float(full-m), 1), round(float(100*(full-m)/full))]); o.append(f"  {k:44s} {m:5.1f}   -{full-m:4.1f}   {100*(full-m)/full:3.0f} %")
        c = csv.writer(open(HERE+"/tests.csv", "w", newline="")); c.writerow("known,width,narrower,percent".split(",")); c.writerows(R)
    open(HERE+f"/first_tests_{part}.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
