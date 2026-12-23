"""Does it go in? One sum for three things: today's dart (two 46 mm deep drills), the fork of anchor_b, one printed test screw turned by hand.
Hardness q = pressure on a thin rod or cone pushed into the soil, MPa. In sand q means the value 100 mm down (it grows evenly with depth), else the mean of the top.
strict = the whole core must push the soil aside. kind = the thread carries soil up like a drill, only a 4 mm point must push. The truth is somewhere between: NOT KNOWN, test T1 decides."""
import os, sys, math; sys.dont_write_bytecode = True; os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../anchor_b/sums"))
import numpy as np
import hold                                                    # sets the paths to kedge/soil and next_version/src
from hold import draw, way_a, R
import fork, dart_hold
from stake import fast_wedge
from ranges import force, DART
dart_hold.wedge = lambda d, w, a, ph, de, c, g, *k: (fast_wedge(d, w, a, ph, de, c, g),)      # the same sum, faster (as in nv_numbers.py)
SOILS = ("dry sand", "damp sand", "dug bed", "settled loam", "firm lawn")
CLASS = {"dry sand": "dry firm sand", "damp sand": "damp sand", "dug bed": "dug loose bed", "settled loam": "settled moist loam", "firm lawn": "firm or rooted lawn"}
C_LO, C_HI = {"dry sand": 0, "damp sand": .5, "dug bed": 1, "settled loam": 3, "firm lawn": 8}, {"dry sand": .3, "damp sand": 2, "dug bed": 3, "settled loam": 8, "firm lawn": 18}
GUESS = {"dry sand": (.05, .25), "damp sand": (.1, .5), "dug bed": (.1, .3), "settled loam": (.3, 1.0), "firm lawn": (.7, 2.0)}   # what anchor_b used
BOOKS = {"dry sand": (.05, 2.0), "damp sand": (.12, 1.6), "dug bed": (.2, 1.0), "settled loam": (.6, 2.2), "firm lawn": (.9, 3.0)}     # from HARDNESS.md, table 1
def soils(nm, spots=None, rng_q=None, N=60, seed=5, tie=True, top=.5):
    """random soils of a class. spots: list of measured spots, each {depth mm: MPa} (one is drawn each time), or rng_q = (lo, hi).
    top: hardness right at the surface as a share of the hardness from 50 mm down (books give means over 0 to 200 mm, the top is softer; the share is GUESSED). Sand: grows from zero.
    tie: hard soil is also stickier. Cohesion then lies between the class value and what the hardness asks for (q = 48 x cohesion, bearing formula at 30 degrees)"""
    r = np.random.default_rng(seed); o = []
    for _ in range(N):
        so, kw = draw(r, CLASS[nm]); u, v, t, rem = r.uniform(size=4)
        sand = nm in ("dry sand", "damp sand")
        if spots is not None:
            sp = spots[int(r.integers(len(spots)))]; d = sorted(sp); zs = [x / 1e3 for x in d]; qs = [sp[x] for x in d]; qq = float(np.mean(qs))
            if sand: zs, qs = [0.] + zs + [2 * zs[-1]], [0.] + qs + [2 * qs[-1]]
        else: x = .5 * (so["c"] / 1e3 - C_LO[nm]) / (C_HI[nm] - C_LO[nm]) + .5 * u; qq = rng_q[0] * (rng_q[1] / rng_q[0]) ** x; zs, qs = ([0., .1, .3], [0., qq, 3 * qq]) if sand else ([0., .05], [top * qq, qq])
        so["q"] = qq * 1e6; so["turn"] = .4 + .4 * t; so["rem"] = .5 + .5 * rem; so["sand"] = nm == "dry sand"; so["zs"], so["qs"] = np.array(zs), np.array(qs) * 1e6
        if tie and so["c"] > 400: so["c"] *= max(1., so["q"] / 48 / so["c"]) ** v
        o.append((so, kw))
    return o
def q_at(so, z): return np.interp(z, so["zs"], so["qs"])
_s = (np.arange(400) + .5) * .5e-3                             # distance from the point, metres
def shape(core, outer, frm, to): return dict(core=np.array([core(s) for s in _s]), out=np.array([outer(s) if frm <= s <= to else 0. for s in _s]))
FORK = shape(lambda s: .006 * min(1, s / .010), lambda s: .006 + .010 * min(1, (s - .012) / .010), .012, .107)
DRILL = shape(lambda s: .0006 + (.0058 - .0006) * min(1, s / .014) + .0038 * max(0, (s - .014) / .047), lambda s: .0006 + .0154 * min(1, s / .014), 0, .061)    # sharp point, thread 16 mm after 14 mm, core 5.8 to 9.6 (SOIL_CHECK.md, part 2)
HAND = shape(lambda s: .0012 + .0068 * min(1, s / .012), lambda s: .008 + .008 * min(1, (s - .012) / .010), .012, .107)                                      # the printed test screw: 8 mm core
def state(so, S, L, sl, kind):
    """(push the core and the thread's edge need, pull of the thread, turning force) with L metres in the ground"""
    m = _s <= L; z = (L - _s[m]) * sl; c, D = S["core"][m], S["out"][m]; ds = .5e-3
    tau = so["rem"] * .8 * so["c"] + so["g"] * z * math.tan(R(so["phi"])) * (.5 if so["sand"] else .6)
    dA = np.diff(np.concatenate([[0], np.maximum.accumulate(c)])) * c * math.pi / 2                                                          # new area each slice of the core must open
    if kind: dA = np.where(c <= .004, dA, 0)
    qz = q_at(so, z); k = D > 0; edge = q_at(so, float(np.mean(z[k]))) * float((D[k] - c[k]).max(initial=0)) / 2 * .0012 if k.any() else 0.
    grip = float((tau * math.pi * D * ds).sum()); T = float((tau * math.pi * np.where(k, D, .5 * c) ** 2 / 2 * ds).sum())
    return float((qz * dA).sum()) * so["turn"] + edge, grip, T
