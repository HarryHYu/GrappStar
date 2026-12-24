"""Invents results, to try score.py.  Everything it writes says PRETEND.   python pretend.py   ->  folder pretend/
In this invented world the drills go in much worse than the sums say, the launcher throws a bit short, sticks hold a bit more, and all the rest scatters round our guesses."""
import csv, os, math, random, collect, score
H = os.path.dirname(os.path.abspath(__file__)); OUT = H+"/pretend"; KIT = OUT+"/testkit"; R = random.Random(24); T = "PRETEND"
near = lambda x, s=.2: x*math.exp(R.gauss(0, s))
def like(test, rows):
    """rows in the kit's own form: every column of its made-up example, ours on top"""
    p = [f for f in os.listdir(score.ROOT+"/testkit/tests/made_up") if f"_{test}_" in f][0]; ex = score.rows_of(score.ROOT+"/testkit/tests/made_up/"+p); base = {**{k: "" for k in ex[0]}, "date": "2000-01-01", "place": T, "note": T+" MADE UP", "left_out": "no"}
    with open(f"{KIT}/PRETEND_{test}.csv", "w", newline="") as f: w = csv.DictWriter(f, list(ex[0]), lineterminator="\n"); w.writeheader(); [w.writerow({**base, "nr": i, **r}) for i, r in enumerate(rows, 1)]
def main():
    os.makedirs(KIT, exist_ok=True); q = []
    for gr, push, turned, true in (("ordinary", 150, "right", 7), ("ordinary", 150, "wrong", 5), ("ordinary", 1000, "right", 17), ("bed", 150, "right", 24), ("bed", 300, "right", 33)):
        for _ in range(3): d = min(61, near(true, .15)); q.append(dict(part="first", wet="moist", dents="two", ground=gr, turned=turned, push_g=push, lean_deg=45, guess=2, mm10=round(d*.6), mm20=round(d*.8), mm40=round(d), going="yes" if d > 20 else "no"))
    like("S2", q)
    like("T4", [dict(springs=n, line=l, body="dummy", rail_deg=34, start_height_cm=34.5, wind="none", distance_cm=round(100*near(v, .04)), side_cm=R.randint(-15, 15), nose_first="yes", damage="no") for n, l, v in ((1, "yes", 1.35), (2, "yes", 2.8), (3, "yes", 3.4)) for _ in range(6)])
    like("S4", [dict(soil_no=2, soil_kind="sand_dry", kind="free", guess=2, peak_kg=round(near(1.4), 1), cart_cm=c, slip_cm=2, gave="nothing") for c in (45, 44, 52, 31, 47)])
    head = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note".split(",")
    with open(OUT+"/my_pulls.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); f.write("# PRETEND, invented by pretend.py\n"); w.writerow(head)
        for r in range(1, 13): s = near(1, .15); [w.writerow(["settled soil", r, p, round(near(v*s, .12), 1), "", "out", T]) for p, v in (("thick stick", 8.5), ("long screw", 6.6), ("middle stick", 7.2))]
    with open(OUT+"/sand_short.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); f.write("# PRETEND, invented by pretend.py\n# helper_push_kg=0.7\n"); w.writerow(head)
        for r in range(1, 7): [w.writerow(["dry sand", r, p, a, b, e, T]) for p, a, b, e in (("cart locked", round(near(6), 1), 4.4, "out"), ("cart free", round(near(3.4), 1), 1.8, "out"), ("cart turned", round(near(.8), 1), "", "out"))]
        for r in range(7, 12): [w.writerow(["dry sand", r, p, a, b, e, T]) for p, a, b, e in (("one scoop", .4, round(near(3.9), 1), "out"), ("cart locked", round(near(6), 1), 4.3, "out"))]
    want = ("WHEEL-table-", "WHEELCHECK-", "DIGIN-", "ONEMOTOR-", "FIRSTHOUR-", "TURN-", "SCOOPDROP-", "HOOK-", "RIBS-")
    with open(OUT+"/measured.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "value", "tries", "note"]); seen = {}
        L = collect.lines(); old = {r['replaces'] for r in L}
        for r in L:
            if r['id'] in old: continue
            if not r["id"].startswith(want): continue
            key = r["id"].rsplit("-sum", 1)[0]
            if key not in seen: b = float(r["best"]); seen[key] = round(near(b, .35), 2) if r["unit"] not in ("of 3", "of 5", "of 6", "of 10", "yes or no") else max(0, min(round(b+R.choice((-2, -1, 0, 0, 0))), int(r["unit"].split()[-1]) if r["unit"][0] == "o" else 1))
            w.writerow([r["id"], min(seen[key], 10) if r["id"] == "FIRSTHOUR-hole-depth" else seen[key], r["tries"], T])
TEN = (("EXPECT-ordinary-150", "AB", 7, 3), ("FLAT-ordinary-150", "AB", 6, 3), ("EXPECT-wrongway", "AB", 5, 3), ("EXPECT-ordinary-1000", "AB", 23, 3), ("DOOR-yes", "", 0, 1), ("DRILLPULL-1000", "", .3, 3),
       ("GARDEN-thick_stick-settled_soil", "", 8.4, 12), ("GARDEN-long_screw-settled_soil", "", 6.5, 12), ("GARDEN-middle_stick-settled_soil", "", 7.1, 12), ("GARDEN-long_screw_by_middle_stick-settled_soil", "", .91, 12))
def first_ten():
    """ten questions of the first two weeks, invented: how the word about good or only wide guesses looks. The drill goes in worse than we said, the garden holds a bit more"""
    o = OUT+"/first_ten"; os.makedirs(o, exist_ok=True)
    with open(o+"/measured.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "value", "tries", "note"]); [w.writerow([i+("-"+k if k else ""), v, n, T]) for i, ab, v, n in TEN for k in (ab or [""])]
    return o
if __name__ == "__main__": o = first_ten(); score.main(["--data", o, "--out", o]); main(); score.main(["--data", OUT, "--out", OUT])
