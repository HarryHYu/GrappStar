"""Every number of WHEELS_IN_SAND.pdf that is a sum.   python sums.py > sums.txt   (seconds)
Rule and measured wheels: ../wheels_first.py (18 wheels measured by others). Range: four fits (two forms, with and without the narrow wheels)."""
import math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from wheels_first import *
C = {f: fit(NEW, f) for f in FORM}; LESS = {f: fit([r for r in NEW if r[0] != "four in line" and r[1:3] != (116, 50)], f) for f in FORM}
deg = lambda p: math.degrees(math.atan(max(p, 0)))
def p4(D, b, rib, N): a = [push(c, f, D, b, rib, N) for S in (C, LESS) for f, c in S.items()]; return push(C["log"], "log", D, b, rib, N), min(a), max(a)
GOOD, BAD = math.tan(math.radians(7.5)), math.tan(math.radians(2.5))    # push / weight. The page rounds to 0, 5, 10 ... degrees: 0 = red, 5 = yellow, 10 and more = green
round5 = lambda p: 5*round(deg(p)/5)
careful = lambda D, b, rib, N: min(push(c, f, D, b, rib, N) for f, c in C.items())      # the page takes the lower of two forms of the rule, both fitted to all 18 wheels. (Without the narrow wheels the rule says 0 degrees where one was measured at 8: not used)
word = lambda p: "goes" if p >= GOOD else "digs in" if p < BAD else "struggles"
if __name__ == "__main__":
    c = C["log"]; print("rule: push / weight =", c.round(3), "(smooth, 3 % ribs, 10 % ribs, slope)")
    print("\n1. LIMITS of the number L = kg on one wheel / (width x height x height in dm)")
    for n, s in (("smooth", c[0]), ("ribs 3 %", c[1]), ("ribs 5 %", c[1]+(c[2]-c[1])*2/7)): print(f"  {n}: goes under L {1.5*math.exp((s-GOOD)/c[3]):.1f}, digs in over {1.5*math.exp((s-BAD)/c[3]):.1f}")
    L = lambda r: r[4]/9.81/(r[2]/100*(r[1]/100)**2)
    for n, q in (("smooth", [r for r in NEW if r[3] == 0]), ("ribs", [r for r in NEW if r[3]])): print(f"  measured {n} wheels: L from {min(map(L, q)):.2f} to {max(map(L, q)):.2f}, {len(q)} of them")
    e = [(word(push(c, 'log', r[1], r[2], r[3]/r[1], r[4])), word(r[5]), r) for r in NEW]; print("  the three words against the measured wheels: right", sum(a == b for a, b, _ in e), "of", len(e), [(a, b, r) for a, b, r in e if a != b])
    q = [abs(push(c, 'log', r[1], r[2], r[3]/r[1], r[4])-r[5]) for r in NEW]; print(f"  error: middle {np.median(q):.3f}, largest {max(q):.3f}")
    def limit(rib, want):
        lo, hi = .01, 200.
        for _ in range(60):
            m = math.sqrt(lo*hi); lo, hi = (m, hi) if careful(100, 100, rib, m*9.81) > want else (lo, m)
        return lo
    for n, r in (("smooth", 0.), ("ribs 5 %", .05)): print(f"  the careful one of two forms, {n}: green under L {limit(r, GOOD):.2f}, red over {limit(r, BAD):.1f}")
    print(f"  pull / weight at the borders: {BAD:.3f} and {GOOD:.3f}")
    print("\n2. TABLE, degrees of loose dry sand it can climb: best (lowest to highest of four fits), word, L")
    for D, b in ((60, 25), (80, 30), (100, 25), (100, 50), (150, 50), (200, 80)):
        for kg in (.25, .5, 1, 2.5):
            o = []
            for rib in (0., .05): x = p4(D, b, rib, kg*9.81); o.append(f"{deg(x[0]):3.0f} ({deg(x[1]):.0f} to {deg(x[2]):.0f}) {word(x[0]):9s} [{word(x[1])} .. {word(x[2])}]")
            print(f"  {D/10:g} x {b/10:g} cm, {kg} kg a wheel, L {kg/(b/100*(D/100)**2):5.2f} | smooth {o[0]} | ribs 5 % {o[1]}")
    print("\n3. WHAT ONE CHANGE ADDS. Measured on pairs that differ in one thing (push / weight, and degrees near 10)")
    M = {(r[0], r[1], r[2], r[3]): r[5] for r in NEW}; d = lambda a, b: print(f"  {a} -> {b}: {M[a]:.3f} -> {M[b]:.3f} = +{M[b]-M[a]:.3f}, {deg(M[a]):.0f} -> {deg(M[b]):.0f} degrees") if a in M and b in M else print("  not there", a, b)
    for lab, D, b in sorted({(r[0], r[1], r[2]) for r in NEW}):
        h = sorted(k[3] for k in M if k[:3] == (lab, D, b)); [d((lab, D, b, x), (lab, D, b, y)) for x, y in zip(h, h[1:])]
    for D, h in ((116, 5), (202, 9)): d(("nine wheels", D, 50, h), ("nine wheels", D, 100, h)); d(("nine wheels", D, 100, h), ("nine wheels", D, 150, h))
    for b in (50, 100, 150): d(("nine wheels", 116, b, 5), ("nine wheels", 202, b, 9))
    print("  by the rule: ribs 5 %% +%.2f, twice the width or half the weight +%.3f, 1.75 times the height +%.3f, twice the height +%.3f" % (c[1]+(c[2]-c[1])*2/7-c[0], c[3]*math.log(2), 2*c[3]*math.log(1.75), 2*c[3]*math.log(2)))
