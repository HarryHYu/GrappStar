"""The one morning version: one peg, one screw (both from docs/next_version/anchor_tests), 12 rounds pulled level, 3 rounds pulled up.
The tables have the columns of the garden pull test (soil, round, piece, kg_first_5cm, kg_60_to_120cm, end, note), so its program reads the level pulls too.
   python3 one_morning.py draw 3 5 1 6 2 2          who goes first in each pair, from six throws of a die
   python3 one_morning.py sum LEVEL.csv OUT [UP.csv]   the result and one figure
   python3 one_morning.py plan                      how wide the range will be (invented experiments, a few seconds)
   python3 one_morning.py invent                    makes invented/INVENTED_one_morning.csv, to try the program
Needs numpy, scipy, matplotlib (draw needs nothing)."""
import csv, os, random, sys
PAIRS, UPS, LIMIT, DEEP, WIDE, CORE, E = 12, 3, 15.0, 80, 25, 18, 5.0
HEAD = ["soil", "round", "piece", "kg_first_5cm", "kg_60_to_120cm", "end", "note"]; PEG, SCREW = "thick stick", "long screw"
HERE = os.path.dirname(os.path.abspath(__file__))
def draw(dice): r = random.Random("m" + "-".join(dice)); return [dict(pair=i + 1, pull="level" if i < PAIRS else "up", first=r.choice(["peg", "screw"])) for i in range(PAIRS + UPS)]
def save(rows, f, soil=""):
    """one line for every pull, in the order of pulling"""
    with open(f, "w", newline="") as h:
        w = csv.DictWriter(h, HEAD, restval=""); w.writeheader()
        for r in rows:
            for p in ((PEG, SCREW) if r["first"] == "peg" else (SCREW, PEG)): w.writerow({"soil": soil, "round": r["pair"], "piece": p, **r.get(p, {})})
def pairs(f):
    """complete rounds only. A round with a stone or a broken piece is left out as a whole; a round at the limit is counted, but not in the ratio"""
    R = {}
    for r in csv.DictReader(l for l in open(f, encoding="utf-8-sig") if l.strip() and not l.startswith("#")):
        if r["piece"] in (PEG, SCREW) and r["end"] in ("out", "limit") and r["kg_first_5cm"]:
            if r["piece"] in R.setdefault((r["soil"], r["round"]), {}): sys.exit(f"round {r['round']} has two lines for the {r['piece']}")
            R[r["soil"], r["round"]][r["piece"]] = (float(r["kg_first_5cm"].replace(",", ".")), r["end"] == "limit")
    return [(v[PEG][0], v[SCREW][0], v[PEG][1] or v[SCREW][1]) for v in R.values() if len(v) == 2]
def result(q):
    import numpy as np; from scipy import stats
    lost = sum(c for *_, c in q); q = [r for r in q if not r[2]]                     # a round at the stop limit is not in the ratio, the rule of the garden pull test
    x = np.log([b / a for a, b, _ in q]); n = len(x); m, se = x.mean(), x.std(ddof=1) / n ** .5; t = stats.t.ppf(.975, n - 1); peg = np.log([a for a, _, _ in q])
    return dict(n=n, ratio=np.exp(m), low=np.exp(m - t * se), high=np.exp(m + t * se), p=2 * stats.t.sf(abs(m) / se, n - 1), limit=lost, each=np.exp(x), peg=np.exp(peg.mean()), scatter=peg.std(ddof=1))
def plan():
    import numpy as np; from scipy import stats
    rng = np.random.default_rng(3); print("scatter of one pull | pairs | typical 95 % range around the found ratio | chance to see a true 0.82 | 1.25 | 1.5 | 2.0   (second way: formula)")
    for sd in (.20, .25, .28, .35):
        for n in (8, 12, 16):
            s = (2 * sd * sd + .1 ** 2) ** .5; t = stats.t.ppf(.975, n - 1); d = rng.normal(0, s, (40000, n)); se = d.std(1, ddof=1) / n ** .5; f = np.exp(np.median(t * se)); a = []; b = []
            for r in (.82, 1.25, 1.5, 2.): e = np.log(r); a.append((abs(d.mean(1) + e) > t * se).mean()); nc = abs(e) / s * n ** .5; b.append(1 - stats.nct.cdf(t, n - 1, nc) + stats.nct.cdf(-t, n - 1, nc))
            print(f"{sd:.2f} | {n:2d} | divide or multiply by {f:.2f} | " + " | ".join(f"{100*x:.0f} %" for x in a) + "   (" + ", ".join(f"{100*x:.0f}" for x in b) + ")")
    sys.path.insert(0, os.path.join(HERE, *[".."] * 4, "kedge", "soil")); from stick import stick; from predict import soils
    for k in ("bed_dug", "loam_settled"):
        for f in ("hansen", "broms"): h = {w: np.array([stick(DEEP / 1e3, w / 1e3, c, p, g, f, E / 1e3, 24) for c, p, g in soils(k)]) for w in (WIDE, CORE)}; print(f"{k}, {f}: a peg without its point {np.median(h[WIDE]):.0f} N, only the core counts: ratio {np.median(h[CORE] / h[WIDE]):.2f}")
