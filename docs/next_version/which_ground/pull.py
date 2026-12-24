"""How hard must one pull?  P = m g (R cos b + sin b), line along the slope.  python pull.py
R = resistance as a share of the weight.  CORRECTED 24 Dec 2026: loose sand now has two cases, wheels dead (do not turn) and wheels turning slowly.
WITHDRAWN 24 Dec 2026: R = 0.57 (0.3 to 1.0) for loose sand, from one car pulled with a jerk. That gave 56 N for 10 kg. Too low for dead wheels."""
import math
G = 9.81; MASS = (2, 5, 10, 30, 60)
# One LOCKED wheel dragged slowly through dry silica sand, MEASURED by Fujiwara and others 2020, read off figures 12 and 15 by me: wheel mass kg, force N, depth cm
LOCKED = ((.77, 6.95, 2.0), (1.32, 10.85, 2.8), (1.71, 14.65, 3.4), (2.48, 23.6, 4.5))
# dug in to the axles, share of the weight low / best / high: PULL_SECOND_OPINION.md (calculated; small rovers need more for each kg). 60 kg: same as 30, guessed
DEAD = {2: (.92, 1.58, 3.0), 5: (.8, 1.3, 2.3), 10: (.8, 1.2, 2.1), 30: (.8, 1.0, 1.8), 60: (.8, 1.0, 1.8)}
TURN = (0.0, .3, .8)                                     # mostly judgement. Careful: 0.6, two numbers of others, docs/report/PULL_TO_WEIGHT.md and careful.py
def share(m, k):
    """dead wheels, between the masses of the table"""
    ms = sorted(DEAD); m = min(max(m, ms[0]), ms[-1])
    for a, b in zip(ms, ms[1:]):
        if m <= b: t = math.log(m/a)/math.log(b/a); return DEAD[a][k]+t*(DEAD[b][k]-DEAD[a][k])
CASES = [("Loose sand, dug in, wheels DEAD, level", 0, "dead"), ("Loose sand, dug in, wheels TURNING slowly, level", 0, TURN),
         ("Loose sand, dug in, DEAD, 15 deg uphill", 15, "dead"), ("Loose sand, dug in, TURNING, 15 deg uphill", 15, TURN),
         ("Wet soft soil, sunk to the axles, level", 0, (.5, 1.0, 2.0)), ("Firm wet grass, wheels roll, 20 deg uphill", 20, (.05, .10, .2)),
         ("Firm wet grass, wheels DEAD, 20 deg uphill", 20, (.3, .5, .8)), ("Snow, belly on the snow, level", 0, (.21, .4, .8))]
def pull(m, b, r): b = math.radians(b); return max(0, m*G*(r*math.cos(b)+math.sin(b)))
def frees(p, k, turning):
    """heaviest rover that a pull p can free on the level"""
    m = .3
    while m < 200 and pull(m, 0, TURN[k] if turning else share(m, k)) <= p: m += .05
    return m
if __name__ == "__main__":
    print("locked wheel, force / weight:", [round(f/m/G, 2) for m, f, d in LOCKED])
    for n, b, r in CASES: print(f"{n:50s}", *(f"{m} kg: {pull(m,b,share(m,1) if r=='dead' else r[1]):.0f} ({pull(m,b,share(m,0) if r=='dead' else r[0]):.0f} to {pull(m,b,share(m,2) if r=='dead' else r[2]):.0f}) |" for m in MASS))
    for p in (40, 55, 75, 150): print(p, "N frees, level: dead", f"{frees(p,1,0):.1f} kg ({frees(p,2,0):.1f} to {frees(p,0,0):.1f}); turning {frees(p,1,1):.0f} kg ({frees(p,2,1):.0f} up)")
