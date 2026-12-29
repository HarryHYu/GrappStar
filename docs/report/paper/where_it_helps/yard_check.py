"""The same rovers, played again step by step in the rescue yard (jetson_smart/smart_rover/sim/yard.py): rope with stretch, hole that gets shallower, anchor that creeps and breaks.
python yard_check.py [rovers for each box]  -> yard_check.txt. Anchors of 6 to 200 N only: the yard's winch formula stops at 250 N."""
import math, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../../jetson_smart")]; sys.dont_write_bytecode = True
import helps as K; from smart_rover.sim import yard as Y; from smart_rover.pull import Rover
from multiprocessing import Pool


class Case(Y.Case):
    """a rover of helps.py in the yard: need and tipping come from there, hole and ground breaking from the yard"""
    start = 0.; end = 0.; tip = 0.
    def needs(self, way, turning): f = max(0., 1-way/self.rim_m); return max(0., self.end+(self.start-self.end)*f)


def play(a):
    seed, need, end, tip, hold, limit, L = a; c = Case(seed); r = np.random.default_rng(seed); c.rover = Rover(5., L, .1, .05); c.start, c.end, c.tip, c.hold_n = need, end, tip, hold; c.dart_m = 4.
    c.rim_m = float(r.uniform(.15, .45)); c.brittle = bool(r.random() < .3); c.fault = "none"; Y.tipping_pull = lambda rover, dart, slope, q=0.: c.tip; y = Y.Yard(c); go = True; stop = min(limit, tip*2/3)
    while go and y.t < 60.: go = y.step(y.pull < stop, True)
    return y.out.free, y.out.anchor_out, y.out.top_pull


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40; J, quick, tag = [], [], []
    for g in K.GROUND:
        for kg in K.KG:
            w = K.stuck(kg, g, n, np.random.default_rng([77, kg, list(K.GROUND).index(g)]))
            for size in K.SIZE[:4]:
                _, t, F, B = K.pull(w, size); lo, hi = K.KIT[size]; m = lo+(hi-lo)*w["um"]; W = (kg+m)*w["g"]; L = .3*(kg/5)**(1/3); c, s = np.cos(w["b"]), np.sin(w["b"]); tip = np.maximum(W*(.5*L*c-.35*L*s)/(w["uh"]*L), 0)
                hold = np.where(w["usit"] < .85, size*np.exp(.4*w["zh"]), .1*size)
                for i in np.flatnonzero(F >= 0): J.append((len(J), float(B[i]), float(min(B[i], W[i]*(.1*c[i]+s[i]))), float(tip[i]), float(hold[i]), 1.25*size, L)); quick.append(bool(t[i])); tag.append((g, size))
    with Pool(2) as p: R = p.map(play, J, chunksize=50)
    y = np.array([r[0] for r in R]); q = np.array(quick); out = np.array([r[1] for r in R]); o = [f"{len(J)} rescues played step by step in the yard, rope and turning wheels, anchor not too heavy for the rover. Of 100: free by the quick sum | free in the yard | anchor torn out in the yard"]
    for k, nm in ((0, "ground"), (1, "size")):
        for v in dict.fromkeys(t[k] for t in tag): i = np.array([t[k] == v for t in tag]); o.append(f"  {str(v)+(' N' if k else ''):12s} {i.sum():5d}  {100*q[i].mean():5.1f} | {100*y[i].mean():5.1f} | {100*out[i].mean():5.1f}")
    o.append(f"  all          {len(J):5d}  {100*q.mean():5.1f} | {100*y.mean():5.1f} | {100*out.mean():5.1f}"); o.append(f"  same answer in {100*(q == y).mean():.1f} of 100; quick sum says free, yard says no: {100*(q & ~y).mean():.1f}; the other way round: {100*(~q & y).mean():.1f}")
    open(H+"/yard_check.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
