"""Row B of page 9: the salt is lower than the rim, so the thread pulls upwards. And a blunt edge (blob, hairs). How often does the small scoop still bite?   python thread_up.py > thread_up.txt     CALCULATED with ../scoop_tips
Held until the thread is tight, nose 5 mm in, 100 salts, 10 cm of pull, stick 20 cm in front. Bitten = more than 38 g and not on its back, as in how_sure_small.py. The cup itself then pulls at the same slant."""
import os, sys; T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scoop_tips"); sys.path.insert(0, T); sys.dont_write_bytecode = True
from small import *; import tip3d
src = open(os.path.join(T, "tip3d.py")).read(); q = src[src.index("@njit(cache=True)\ndef pull("):src.index("def body(")].replace("@njit(cache=True)", "@njit").replace("def pull(", "def pull_h(HZ, ").replace("e[1], .01, 9.", "e[1], HZ, 9.").replace("(e[2]-.01)", "(e[2]-HZ)"); assert q.count("HZ") == 3; exec(q, tip3d.__dict__); B2 = {}
def one(a):
    hz, edge, ex, k = a
    if (edge, ex) not in B2: z = dict(Z, edge=edge); g = z.pop("s"); B2[edge, ex] = body(SC.par(g, **z), extra=((8., (22., 0, 2.)),) if ex else ())
    b = B2[edge, ex]; so, st, mu = salt(100)[k]; X, R = start(b, np.random.default_rng(k).uniform(-5, 5), .005); sp = np.array([st, so[0], .5, mu, so[3], so[4], 1., 1., 0.])
    l, _, _ = tip3d.pull_h(hz, b["C"], b["N"], b["A"], b["E"], b["EN"], X, R, b["eye"], b["M"], b["IB"], sp, .0015, .1, 0, int(.1 / .1 / .0015), .2, b["tip"]); return l[-20:, 1].mean() / 9.81e-3, abs(l[-1, 2])
if __name__ == "__main__":
    with Pool(4) as p:
        for edge in (.36, .6, 1.):
            for hz in (.005, .01, .02, .03, .04, .05):
                r = np.array(p.map(one, [(hz, edge, 0, k) for k in range(100)], chunksize=5)); print(f"edge {edge} mm, stick {hz*1e3:2.0f} mm above the salt: bitten {100*np.mean((r[:,0]>38)&(r[:,1]<120)):3.0f}, middle {np.median(r[:,0]):3.0f} g", flush=True)
