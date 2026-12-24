"""How much does a dug-in scoop still hold when the line comes steeper?  104 g scoop, dry sand, first team's drag sum only (the second team's cannot do it).  python steep.py > steep.txt
Pull it 40, 66 or 100 cm with a long low line, then turn the line to a fixed angle: most it holds on the next 3 cm (it stays where it is) and on the next 35 cm (it may dig on), as a share of the pull just before."""
import os, sys, math, copy; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../../one_scoop"]; sys.dont_write_bytecode = True; os.chdir(H+"/../../one_scoop")
import numpy as np
from multiprocessing import Pool
DEG = (2, 5, 8.5, 12, 17, 22, 31, 45)
def J(x):
    from smallest import modC, soilC, design, simC
    from nose_cost import var
    i, way = x; p, e = var(.70, "keel 1.5 x"); a = modC(**{k: v for k, v in {**p, "edge": e}.items() if k != "k"}); S = soilC("dry sand", i); r = design.pull(a, S, way, start=simC.on_ground(a), stop=150.); T = np.asarray(r["T"])[-30:].mean()
    if T < 10: return None                          # this sand never holds it
    b = copy.copy(a); b.line_d = 0.; q = (-r["depth"][-1], math.radians(r["shank"][-1]), math.radians(r["fluke"][-1])); o = []
    for w in DEG: f = np.asarray(simC.simulate(b, S, .35, start=q, dist=-1., height=math.radians(w), step=.001)["T"]); o.append((f[:30].max()/T, f.max()/T))
    return o
if __name__ == "__main__":
    print("line, degrees: "+"  ".join(f"{d:>4}" for d in DEG))
    for way in (.4, .66, 1.):
        with Pool(4) as P: R = np.array([r for r in P.map(J, [(i, way) for i in range(40)], chunksize=2) if r])
        for k, n in enumerate(("stays", "digs on")): print(f"after {100*way:3.0f} cm, {len(R)} sands, {n:8s} "+"  ".join(f"{v:4.2f}" for v in np.median(R[:, :, k], 0))+"   low tenth "+"  ".join(f"{v:4.2f}" for v in np.percentile(R[:, :, k], 10, axis=0)))
    # --- the table of HOW_FAR.md again: old share of the hold (another, lighter scoop) against the new one
    import how_far as HF; from scipy.optimize import brentq
    C = HF.curves(); FAR = (2.1, 2.4, 3.0, 3.6); ROW = {}; X = lambda d: math.degrees(math.atan2(.12, max(d, .02)))
    for t in FAR:
        rng_ = lambda d: HF.TH.fly(HF.TH.leave(d, .104), .104)[0]; d = 163. if t == 2.1 else 241. if t == 3.6 else brentq(lambda d: rng_(d)-t, 120, 260); v = HF.TH.leave(d, .104); ROW[t] = (698+34*(d-163)/78, (HF.TH.fly(v*.93, .104, T0=.3)[0]/t, 1, HF.TH.fly(v*1.05, .104, T0=.05)[0]/t))
    old = HF.ANG; new = lambda q: (lambda d: np.interp(X(d), [0, 12, 17, 22, 31, 45, 80], q)); V = {"old": old, "new": new([1, 1, .83, .66, .43, .25, .1]), "new, worst tenth of the sands": new([1, .95, .74, .57, .30, .21, .08])}
    print("\nof 100 simulated sands and throws, 104 g: plain 60 cm (harsh).  Rover may come to 10 cm (plain) or 50 cm (harsh) before the scoop")
    for sh in (.3, .5, .8):
        for kg in (2, 3, 5):
            for n, f in V.items(): HF.ANG = f; print(f"  share {sh}, {kg} kg, {n:30s}: "+" | ".join(f"{t} m {100*HF.chance(C['104 g'], t, ROW[t][1], sh, kg+(ROW[t][0]+147)/1000, kg, .6)[0]:3.0f} ({100*HF.chance(C['104 g'], t, ROW[t][1], sh, kg+(ROW[t][0]+147)/1000, kg, .6, True)[0]:3.0f})" for t in FAR))
    HF.ANG = old
