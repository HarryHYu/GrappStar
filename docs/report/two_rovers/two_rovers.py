"""What does a second rover hold as an anchor in dry sand, and is it enough? Makes two_rovers.txt. python docs/report/two_rovers/two_rovers.py  (numpy, 10 s)
CALCULATED from guesses and from single wheels MEASURED BY OTHERS. Nothing here is measured by us. The sources stand in ../TWO_ROVERS.md"""
import math, os, sys; sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../next_version/which_ground/pull_check"); import own_pull as O
KG = {3: 10, 5: 12, 10: 15}                            # kg: wheel height in cm, as on the page HOW_HARD
rng = np.random.default_rng(1); N = 20000; out = []; say = lambda *a: (print(*a), out.append(" ".join(map(str, a))))


def dead(m, end={}): return O.need(m, D=KG[m] / 100, **end)[0] / m / 9.81


def blade(d, w=0.12, phi=34, side=1.5, wet=0.5):
    """a flat blade w wide, d deep, pulled level: earth pressure of a wall (Coulomb, wall friction = wet x phi), times side for the sand beside it -> N pull, N it wants to climb"""
    p, dl = math.radians(phi), math.radians(phi * wet); K = math.cos(p) ** 2 / (math.cos(dl) * (1 - math.sqrt(math.sin(p + dl) * math.sin(p) / math.cos(dl))) ** 2)
    f = 0.5 * 15500 * d * d * w * K * side; return f * math.cos(dl), f * math.sin(dl)


def push_in(d, w=0.12, t=0.003, phi=34):
    """force to press the thin edge in: bearing of a deep strip + rubbing on both faces"""
    p = math.radians(phi); Nq = math.exp(math.pi * math.tan(p)) * math.tan(math.pi / 4 + p / 2) ** 2; return Nq * 15500 * d * w * t + 2 * 0.5 * 0.5 * 15500 * d * d * w * 0.4


def tri(lo, mid, hi): return rng.triangular(lo, mid, hi, N)


SOFT, HARD = dict(zeta=.25, wr=.35, belly=.4), dict(zeta=.7, wr=.6, belly=.2); DEAD = {m: (dead(m, SOFT), dead(m), dead(m, HARD)) for m in KG}; TURN = (0, .3, .8)
b = lambda x, m: "%.1f (%.1f to %.1f) kg" % (x[1] * m, x[0] * m, x[2] * m)
say("NEED, on a luggage scale, dry level sand, wheels in to the axles"); [say(f"  {m} kg: turning {b(TURN, m)}, careful {0.6 * m:.1f}; dead {b(DEAD[m], m)}, {DEAD[m][1]:.2f} ({DEAD[m][0]:.2f} to {DEAD[m][2]:.2f}) of its weight") for m in KG]
D = 0.08; lo, mid, hi = blade(D, phi=30, side=1.2, wet=.3), blade(D), blade(D, phi=38, side=1.8, wet=.6); need_push = push_in(D)
say(f"BLADE 12 cm wide pressed {D * 100:.0f} cm deep by the rover's weight: holds {lo[0] / 9.81:.1f} / {mid[0] / 9.81:.1f} / {hi[0] / 9.81:.1f} kg, wants to climb with {mid[1] / 9.81:.1f} kg, pressing in takes about {need_push / 9.81:.1f} kg")
[say(f"  the same {round(d * 100)} cm deep: {blade(d)[0] / 9.81:.1f} kg, pressing in {push_in(d) / 9.81:.1f} kg") for d in (.04, .06, .10, .12)]
WAY = {}
for m in KG:
    up = mid[1] / 9.81 / m; WAY[m] = {"drives and pulls": (.10, .26, .35), "stands on the sand, wheels locked": (.32, .80, 1.07), "dug in on purpose, locked": DEAD[m],
        "locked, blade pressed in under its weight": tuple(a * max(.3, 1 - k[1] / 9.81 / m) + k[0] / 9.81 / m for a, k in ((.32, lo), (.80, mid), (1.07, hi)))}
say("\nHOLD of a second rover of the SAME weight, on a luggage scale, and in how many of 100 draws it is enough (need and hold drawn on their own, triangle from low over middle to high)")
for w in WAY[3]:
    for m in KG:
        h = tri(*WAY[m][w]); q = [round(100 * np.mean(h >= n)) for n in (tri(*TURN), tri(*DEAD[m]))]; s = WAY[m][w]
        say(f"  {w}, {m} kg: {b(s, m)}, {s[1]:.2f} ({s[0]:.2f} to {s[2]:.2f}) of its weight; careful 0.6: {'yes' if s[1] >= .6 else 'no'}; enough, turning {q[0]}, dead {q[1]}")
say("\nHOW MUCH HEAVIER must the second rover be, middle / careful (same wheels, share stays): "); [say(f"  {w}: turning {.3 / WAY[5][w][1]:.1f} / {.6 / WAY[5][w][1]:.1f} times, dead {DEAD[5][1] / WAY[5][w][1]:.1f} times") for w in WAY[5]]
s = tri(0, 3.1, 5.6); say("\nSCOOP of 104 g that the second rover brings and lays down straight, after 60 to 120 cm of slipping: 3.1 (0 to 5.6) kg, whatever the second rover weighs"); [say(f"  {m} kg stuck: enough, turning {round(100 * np.mean(s >= tri(*TURN) * m))}, dead {round(100 * np.mean(s >= tri(*DEAD[m]) * m))} of 100") for m in KG]
say("\nTIPPING: the rope must leave the second rover lower than this, or its front wheels dig in and its rear lifts (weight in the middle, axles 20 cm apart)"); [say(f"  pull {f} x its weight: {10 / f:.0f} cm") for f in (.3, .8, 1.2, 2)]
u = np.sort(rng.random(N)); same = lambda lo, mid, hi: np.where(u < (mid - lo) / (hi - lo), lo + np.sqrt(u * (hi - lo) * (mid - lo)), hi - np.sqrt((1 - u) * (hi - lo) * (hi - mid)))
say("\nTHE SAME, but need and hold go up and down together (one sand for both), 5 kg, enough of 100, turning / dead"); [say(f"  {w}: {round(100 * np.mean(same(*WAY[5][w]) >= same(*TURN)))} / {'the same number' if w.startswith('dug') else round(100 * np.mean(same(*WAY[5][w]) >= same(*DEAD[5])))}") for w in WAY[5]]
open(H + "/two_rovers.txt", "w").write("\n".join(out) + "\n")
