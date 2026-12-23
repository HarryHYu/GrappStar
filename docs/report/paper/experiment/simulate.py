"""INVENTED numbers, only to test analyse.py. Usage: python3 simulate.py [ratio] [seed] [folder]. Every file name and every table carries the word INVENTED."""
import csv, os, sys
import numpy as np
from design import *
from draw import plan
def make(ratio=.90, seed=7, out="invented", strips=STRIPS, sd=.25, spoil=True, tau=.12):
    r = np.random.default_rng(seed); os.makedirs(out, exist_ok=True); pr = {(p["state"], int(p["width"])): float(p["best"]) for p in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "predictions.csv")))}
    P = plan([1 + (seed + i) % 6 for i in range(6)], strips); ss = {(s, k): r.normal(0, .15) for s in range(1, strips + 1) for k in STATES}; ts = {s: r.normal(0, tau) for s in range(1, strips + 1)}; hs = {k: np.log(ratio) + ts[k[0]] + r.normal(0, .1) for k in ss}
    read = []
    for p in P:
        k = (p["strip"], p["state"]); w = p["width_mm"]
        m = np.log(pr[p["state"], w] * .8) if p["direction"] == "level" else np.log(4 if p["state"] == "dug" else 9)
        m += ss[k] + r.normal(0, sd) + ((hs[k] if p["direction"] == "level" else np.log(3)) if p["shape"] == "screw" else 0); kg = np.exp(m) / G; lim = kg >= p["limit_kg"]; kg = min(kg, p["limit_kg"])
        p.update(date="INVENTED", stopped_by="limit" if lim else "let go", left_out="", why_left_out="", note="")
        if spoil and p["nr"] in (17, 58): p.update(left_out="yes", why_left_out="stone or root")
        true = kg; kg = (kg - .03) / 1.02; read.append(dict(film=p["film"], peak_kg=round(kg + r.normal(0, .01), 2), reader="A"))
        if r.random() < .2: read.append(dict(film=p["film"], peak_kg=round(kg + r.normal(0, .01), 2), reader="B"))
    soil = [dict(strip=s, state=k, tin_ml=400, tin_g=50, wet_g=round(50 + 400 * (1.15 if k == "dug" else 1.6) * r.normal(1, .03)), dry_g=0, rod1_mm=0, rod2_mm=0, rod3_mm=0, thumb="b" if k == "dug" else "c", note="INVENTED") for s, k in ss]
    for q in soil:
        q["dry_g"] = round(50 + (q["wet_g"] - 50) / (1 + r.normal(.17, .015)))
        for j in "123": q[f"rod{j}_mm"] = round((95 if q["state"] == "dug" else 38) * r.normal(1, .12))
    scale = [dict(true_kg=t, shown_kg=round((t - .03) / 1.02 + r.normal(0, .01), 2)) for t in (.3, 1, 2, 3, 5, 10, 10, 5, 3, 2, 1, .3)]
    for n, x in (("plan", P), ("reader", read), ("soil", soil), ("scale", scale)):
        with open(os.path.join(out, f"INVENTED_{n}.csv"), "w", newline="") as f: w = csv.DictWriter(f, list(x[0])); w.writeheader(); w.writerows(x)
if __name__ == "__main__":
    a = sys.argv[1:]; make(float(a[0]) if a else .90, int(a[1]) if len(a) > 1 else 7, a[2] if len(a) > 2 else "invented"); print("written. All of it is INVENTED.")
