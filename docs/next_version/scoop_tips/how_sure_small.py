"""Row B of the ten drops (../which_way/DOES_IT_DIG_IN.md): the small sharp scoop, set down by hand, nose 5 mm in, pulled 10 cm through table salt, then a cup of 50 g on the thread.   python how_sure_small.py > how_sure_small.txt
CALCULATED, tip3d.py, 100 salts as in small.py.  Bitten = after 10 cm it holds more than the 38 g that at most arrive at the scoop (../scoop_drop/hold10.txt) and does not lie on its back."""
import os, sys; sys.dont_write_bytecode = True
from small import *
F = {"loose salt": {}, "loose, up to 10 degrees off": dict(roll=10), "loose, nose only laid down": dict(sink=.0005), "pressed salt, 1.5 times as firm": dict(firm=1.5), "pressed salt, 2 times": dict(firm=2.), "pressed salt, 3 times": dict(firm=3.), "pressed 2 times, nose only laid down": dict(firm=2., sink=.0005)}
W = {"row B, no coins": (), "row C, 8 g of coins": ((8., (22., 0, 2.)),)}; B2 = {}


def one(a):
    w, f, k = a; q = dict(F[f]); h = q.pop("firm", 1.); r = q.pop("roll", 5); s = q.pop("sink", .005)
    if w not in B2: z = dict(Z); g = z.pop("s"); B2[w] = body(SC.par(g, **z), extra=W[w])
    so, st, mu = salt(100)[k]; l, _, _ = go(B2[w], (*so[:3], so[3] * h, so[4] * h, so[5]), np.random.default_rng(k).uniform(-r, r), k=st * h, cut=1., mu=mu, way=.1, U=.1, dt=.0015, sink=s)
    return l[-20:, 1].mean() / 9.81e-3, abs(l[-1, 2])


if __name__ == "__main__":
    print("bitten, of 100; middle of the grams it holds after 10 cm")
    with Pool(4) as p:
        for w in W:
            print(w)
            for f in F: r = np.array(p.map(one, [(w, f, k) for k in range(100)], chunksize=5)); print(f"   {f:40s} {100 * np.mean((r[:, 0] > 38) & (r[:, 1] < 120)):3.0f}   {np.median(r[:, 0]):4.0f} g", flush=True)
