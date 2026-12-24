"""What would give the drills more push in the first 2 cm? Every way without a new motor and without a bought part, by one and the same sum (levers of sit.py, soils of turning/expect.py).
Push = along ONE drill, in grams, dart of 255 g. Nothing here was tried. Run: python more_push.py > more_push.txt (about a minute); it also writes more_push.json for the page's picture (more_push_pic.py)."""
import os, sys, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); os.environ["DART"] = "out37"; sys.path[:0] = [HERE, os.path.join(HERE, "../turning"), os.path.join(HERE, "../timeline")]; os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np, sit, expect as E, turned as t, life
from scipy.spatial import ConvexHull
from multiprocessing import Pool
R = math.radians; g_ = 1 / .00981; H0, PIV0, CD0, CF0, W0, TIP0 = sit.H2, sit.PIV.copy(), sit.CD.copy(), sit.CF.copy(), sit.W, sit.TIPL
def reset(): sit.H2, sit.PIV, sit.CD, sit.CF, sit.W, sit.TIPL = H0, PIV0.copy(), CD0.copy(), CF0.copy(), W0, TIP0
def leg_out():
    """the righting leg swung over the nose: turned 178 degrees about its axle, now part of what can touch the ground; its own weight moves too (4.9 g, middle from mass_props.json)"""
    ax = np.array([33., 14.5]); v = sit.pts("righting_leg")[:, [0, 2]] - ax; a = R(178); v = np.stack([v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a)], 1) + ax
    q = np.vstack([H0, v]); sit.H2 = q[ConvexHull(q).vertices]; m = 4.93; d = np.array([-16.49, 12.76]) - np.array([82.4, 17.97]); sit.CD = CD0 + d * m / (W0 * g_)
def mass(gram, x, z=0.): W = W0 + gram / g_; sit.CD = (CD0 * W0 + np.array([x, z]) * gram / g_) / W; sit.CF = (CF0 * W0 + np.array([x, z]) * gram / g_) / W; sit.W = W
def push(th=sit.STOP, tail=False, pull=0., up=8.):
    """grams along one drill at 0, 10, 20 mm along the drill; lean; share of the arm motor; pull that tips it back"""
    o = []
    for s in np.arange(0, 26, 1.):
        q = sit.levers(th, tail, pull, up, sink=s)
        if q: o.append((s / math.sin(R(q["drill_deg"])), q["along"] * g_, q["drill_deg"], q["motor"], sit.W * q["cg_to_tip"] / (q["rope_h"] * math.cos(R(8))) if not tail else 0, q["over"]))
    o = np.array(o, float); f = lambda k, x: float(np.interp(x, o[:, 0], o[:, k])); L = np.linspace(0, 20, 21)
    return dict(at=[f(1, x) for x in (0, 10, 20)], mean=float(np.mean([f(1, x) for x in L])), lean=f(2, 0), motor=f(3, 0), tips=f(4, 0), over=bool(o[0, 5]))
def slide(mu, pull_up=8.): return mu * sit.W / (math.cos(R(pull_up)) + mu * math.sin(R(pull_up)))
WAYS = []
def way(key, who, prep=None, **k): reset(); prep and prep(); WAYS.append(dict(key=key, who=who, **push(**k), slips=[slide(m) for m in (.4, .6, .8)])); reset()
way("now, slack rope", "-")
for p in (1., 2., 3., 5.): way(f"rope {p:.0f} N", "rover", pull=p)
for a in (30., 40.):
    for p in (0., 1., 2., 3.): way(f"arms wait at {a:.0f} deg, rope {p:.0f} N", "dart + rover" if p else "dart", th=a, pull=p)
way("tail sitting", "dart + rover", tail=True)
way("leg out in front of the nose", "dart", leg_out); way("leg out, rope 1 N", "dart + rover", leg_out, pull=1.); way("leg out, rope 2 N", "dart + rover", leg_out, pull=2.)
for m in (50, 100): way(f"{m} g more in the nose", "shape", lambda: mass(m, 8.)); way(f"{m} g more between the arms", "shape", lambda: mass(m, 80.)); way(f"{m} g more at the tail end", "shape", lambda: mass(m, 152.))
way("100 g more in the nose, rope 1 N", "shape", lambda: mass(100, 8.), pull=1.); way("100 g more at the tail end, rope 1 N", "shape", lambda: mass(100, 152.), pull=1.)
for a in (55., 60., 70.): way(f"arms stop at {a:.0f} deg", "shape", th=a); way(f"arms stop at {a:.0f} deg, rope 1 N", "shape", th=a, pull=1.)
def nearer(): sit.PIV = PIV0 - [10, 0]
way("arms 10 mm nearer to the nose", "shape", nearer)
for u in (0., 20.): way(f"rope 1 N, {u:.0f} deg up instead of 8", "rover", pull=1., up=u)
MU = {"grass": (.3, .6), "soil": (.4, .8), "sand": (.3, .6)}; ON = {"grass": "firm lawn", "soil": "settled loam", "sand": "dry sand"}
def side(g):
    """pull at which the dart slides, soils of the sums, for points 0, 5, 10, 20 mm in; share of 100 soils in which 1, 2, 3, 5 N do NOT slide it"""
    r = np.random.default_rng(3); o = []
    for s in (0, 1):
        for so, kind, c, k, mu, rng in E.draws(ON[g], s):
            H = E.prep(so, kind, s, rng)[4]; m = r.uniform(*MU[g]); o.append([(m * W0 + 2 * float(np.interp(x, life.LG, H))) / (math.cos(R(8)) + m * math.sin(R(8))) for x in (0, 5, 10, 20)])
    return g, np.array(o)
