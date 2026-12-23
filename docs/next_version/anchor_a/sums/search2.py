"""Second search near the best shapes, now also over the shank thickness. Dry sand judged at 60 and 100 cm of drag."""
import sys, time, numpy as np
from dragsim import *; from soils import soils
S = soils(); NEED = {"dug bed": 50}
def mass(x): return (x["Lf"]*x["wf"]*.0022*1.35 + x["Ls"]*.013*x["ts"] + 5e-6)*1200 + .015
def build(x): return Anchor("s", x["Lf"], x["wf"], .0022, x["Ls"], .013, x["ts"], x["be"], mass(x), .15, .08, .6e-3, .22, x["edge"], 0, 0, x["mt"])
def rate(a, starts=(.0005, .002), line0=3.5):
    out = {}
    for n, L in S.items():
        f = [run(a, s, .6, .002, line0=line0, start=st)[:, 1].max() for s in L for st in starts]; f = np.array(f); out[n] = (np.mean(f >= NEED.get(n, 75)), np.median(f), np.quantile(f, .1))
    return out
def txt(r): return " | ".join(f"{n[:7]} {v[0]*100:3.0f}% {v[1]:4.0f}({v[2]:3.0f})" for n, v in r.items())
if __name__ == "__main__":
    rng = np.random.default_rng(int(sys.argv[1])); t = time.time()
    lo = dict(Lf=.115, wr=.75, sr=1.6, be=30, edge=.15, mt=.015, ts=.0025); hi = dict(Lf=.15, wr=1.05, sr=2.6, be=38, edge=.35, mt=.055, ts=.005); best = None
    while time.time()-t < 100:
        if best is None or rng.random() < .35: g = {k: rng.uniform(lo[k], hi[k]) for k in lo}
        else: g = {k: float(np.clip(best[1][k]+rng.normal()*.15*(hi[k]-lo[k]), lo[k], hi[k])) for k in lo}
        x = dict(g); x["wf"] = g["Lf"]*g["wr"]; x["Ls"] = g["Lf"]*g["sr"]
        r = rate(build(x)); m = mass(x)+x["mt"]; sc = sum(v[0] for v in r.values()) + 2*r["dry sand"][0] - max(0, m-.11)*10
        if best is None or sc > best[0]: best = (sc, g)
        print(f"{sc:.2f} L{x['Lf']*1000:.0f} w{x['wf']*1000:.0f} S{x['Ls']*1000:.0f} b{x['be']:.0f} e{x['edge']:.2f} mt{x['mt']*1000:.0f} ts{x['ts']*1000:.1f} m{m*1000:.0f}g | {txt(r)}", flush=True)
