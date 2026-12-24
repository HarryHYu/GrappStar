"""How much does the answer hang on my choices?  Also: nose pressed in by hand, and a plough like the measured one.   python doubt.py > doubt.txt   Stirred sand, starts 3, 15, 30, 45, 60 degrees; digs in, of 100 (24 sands)"""
from compare import *; import compare
D["plough like the measured one, 250 g"] = dict(L=150., W=100., ang=22., Ls=270., vee=K(20), nose_g=135.)
CH = {"as in compare.py": {}, "pressing down twice as strong against level": dict(shape=2.), "sand half as strong": dict(half=.5), "sand twice as strong": dict(half=2.), "hand 0.7 m away, not 2 m": dict(dist=.7), "pulled at 5 cm/s": dict(U=.05, dt=.008), "steps half as long": dict(dt=.001), "nose pressed 20 mm in": dict(sink=.02), "nose pressed 30 mm in": dict(sink=.03)}
def job(a):
    nm, k, roll, ch = a; q = dict(CH[ch]); h = q.pop("half", 1.)
    if nm not in C: q_ = {**E, **D[nm]}; ex = q_.pop("extra", ()); C[nm] = body(SC.par(.8125, **q_), extra=ex)
    so, st, mu = sands()[k]; so = (*so[:3], 0., so[4]*h, so[5]); l, X, R = go(C[nm], so, roll, k=st*h, cut=1., mu=mu, way=.6, **q); w = l[:, 0]; z = l[-1]
    return np.median(l[w > .3, 3]) > .3*C[nm]["L"] and abs(z[2]) < 75
if __name__ == "__main__":
    ONLY = sys.argv[1:]
    with Pool(4) as p:
        for nm, S_ in [z for z in (("as it is", CH), ("40 g more at the nose", CH), ("120 g of coins on the middle of the blade", CH), ("V 20 up + 40 g nose", CH), ("plough like the measured one, 250 g", ("as in compare.py",))) if not ONLY or z[0] in ONLY]:
            print(nm)
            for ch in S_: r = np.array(p.map(job, [(nm, k, r, ch) for r in ROLL for k in range(24)], chunksize=5), float).reshape(5, 24).mean(1); print(f"   {ch:46s}", " ".join(f"{100*v:3.0f}" for v in r), flush=True)
