"""First pull of a free wheel that sits deeper than its load explains: a critical reader's sum, done again by us. OUR OWN SIMPLE SUM, NO TEST.  python climb.py -> climb.txt
Rim pressure = k x depth^n towards the axle. k and n from 6 measured rolling depths (given to us by the reader from a report of Hambleton and Drescher, 2008, table 5.5; we have not seen the report).
Then: contact only from the angle t1 up to the surface of the sand, t1 so that the sand carries just the load; pull = the backward part of the same pressure."""
import os, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); R, B = .0575, .038; LOAD = np.array([3.8, 4.4, 7.1, 10., 13.1, 15.1]); DEPTH = np.array([2., 2.7, 5.3, 8.7, 10.7, 13.8])/1000
def forces(k, n, d, t1=0., m=4000):
    """up, back in newtons; d = depth in m; t1 = lowest angle of contact"""
    t0 = np.arccos(1-d/R); t = np.linspace(t1, t0, m); p = k*np.clip(R*(np.cos(t)-np.cos(t0)), 0, None)**n; g = lambda y: float(((y[1:]+y[:-1])/2*np.diff(t)).sum()); return B*R*g(p*np.cos(t)), B*R*g(p*np.sin(t))


def fit(n):
    u = np.array([forces(1., n, d)[0] for d in DEPTH]); k = np.exp(np.log(LOAD/u).mean()); return k, float(((np.log(LOAD/(k*u)))**2).mean()**.5)


def pull(k, n, e, load=15.):
    """pull / load at a depth of e radii"""
    lo, hi = 0., float(np.arccos(1-e))
    if forces(k, n, e*R)[0] < load: return float("nan")
    for _ in range(50): m = (lo+hi)/2; lo, hi = (m, hi) if forces(k, n, e*R, m)[0] > load else (lo, m)
    return forces(k, n, e*R, lo)[1]/load


if __name__ == "__main__":
    N = np.arange(.2, 2.01, .05); best = min(N, key=lambda n: fit(n)[1]); E = (.4, .6, .8, 1.); roll = [np.tan(.5*np.arccos(1-e)) for e in E]; o = ["OUR OWN SIMPLE SUM, NO TEST. Pull / load at 0.4, 0.6, 0.8, 1.0 wheel radii, load 15 N", "  steady rolling (formula)       "+" / ".join(f"{x:.2f}" for x in roll)]
    for n in (round(float(best), 2), .5, 1., 1.5): k, s = fit(n); v = [pull(k, n, e) for e in E]; o.append(f"  climbing out, n = {n:4.2f} (misfit {100*s:3.0f} %)  "+" / ".join(f"{x:.2f}" for x in v)+"   times rolling: "+" / ".join(f"{a/b:.2f}" for a, b in zip(v, roll)))
    o = "\n".join(o); print(o); open(H+"/climb.txt", "w").write(o+"\n")
