"""The small tables and all landings packed:   python tables.py CSV_FOLDER OUT_FOLDER"""
import csv, gzip, sys; import evaluate as E
D, OUT = sys.argv[1:3]; KEYS = ("upright", "touch", "deep", "wrap", "ok"); f = csv.writer(open(OUT + "/by_ground.csv", "w")); f.writerow(["dart (all simulated)", "ground", "landings", "what", "count", "percent", "95 % from", "to"])
for v in ("today", "leg105", "eye_top"):
    R = [r for r in E.load(v).values() if r["n"] >= E.START]
    for c in [None, 0, 1, 2, 3, 4]:
        L = [r for r in R if c is None or r["cls"] == c]
        for k in KEYS: n = sum(r[k] for r in L); p, a, b = E.wilson(n, len(L)); f.writerow([v, "all" if c is None else E.CL[c], len(L), {"upright": "stands upright", "touch": "both drills reach the ground", "deep": "both drills 25 mm or more", "wrap": "rope 3/4 turn or more round the body", "ok": "good: drills reach, rope not round"}[k], n, E.fl(p), E.fl(a), min(100.0, round(E.math.ceil(1000 * b - 1e-9) / 10, 1))])
g = csv.writer(open(OUT + "/changes_trial.csv", "w")); g.writerow(["change (simulated, same 460 throws)", "good before, bad now", "bad before, good now", "change in points", "95 % from", "to", "on the back, today", "on the back, changed"]); T = E.load("today")
for v in ("leg105", "leg90", "leg145", "square", "eye_top", "eye_belly", "leg105_top", "brake3", "brake3long", "brake8"):
    B = E.load(v); s = lambda r: r["n"] < E.START; n, b, c, d, lo, hi = E.paired(T, B, "ok", s); g.writerow([v, b, c, E.down(d), round(lo, 1), round(hi, 1), sum(r["rest"] == "back" for r in T.values() if s(r)), sum(r["rest"] == "back" for r in B.values() if s(r))])
with gzip.open(OUT + "/all_landings.csv.gz", "wt", compresslevel=9) as h:
    w = csv.writer(h); w.writerow(["dart"] + E.COL)
    for v in ("today", "leg105", "eye_top"):
        for k, r in sorted(E.load(v).items()):
            if k[1] >= E.START: w.writerow([v] + [r[q] if isinstance(r[q], str) else "%g" % r[q] for q in E.COL])
