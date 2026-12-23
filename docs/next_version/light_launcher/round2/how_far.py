"""How far must the scoop be thrown?  Everything CALCULATED or GUESSED (G).  python how_far.py  (about a minute; pull curves are kept in curves.npz)
Rescue, step by step: the scoop drags until it holds what the rover needs, then the rover moves.  The nearer the rover, the steeper the line and the less the scoop holds."""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+"/../../one_scoop"]; os.chdir(H+"/../../one_scoop")
import numpy as np, throw as TH
W = np.arange(0, 2.51, .01); KINDS = {"69 g": (.60, {}), "104 g": (.70, {}), "104 g, 33 deg": (.70, dict(ang=33)), "104 g, 37 deg": (.70, dict(ang=37)), "140 g": (.8125, {})}
def J(x):
    from smallest import modC, modA, soilC, SOILA, design, simC, simA
    from nose_cost import var
    k, sim, i = x; s, q = KINDS[k]; p, e = var(s, "keel 1.5 x" if s < .8 else "as drawn"); p = {a: v for a, v in {**p, "edge": e, **q}.items() if a != "k"}
    if sim == "C": a = modC(**p); r = design.pull(a, soilC("dry sand", i), 2.5, start=simC.on_ground(a), stop=150.); w, T = np.asarray(r["pull"]), np.asarray(r["T"])
    else: r = simA.run(modA(**p), SOILA["dry sand"][i], 2.5, .002, line0=3.5, start=.002); w, T = r[:, 0], r[:, 1]
    return np.interp(W, w, T)
def curves():
    f = H+"/curves.npz"
    if os.path.exists(f): return {k: {s: z[k+"|"+s] for s in "CA"} for z in [np.load(f)] for k in KINDS}
    from multiprocessing import Pool
    with Pool(4) as P: o = {k: {s: np.array(P.map(J, [(k, s, i) for i in range(n)], chunksize=3)) for s, n in (("C", 80), ("A", 11))} for k in KINDS}
    np.savez_compressed(f, **{k+"|"+s: v.astype("f4") for k, a in o.items() for s, v in a.items()}); return o
ANG = lambda d: np.interp(math.degrees(math.atan2(.12, max(d, .02))), [0, 9, 17, 31, 45, 80], [1, .88, .8, .63, .41, .1])      # share of the hold left (anchor_c, line 12 cm high: 45, 32, 21 of 51 N at 0.8, 0.4, 0.2 m)
BASE = {2: .20, 3: .24, 5: .30, 10: .40}                                                                                       # wheelbase, G (system_sum)
def rescue(T, line, need, kg, total, way, hard=False):
    """hard = my harsh case: scoop holds 0.75 of the sum, the line acts as if twice as steep, last 50 cm not used (all G)"""
    w = y = 0.; m = np.maximum.accumulate(T)*0+T
    while y < way:
        d = line-w-y
        if d < (.5 if hard else .10): return False
        a = math.atan2(.12, d)
        if need > min(40., total*9.81*BASE[kg]/2/(.12*math.cos(a)+.17*math.sin(a))): return False                                   # winch, tipping
        if T[min(int(w*100), 250)]*(.75*ANG(d/2) if hard else ANG(d)) >= need: y += .01
        else: w += .01
    return True
def chance(C, throw, spread, share, total, kg, way, hard=False):
    """half weight for each of the two sums; the throw is spread evenly between short and long"""
    need = share*9.81*total; o = []
    for s in "CA": o.append(np.mean([rescue(T, throw*f-.18, need, kg, total, way, hard) for T in C[s] for f in spread]))
    return np.mean(o), o
if __name__ == "__main__":
    C = curves()
    for k in KINDS: print(k, "holds after 20 / 40 / 66 / 120 cm, middle of sum C and A:", " | ".join(f"{np.median(C[k]['C'][:, i]):.0f} / {np.median(C[k]['A'][:, i]):.0f}" for i in (20, 40, 66, 120)))
    from scipy.optimize import brentq
    rng = lambda d, m: TH.fly(TH.leave(d, m), m)[0]
    print("\nthrow | draw, stored J, hand pull N | speed, J in flight, lands at m/s (no line) | short throw | worst case, no line | rail, deck cm | mass by hand, with motor g")
    ROW = {}
    for t in (2.1, 2.4, 3.0, 3.6):
        d = 163. if t == 2.1 else 241. if t == 3.6 else brentq(lambda d: rng(d, .104)-t, 120, 260); v = TH.leave(d, .104); W0 = 1e-3*((4+.114*23.8)*d+.057*d*d); lo = TH.fly(v*.93, .104, T0=.3)[0]; hi = TH.fly(v*1.05, .104, T0=.05)[0]
        up = TH.UP; TH.UP = math.radians(40); vm = math.sqrt(2*W0*1.1/(.069+.0747)); far = max(TH.fly(vm, .069, T0=0, h=.5)[0], 0); TH.UP = up
        mass = 698+(732-698)*(d-163)/78; ROW[t] = (d, mass, (lo/t, 1, hi/t)); r69 = rng(d, .069)
        print(f"{t:.1f} | {d:.0f} mm, {W0:.1f} J, {4+.114*(d+23.8):.0f} N | {v:.1f} m/s, {.052*v*v:.1f} J, {math.hypot(v, math.sqrt(2*9.81*.33)):.1f} | {lo:.1f} to {hi:.1f}, 69 g {r69:.1f} | {far:.1f} m, {vm:.1f} m/s | {41.6+(d-163)/10:.0f}, {36+(d-163)*.0891:.0f} | {mass:.0f}, {mass+67:.0f}")
    for k, g in (("104 g", 104), ("69 g", 69), ("104 g, 33 deg", 104)):
        print(f"\n{k}: of 100 simulated sands and throws, in how many does the rover get on?  plain 60 cm / plain 100 cm / harsh 60 cm.  Level, dry; motor and 80 g battery on top")
        for share in (.2, .3, .5, .8):
            for kg in (2, 3, 5):
                o = f"  share {share}, {kg} kg:"
                for t, (d, mass, f) in ROW.items():
                    tt = t if g == 104 else rng(d, .069); a = (C[k], tt, f, share, kg+(mass+147-104+g)/1000, kg); o += f" | {t} m  " + " / ".join(f"{100*chance(*a, w, h)[0]:3.0f}" for w, h in ((.6, False), (1., False), (.6, True)))
                print(o)
