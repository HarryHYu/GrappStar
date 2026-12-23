"""Draw the lot. Throw a die six times and type the numbers:   python3 draw.py 3 5 1 6 2 2 [strips]
Writes plan.csv (for the person who pulls: which half is dug, which pin in which spot, in which order, which film code) and
reader.csv (for the person who reads the films: codes only, in another order, nothing about pins). Same dice, same plan. Standard library only."""
import csv, os, random, sys
from design import *
def plan(dice, strips=STRIPS):
    r = random.Random("-".join(map(str, dice))); rows, used = [], set()
    def code():
        while True:
            c = "".join(r.choice("ACDEFHJKLMNPRTUVWXY") for _ in range(3))
            if c not in used: used.add(c); return c
    for s in range(1, strips + 1):
        halves = ["west", "east"]; dug = r.choice(halves); r.shuffle(halves)
        for h in halves:
            pins = [("level", a, w, d) for a in SHAPES for w in WIDTHS for d in DEPTHS] + [("up", a, *UP) for a in SHAPES]; r.shuffle(pins)
            spots = list(range(1, SPOTS[0] * SPOTS[1] + 1)); r.shuffle(spots)
            for (di, a, w, d), sp in zip(pins, spots):
                rows.append(dict(nr=len(rows) + 1, strip=s, half=h, state="dug" if h == dug else "left", spot=sp, direction=di, shape=a, width_mm=w, depth_mm=d,
                                 peg_faces=r.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]) if di == "level" and a == "peg" else "", film=code(), limit_kg=LIMIT_KG[w]))
    return rows
RESULT = ["date", "stopped_by", "left_out", "why_left_out", "note"]     # filled in beside the hole, BEFORE anybody reads the film
if __name__ == "__main__":
    a = [int(x) for x in sys.argv[1:]]
    if len(a) < 6 or any(not 1 <= x <= 6 for x in a[:6]): sys.exit(__doc__)
    rows = plan(a[:6], a[6] if len(a) > 6 else STRIPS)
    with open("plan.csv", "w", newline="") as f: w = csv.DictWriter(f, list(rows[0]) + RESULT, restval=""); w.writeheader(); w.writerows(rows)
    c = sorted(x["film"] for x in rows)
    with open("reader.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["film", "peak_kg", "reader"]); w.writerows([[x, "", ""] for x in c])
    print(len(rows), "pulls. First three:", *rows[:3], sep="\n")
