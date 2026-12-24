"""Garden or sand on the first free mornings? Two orders played 200,000 times.   python sand_first.py > sand_first.txt     CALCULATED from guesses, nothing measured. Seconds.
Mornings with an adult: 28, 29 December, 2, 3 January, 10 January. Garden needs two mornings (12 rounds), sand one (four T pulls or more). Conrad is handed in on 7 January, Diamond on the 13th.
Garden first = the plan until 24 December: garden whenever it is allowed, 2 and 3 January too, sand only on the 10th. Sand first = on every morning: sand if it is allowed and not done, else garden. Tenth of January: whatever is missing, sand first.
A yes that has come stays. All chances are GUESSES: G = the cable plans are there and the ground is watered, S = an owner has said yes to digging, rain_s = 12 rain days in a January, the average of the Bureau of Meteorology (rain in the night or in the morning: no sand; one dry day before is enough for the top, which_ground/IS_THE_SAND_DRY.md), C = four smooth wheels (a toy; from 2 January also a printed cart)."""
import random, sys
DAYS = (28, 29, 33, 34, 41); N = 200000
P = dict(G=(.60, .70, .85, .85, .90), S=(.20, .20, .35, .35, .60), C=(.50, .50, .60, .60, .90), adult=(.85, .70, .80, .80, .80), rain_g=.25, rain_s=.39, short=.10)
def play(sandfirst, seed=1, **ch):
    p = dict(P, **ch); R = random.Random(seed); c = dict(sand7=0, sand13=0, g12_7=0, g12_13=0, half7=0, both7=0, both13=0, none7=0)
    for _ in range(N):
        g, s, w = R.random(), R.random(), R.random(); garden = 0; sand = False
        for i, d in enumerate(DAYS):
            ad, rain, br = R.random() < p["adult"][i], R.random(), R.random()
            if d == 41: snap = (garden, sand)
            if not ad: continue
            can_s = not sand and s < p["S"][i] and w < p["C"][i] and (sandfirst or d == 41); can_g = garden < 2 and g < p["G"][i]
            if can_s: sand = rain >= p["rain_s"] and br >= p["short"]; continue          # planned the evening before: rain loses the morning
            if can_g: garden += rain >= p["rain_g"]
        a, b = snap; c["sand7"] += b; c["g12_7"] += a == 2; c["half7"] += a == 1; c["both7"] += b and a == 2; c["none7"] += not b and a < 2; c["sand13"] += sand; c["g12_13"] += garden == 2; c["both13"] += sand and garden == 2
    return {k: 100 * v / N for k, v in c.items()}
NAMES = dict(sand7="sand done before Conrad", g12_7="garden whole (12 rounds) before Conrad", half7="garden half (6 rounds, no answer) before Conrad", both7="both before Conrad", none7="neither has an answer before Conrad", sand13="sand done before Diamond", g12_13="garden whole before Diamond", both13="both before Diamond")
CASES = (("as we guess", {}), ("an owner already says yes on the 28th, toy there", dict(S=(1,) * 5, C=(1,) * 5)), ("both allowed on the 28th, toy there", dict(S=(1,) * 5, C=(1,) * 5, G=(1,) * 5)), ("no owner before 10 January", dict(S=(0, 0, 0, 0, .6))), ("only 28 and 29 December and the 10th free", dict(adult=(.85, .70, 0, 0, .8))), ("both allowed, only 28, 29 December and the 10th", dict(S=(1,) * 5, C=(1,) * 5, G=(1,) * 5, adult=(.85, .70, 0, 0, .8))))
if __name__ == "__main__":
    print("of 100 plays: garden first / sand first")
    for n, k in CASES:
        a, b = play(False, **k), play(True, **k); print(f"\n{n}"); [print(f"   {NAMES[q]:48s} {a[q]:3.0f} / {b[q]:3.0f}") for q in NAMES]
