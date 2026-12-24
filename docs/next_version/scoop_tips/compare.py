"""Changes that cost almost nothing: does the scoop still tip?   python compare.py [set] > compare.txt   24 sands, five starts, edge hardness counted 0.4 and in full"""
import sys; from tip3d import *; from multiprocessing import Pool
E = dict(edge=.32); K = math.radians
D = {"as it is": {}, "line end 20 % shorter arm": dict(Ls=265*.8125*.8), "arm 20 % longer": dict(Ls=265*.8125*1.2), "arm fixed 25 mm further forward": dict(hinge=41.), "steeper, 34 degrees": dict(ang=34.), "flatter, 22 degrees": dict(ang=22.),
     "blade 20 % wider": dict(W=184*.8125*1.2), "blade 20 % narrower": dict(W=184*.8125*.8), "20 g more at the nose": dict(nose_g=30.), "40 g more at the nose": dict(nose_g=50.), "no coins at the line end": dict(eye_g=.5), "hoop 30 % lower": dict(hoopz=91*.7), "hoop 30 % higher": dict(hoopz=91*1.3),
     "V, sides 10 degrees up": dict(vee=K(10)), "V, sides 20 degrees up": dict(vee=K(20)), "sides 10 degrees down": dict(vee=K(-10)), "sides 20 degrees down": dict(vee=K(-20)), "fins 20 mm down": dict(fin=20.), "fins 40 mm down": dict(fin=40.), "wings 20 mm out": dict(wing=20.), "wings 40 mm out": dict(wing=40.),
     "V 15 up + arm 20 % longer": dict(vee=K(15), Ls=258.), "V 20 up + 20 g nose": dict(vee=K(20), nose_g=30.), "V 15 up + arm longer + 20 g nose": dict(vee=K(15), Ls=258., nose_g=30.), "V 20 up + arm longer + 20 g nose": dict(vee=K(20), Ls=258., nose_g=30.), "wider + arm longer + 20 g nose": dict(W=179.4, Ls=258., nose_g=30.), "V 15 up + wider + arm longer + 20 g nose": dict(vee=K(15), W=179.4, Ls=258., nose_g=30.), "V 30 up": dict(vee=K(30)), "V 20 up + 40 g nose": dict(vee=K(20), nose_g=50.), "arm longer + 40 g nose": dict(Ls=258., nose_g=50.), "80 g more at the nose": dict(nose_g=90.), "80 g of coins on the middle of the blade": dict(extra=((80., (75., 0, 4.)),)), "120 g of coins on the middle of the blade": dict(extra=((120., (75., 0, 5.)),)), "V 15 up + arm longer + 40 g nose": dict(vee=K(15), Ls=258., nose_g=50.)}
ROLL = (3, 15, 30, 45, 60); C = {}
def job(a):
    nm, k, roll, cut = a
    if nm not in C: q = {**E, **D[nm]}; ex = q.pop("extra", ()); C[nm] = body(SC.par(.8125, **q), extra=ex)
    so, st, mu = sands()[k]; so = (*so[:3], 0., so[4], so[5]) if cut < 0 else so; cut = abs(cut); l, X, R = go(C[nm], so, roll, k=st, cut=cut, mu=mu, way=.6); w = l[:, 0]; z = l[-1]; L = C[nm]["L"]; i = w > .3
    dug = np.median(l[i, 3]) > .3*L and abs(z[2]) < 75; return dug, abs(z[2]), l[-1, 1], abs(l[w == 0][-1, 2]), l[:, 5].max()
def study(names, p, n=24, cuts=(.4, 1.)):
    J = [(nm, k, r, c) for nm in names for c in cuts for r in ROLL for k in range(n)]; r_ = np.array(p.map(job, J, chunksize=6), float).reshape(len(names), len(cuts), len(ROLL), n, 5); return r_
def lab(cuts, c): return "salt     " if cuts[0] == 1. else "stirred  " if cuts[c] < 0 else "edge x%.1f" % cuts[c]
def show(names, r, base, cuts=(.4, 1.)):
    for a, nm in enumerate(names):
        for c in range(len(cuts)):
            x = r[a, c]; up = x[..., 0]*(x[..., 1] < 20)
            print(f"{nm if c == 0 else '':32s} {lab(cuts, c)}  digs in, of 100: " + " ".join(f"{100*v:3.0f}" for v in x[..., 0].mean(1)) + "   of them upright: " + " ".join(f"{100*v:3.0f}" for v in up.mean(1)) + f"   rests at {np.median(x[-1, :, 3]):.0f}, ends at {np.median(x[-1, x[-1, :, 0] > 0, 1]) if x[-1, :, 0].any() else np.nan:.0f} degrees; hold from 3 degrees {np.median(x[0, :, 2])/base:.2f}, from 60 {np.median(x[-1, :, 2])/base:.2f}" + (f"  (balance error {x[..., 4].max():.2f})" if x[..., 4].max() > .05 else ""), flush=True)
if __name__ == "__main__":
    CUTS = (-1.,) if "loose" in sys.argv else (.4, 1.)          # loose: stirred sand, no hardness at the surface, 0.25 MPa at 10 cm
    print("starts at 3, 15, 30, 45, 60 degrees; 'digs in' = nose more than a third of the blade deep between 30 and 60 cm of way, not on its back"); N = [n for n in D if len(sys.argv) < 2 or n in sys.argv[1:] or n == "as it is"]
    with Pool(4) as p:
        for i in range(0, len(N), 3): q = N[i:i+3]; R_ = study(q, p, cuts=CUTS); base = np.median(R_[0, 0, 0, :, 2]) if i == 0 else base; show(q, R_, base, CUTS)
