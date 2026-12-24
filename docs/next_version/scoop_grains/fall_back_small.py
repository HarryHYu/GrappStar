"""Rows B and C of the ten drops (../which_way/DOES_IT_DIG_IN.md): the small scoop laid down by hand in table salt. Held until the thread is tight (0 s), or let go for 3 s?   CALCULATED with ../scoop_tips.   python fall_back_small.py > fall_back_small.txt
Bitten = as in ../scoop_tips/how_sure_small.py: after 10 cm more than 38 g, not on its back. 100 salts a line"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scoop_tips")); sys.dont_write_bytecode = True
from small import *
W = {"no coins": (), "8 g of coins": ((8., (22., 0, 2.)),)}; B2 = {}
def make(w): z = dict(Z); g = z.pop("s"); return body(SC.par(g, **z), extra=W[w])
def one(a):
    w, rest, firm, ro, sink, k = a; b = B2.setdefault(w, None) or B2.__setitem__(w, make(w)) or B2[w]; so, st, mu = salt(100)[k]; n = int(rest / .0015)
    l, _, _ = go(b, (*so[:3], so[3] * firm, so[4] * firm, so[5]), np.random.default_rng(k).uniform(-ro, ro), k=st * firm, cut=1., mu=mu, way=.1, U=.1, dt=.0015, sink=sink, rest=rest); i = max(n - 1, 0); return l[-20:, 1].mean() / 9.81e-3, abs(l[-1, 2]), l[i, 4] * 1e3, abs(l[i, 2])
if __name__ == "__main__":
    for w in W: b = make(w); X, R = start(b, 0., 0.); print(f"{w}: {b['M']*1e3:.1f} g, balance point {((X+R@b['tip'])[0]-X[0])*1e3:.0f} mm behind the nose")
    with Pool(4) as p:
        for w in W:
            for firm, ro in ((1., 5), (1., 10), (2., 5)):
                for sink in (.0005, .005):
                    for rest in (0., 3.):
                        r = np.array(p.map(one, [(w, rest, firm, ro, sink, k) for k in range(100)], chunksize=5)); print(f"{w:12s} | salt {firm:.0f} times as firm, laid up to {ro:2d} degrees off, nose {sink*1e3:.1f} mm in | {'let go 3 s' if rest else 'held':10s} | bitten {100*np.mean((r[:,0]>38)&(r[:,1]<120)):3.0f}, middle {np.median(r[:,0]):3.0f} g | before the pull: line end {np.median(r[:,2]):3.0f} mm up, on its side {np.median(r[:,3]):2.0f} degrees", flush=True)
