"""Does the push on the nose, taken from cone tests, fit the two MEASURED drag tests in dry sand? And how much does the start depth matter?"""
import sys; from check_drag import *; from from_cad import *
if sys.argv[1] == "0":
    for q in (0, .05, .1, .24, .5, 1.0):
        A = replace(ac14, q=q*1e6, te=.010, tn=.010, nw=.09, w0=.06, w1=.09); B = replace(plough, q=q*1e6, te=.004, tn=.004, nw=.03, w0=.03, w1=.10)
        a = [run(A, s, .6, .002)[-30:, 1].mean() for s in S["dry sand"]]; b = [run(B, s, 1.2, .002)[:, 1].max() for s in S["dry sand"]]
        print(f"dry sand hardness {q:4} MPa: ship model {np.median(a):4.0f} ({min(a):.0f}-{max(a):.0f}) N, measured 25-27 | plough {np.median(b):4.0f} ({min(b):.0f}-{max(b):.0f}) N, measured 58-90", flush=True)
else:
    for h in ("wide", "firm"):
        a, _ = anchor(head(h))
        for st in (.0005, .002, .005, .010, .015, .025): print(h, f"nose starts {st*1e3:4.1f} mm deep:", " | ".join(f"{n[:7]} {np.mean([run(a, s, .6, .002, line0=3.5, start=st)[:,1].max() >= NEED.get(n,75) for s in L])*100:3.0f}%" for n, L in S.items()), flush=True)
