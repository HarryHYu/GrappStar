"""Draws the order of the tries BEFORE the day and writes the empty table.
python order.py            -> table_empty.csv, 48 tries: 15 rounds with the low line (wheels turning, taped), 8 of them also with the middle line, 10 with the high one
python order.py afternoon  -> table_afternoon.csv, 26 tries: 8 low turning, 8 low taped, 10 high.      A number behind it draws another order. t = wheels turning, x = taped"""
import csv, os, sys, random; from common import CASES, HEIGHTS, BASE
HEAD = "try,round,line,wheels,line_cm,car_g,balance_cm,axles_cm,wheel_radius_cm,hole_cm,pull_g,pull_5cm_g,rear_lift,result,moved_cm,note".split(",")
def table(short, number=2912):
    r = random.Random(number); n = 8 if short else 15; R = max(n, 10); most = {("low", "turning"): n, ("low", "taped"): n, ("high", "turning"): 10, ("middle", "turning"): 0 if short else 8}; days = {c: set(r.sample(range(R), most[c])) for c in CASES}; rows = []
    for k in range(R): q = [c for c in CASES if k in days[c]]; r.shuffle(q); rows += [dict(zip(HEAD, [len(rows)+i+1, k+1, h, w, round(100*HEIGHTS[h]*BASE)]+[""]*11)) for i, (h, w) in enumerate(q)]
    return rows


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "afternoon"]; short = "afternoon" in sys.argv; rows = table(short, int(a[0]) if a else 2912); p = os.path.dirname(os.path.abspath(__file__))+("/table_afternoon.csv" if short else "/table_empty.csv")
    with open(p, "w", newline="") as f: w = csv.DictWriter(f, HEAD); w.writeheader(); w.writerows(rows)
    print(len(rows), "tries:", " ".join(q["line"][0].upper()+("t" if q["wheels"] == "turning" else "x") for q in rows))
