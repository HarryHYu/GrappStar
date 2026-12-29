"""Why does one set say that 83 of 100 drive back out and the other 13? The numbers side by side, a third sum from the geometry of a rolling wheel, and what it does to the chain. CALCULATED, NOT TESTED.  python why_back.py -> why_back.txt"""
import os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../first_tests"); import first_tests as F; OLD = F.shares
def roll(e): e = np.clip(e, 0, None); return np.where(e <= 1, np.tan(.5*np.arccos(1-np.minimum(e, 1.))), 1+2*(e-1))      # pull / load of a free wheel that must cut or climb e wheel radii (Hambleton and Drescher, eq. 3); over the axle: doubles at 1.5, as in our rules


def third(w, d, k, rut, push):
    """X, B, F, S. Forward into fresh sand from the depth d, back only out of the part that is deeper than the own track"""
    s = F.span((1., .75, 1.33), w["zg"]); T = push[0]+(push[1]-push[0])*((w["T"]-.09)/.26); deep = rut[0]+(rut[1]-rut[0])*((w["d0"]-.05)/.15); D = roll(d)*s; back = np.maximum(roll(d-deep)*s, .05); S = OLD(w, d, k)[0][3]
    return D-T, back-T, D, np.maximum(S, D)


if __name__ == "__main__":
    n = 200000; w = F.draws(n, 5); o = ["CALCULATED, NOT TESTED. d = depth of the wheels in wheel radii. Middle values, level ground, share of the weight", "MEASURED by Onafeko and Reece, free wheel 1.2 m, loose sand, read off figure 10 of Hambleton and Drescher: pull / load "+", ".join(f"{np.tan(np.radians(b)):.2f} at d {2*s:.2f}" for s, b in ((.076, 15.2), (.137, 23.3), (.184, 25.8)))]
    for kg in (5., 10.):
        w["kg"][:] = kg
        for d in (.4, .6, .8, 1.):
            a, b = F.shares(w, np.full(n, d), w["k"]); m = lambda x: float(np.median(x)); o.append(f"  {kg:2.0f} kg d {d}: rolling forward, set 1 {m(a[2]):.2f}, set 2 {m(b[2]):.2f}, geometry {float(roll(np.array(d))):.2f} | push of the wheels {m(a[2]-a[0]):.2f}, {m(b[2]-b[0]):.2f} | back = 0.85 x drag - push: {m(a[1]):.2f}, {m(b[1]):.2f}")
    w["kg"][:] = 5.; o.append("\nWHICH NUMBER MAKES IT? 5 kg, d 0.4, drives back out alone, of 100"); a, b = F.shares(w, np.full(n, .4), w["k"]); T1, T2 = a[2]-a[0], b[2]-b[0]
    for nm, D, T in (("set 1", a[2], T1), ("set 1 with the drag of set 2", b[2], T1), ("set 1 with the push of set 2", a[2], T2), ("set 2", b[2], T2)): o.append(f"  {nm:32s} {100*(w['k']*D-T <= 0).mean():4.0f}")
    o.append("\nTHIRD SUM (guess): back only out of the part deeper than the own track. Drives back out alone, of 100, at d 0.4 / 0.6 / 0.8 / 1.0"); w = F.draws(n, 5)
    CASES = (("pressed in, or no track: 0", (0., 0.), (.2, .45)), ("track 0.1 to 0.3 radii deep, push 0.20 to 0.45", (.1, .3), (.2, .45)), ("the same, weak push 0.09 to 0.35 (set 1)", (.1, .3), (.09, .35)), ("the same, strong push 0.35 to 0.55 (set 2)", (.1, .3), (.35, .55)), ("as deep as the hole", (9., 9.), (.2, .45)))
    for nm, rut, push in CASES: o.append(f"  {nm:52s}"+" / ".join(f"{100*(third(w, np.full(n, d), w['k'], rut, push)[1] <= 0).mean():3.0f}" for d in (.4, .6, .8, 1.)))
    o.append("\nTHE CHAIN with it: rovers out of 100, by reversing (with the alarm), by the thrown anchor"); w = F.draws(n, 1); old = F.shares
    for nm, m in (("set 1", 0), ("set 2", 1)): r = F.world(w, [m]*4, F.BASE); o.append(f"  {nm:52s}{r[0]:4.0f} = {r[1]:3.0f} + {r[2]:3.0f}")
    for nm, rut, push in CASES[:4]: F.shares = lambda a, d, k: (third(a, d, k, rut, push),)*2; r = F.world(w, [0]*4, F.BASE); o.append(f"  {nm:52s}{r[0]:4.0f} = {r[1]:3.0f} + {r[2]:3.0f}")
    F.shares = old; open(HERE+"/why_back.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
