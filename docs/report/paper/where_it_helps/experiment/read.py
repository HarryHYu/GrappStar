"""Reads the filled table, says what may be said, draws the figure.  python read.py table.csv [folder for the figure]
A table with "invented" in its name or in a note gets INVENTED DATA written across the figure and in every line of the answer."""
import csv, os, sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from common import *
WORD = {"holds": "HOLDS in this test", "WRONG": "speaks AGAINST the paper", "open": "OPEN, this test cannot say"}
def read(p):
    R = []; bad = []; text = open(p, encoding="utf-8-sig").read(); inv = "invented" in (os.path.basename(p)+text).lower()
    for q in csv.DictReader(text.splitlines()):
        res = (q["result"] or "").strip().lower()
        if not res: continue
        if res not in ("free", "tips"): bad.append(f"try {q['try']}: {res} {q['note']}".strip()); continue
        try: v = {k: float(q[k].replace(",", ".")) for k in ("line_cm", "car_g", "balance_cm", "axles_cm", "wheel_radius_cm", "hole_cm", "pull_g")}
        except ValueError: raise SystemExit(f"try {q['try']}: a number is missing or not readable")
        if v["pull_g"] <= 0 or v["car_g"] <= 0: raise SystemExit(f"try {q['try']}: pull and weight must be over 0")
        R.append(dict(v, line=q["line"], wheels=q["wheels"], free=res == "free", share=v["pull_g"]/v["car_g"]))
    return R, bad, inv


def answer(R, r):
    g = lambda h, w: [q for q in R if q["line"] == h and q["wheels"] == w]; lo, hi, tape = g("low", "turning"), g("high", "turning"), g("low", "taped"); o = {}
    if lo and hi: a, b = sum(q["free"] for q in lo), sum(q["free"] for q in hi); s = span(a, len(lo), b, len(hi)); o["height"] = verdict_height(a, len(lo), b, len(hi)), f"low line: {a} of {len(lo)} came free, high line: {b} of {len(hi)}. Difference {100*(a/len(lo)-b/len(hi)):.0f} points (95 of 100 sure: {100*s[0]:.0f} to {100*s[1]:.0f})"
    if len(lo) > 2 and len(tape) > 2: x, y = [q["share"] for q in lo], [q["share"] for q in tape]; o["wheels"] = verdict_wheels(x, y, r, max(np.mean([not q["free"] for q in v]) for v in (lo, tape))), f"low line, middle pull: wheels turning {np.median(x):.2f} of the weight, taped {np.median(y):.2f}. Ratio {ratio(x, y)[0]:.2f} (95 of 100 sure: {ratio(x, y)[1]:.2f} to {ratio(x, y)[2]:.2f}); {sum(not q['free'] for q in tape)} of the taped tries tipped and would have needed even more"
    t = [q for q in R if not q["free"]]; f = [q["share"]*(q["line_cm"]-.4*q["hole_cm"])/q["balance_cm"] for q in t]
    if len(t) > 3: m = math.exp(np.log(f).mean()); o["lever"] = "holds" if 2/3 < m < 1.5 else "WRONG", f"{len(t)} tries that tipped: measured pull / pull from the lever rule = {m:.2f}"
    return o


def draw(R, inv, p):
    f, a = plt.subplots(figsize=(7.1, 3.6)); r = np.random.default_rng(0); q = R[0]; x = np.linspace(4, max(v["line_cm"] for v in R)*1.12, 200); hole = np.median([v["hole_cm"] for v in R]); y = q["balance_cm"]/np.maximum(x-.4*hole, .1); a.plot(x[y < 4], y[y < 4], color="#888888", lw=1.4, ls="--", label="tips here, by the lever rule")
    for w, col in (("turning", "#1c5cab"), ("taped", "#c2501a")):
        for free, mk in ((True, "o"), (False, "v")):
            v = [q for q in R if q["wheels"] == w and q["free"] == free]
            if v: a.scatter([q["line_cm"]+r.uniform(-.5, .5)+(.7 if w == "taped" else -.7) for q in v], [q["share"] for q in v], marker=mk, s=34, facecolor=col if free else "white", edgecolor=col, lw=1.3, label=f"wheels {w}: {'comes free' if free else 'tips'}")
    a.set_yscale("log"); T = (.2, .3, .5, 1, 2, 3); a.set_yticks(T, [str(t) for t in T]); a.minorticks_off(); a.set_ylim(.12, 5); a.set_xlabel("height of the line, cm above the floor the wheels stand on"); a.set_ylabel("highest pull / weight of the car"); a.legend(frameon=False, fontsize=8, loc="upper right"); [a.spines[s].set_visible(False) for s in ("top", "right")]
    if inv: a.text(.5, .5, "INVENTED DATA", transform=a.transAxes, ha="center", va="center", rotation=18, size=40, color="#cc0000", alpha=.35, weight="bold")
    f.tight_layout(); f.savefig(p, dpi=160); plt.close(f)


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    R, bad, inv = read(sys.argv[1]); tag = "INVENTED DATA  " if inv else ""
    if not R: raise SystemExit("no filled tries in the table")
    print(f"{tag}{len(R)} tries used, {len(bad)} not used: {'; '.join(bad) or 'none'}"); NAME = {"height": "A low line frees more than a high one", "wheels": "Turning wheels need less pull", "lever": "The lever rule gives the tipping pull"}
    for k, (v, t) in answer(R, np.random.default_rng(1)).items(): print(f"{tag}{NAME[k]}: {WORD[v]}. {t}.")
    print(f"{tag}One car, one sand, one day. Nothing here says how many real rovers would be saved."); p = os.path.join(sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(sys.argv[1])), ("INVENTED_" if inv else "")+"figure.png"); draw(R, inv, p); print(tag+"figure:", p)
