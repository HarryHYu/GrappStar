"""The small scoop of the kitchen table (0.25 of the drawing), old shape and V, in dry sand.   python small.py > small.txt   Edge 0.36 mm, no coins unless said"""
from compare import *; import compare
Z = dict(s=.25, edge=.36, eye_g=.01, nose_g=.01); V = {"small, as it is": {}, "small, 2.5 g at the nose": dict(nose_g=2.5), "small, 4 g at the nose": dict(nose_g=4.), "small, 8 g of coins on the middle of the blade": dict(extra=((8., (22., 0, 2.)),)), "small V 20": dict(vee=K(20)), "small V 20, 2.5 g at the nose": dict(vee=K(20), nose_g=2.5), "small V 20, 4 g at the nose": dict(vee=K(20), nose_g=4.), "small V 20, 8 g of coins on the middle": dict(vee=K(20), extra=((8., (22., 0, 6.)),))}
def salt(n=24):
    """freshly stirred table salt as in ../table_test/table_sums.py: no hardness at the surface, 0.2 to 0.6 N/cm3 below"""
    u = np.random.default_rng(2).random((n, 3)); f = lambda a, b, x: a+(b-a)*x; return [((f(11.3e3, 12.8e3, x[0]), 0, 0., 0., f(.02e6, .06e6, x[0]), x[2]), f(1.5e5, 5e5, x[0]), f(.35, .55, x[1])) for x in u]
def job(a):
    nm, k, roll, cut = a; q = {**Z, **V[nm]}; s = q.pop("s"); ex = q.pop("extra", ())
    if nm not in C: C[nm] = body(SC.par(s, **q), extra=ex)
    so, st, mu = salt()[k] if cut < 2 else sands()[k]; cut = 1. if cut > 1 else cut; b = C[nm]; l, X, R = go(b, so, roll, k=st, cut=cut, mu=mu, way=.15, U=.1, dt=.0015, sink=.0005); w = l[:, 0]; z = l[-1]; i = w > .08
    dug = np.median(l[i, 3]) > .3*b["L"] and abs(z[2]) < 75; return dug, abs(z[2]), l[np.searchsorted(w, .1), 1]/9.81*1e3, abs(l[w == 0][-1, 2]), l[:, 5].max()
if __name__ == "__main__":
    compare.job = job
    print("starts at 3, 15, 30, 45, 60 degrees; hold = grams on the thread after 10 cm")
    with Pool(4) as p:
        for nm in V: r = np.array(p.map(job, [(nm, k, r, c) for c in (1.,) for r in ROLL for k in range(24)], chunksize=6), float).reshape(1, 1, 5, 24, 5); show([nm], r, 1., (1.,))
