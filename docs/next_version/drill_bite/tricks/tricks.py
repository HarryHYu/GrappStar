"""What each trick is worth: push on one drill, and the share of soils in which one printed drill (16 mm) passes 20 mm. Both sums of rank.py, dart's own angle and push at every depth.
Run: python tricks.py (under a minute)"""
import os, sys, math; sys.dont_write_bytecode = True; os.environ.setdefault("DART", "out37"); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import sit; from sit import levers, STOP, W, cg, rot, tip, H2, R as D2R
from rank import *
LL = np.arange(1., 20.5, 1.)
def tail_push():
    """along the drill, with depth, sitting on the tail with a slack rope"""
    s = np.arange(0, 22, 2.); q = [levers(STOP, True, sink=x) for x in s]; along = [x["along"] for x in q]; L = [a / math.sin(D2R(x["drill_deg"])) for a, x in zip(s, q)]; return np.interp(LL, L, along)
def nose(p, th=STOP): q = levers(th, False, p); return q["along"], q["drill_deg"]
CASES = {}
a0, d0 = nose(0); CASES["now, slack rope, arms down"] = (np.full(20, a0), d0)
a2, d2 = nose(2.); CASES["rope steady 2 N"] = (np.full(20, a2), d2)
CASES["sitting on the tail, slack rope"] = (tail_push(), 90.)
CASES["test row: upright, 80 g"] = (np.full(20, .080 * 9.81), 90.)
CASES["test row: upright, 150 g"] = (np.full(20, .150 * 9.81), 90.)
def w1(a):
    nm, soil, kind, tie = a; push, deg = CASES[nm]; sl = math.sin(D2R(deg)); D = hard(50, tie) if soil == SO[2] else soils("dug bed" if soil == SO[0] else "settled loam", rng_q=BOOKS["dug bed" if soil == SO[0] else "settled loam"], tie=tie, N=50)
    return a, 100 * float(np.mean([np.all(needs(so, PT["TODAY"], sl, kind, LL)[0] <= push) for so, _ in D]))
def w2(nm, soil, slow=1.):
    """second team's sum with the push at each depth. slow: rim way per mm compared with 13 times. 20 mm in 25 s is 63 times, in 90 s 226 times (corrected: I first took 13 for 25 s); the rest of the push falls as in their sand formula (1/(1+slip/1.34)), in earth only HALF of that gain is counted: GUESSED"""
    push, _ = CASES[nm]; N = 6000; r = np.random.default_rng(3); U = lambda a, b: r.uniform(a, b, N); LU = lambda a, b: np.exp(r.uniform(math.log(a), math.log(b), N)); lo, hi = {SO[0]: (.1, .5), SO[1]: (.3, 1.1), SO[2]: (1.6, 5.)}[soil]
    q, R_, part = LU(lo, hi), LU(.1, .5), U(.15, .6); g = (1 + 13 / 1.34) / (1 + 13 * slow / 1.34); R_ = R_ * (1 + g) / 2; tau = .8 * q / U(25, 50); k = (S >= 1.5) & (S <= 20); d = PT["TODAY"]; A = np.maximum.accumulate(math.pi / 4 * d["c"] ** 2)[k]; cyl = np.cumsum(math.pi * d["o"] * .5)[k]
    return 100 * float(np.mean(np.all((q * R_)[:, None] * A - (part * tau)[:, None] * cyl <= np.interp(S[k], LL, push)[None], axis=1)))
if __name__ == "__main__":
    print(f"dart {sit.OUT}, {W:.2f} N, drill arm {sit.TIPL:.1f} mm")
    for n, (p, d) in CASES.items(): print(f"  {n:34s} push along one drill {p[0]:.2f} N at the start, {p[9]:.2f} at 10 mm, {p[-1]:.2f} at 20 mm; drill {d:.0f} deg to the ground")
    with Pool() as p: r = dict(p.map(w1, [(n, s, k, t) for n in CASES for s in SO for k in (0, 1) for t in (True, False)], chunksize=2))
    print("share of soils (%) in which ONE printed drill passes 20 mm along itself: way 1 lowest to highest of four | way 2")
    for s in SO:
        for n in CASES: v = [r[n, s, k, t] for k in (0, 1) for t in (True, False)]; print(f"  {s:20s} {n:34s} {min(v):3.0f} to {max(v):3.0f} | {w2(n, s, 63 / 13):3.0f} in 25 s | {w2(n, s, 226 / 13):3.0f} in 90 s   (13 times turning, as their sum has it: {w2(n, s):.0f})")
    q = levers(STOP, False); need = W * q["cg_to_tip"] / (q["rope_h"] * math.cos(D2R(8)) - 0); t = levers(STOP, True)
    print(f"\ntipping back: pull {need:.1f} N with the arms on their stops ({W*levers(40,False)['cg_to_tip']/levers(40,False)['rope_h']/math.cos(D2R(8)):.1f} N at 40 deg)")
    for mu in (.4, .6, .8, 1.): p = mu * W / (math.cos(D2R(8)) + mu * math.sin(D2R(8))); print(f"   grip {mu}: the dart slides at {p:.1f} N" + (" -> slides before it tips" if p < need else " -> tips"))
    c0 = cg(STOP) - tip(STOP); g = np.arange(q["nose_up"], t["nose_up"], 1.); h = np.array([rot(c0, x)[1] for x in g]); over = math.hypot(t["cg_h"], t["cg_from_support"]) - t["cg_h"]
    print(f"   it falls {max(h)-t['cg_h']:.0f} mm onto its tail; to go on over the tail onto its back it would have to climb {over:.0f} mm ({over*W/1e3:.3f} J). Rope pull with 1 N too much over 50 mm brings {.05:.2f} J: too much pull CAN throw it onto its back")
    for p in (1, 2, 3): print(f"   rope left at {p} N while it sits on the tail: push at the start {levers(STOP, True, p)['along']:.2f} N")
