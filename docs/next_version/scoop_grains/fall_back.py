"""Does the scoop fall over backwards when it is set down on nose and line end, and does that spoil the pull?   CALCULATED with ../scoop_tips/tip3d.py: first it may settle, then the hand walks 50 cm.
python fall_back.py pose | hold | drawn      start: "held" = the cord is tight before anybody lets go, "let go" = nobody holds it for 3 seconds. Holds = as in ../scoop_tips/coins.py. TIPS=folder of scoop_tips if it is elsewhere"""
import os, sys; TIPS = os.environ.get("TIPS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../scoop_tips")); sys.path.insert(0, TIPS); sys.dont_write_bytecode = True
ME = sys.argv[1] if len(sys.argv) > 1 else "pose"; import tip3d, inspect, numpy as np, math
src = open(os.path.join(TIPS, "tip3d.py")).read(); a = src.index("@njit(cache=True)\ndef pull("); b = src.index("def body("); q = src[a:b].replace("@njit(cache=True)", "@njit").replace("def pull(", "def pull_h(HZ, ").replace("e[1], .01, 9.", "e[1], HZ, 9.").replace("(e[2]-.01)", "(e[2]-HZ)"); assert q.count("HZ") == 3; exec(q, tip3d.__dict__)      # the same pull, height of the hand free
from coins import *
COINS = (("no coins on the blade", ()), ("120 g at the rear bar", tray(38, 60, 60)), ("120 g, middle of the blade", tray(75, 60, 60)), ("120 g, 95 mm from the rear edge", tray(95, 60, 60))); STARTS = (("held", 0., .0), ("let go", 3., 0.)); C = {}
def one(a):
    ex, k, kind, how, rest, hz, way = a; q = dict(how); e = q.pop("edge", .32); f = q.pop("firm", 1.); ro = q.pop("roll", 5); key = (ex, e)
    if key not in C: C[key] = body(SC.par(.8125, edge=e), extra=ex)
    b = C[key]; so, cut, st, mu = sand(k, kind); X, R = start(b, np.random.default_rng(k).uniform(-ro, ro), .001); sp = np.array([st * f, so[0], .5, mu, so[3] * f, so[4] * f, cut, 1., 0.]); n0 = int(rest / .002)
    l, _, _ = tip3d.pull_h(hz, b["C"], b["N"], b["A"], b["E"], b["EN"], X, R, b["eye"], b["M"], b["IB"], sp, .002, .2, n0, int(way / .2 / .002), 2., b["tip"]); at = lambda x: l[n0 + int(x / .2 / .002) - 1]
    return l[-25:, 1].mean(), l[-25:, 3].mean() / b["L"], l[max(0, n0 - 1), 4] * 1e3, at(.05)[4] * 1e3, at(.1)[3] * 1e3, at(.2)[3] * 1e3
def drawn(a):
    """one person: tight cord half a metre in front of the scoop, drawn `first` m by hand, let go for 5 s, then 2 m away and the rest up to 50 cm"""
    ex, k, kind, how, first, hz = a; q = dict(how); e = q.pop("edge", .32); f = q.pop("firm", 1.); ro = q.pop("roll", 5); key = (ex, e)
    if key not in C: C[key] = body(SC.par(.8125, edge=e), extra=ex)
    b = C[key]; so, cut, st, mu = sand(k, kind); X, R = start(b, np.random.default_rng(k).uniform(-ro, ro), .001); sp = np.array([st * f, so[0], .5, mu, so[3] * f, so[4] * f, cut, 1., 0.]); A = (b["C"], b["N"], b["A"], b["E"], b["EN"]); B = (R0 := R, b["eye"], b["M"], b["IB"], sp, .002, .2)
    l, X, R = tip3d.pull_h(.05, *A, X, *B, 0, int(first / .2 / .002), .5, b["tip"]); T1 = l[:, 1].max(); up1 = l[-1, 4]; l, X, R = tip3d.pull_h(hz, *A, X, R, *B[1:], 2500, int((.5 - first) / .2 / .002), 2., b["tip"]); return l[-25:, 1].mean(), l[-25:, 3].mean() / b["L"], up1 * 1e3, l[2499, 4] * 1e3, T1
if __name__ == "__main__":
    if ME == "pose":
        for nm, ex in COINS:
            b = body(SC.par(.8125, edge=.32), extra=ex); X, R = start(b, 0., 0.); t = X + R @ b["tip"]; print(f"{nm}: {b['M']*1e3:.0f} g, balance point {(t[0]-X[0])*1e3:.0f} mm behind the nose on hard ground")
    elif ME == "drawn":
        with Pool(4) as p:
            goal = {kind: np.median(np.array(p.map(one, [((), k, kind, {}, .2, .01, .5) for k in range(N)], chunksize=5))[:, 0]) for kind in KIND}; ex = COINS[1][1]
            for w, how in (("as planned", GOOD), ("all three bad", BAD)):
                for first in (.05, .10, .15):
                    Q = [np.array(p.map(drawn, [(ex, k, kind, how, first, .01) for k in range(N)], chunksize=5)) for kind in KIND]; h = [round(100 * np.mean((r[:, 0] >= .5 * max(goal[kind], .25 * goal["stirred"])) & (r[:, 1] > 1 / 3))) for r, kind in zip(Q, KIND)]; r = Q[0]
                    print(f"120 g at the rear bar | {w:13s}| drawn {first*100:2.0f} cm by hand, then let go for 5 s | holds {h[0]:3d} / {h[1]:3d} / {h[2]:3d} | line end {np.median(r[:,2]):.0f} mm high, after letting go {np.median(r[:,3]):.0f}; hand needs {np.median(r[:,4]):.0f} N, 9 of 10 under {np.percentile(r[:,4],90):.0f}", flush=True)
    else:
        with Pool(4) as p:
            run = lambda ex, kind, how, rest, hz: np.array(p.map(one, [(ex, k, kind, how, rest, hz, .5) for k in range(N)], chunksize=5)); goal = {kind: np.median(run((), kind, {}, .2, .01)[:, 0]) for kind in KIND}
            for nm, ex in COINS:
                for w, how in (("as planned", GOOD), ("all three bad", BAD)):
                    for hz in (.01, .15):
                        for s, rest, _ in STARTS:
                            Q = [run(ex, kind, how, rest, hz) for kind in KIND]; h = [round(100 * np.mean((r[:, 0] >= .5 * max(goal[kind], .25 * goal["stirred"])) & (r[:, 1] > 1 / 3))) for r, kind in zip(Q, KIND)]; r = Q[0]
                            print(f"{nm:32s}| {w:13s}| hand {hz*100:2.0f} cm | {s:6s} | holds {h[0]:3d} / {h[1]:3d} / {h[2]:3d} | loosened sand, middle: line end {np.median(r[:,2]):3.0f} mm high before the pull, {np.median(r[:,3]):3.0f} after 5 cm; nose {np.median(r[:,4]):.0f} / {np.median(r[:,5]):.0f} mm deep after 10 / 20 cm; pull {np.median(r[:,0])/goal['stirred']:.2f}", flush=True)