def share(a): return a, E.hand(a)[1]["past20"][3]
GR = ("settled loam", "dug bed", "firm lawn")
if __name__ == "__main__":
    base = WAYS[0]
    print("along one drill, g            at 0   10   20 mm   mean  gained | drill leans | arm motor N m of 0.21 | tips back at N | who must change")
    for w in WAYS: print(f"{w['key']:38s}" + " ".join(f"{x:5.0f}" for x in w["at"]) + f" {w['mean']:7.0f} {w['mean']-base['mean']:+6.0f} | {w['lean']:4.0f} | {w['motor']:.2f} | {w['tips']:.1f}{' NOSE LIFTS' if w['over'] else ''} | {w['who']}")
    with Pool() as p: S = dict(p.map(side, MU)); G = (20, 26, 33, 47, 66, 87, 100, 137, 183, 267); J = [("hand", g, s, m, d) for g in GR for s in (0, 1) for m in G for d in (24,)] + [("hand", g, s, 98, 90) for g in GR for s in (0, 1)]; P = dict(p.map(share, J))
    print("\nthe rope and sliding. mu GUESSED: " + str(MU))
    for g, o in S.items():
        print(f"{g:6s} slides at, middle (10 to 90 %):  " + " | ".join(f"points {x} mm in {np.median(o[:, i]):.1f} ({np.percentile(o[:, i], 10):.1f} to {np.percentile(o[:, i], 90):.1f}) N" for i, x in enumerate((0, 5, 10, 20))))
        for i, x in enumerate((0, 5, 10, 20)): print(f"        points {x:2d} mm in: does not slide in " + ", ".join(f"{p} N {100*(o[:, i] > p).mean():.0f}" for p in (1, 2, 3, 5)) + " of 100")
    print("\nwhat grams buy: one drill lying at 24 deg, 90 turns, past 2 cm in x of 100 soils (first / second sum)")
    for g in GR: print(f"{g:13s}" + "  ".join(f"{m} g {P['hand', g, 0, m, 24]:.0f}/{P['hand', g, 1, m, 24]:.0f}" for m in G) + f"  | upright 98 g {P['hand', g, 0, 98, 90]:.0f}/{P['hand', g, 1, 98, 90]:.0f}")
    reset(); leg_out(); q = sit.levers(sit.STOP, False); tq = (W0 - 2 * q["down"]) * (float(sit.H2[:, 0].min()) - 33) / -1e3
    print(f"\nleg out, second way: down on each point by levers {q['down']:.2f} N, by the work of the weight when the points sink a hair {sit.work(sit.STOP, False):.2f} N; the leg's end is {33-sit.H2[:,0].min():.0f} mm from its axle, the leg motor carries {tq:.2f} N m")
    reset(); mass(100, 152.); q = sit.levers(sit.STOP, False); print(f"100 g at the tail end, second way: levers {q['down']:.2f} N, work {sit.work(sit.STOP, False):.2f} N"); reset()
    q = sit.levers(60., False); print(f"arms stop at 60 deg, second way: levers {q['down']:.2f} N, work {sit.work(60., False):.2f} N")
    for v in (.04, .065): print(f"jerk: dart at {v*100:.1f} cm/s holds {.5*W0/9.81*v*v*1000:.2f} mJ; stopped over 5 mm that is {.5*W0/9.81*v*v/.005/2*g_:.0f} g on each drill, once")
    json.dump(dict(ways=WAYS, slide={g: {str(x): [float((o[:, i] > p).mean()) for p in (1, 2, 3, 5)] for i, x in enumerate((0, 5, 10, 20))} for g, o in S.items()}, buys={f"{g}|{s}": [[m, P["hand", g, s, m, 24]] for m in G] for g in GR for s in (0, 1)}), open(HERE + "/more_push.json", "w"), indent=0)
