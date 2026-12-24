"""From the tables to every figure, every table and every number of the paper. Written BEFORE the first pull.
   python3 analyse.py DATA_FOLDER OUT_FOLDER
   python3 analyse.py spread DATA_FOLDER     after strip 5: prints only the spread and 10 or 14 strips, never the ratio
DATA_FOLDER holds plan.csv, reader.csv, soil.csv, scale.csv (COLUMNS.md). If a file name starts with INVENTED_, every figure, table and number is marked.
Real and invented files in one folder: the program stops. Needs numpy, scipy, matplotlib."""
import csv, itertools, json, os, sys
import numpy as np
from scipy import stats
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from design import *
HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
COL = dict(peg=BLUE, screw=ORANGE); MK = dict(peg="o", screw="^")
plt.rcParams.update({"font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "pdf.fonttype": 42, "legend.frameon": False})
WHY = {"stone or root", "pin broke", "film unreadable", "wrong pin or depth"}       # the only reasons to leave a pull out
STOP = {"let go", "limit", "never went in"}

def load(folder):
    names = os.listdir(folder); inv = [n for n in names if n.startswith("INVENTED_") and n.endswith(".csv")]; real = [n for n in names if n in ("plan.csv", "reader.csv", "soil.csv", "scale.csv")]
    if inv and real: sys.exit("Real and invented files in one folder. Stop.")
    if not inv and not real: sys.exit("No data here.")
    pre = "INVENTED_" if inv else ""; T = {n: list(csv.DictReader(open(os.path.join(folder, f"{pre}{n}.csv")))) for n in ("plan", "reader", "soil", "scale")}
    if not inv and any("INVENTED" in str(v) for t in T.values() for r in t for v in r.values()): sys.exit("The word INVENTED stands inside a real file. Stop.")
    return T, bool(inv)
def tci(x, level=.95):
    """mean, low, high, p of a one sample t test"""
    x = np.asarray(x, float); n = len(x); m = x.mean(); se = x.std(ddof=1) / n ** .5; q = stats.t.ppf(.5 + level / 2, n - 1); return m, m - q * se, m + q * se, float(2 * stats.t.sf(abs(m) / se, n - 1))
def signflip(x):
    """second way: how often is the mean at least this far from 0 if every sign were luck"""
    x = np.asarray(x); a = [abs((x * s).mean()) for s in itertools.product((1, -1), repeat=len(x))]; return float(np.mean(np.array(a) >= abs(x.mean()) - 1e-12))
def pulls(T, log):
    s = np.array([(float(r["shown_kg"]), float(r["true_kg"])) for r in T["scale"]]); b, a = np.polyfit(s[:, 0], s[:, 1], 1); log["scale_slope"], log["scale_zero"] = float(b), float(a)
    rd = {}
    for r in T["reader"]:
        if r["peak_kg"] != "": rd.setdefault(r["film"], []).append(float(r["peak_kg"]))
    two = [v[0] - v[1] for v in rd.values() if len(v) > 1]; log["read_twice"] = len(two); log["reader_sd_kg"] = float(np.std(two, ddof=1) / 2 ** .5) if len(two) > 2 else None
    out = []; log.update(planned=len(T["plan"]), left_out={}, limit=0, never=0)
    did = {r["strip"] for r in T["plan"] if r["stopped_by"].strip()}; T["plan"] = [r for r in T["plan"] if r["strip"] in did]; log["planned"] = len(T["plan"])     # strips 11 to 14 may stay empty
    for r in T["plan"]:
        if r["left_out"].strip():
            y = r["why_left_out"].strip()
            if y not in WHY: sys.exit(f"Pull {r['nr']}: '{y}' is not one of the four reasons fixed before the test.")
            log["left_out"][y] = log["left_out"].get(y, 0) + 1; continue
        if r["stopped_by"] not in STOP: sys.exit(f"Pull {r['nr']}: stopped_by is '{r['stopped_by']}'.")
        if r["stopped_by"] == "never went in": log["never"] += 1; continue
        if r["film"] not in rd: sys.exit(f"Pull {r['nr']}: film {r['film']} was never read, and the pull is not left out.")
        N = max((a + b * np.mean(rd[r["film"]])) * G, .05); lim = r["stopped_by"] == "limit"; log["limit"] += lim and r["direction"] == "level"
        out.append(dict(strip=int(r["strip"]), state=r["state"], dir=r["direction"], shape=r["shape"], w=int(r["width_mm"]), N=N, lim=lim))
    log["used"] = len(out); log["used_level"] = sum(p["dir"] == "level" for p in out); return out
def strips_(P):
    """log ratios of every strip: screw / full peg, screw / thin peg, thin peg / full peg. Four pairs each (2 sizes, 2 halves). At least 3 pairs with the screw, else the strip is dropped and named"""
    L = {(p["strip"], p["state"], p["shape"], p["w"]): np.log(p["N"]) for p in P if p["dir"] == "level"}; R, gone = {}, []
    for s in sorted({p["strip"] for p in P}):
        g = lambda k, a, w: L.get((s, k, a, w), np.nan); q = {}
        for n, f in (("full", lambda k, w: g(k, "screw", w) - g(k, "peg", w)), ("thin", lambda k, w: g(k, "screw", w) - g(k, "peg", CORE[w])), ("pegs", lambda k, w: g(k, "peg", CORE[w]) - g(k, "peg", w))): q[n] = {(k, w): f(k, w) for k in STATES for w in SCREWS if np.isfinite(f(k, w))}
        if min(len(q["full"]), len(q["thin"])) < 3 or len(q["pegs"]) < 2: gone.append(s)
        else: R[s] = q
    return L, R, gone
def spread(folder):
    T, inv = load(folder); T["plan"] = [r for r in T["plan"] if int(r["strip"]) <= CHECK]; _, R, gone = strips_(pulls(T, {}))
    if len(R) < CHECK: sys.exit(f"Needs {CHECK} complete strips, has {len(R)}.")
    x = np.array([[np.mean(list(q[n].values())) for n in ("full", "thin")] for q in R.values()]); v = float(x.var(0, ddof=1).mean() ** .5); return v, MORE if v > SPREAD else STRIPS, inv
def sums(P, log):
    L, S, gone = strips_(P); log["strips_dropped"] = gone; mean = lambda q: float(np.mean(list(q.values()))); R = {s: {n: mean(q[n]) for n in q} for s, q in S.items()}; strips = list(S)
    for n in ("full", "thin", "pegs"): x = [R[s][n] for s in strips]; m, lo, hi, p = tci(x); log[n] = dict(ratio=np.exp(m), low=np.exp(lo), high=np.exp(hi), p=p, p_signflip=signflip(x), strips=len(x), spread=float(np.std(x, ddof=1)))
    f, t, g = (log[n] for n in ("full", "thin", "pegs")); less, more = f["p"] < .05 and f["ratio"] < 1, f["p"] < .05 and f["ratio"] > 1; over, under = t["p"] < .05 and t["ratio"] > 1, t["p"] < .05 and t["ratio"] < 1
    log["verdict"] = ("the screw holds more than the full peg" if more else "the screw holds less than its own core" if under else "the screw lies between the thin and the full peg" if less and over else
                      "this fits ``the outside width counts'' and speaks against ``only the core counts''" if over else "this fits ``only the core counts'' and speaks against ``the outside width counts''" if less else "not decided")
    if not (g["p"] < .05 and g["ratio"] < 1): log["verdict"] += "; but the thin and the full peg did not differ clearly, so this test cannot tell the two ideas apart"
    log["capped"] = log["limit"] / max(log["used_level"], 1)
    if log["capped"] > .05: log["verdict"] += "; more than 5 in 100 level pulls ended at the limit, so all ratios lean toward 1"
    sec = {}
    def add(name, v):
        v = [x for x in v if np.isfinite(x)]
        if len(v) > 2: m, lo, hi, p = tci(v); sec[name] = dict(mean=m, low=lo, high=hi, p=p, n=len(v))
    g = lambda s, k, a, w: L.get((s, k, a, w), np.nan); av = lambda v: float(np.mean([x for x in v if np.isfinite(x)] or [np.nan]))
    add("left / dug", [av([g(s, "left", "peg", w) - g(s, "dug", "peg", w) for w in PEGS]) for s in strips])
    add("state x shape", [av([S[s]["full"].get(("left", w), np.nan) for w in SCREWS]) - av([S[s]["full"].get(("dug", w), np.nan) for w in SCREWS]) for s in strips])
    U = {(p["strip"], p["shape"]): np.log(p["N"]) for p in P if p["dir"] == "up"}; add("up screw / peg", [U.get((s, "screw"), np.nan) - U.get((s, "peg"), np.nan) for s in strips])
    order = sorted(sec, key=lambda n: sec[n]["p"]); run = 0
    for i, n in enumerate(order): run = max(run, min(1, (len(order) - i) * sec[n]["p"])); sec[n]["p_holm"] = run
    add("width exponent", [av([g(s, k, "peg", 24) - g(s, k, "peg", 12) for k in STATES]) / np.log(2) for s in strips]); log["side"] = sec
    pred = {(q["state"], int(q["width"])): {k: float(q[k]) for k in ("best", "low", "high", "hansen", "broms")} for q in csv.DictReader(open(os.path.join(HERE, "predictions.csv")))}; log["cells"] = []
    for k in STATES:
        for a, w in PINS:
            v = np.log([p["N"] for p in P if p["dir"] == "level" and (p["state"], p["shape"], p["w"]) == (k, a, w)]); log["cells"].append(dict(state=k, shape=a, width=w, N=float(np.exp(v.mean())) if len(v) else None, n=len(v), sd=float(v.std(ddof=1)) if len(v) > 1 else None, **(pred[k, w] if a == "peg" else {})))
    pg = [q for q in log["cells"] if q["shape"] == "peg" and q["N"]]
    for f in ("hansen", "broms"): log["peg / " + f] = float(np.exp(np.mean([np.log(q["N"] / q[f]) for q in pg])))
    log["pegs_in_range"] = [sum(q["low"] <= q["N"] <= q["high"] for q in pg), len(pg)]; return R
def soil(T, log):
    o = []
    for r in T["soil"]:
        f = lambda k: float(r[k]); o.append(dict(strip=int(r["strip"]), state=r["state"], water=100 * (f("wet_g") - f("dry_g")) / (f("dry_g") - f("tin_g")), density=(f("dry_g") - f("tin_g")) / f("tin_ml"), rod=np.mean([f("rod1_mm"), f("rod2_mm"), f("rod3_mm")])))
    log["soil"] = {k: {q: [float(np.mean(v)), float(np.std(v, ddof=1))] for q in ("water", "density", "rod") for v in [[x[q] for x in o if x["state"] == k]]} for k in STATES}; return o
def figs(P, R, S, log, out, inv):
    pj = json.load(open(os.path.join(HERE, "predictions.json")))
    def save(f, n):
        if inv: f.text(.5, .5, "INVENTED DATA", fontsize=30, color="#c1121f", alpha=.22, ha="center", va="center", rotation=22, zorder=99); f.text(.997, .5, "INVENTED numbers, only to test the program", fontsize=6, color="#c1121f", ha="right", va="center", rotation=90, weight="bold")
        for e in ("pdf", "png"): f.savefig(os.path.join(out, f"{n}.{e}"), dpi=200)
        if inv: __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../testkit")); from stamp import stamp; stamp(os.path.join(out, f"{n}.png"))
        plt.close(f)
    f, ax = plt.subplots(1, 2, figsize=(7, 2.9), sharey=True)                       # figure 1: every pull
    for a, k in zip(ax, STATES):
        for i, (s, w) in enumerate(PINS):
            v = [(p["N"], p["lim"]) for p in P if p["dir"] == "level" and (p["state"], p["shape"], p["w"]) == (k, s, w)]; x = i + np.linspace(-.2, .2, max(len(v), 2))[:len(v)]
            for t in (False, True): q = [(a_, b[0]) for a_, b in zip(x, v) if b[1] == t]; a.scatter([z[0] for z in q], [z[1] for z in q], s=20, marker=MK[s], facecolor="white" if t else COL[s], edgecolor=COL[s] if t else "white", linewidth=.9 if t else .5, zorder=3)
            if v: a.plot([i - .3, i + .3], [np.exp(np.mean([np.log(z[0]) for z in v]))] * 2, color=INK, lw=1.4, zorder=4)
        a.set_yscale("log"); a.set_xticks(range(5), [f"{s}\n{w} mm" + (f"\ncore {CORE[w]}" if s == "screw" else "") for s, w in PINS]); a.set_title("dug over" if k == "dug" else "left alone", fontsize=9, color=INK); a.grid(axis="x", visible=False)
    y = [q for q in (2, 5, 10, 20, 50, 100, 150) if ax[0].get_ylim()[0] <= q <= ax[0].get_ylim()[1]]; [(a.set_yticks(y, [f"{q}" for q in y]), a.minorticks_off()) for a in ax]
    ax[0].set_ylabel("largest level pull (N)"); f.subplots_adjust(left=.075, right=.965, top=.91, bottom=.2, wspace=.05); save(f, "fig_pulls")
    f, a = plt.subplots(figsize=(3.4, 3.1)); ks = list(R); n = len(ks); a.axvline(1, color=INK2, lw=1)     # figure 2: the answer. Everything divided by the full peg
    for t, c, m, y in (("pegs", BLUE, "o", -1), ("full", ORANGE, "^", -2)):
        M = log[t]; a.scatter([np.exp(R[s][t]) for s in ks], [n - i for i in range(n)], s=22, facecolor="white" if t == "pegs" else c, edgecolor=c, marker=m, zorder=3); a.plot([M["low"], M["high"]], [y, y], color=INK, lw=2); a.scatter([M["ratio"]], [y], s=36, facecolor="white" if t == "pegs" else c, edgecolor=INK, marker=m, zorder=4)
    a.set_yticks([n - i for i in range(n)] + [-1, -2], [f"strip {s}" for s in ks] + ["thin peg (95 %)", "screw (95 %)"]); v = [np.exp(R[s][t]) for s in ks for t in ("pegs", "full")] + [log["full"]["high"], log["full"]["low"]]; lo, hi = min(v + [.6]) * .92, max(v + [1.4]) * 1.08
    a.set_xscale("log"); a.set_xlim(lo, hi); t = [q for q in (.3, .4, .6, .8, 1, 1.25, 1.5, 2, 3) if lo <= q <= hi]; a.set_xticks(t, [f"{q:g}" for q in t]); a.minorticks_off(); a.set_ylim(-2.7, n + 1.6); a.text(1.02, n + 1.5, "full peg", fontsize=6.5, color=INK2, va="top"); a.set_xlabel("level pull / pull of the full peg"); a.grid(axis="y", visible=False); f.subplots_adjust(left=.285, right=.935, top=.98, bottom=.15); save(f, "fig_ratio")
    f, a = plt.subplots(figsize=(3.4, 2.9)); C = [q for q in log["cells"] if q["shape"] == "peg" and q["N"]]              # figure 3: formulas
    v = [q[k] for q in C for k in ("hansen", "broms", "N")]; l = [min(v) * .7, max(v) * 1.5]; a.plot(l, l, color=INK2, lw=1)
    for k, c, m, n in (("hansen", BLUE, "o", "Brinch Hansen"), ("broms", ORANGE, "s", "Broms")): a.scatter([q[k] for q in C], [q["N"] for q in C], s=28, color=c, marker=m, edgecolor="white", linewidth=.5, zorder=3, label=n)
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(l); a.set_ylim(l); a.set_xlabel("calculated before the test (N)"); a.set_ylabel("measured, plain pegs (N)"); a.legend(loc="lower right")
    y = [q for q in (2, 5, 10, 20, 50, 100, 150) if l[0] <= q <= l[1]]; a.set_xticks(y, [f"{q}" for q in y]); a.set_yticks(y, [f"{q}" for q in y]); a.minorticks_off()
    f.subplots_adjust(left=.15, right=.935, top=.97, bottom=.16); save(f, "fig_formulas")
    f, ax = plt.subplots(1, 3, figsize=(7, 2.1))                                    # figure 4: the soil
    for a, (k, t) in zip(ax, (("water", "water (% of dry mass)"), ("density", "dry density (g/mL)"), ("rod", "depth of dropped rod (mm)"))):
        for i, s in enumerate(STATES): v = [q[k] for q in S if q["state"] == s]; a.scatter(v, i + np.linspace(-.15, .15, len(v)), s=22, color=INK2, zorder=3); a.plot([np.mean(v)] * 2, [i - .28, i + .28], color=INK, lw=1.6)
        a.set_yticks([0, 1], ["dug over", "left alone"] if a is ax[0] else ["", ""]); a.set_ylim(-.5, 1.5); a.set_xlabel(t); a.grid(axis="y", visible=False)
    f.subplots_adjust(left=.09, right=.965, top=.95, bottom=.24, wspace=.1); save(f, "fig_soil")
def write(log, out, inv):
    tag = r"\invented{%s}" if inv else "%s"; t = lambda s: tag % s; M, C, W, s = log["full"], log["thin"], log["pegs"], log["side"]; e = lambda q, f=np.exp: f"{f(q['mean']):.2f} ({f(q['low']):.2f} to {f(q['high']):.2f})"; same = lambda x: x; pv = lambda p: "$<$0.001" if p < .001 else f"{p:.3f}"
    N = dict(resRatio=f"{M['ratio']:.2f}", resCI=f"{M['low']:.2f} to {M['high']:.2f}", resP=pv(M["p"]), resFlip=pv(M["p_signflip"]), resCore=f"{C['ratio']:.2f}", resCoreCI=f"{C['low']:.2f} to {C['high']:.2f}", resCoreP=pv(C["p"]), resPegs=f"{W['ratio']:.2f} ({W['low']:.2f} to {W['high']:.2f})", resSpread=f"{M['spread']:.2f}", resGram=" and ".join("--" if q["N"] is None else f"{q['N'] / GRAMS[q['shape'], 16]:.1f}" for a in ("peg", "screw") for q in log["cells"] if (q["state"], q["shape"], q["width"]) == ("left", a, 16)), resVerdict=log["verdict"], resStrips=M["strips"], resUsed=log["used"], resPlanned=log["planned"], resOut=sum(log["left_out"].values()), resNever=log["never"], resLimit=log["limit"],
             resReader="not known" if log["reader_sd_kg"] is None else f"{log['reader_sd_kg']*1000:.0f} g", resHansen=f"{log['peg / hansen']:.2f}", resBroms=f"{log['peg / broms']:.2f}", resInRange="%d of %d" % tuple(log["pegs_in_range"]))
    for k, n, f in (("left / dug", "resState", np.exp), ("state x shape", "resInter", np.exp), ("up screw / peg", "resUp", np.exp), ("width exponent", "resWidthExp", same)): N[n] = e(s[k], f) if k in s else "not known"
    open(os.path.join(out, "numbers.tex"), "w").write("% made by analyse.py, do not edit\n" + "".join(f"\\renewcommand{{\\{k}}}{{{t(v)}}}\n" for k, v in N.items()))
    c = {(q["state"], q["shape"], q["width"]): q for q in log["cells"]}; b = lambda q: "--" if q["N"] is None else t(f"{q['N']:.1f}") + f" ({q['n']}; {'--' if q['sd'] is None else '%.2f' % q['sd']})"; z = lambda q: f"{q['best']:.0f} ({q['low']:.0f}--{q['high']:.0f})"
    open(os.path.join(out, "table_pulls.tex"), "w").write("".join(f"{'dug over' if k == 'dug' else 'left alone'} & {w} & {CORE[w]} & {z(c[k, 'peg', CORE[w]])} & {z(c[k, 'peg', w])} & {b(c[k, 'peg', CORE[w]])} & {b(c[k, 'screw', w])} & {b(c[k, 'peg', w])} \\\\\n" for k in STATES for w in SCREWS))
    open(os.path.join(out, "table_soil.tex"), "w").write("".join(f"{n} & {t('%.0f' % a[0])} ({a[1]:.0f}) & {t('%.2f' % c[0])} ({c[1]:.2f}) & {t('%.0f' % d[0])} ({d[1]:.0f}) \\\\\n" for k, n in (("dug", "dug over"), ("left", "left alone")) for a, c, d in [[log["soil"][k][x] for x in ("water", "density", "rod")]]))
    json.dump(log, open(os.path.join(out, "results.json"), "w"), indent=1, default=float)
    z = [("# INVENTED DATA. Not a result\n" if inv else "# Results\n"), f"Verdict by the rule fixed before the test: **{log['verdict']}**\n", *(f"- {k}: {v}" for k, v in N.items())]; open(os.path.join(out, "RESULTS.md"), "w").write("\n".join(z).replace("$<$", "<") + "\n")
def run(folder, out, draw=True):
    log = {}; T, inv = load(folder); P = pulls(T, log); R = sums(P, log); S = soil(T, log); log["invented"] = inv
    if out: os.makedirs(out, exist_ok=True); draw and figs(P, R, S, log, out, inv); write(log, out, inv)
    return log
if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    if sys.argv[1] == "spread": v, k, inv = spread(sys.argv[2]); print(("INVENTED DATA. " if inv else "") + f"Spread of the strips {v:.3f} (line {SPREAD}). Do {k} strips in all." + (" It is over 0.30: even 14 strips will probably not decide." if v > .30 else "")); sys.exit()
    l = run(*sys.argv[1:]); print(("INVENTED DATA. " if l["invented"] else "") + l["verdict"]); print(json.dumps({k: l[k] for k in ("full", "thin", "pegs", "side", "left_out", "limit", "peg / hansen", "peg / broms", "scale_slope", "scale_zero", "reader_sd_kg")}, indent=1, default=float))
