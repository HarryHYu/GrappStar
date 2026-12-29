"""The hour version: ten pulls on a kitchen table. Does the tipping pull fall with the height of the string as the lever rule says?
python hour.py             -> plays it in the computer (SIMULATED), writes hour.txt and the empty table_hour.csv with an order drawn beforehand
python hour.py table.csv   -> reads the filled table and says holds / WRONG / open"""
import csv, math, os, random, sys, numpy as np
T95 = {4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306}; ROOM = math.log(1.5)          # room: the lever rule may miss by a factor of 1.5
def verdict(low, high, want):
    """pulls at the low and the high hole; want = expected pull(low)/pull(high) = h(high)/h(low). Friction at the pen is in both and drops out"""
    x, y = np.log(low), np.log(high); n = len(x)+len(y)-2
    if len(x) < 3 or len(y) < 3: return "open", None
    d = x.mean()-y.mean(); s = math.sqrt((((x-x.mean())**2).sum()+((y-y.mean())**2).sum())/n*(1/len(x)+1/len(y)))*T95[min(n, 8)]; a, b = d-s, d+s; w = math.log(want)
    return ("holds" if a > w-ROOM and b < w+ROOM else "WRONG" if b < w-ROOM or a > w+ROOM else "open"), (math.exp(d), math.exp(a), math.exp(b))


def play(r, power, spread, slip=.2, n=5):
    """pull ~ 1/h^power. slip: height read wrong by so many cm (standard deviation), once for each hole: more pulls do not repair it"""
    p = [(12/(h+slip*r.standard_normal()))**power*np.exp(spread*r.standard_normal(n)) for h in (3, 12)]; return verdict(p[0], p[1], 4)[0]


if __name__ == "__main__":
    H = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) > 1:
        text = open(sys.argv[1], encoding="utf-8-sig").read(); q = [v for v in csv.DictReader(text.splitlines()) if (v["pull_g"] or "").strip()]; g = lambda k, c: [float(v[c].replace(",", ".")) for v in q if v["hole"] == k]; tag = "INVENTED DATA  " if "invented" in (sys.argv[1]+text).lower() else ""
        if len(g("low", "pull_g")) < 3 or len(g("high", "pull_g")) < 3: raise SystemExit(tag+"fewer than 3 pulls at one hole: OPEN")
        want = np.mean(g("high", "h_cm"))/np.mean(g("low", "h_cm")); v, (d, a, b) = verdict(g("low", "pull_g"), g("high", "pull_g"), want); print(f"{tag}low hole / high hole: {d:.2f} times the pull (95 of 100 sure: {a:.2f} to {b:.2f}); lever rule: {want:.2f}\n{tag}The lever rule {dict(holds='HOLDS for this car on this table', WRONG='is WRONG for this car on this table', open='stays OPEN')[v]}."); raise SystemExit
    r = np.random.default_rng(11); o = ["SIMULATED. Ten pulls: 5 with the string 3 cm, 5 with it 12 cm over the strip. Each height is read wrong by about 2 mm, for all 5 pulls alike.", "Says holds / WRONG / open, in %", f"  {'one pull spreads by':44s}"+"".join(f"{100*s:>16.0f} %" for s in (.05, .1, .15, .2, .3))]
    for t, p in (("lever rule true (4 times the pull)", 1), ("height counts half (2 times the pull)", .5), ("height does not matter (same pull)", 0)):
        row = []
        for s in (.05, .1, .15, .2, .3): v = [play(r, p, s) for _ in range(5000)]; row.append(" / ".join(f"{100*v.count(k)/5000:.0f}" for k in ("holds", "WRONG", "open")))
        o.append(f"  {t:44s}"+"".join(f"{q:>18s}" for q in row))
    o = "\n".join(o); print(o); open(H+"/hour.txt", "w").write(o+"\n")
    c = ["low"]*5+["high"]*5; random.Random(2912).shuffle(c); f = csv.writer(open(H+"/table_hour.csv", "w", newline="")); f.writerow("try,hole,h_cm,car_g,balance_cm,pull_g,note".split(",")); f.writerows([[i+1, k, "", "", "", "", ""] for i, k in enumerate(c)]); print(" ".join(c))
