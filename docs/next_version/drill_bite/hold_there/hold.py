"""How much does it hold at the depth it really reaches? Today's dart against a plain steel peg, the 10 cm screw, the 104 g scoop. Same drawn soils for depth and hold.
FIRST sum: balance of the whole dart (kedge/soil/dart_hold.py). While its tail is up (drills under about 45 mm) a pull first tips it back onto its tail, then it stands on tail and drill points.
SECOND sum: each drill as a stick that is pushed along and cannot turn (Brinch Hansen x 1.1, checked with 44 cases of others, thread 0.85) + rubbing of the dart, but not more than the thread can stand before the drills are levered up over the tail. The top 0 to 20 mm hold nothing (GUESSED: dry, cracked), as in set_before/hold_checked; 'firm top' = without that loss.
Peg and screw: the same formula, but they may turn over (kedge/soil/stick.py), cord 6 mm above the ground. Run: python hold.py > hold.txt (about a minute)"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "../turning"), os.path.join(HERE, "../../../../kedge/soil")]
import turned as t, life, numpy as np, math, json, dart_hold, sit
from turned import *
from expect import draws
from stick import stick, press, shove
from stake import fast_wedge
HERE = os.path.dirname(os.path.abspath(__file__)); dart_hold.wedge = lambda d, w, a, ph, de, c, g, *k: (fast_wedge(d, w, a, ph, de, c, g),); DART = dart_hold.DART
DEEP = (10, 20, 30, 50, 60); PEGG = math.pi / 4 * 1 * 10 * 7.85                     # g of a steel peg 10 x 100 mm = 62
def first(so, L, top=0.):
    f = float(np.interp(L, LG, TIPN)) if L < 50 else 0.; L0, L = L, L - top      # tail up: the weight alone holds against tipping back
    if L < 1: return f
    if L0 >= 50: return force(so, dict(pitch=0., rope_up=6.), DART, 60.7 - L)
    g = sit.pose(STOP, True, L); up = dart_hold.hold(so, DART, g, 8., "low")["T"] if g else 0.
    return max(f, up)
def second(so, L, top=0.):
    s = (np.arange(int(L * 2)) + .5) * .5; w = np.maximum(np.interp(s, S, np.maximum(D9["o"], D9["c"])), .6) / 1e3; z = (L - s) / 1e3; k = z > top / 1e3; s, w, z = s[k], w[k], z[k]
    push = 2 * 1.1 * .85 * sum(press(a, b, so["c"], so["phi"], so["g"], "hansen") for a, b in zip(z, w)) * .5e-3
    skin = 2 * sum((so["rem"] * .8 * so["c"] + so["g"] * a * math.tan(R(so["phi"])) * .6) * math.pi * b for a, b in zip(z, w)) * .5e-3      # the thread against being pulled up
    return min(push, (skin + W) * 108 / (18 + top + 2 * max(L - top, 0) / 3)) + so["mu"] * W      # the pull acts 18 mm above, the soil 2/3 of the depth below the ground: that lifts the drills over the tail, 108 mm behind them
K_ = lambda so: 1.1 * (1.2 if so["c"] < 400 else 1)
pin = lambda so, L, top, w: K_(so) * stick((L - top) / 1e3, w, so["c"], so["phi"], so["g"], "hansen", (6 + top) / 1e3, 24) if L - top > 1 else 0.
peg = lambda so, L, top=0.: pin(so, L, top, .010)
screw = lambda so, L, top=0.: .85 * pin(so, L, top, .0115)
def job(a):
    g, sec = a; at, got = [], []; r2 = np.random.default_rng(4)
    for so, kind, c, k, mu, rng in draws(g, sec, 20, 40):
        P5 = prep(so, kind, sec, rng); F = tab(so, kind, sec, c, k); L = t.one((F, P5, mu, (90., True)))[0][-1][1]; h = second if sec else first; tp = 20 * r2.random()
        at.append([[h(so, d, tp) for d in DEEP], [peg(so, d, tp) for d in DEEP], [screw(so, d, tp) for d in DEEP], [h(so, d) for d in DEEP]]); got.append((L, h(so, L, tp), peg(so, L, tp), peg(so, 100, tp), h(so, L)))
    return a, np.array(at), np.array(got)
if __name__ == "__main__":
    lug = [(10, .3, .6), (20, .9, 1.8), (30, 1.9, 3.7), (40, 2.9, 6.5)]; print("CHECK, dry sand, steel plate 30 mm wide, upright, pushed along (measured by others, read off a figure: after a few mm / after 250 mm) against the formula x 1.1 (phi 38, 1480 kg/m3)")
    for d, a, b in lug: print(f"  {d} mm deep: measured {a} / {b} N, formula {1.1*shove(d/1e3, .03, 0, 38.1, 1480*9.81, 'hansen'):.1f} N")
    with Pool() as p: R = {a: (x, y) for a, x, y in p.map(job, [(g, s) for g in GROUND for s in (0, 1)], chunksize=1)}
    J = {}; q = lambda v: [round(float(x), 1) for x in np.percentile(v, (10, 50, 90))]; f = lambda v: "%.0f (%.0f to %.0f)" % (lambda b: (b[1], b[0], b[2]))(q(v)) if q(v)[1] >= 9.5 else "%.1f (%.1f to %.1f)" % (lambda b: (b[1], b[0], b[2]))(q(v))
    print("\nHOLD in N, middle (8 of 10 soils), at the same depth of", DEEP, "mm")
    for g in GROUND:
        print("==", g)
        for i, n in enumerate(("dart", "steel peg 10 mm", "screw 11.5 mm", "dart, firm top")):
            for s in (0, 1):
                v = R[g, s][0][:, i]; J[f"{g}|{n}|{s}"] = [q(v[:, k]) for k in range(len(DEEP))]
                if i in (0, 3) or s == 0: print(f"  {n:16s} {('first ', 'second')[s] if i in (0, 3) else '      '} " + " | ".join(f(v[:, k]) for k in range(len(DEEP))))
        for s in (0, 1):
            y = R[g, s][1]; J[f"{g}|reached|{s}"] = [q(y[:, k]) for k in range(5)] + [float(100 * np.mean(y[:, k] >= x)) for k in (1, 4) for x in (10, 25, 38)]
            print(f"  where the dart stops, {('first ', 'second')[s]} sum: {f(y[:, 0])} mm; holds {f(y[:, 1])} N; 10 N or more in {100*np.mean(y[:, 1] >= 10):.0f} %, 25 N in {100*np.mean(y[:, 1] >= 25):.0f} %, 38 N in {100*np.mean(y[:, 1] >= 38):.0f} %; with a firm top {f(y[:, 4])}, 38 N in {100*np.mean(y[:, 4] >= 38):.0f} %; a peg at that depth {f(y[:, 2])}; a peg 10 cm deep {f(y[:, 3])}")
    print("\nPER 100 g, middle: dart 255 g where it stops (first / second sum) | the same if all the way in | steel peg 10 x 100 mm, 62 g, all the way in by hand (same soils, first / second team's)")
    for g in GROUND: a, b = R[g, 0], R[g, 1]; m = np.median; print(f"  {g:13s} {m(a[1][:, 1])/2.55:5.1f} / {m(b[1][:, 1])/2.55:5.1f} | {m(a[0][:, 0, 4])/2.55:5.1f} / {m(b[0][:, 0, 4])/2.55:5.1f} | {m(a[1][:, 3])/PEGG*100:5.0f} / {m(b[1][:, 3])/PEGG*100:5.0f}")
    json.dump(J, open(HERE + "/hold.json", "w"), indent=0)
