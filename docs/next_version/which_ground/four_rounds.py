"""Six rounds in one sand morning: how many are really done, and what are 3, 4, 5 or 6 worth?   python four_rounds.py > four_rounds.txt   (fixed seed)
CALCULATED from guesses, nobody has pulled. The minutes come from three readers who played the morning on paper (docs/review/attack_beginner/THE_SAND_MORNING.md).
Clock: first round at 6:35 (guess, 6:25 to 6:50), one round 25 to 38 minutes (the readers: 27, 34, 35), one round in 8 is done again, break 10 minutes after the second round. No new round after 9:30. One pull = (round - 5 minutes for sticks on and off) / 3, 7 to 11 minutes, 2 more when the pins go out and the sticks from 11 to 10 o'clock. Only TURNED: LOCKED first, then six rounds of one pull, LOCKED last. The last column asks for three FREE pulls more, begun before 9:30 (not planned any more: one pull with a stick took their place, it is shorter). Late helper: the first round starts one hour later.
Pulls: true kg x e^(scatter x normal random number), true kg and the helper's push as in morning_design.py and turned_decides.py. Ratio rule: over 1 in every round (one may go the other way when there are six) and the middle one 1.5 or more."""
import random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import morning_design as M, turned_decides as T
need = lambda n: n - 1 if n >= 6 else n
def clock(late=0, short=0, only=False, N=100000, seed=3):
    R = random.Random(seed); c = [0] * 7; extra = 0
    for _ in range(N):
        t, n, one = 395 + R.uniform(-10, 15) + late, 0, R.uniform(25, 38) - short; pull = (one + short - 5) / 3; one = pull + 2 if only else one; t += pull if only else 0
        while n < 6 and t <= 570:
            t += one * R.uniform(.9, 1.1) + (10 if n == 2 else 0); n += R.random() > 1 / 8
        c[n] += 1; extra += n == 6 and t + (pull if only else 0) + 2 * pull <= 570
    return [100 * sum(c[k:]) / N for k in (3, 4, 5, 6)] + [100 * extra / N]
def machine(n, truth, sd):
    R = random.Random(7); v = [T.morning(R, truth, rounds=n, push="half", scatter=sd) for _ in range(20000)]
    return [100 * sum(f(x) for x in v) / len(v) for f in (lambda x: x < 2.1, lambda x: 2.1 <= x <= 2.9, lambda x: x > 2.9)]
if __name__ == "__main__":
    print("Of 100 mornings: at least so many whole rounds are done\n" + " " * 44 + "   3    4    5    6    and time for three pulls more")
    for t, k in (("three pulls a round, the page until now", {}), ("the same, helper one hour late", dict(late=60)), ("two pulls a round (locked, turned)", dict(short=11)), ("the same, helper one hour late", dict(short=11, late=60)), ("one pull (turned), LOCKED first and last: now", dict(only=True)), ("the same, helper one hour late", dict(only=True, late=60))):
        print(f"{t:44s}" + "".join(f"{x:5.0f}" for x in clock(**k)))
    for sd in (.2, .3, .4):
        print(f"\nScatter of one pull {100 * sd:.0f} %.  The machine: says possible / too close / none.  Ratios: wrong yes / yes is missed\nrounds   truth 1.0 kg    1.7 kg         2.5 kg         3.0 kg         4.0 kg          locked / free    locked / turned")
        for n in (3, 4, 5, 6):
            a, b, c, d = M.yes(M.FREE, M.FREE, n, need(n), sd), M.yes(M.LOCKED, M.FREE, n, need(n), sd), M.yes(M.LOCKED, M.LOCKED, n, need(n), sd, True), M.yes(M.LOCKED, M.TURNED, n, need(n), sd, True)
            print(f"  {n}   " + "  ".join("%3.0f/%3.0f/%3.0f  " % tuple(machine(n, t, sd)) for t in T.TRUTH) + f"   {a[0]:4.1f} / {100 - b[0]:3.0f}      {c[0]:4.1f} / {100 - d[0]:3.0f}")