def show(f_level, out, f_up=None):
    import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    inv = "INVENTED" in f_level + (f_up or "") or "INVENTED" in open(f_level).read(); q = pairs(f_level)
    if sum(not r[2] for r in q) < 5: sys.exit("Fewer than 5 complete rounds: no result.")
    L = result(q); U = result(pairs(f_up)) if f_up and sum(not r[2] for r in pairs(f_up)) > 1 else None; os.makedirs(out, exist_ok=True); I2 = "#666666"; f, a = plt.subplots(figsize=(5, 3.2)); y = np.arange(L["n"], 0, -1)
    a.axvline(1, color=I2, lw=1); a.scatter(L["each"], y, marker="^", s=30, color="#f47230", zorder=3); a.plot([L["low"], L["high"]], [-.6, -.6], color="#191919", lw=2); a.scatter([L["ratio"]], [-.6], marker="D", s=42, color="#191919", zorder=4)
    a.set_xscale("log"); lo, hi = min(L["each"].min(), .6) * .9, max(L["each"].max(), 1.6) * 1.1; a.set_xlim(lo, hi); t = [q for q in (.3, .5, .75, 1, 1.5, 2, 3, 4) if lo <= q <= hi]; a.set_xticks(t, [f"{q:g}" for q in t]); a.minorticks_off(); a.set_yticks([(L["n"] + 1) / 2, -.6], ["every round", "all (95 %)"]); a.tick_params(axis="y", length=0, colors=I2); a.tick_params(axis="x", colors=I2)
    a.set_xlabel("pull of screw / pull of peg, level", color=I2); a.spines[["top", "right", "left"]].set_visible(False); f.subplots_adjust(left=.17, right=.94, top=.97, bottom=.16)
    if inv: f.text(.55, .55, "INVENTED DATA", fontsize=28, color="#c1121f", alpha=.22, ha="center", va="center", rotation=22); f.text(.995, .5, "INVENTED numbers, only to test the program", fontsize=6.5, color="#c1121f", rotation=90, ha="right", va="center", weight="bold")
    f.savefig(os.path.join(out, "one_morning.png"), dpi=200)
    if inv: __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../testkit")); from stamp import stamp; stamp(os.path.join(out, "one_morning.png"))
    T = ("INVENTED DATA, not a result.\n" if inv else "") + f"Pulled level, the screw held {L['ratio']:.2f} times the peg (95 % range {L['low']:.2f} to {L['high']:.2f}, {L['n']} rounds, {L['limit']} more at the limit, p {L['p']:.3f}).\nMiddle pull of the peg {L['peg']*9.81:.0f} N. Scatter of the pegs {L['scatter']:.2f}.\n" + (f"Pulled up: {U['ratio']:.1f} times ({U['n']} pairs, {U['low']:.1f} to {U['high']:.1f}).\n" if U else ""); print(T); open(os.path.join(out, "one_morning.txt"), "w").write(T)
if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    if a[0] == "draw" and len(a) == 7 and all(len(x) == 1 and x in "123456" for x in a[1:]):
        R = draw(a[1:]); save(R[:PAIRS], "morning_level.csv"); save(R[PAIRS:], "morning_up.csv"); print("\n".join(f"round {r['pair']:2d}  {r['pull']:5s}  first the {PEG if r['first'] == 'peg' else SCREW}" for r in R))
    elif a[0] == "plan": plan()
    elif a[0] == "invent":
        import numpy as np; r = np.random.default_rng(5); R = draw(list("352614"))
        for q in R:
            s = r.normal(0, .15); u = q["pull"] == "up"
            for p, v in ((PEG, 1. if u else 5.), (SCREW, 3. if u else 4.8)): k = float(np.exp(np.log(v) + s + r.normal(0, .25))); q[p] = dict(kg_first_5cm=round(min(k, LIMIT), 2), kg_60_to_120cm=0, end="limit" if k >= LIMIT else "out", note="INVENTED")
        for x, n in ((R[:PAIRS], "level"), (R[PAIRS:], "up")): save(x, os.path.join(HERE, "invented", f"INVENTED_morning_{n}.csv"), "settled soil")
    elif a[0] == "sum" and len(a) in (3, 4): show(*a[1:])
    else: sys.exit(__doc__)