def throw_in(so, E, S, sl, Lmax, n=2, eff=.8):
    """how deep the throw drives the points: the thread hits like a full disc"""
    e = eff * E / n; L = 0.
    while e > 0 and L < Lmax: r = max(S["core"][_s <= L + 1e-3].max(), S["out"][_s <= L + 1e-3].max()); e -= (q_at(so, L * sl) * math.pi * r * r / 4 + 1e-3) * 1e-3; L += 1e-3
    return min(L, Lmax)
def run(so, S, L, Lmax, push, Tmax, sl, kind, hammer=None):
    """hammer = (energy that reaches ONE screw at each blow, blows, recoil on one screw). -> depth along the screw, why it stopped"""
    used = 0.
    while L < Lmax - 1e-6:
        need, grip, T = state(so, S, L, sl(L) if callable(sl) else sl, kind)
        if T > Tmax: return L, "turning force"
        lack = need - grip - push
        if lack > 0:
            if not hammer: return L, "no feed"
            if grip + push < hammer[2]: return L, "no feed"
            used += lack * 2e-3 / hammer[0]
            if used > hammer[1]: return L, "no feed"
        L += 2e-3
    return Lmax, "in"
LDART = .0607
def angle(L): return math.degrees(math.asin(min(1, 32 / (102.63 - L * 1e3))))
def dart(so, push, kind, guard=.67 * .156): return run(so, DRILL, 2e-3, LDART, push, guard, lambda L: math.sin(R(angle(L))), kind)
def push_needed(so, kind):
    """largest push in N that one of today's drills needs on its way in, beyond what its own thread pulls"""
    w = 0.
    for L in np.arange(2e-3, LDART, 2e-3): n, g_, _ = state(so, DRILL, L, math.sin(R(angle(L))), kind); w = max(w, n - g_)
    return w
def dart_hold_N(so, kw, L):
    """on the stops: the soil's hold. Not on the stops: the pull lands on the small arm motor, 5 N allowed (SOIL_CHECK.md 4.2)"""
    if L < LDART - 1e-6: return min(5., .5 * 2.5) if L < .010 else 5.
    return force(so, kw, DART)
def the_fork(so, kind, hammer=True):
    P = fork.P; L0 = throw_in(so, .5 * P["m"] * P["v"] ** 2, FORK, fork.SL, P["L"]); h = (P["blow"] * P["eff"] / 2, P["blows"], P["spring"] / 2) if hammer else None
    return (L0,) + run(so, FORK, L0, P["L"], P["m"] * 9.81 / 2 * fork.SL, P["T"], fork.SL, kind, h)
def fork_hold_N(so, kw, L): a, b = fork.hold2(so, max(L, .01), kw["rope_up"]); return math.sqrt(max(a, 0) * max(b, 0))
def hand(so, kind, push=.8):
    """one test screw turned by hand with only 80 g on it: smallest depth from which it goes on by itself (mm), 999 = not even from 150"""
    ok = 999
    for L in np.arange(.150, .009, -.005):
        need, grip, _ = state(so, HAND, L, 1., kind)
        if need > grip + push: break
        ok = round(L * 1e3)
    return ok
def job(a):
    nm, arg, N, tie = a; r = dict(q=[], dart={}, fork={}, hand={}); D = soils(nm, N=N, tie=tie, **arg); r["q"] = [so["q"] / 1e6 for so, _ in D]
    for kind in (0, 1):
        for p, t in ((.2, "slack"), (1.15, "200 g"), (1.6, "300 g")): r["dart"][t, kind] = [dart(so, p, kind) for so, _ in D]
        f = [the_fork(so, kind) for so, _ in D]; r["fork"][kind] = f; r["fork", "plain", kind] = [the_fork(so, kind, False) for so, _ in D]
        r["hand"][kind] = [hand(so, kind) for so, _ in D]
        r["dart_N", kind] = [dart_hold_N(so, kw, d[0]) for (so, kw), d in zip(D, r["dart"]["300 g", kind])]; r["fork_N", kind] = [fork_hold_N(so, kw, x[1]) for (so, kw), x in zip(D, f)]
    r["need"] = {k: [push_needed(so, k) for so, _ in D] for k in (0, 1)}; r["dart_full"] = [force(so, kw, DART) for so, kw in D]
    return nm, r
share = lambda v, w="in": round(100 * float(np.mean([x[-1] == w for x in v])))
