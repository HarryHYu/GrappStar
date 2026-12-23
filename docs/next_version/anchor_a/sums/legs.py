"""How far must the fluke be tilted when it rests on its point and two rear legs? And the best sand head near the first choice."""
import sys
from heads import *
def tilt_cases(a, tilt, soils_=("dry sand", "damp sand"), D=.6):
    out = []
    for n in soils_:
        f = []
        for s in S[n]:
            t = np.radians(tilt); b = np.radians(a.beta); ps = b - t; Lt = (1-a.aft)*a.Lf          # point 1 mm in the ground
            Hz = Lt*np.sin(t) - .001; r = run(a, s, D, .002, psi0=ps, bury=.002-(Hz + a.Ls*np.sin(ps))); f.append(r[:, 1].max())
        out.append(f"{n[:7]} {np.mean(np.array(f)>=75)*100:3.0f}% {np.median(f):4.0f}({min(f):3.0f})")
    return " | ".join(out)
J = []
for Ls, mt in ((.200, .036), (.200, .045), (.215, .045), (.215, .055), (.230, .045)):
    a = replace(WIDE, Ls=Ls, mt=mt); J.append((f"S{Ls*1000:.0f} tip{mt*1000:.0f} point+eye", lambda a=a: txt(cases(a))))
    for t in (0, 10, 20, 30): J.append((f"S{Ls*1000:.0f} tip{mt*1000:.0f} tilt {t}", lambda a=a, t=t: tilt_cases(a, t)))
for t in (0, 10, 20): J.append((f"firm tilt {t}", lambda t=t: tilt_cases(FIRM, t, ("damp sand", "dug bed", "settled loam", "firm lawn"))))
p = int(sys.argv[1])
for i, (n, f) in enumerate(J):
    if i % 4 == p: print(f"{n:24}", f(), flush=True)
