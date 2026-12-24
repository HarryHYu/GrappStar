"""The guesses that were missing for a test that IS on the pages of these weeks.   python last_guesses.py > last_guesses.txt
Nothing new is assumed: the numbers come from sums and guesses that are already in the project. All CALCULATED from GUESSES, nobody has tested anything."""
import json, os, re, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.join(H, "../../next_version"); r = np.random.default_rng(24); n = 400000
def drawn(best, low, high, sure):
    """a number that lies between low and high in `sure` of 100 cases, half of the rest under, half over"""
    import statistics; k = statistics.NormalDist().inv_cdf(.5+sure/200); z = r.standard_normal(n); b, l, h = map(np.log, (best, low, high)); return np.exp(b+z*np.where(z < 0, b-l, h-b)/k)
q = lambda x, *p: " / ".join(f"{v:.2f}" for v in np.percentile(x, p))
if __name__ == "__main__":
    E = json.load(open(N+"/drill_bite/turning/expect.json"))
    print("One drill by hand, FLAT (20 degrees), 150 g, 40 turns, mm: low / middle / high (10, 50, 90 of 100 gardens)")
    for g in ("settled loam", "dug bed"):
        for s in ("first", "second"): v = E[f"hand|{g}|{s}|150|20"]; print(f"  {g:13s} {s:6s} {v['q'][0][2]:.0f} / {v['q'][1][2]:.0f} / {v['q'][2][2]:.0f}   past 2 cm in {v['past20'][2]:.0f} of 100")
    t = open(N+"/hand_or_thing/drill_hand.txt").read(); print("The door and ten tries, of 100 gardens (../../next_version/hand_or_thing/drill_hand.txt)")
    for s, y, h, no, ten in re.findall(r"SUM (\w), 100 gardens. Perfect hand: doors \{'YES': (\d+), 'HALF': (\d+), 'NO': (\d+)\} \| 5 of 10 leaning 150 g: (\d+)", t): print(f"  sum {s}: YES {y}, HALF {h}, NO {no}. Five of ten leaning, 150 g: {ten}. After a YES: at least {100*(int(ten)-5)/max(int(ten), int(y)):.0f} of 100, if 5 of the ten-try yeses belong to other doors")
    L, T = drawn(4.3, 2.5, 11.5, 80), drawn(1.7, .7, 4.2, 60); e = lambda s=.24: np.exp(s*r.standard_normal(n)); two = (L*e()+L*e())/2; six = T*e(.24/6**.5*1.25)
    print("Sand, locked first and last (mean of the two) divided by the middle turned pull with the push: 20 / 50 / 80 of 100 mornings:", q(two/six, 20, 50, 80), "| from 1.5 to 5 in %.0f of 100" % (100*((two/six > 1.5) & (two/six < 5)).mean()))
    print("Last locked pull divided by the first, if the sand does not change: 10 / 50 / 90 of 100:", q(e()/e(), 10, 50, 90))
    print("Turned with the push, under 2.1 / 2.1 to 2.9 / over 2.9 kg, of 100: our guess %.0f / %.0f / %.0f" % (100*(six < 2.1).mean(), 100*((six >= 2.1) & (six <= 2.9)).mean(), 100*(six > 2.9).mean()), "| with the numbers of others %.0f / %.0f / %.0f" % tuple(100*f(drawn(3, 2.3, 4.5, 40)*e(.12)).mean() for f in (lambda x: x < 2.1, lambda x: (x >= 2.1) & (x <= 2.9), lambda x: x > 2.9)))
    import collect, random, score, statistics as st
    W = [r for r in collect.lines() if collect.page(r) and not r["id"].endswith(("dug_bed", "firm_lawn"))]; J = score.once([dict(r, ok=0) for r in W]); P = [[st.mean(score.hit(q, x) for q in v["all"]) for x in score.scale(v)] for v in J]; R = random.Random(1)
    print(f"Scoring, pages of these weeks, garden = settled soil: {len(W)} lines, {len(J)} questions. Our percentages promise {sum(v['chance'] for v in J)/100:.0f} right, a blind guess gets {sum(map(st.mean, P)):.0f}")
    for m in (10, 20, 30, len(J)):
        k = 0
        for _ in range(400): I = R.sample(range(len(J)), m); got = sum(R.random() < J[i]["chance"]/100 for i in I); k += st.mean(sum(R.choice(P[i]) for i in I) >= got-1e-9 for _ in range(800)) <= .05
        print(f"  after {m} questions the program can say 'better than blind' in {100*k/400:.0f} of 100, if our percentages are honest")
    print("  so wide that a blind guess is right in over 80 of 100:", ", ".join(v["id"] for v, p in zip(J, P) if st.mean(p) > .8))
