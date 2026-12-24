"""The first sand morning with fewer than six rounds: how often is the answer right, wrong or missing, and what does each kind of pull add?   python fewer_rounds.py > fewer_rounds.txt     CALCULATED from guesses, nobody has pulled yet. Seconds.
The morning is the one of turned_decides.py: the helper's push half way between dry run and 0.7, scale steps of 0.1 kg. Truth in the sand: our guess for "turned", 1.7 kg whole pull, 0.7 to 4.2 in 8 of 10 (push_needed.py draws the same).
Rules as on the page. DOOR: middle one of the turned pulls + push, under 2.1 possible, over 2.9 none, between too close. PAIRS: over 1 in all rounds but one (six rounds), in all rounds (five or fewer), and 1.5 or more in the middle one.
wrong = says possible where the truth is over 2.5, or none where it is under. missing = "too close" for the door, no yes for a pair that is really our guess."""
import math, random, statistics as st
from turned_decides import morning
LINE, N = 2.5, 40000; LOCKED, FREE, TURNED = 5., 2.8, 1.7


def truth(R): return 1.7 * math.exp(R.gauss(0, .70))          # 0.7 to 4.2 in 8 of 10
def door(n, scatter=.235, seed=3, **k):
    """(right, wrong, too close) of 100 over all truths that we hold possible"""
    R = random.Random(seed); o = [0, 0, 0]
    for _ in range(N): T = truth(R); m = morning(R, T, rounds=n, push="half", scatter=scatter, **k); o[2 if 2.1 <= m <= 2.9 else 0 if (m < LINE) == (T < LINE) else 1] += 1
    return [100 * x / N for x in o]
def door_at(T, n, scatter=.235):
    R = random.Random(7); v = [morning(R, T, rounds=n, push="half", scatter=scatter) for _ in range(N)]; return [100 * sum(f(x) for x in v) / N for f in (lambda x: x < 2.1, lambda x: 2.1 <= x <= 2.9, lambda x: x > 2.9)]
def pair(a, b, n, scatter=.3, seed=5):
    """(yes is missed although our guess is true, wrong yes when both are equal)"""
    R = random.Random(seed); need = n - 1 if n >= 6 else n; e = lambda: math.exp(R.gauss(0, scatter)); out = []
    for x, y in ((a, b), (b, b)):
        k = 0
        for _ in range(N): q = [x * e() / (y * e()) for _ in range(n)]; k += sum(z > 1 for z in q) >= need and st.median(q) >= 1.5
        out.append(100 * k / N)
    return 100 - out[0], out[1]


def slips(n, chance=.15, by=1.6, seed=3):
    """the door when a turned pull goes wrong now and then (wheels too slow, dug in too deep) and reads 1.6 times too high"""
    R = random.Random(seed); o = [0, 0, 0]
    for _ in range(N):
        T = truth(R); p = max(0., R.gauss(.7, .31)); f = min(5.5, max(1.5, R.gauss(3.5, 1.4))); D = 1.5 * math.exp(R.gauss(0, .2)); S = D * (1 + p / f); r = lambda x: round(x, 1); q = lambda x: st.median(r(x * R.gauss(1, .05)) for _ in range(3)); d, s = q(D), q(S)
        m = st.median(r(max(0., T - p) * math.exp(R.gauss(0, .235)) * (by if R.random() < chance else 1)) for _ in range(n)) + (max(0., 4 * (s - d) / d) + .7) / 2; o[2 if 2.1 <= m <= 2.9 else 0 if (m < LINE) == (T < LINE) else 1] += 1
    return [100 * x / N for x in o]
def peek(seed=5, scatter=.3):
    """wrong yes of locked / free when somebody looks after round 4, 5 and 6 and stops at the first yes"""
    R = random.Random(seed); k = 0; e = lambda: math.exp(R.gauss(0, scatter))
    for _ in range(N): q = [e() / e() for _ in range(6)]; k += any(sum(z > 1 for z in q[:n]) >= (n - 1 if n == 6 else n) and st.median(q[:n]) >= 1.5 for n in (4, 5, 6))
    return 100 * k / N


if __name__ == "__main__":
    print("DOOR (is a machine for a 3 kg rover possible?). Only the TURNED pulls enter its rule. Of 100 mornings, all truths we hold possible: right / wrong / too close")
    for n in range(1, 9): print(f"   {n} turned pulls: " + "    ".join(f"scatter {100*s:.0f} %: {a:3.0f} / {b:3.0f} / {c:3.0f}" for s in (.235, .35) for a, b, c in [door(n, s)]))
    print("   the same, says possible / too close / none, for one truth: " + ", ".join(f"{T} kg" for T in (1., 1.7, 2.5, 3., 4.)))
    for n in (3, 4, 5, 6): print(f"   {n} turned pulls: " + "   ".join("%3.0f/%3.0f/%3.0f" % tuple(door_at(T, n)) for T in (1., 1.7, 2.5, 3., 4.)))
    print("   one turned pull in seven reads 1.6 times too high: " + "   ".join("%d pulls %.0f / %.0f / %.0f" % (n, *slips(n)) for n in (2, 3, 4, 5, 6)))
    print("\nPAIRS. Of 100 mornings: yes missed although our guess is true / wrong yes. Scatter of one pull 30 %")
    for nm, a, b in (("locked / free", LOCKED, FREE), ("locked / turned", LOCKED, TURNED), ("free / turned", FREE, TURNED)): print(f"   {nm:16s}" + "   ".join(f"{n} rounds: {x:3.0f} / {y:3.1f}" for n in (4, 5, 6) for x, y in [pair(a, b, n)]))
    print(f"   who looks after round 4, 5 and 6 and stops at the first yes: wrong yes {peek():.1f}")
    print("\nWHAT EACH KIND OF PULL ADDS")
    d6, d5, d4, d3 = (door(n) for n in (6, 5, 4, 3)); print(f"   turned: the door. Pull 4, 5 and 6 add {d4[0]-d3[0]:.1f}, {d5[0]-d4[0]:.1f} and {d6[0]-d5[0]:.1f} right answers of 100\n   locked: nothing to the door, half of the pair locked / free\n   free: nothing to the door, the other half of that pair")
    a = door(6, .0001); print(f"   six turned pulls without any scatter: {a[0]:.0f} / {a[1]:.0f} / {a[2]:.0f}: what is left is the helper's push")
