"""How often is the verdict true, by the real programs, with the things that go wrong?   python3 whole_way.py > whole_way.txt   (some minutes, fixed seeds)
INVENTED gardens with a known truth go through the program that reads the real table (first_numbers/from_phone.py: decide()), with rounds 41 to 48 where it asks for them, and with a third morning where fewer than 8 rounds are whole.
clean: nothing goes wrong. rough: 12 of 100 pulls are lost (stone, jerk, no film), day two holds a quarter less after rain, in every second garden two kilos of one round are swapped, one kilo in 100 loses its point (62 for 6.2 is refused, so only 1.4 for 14 can stay: ten times too low).
false = one clear sentence that is not true: screw against thick stick, or screw against middle stick."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../next_version/anchor_tests"), os.path.join(H, "../../../next_version/anchor_tests/first_numbers")]
import from_phone as F
TRUTH = (("stick better by 1.4, thread no help", 1 / 1.4, 1 / 1.4 * 1.21), ("stick better by 1.4, thread helps", 1 / 1.4, 1.1), ("screw = thick stick", 1., 1.21), ("thread no help, screw = core", 1 / 1.21, 1.), ("screw better by 1.4", 1.4, 1.4 * 1.21), ("all three the same", 1., 1.))
def pull(r, rnd, piece, true, sd, rough, day2):
    kg = true * math.exp(sd * r.standard_normal()) * (.75 if rough and day2 else 1); end = "out"
    if kg >= 15: kg, end = 15., "limit"
    if rough and r.random() < .01: kg /= 10
    if rough and r.random() < .12: end = "stone"
    return dict(soil="settled soil", round=rnd, piece=piece, kg=round(kg, 1) if end != "stone" else None, end=end, note="", typed=None)
def garden(r, st, sm, sd, rough, core=5.):
    T = {"thick stick": core * sm / st, "long screw": core * sm, "middle stick": core}; row = lambda n, d2: [pull(r, n, p, k, sd, rough, d2) for p, k in T.items()]; P = [p for n in range(1, 13) for p in row(n, n > 6)]
    if rough and r.random() < .5:
        n = int(r.integers(1, 13)); q = [p for p in P if p["round"] == n and p["kg"]]
        if len(q) > 1: i, j = r.choice(len(q), 2, replace=False); q[i]["kg"], q[j]["kg"] = q[j]["kg"], q[i]["kg"]
    good = lambda: [p for p in P if p["end"] in ("out", "limit")]; F.TWO[0] = 7; mornings = 2; n = 18; Q, kind, step, *_ = F.decide(good(), P)
    while kind == "early" and n < 24: P += row(n, True); n += 1; mornings = 3; Q, kind, step, *_ = F.decide(good(), P)
    if kind == "muddle": P += [p for k in range(41, 49) for p in row(k, True)]; mornings += 1; Q, kind, step, *_ = F.decide(good(), P)
    return Q, kind, mornings
def false(Q, *truth): return any(q["says"] == "more" and t <= 1 or q["says"] == "less" and t >= 1 for q, t in zip(Q, truth))
def play(st, sm, sd, rough, N=2000, seed=1):
    """of 100 gardens: a false sentence, not decided, the right side of the thick stick, the right side of the middle stick, a third morning"""
    r = np.random.default_rng(seed); o = np.zeros(5); side = lambda q, t: q["says"] == ("more" if t > 1 else "less" if t < 1 else "open")
    for _ in range(N): Q, kind, m = garden(r, st, sm, sd, rough); o += false(Q, st, sm), kind in ("stop", "muddle", "early"), side(Q[0], st), side(Q[1], sm), m > 2
    return 100 * o / N
if __name__ == "__main__":
    print("INVENTED GARDENS, nothing was measured. Of 100 gardens, 2000 for each line (the dice alone give about 0.5 up or down at 5).\n")
    for rough in (False, True):
        print(("ROUGH" if rough else "CLEAN") + f"\n{'truth (screw / thick, screw / middle)':52s} scatter   false   not decided   right about thick   right about middle   third morning")
        for name, st, sm in TRUTH:
            for sd in (.2, .28, .4): v = play(st, sm, sd, rough); print(f"{name + f' ({st:.2f}, {sm:.2f})':52s} {100 * sd:4.0f} %  {v[0]:6.1f} {v[1]:10.0f} {v[2]:16.0f} {v[3]:19.0f} {v[4]:18.0f}", flush=True)
        print()
