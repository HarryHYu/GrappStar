"""From the tables to every figure, every table and every number of the paper. Written BEFORE the first pull.
   python3 analyse.py DATA_FOLDER OUT_FOLDER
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
    for r in T["plan"]:
        if r["left_out"].strip():
            y = r["why_left_out"].strip()
            if y not in WHY: sys.exit(f"Pull {r['nr']}: '{y}' is not one of the four reasons fixed before the test.")
            log["left_out"][y] = log["left_out"].get(y, 0) + 1; continue
        if r["stopped_by"] not in STOP: sys.exit(f"Pull {r['nr']}: stopped_by is '{r['stopped_by']}'.")
        if r["stopped_by"] == "never went in": log["never"] += 1; continue
        if r["film"] not in rd: sys.exit(f"Pull {r['nr']}: film {r['film']} was never read, and the pull is not left out.")
        N = max((a + b * np.mean(rd[r["film"]])) * G, .05); lim = r["stopped_by"] == "limit"; log["limit"] += lim and r["direction"] == "level"
        out.append(dict(strip=int(r["strip"]), state=r["state"], dir=r["direction"], shape=r["shape"], w=int(r["width_mm"]), d=int(r["depth_mm"]), N=N, lim=lim))
    log["used"] = len(out); log["used_level"] = sum(p["dir"] == "level" for p in out); return out
def sums(P, log):
    strips = sorted({p["strip"] for p in P}); L = {(p["strip"], p["state"], p["shape"], p["w"], p["d"]): np.log(p["N"]) for p in P if p["dir"] == "level"}; cells = [(k, w, d) for k in STATES for w in WIDTHS for d in DEPTHS]
    R = {"strip": {}, "state": {}}
    for s in strips:
        v = {c: L[s, c[0], "screw", c[1], c[2]] - L[s, c[0], "peg", c[1], c[2]] for c in cells if (s, c[0], "screw", *c[1:]) in L and (s, c[0], "peg", *c[1:]) in L}
        if len(v) < 6: log.setdefault("strips_dropped", []).append(s); continue
        R["strip"][s] = np.mean(list(v.values())); R["state"][s] = {k: np.mean([x for c, x in v.items() if c[0] == k]) for k in STATES}
    x = list(R["strip"].values()); m, lo, hi, p = tci(x); _, l9, h9, _ = tci(x, .90)
    log["main"] = dict(ratio=np.exp(m), low=np.exp(lo), high=np.exp(hi), p=p, p_signflip=signflip(x), low90=np.exp(l9), high90=np.exp(h9), strips=len(x))
    capped = log["limit"] / max(log["used_level"], 1); same = l9 > -np.log(MARGIN) and h9 < np.log(MARGIN) and capped <= .10
    word = ("the screw holds more" if m > 0 else "the screw holds less") if p < .05 else "no clear difference"
    log["verdict"] = word + (", and the two are practically the same (within 0.80 to 1.25)" if same else "") + ("" if p < .05 or same else ": not decided"); log["capped"] = capped
    sec = {}
    def add(name, v):
        if len(v) > 2: m, lo, hi, p = tci(v); sec[name] = dict(mean=m, low=lo, high=hi, p=p, n=len(v))
    pe = lambda s, k, w, d: L.get((s, k, "peg", w, d), np.nan); ok = lambda v: [x for x in v if np.isfinite(x)]
    add("left / dug", ok([np.nanmean([pe(s, "left", w, d) - pe(s, "dug", w, d) for w in WIDTHS for d in DEPTHS]) for s in strips]))
    add("state x shape", ok([R["state"][s]["left"] - R["state"][s]["dug"] for s in R["state"]]))
    U = {(p["strip"], p["state"], p["shape"]): np.log(p["N"]) for p in P if p["dir"] == "up"}
    add("up screw / peg", ok([np.mean(ok([U.get((s, k, "screw"), np.nan) - U.get((s, k, "peg"), np.nan) for k in STATES]) or [np.nan]) for s in strips]))
    order = sorted(sec, key=lambda n: sec[n]["p"]); run = 0
    for i, n in enumerate(order): run = max(run, min(1, (len(order) - i) * sec[n]["p"])); sec[n]["p_holm"] = run
    add("depth exponent", ok([np.nanmean([pe(s, k, w, 100) - pe(s, k, w, 50) for k in STATES for w in WIDTHS]) / np.log(2) for s in strips])); add("width exponent", ok([np.nanmean([pe(s, k, 24, d) - pe(s, k, 16, d) for k in STATES for d in DEPTHS]) / np.log(1.5) for s in strips]))
    log["side"] = sec
    pred = {(q["state"], int(q["width"]), int(q["depth"])): {k: float(q[k]) for k in ("best", "low", "high", "hansen", "broms")} for q in csv.DictReader(open(os.path.join(HERE, "predictions.csv")))}
    log["cells"] = []
    for c in cells:
        q = dict(state=c[0], width=c[1], depth=c[2], **pred[c])
        for a in SHAPES: v = [p["N"] for p in P if p["dir"] == "level" and p["shape"] == a and (p["state"], p["w"], p["d"]) == c]; q[a] = float(np.exp(np.mean(np.log(v)))) if v else None; q[a + "_n"] = len(v); q[a + "_sd"] = float(np.std(np.log(v), ddof=1)) if len(v) > 1 else None
        log["cells"].append(q)
    pg = [q for q in log["cells"] if q["peg"]]
    for f in ("hansen", "broms"): log["peg / " + f] = float(np.exp(np.mean([np.log(q["peg"] / q[f]) for q in pg])))
    log["pegs_in_range"] = [sum(q["low"] <= q["peg"] <= q["high"] for q in pg), len(pg)]
    return R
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
        plt.close(f)
    f, ax = plt.subplots(1, 2, figsize=(7, 2.9), sharey=True)                       # figure 1: every pull
    for a, k in zip(ax, STATES):
        for i, (w, d) in enumerate((w, d) for w in WIDTHS for d in DEPTHS):
            for j, s in enumerate(SHAPES):
                v = [(p["N"], p["lim"]) for p in P if p["dir"] == "level" and (p["state"], p["w"], p["d"], p["shape"]) == (k, w, d, s)]; x = i + (j - .5) * .36 + np.linspace(-.09, .09, max(len(v), 2))[:len(v)]
                for t in (False, True): q = [(a_, b[0]) for a_, b in zip(x, v) if b[1] == t]; a.scatter([z[0] for z in q], [z[1] for z in q], s=22, marker=MK[s], facecolor="white" if t else COL[s], edgecolor=COL[s] if t else "white", linewidth=.9 if t else .5, zorder=3, label=s if not t and i == 0 and k == STATES[0] else None)
                if v: a.plot([i + (j - .5) * .36 - .15, i + (j - .5) * .36 + .15], [np.exp(np.mean([np.log(z[0]) for z in v]))] * 2, color=INK, lw=1.4, zorder=4)
        a.set_yscale("log"); a.set_xticks(range(4), [f"{w} wide\n{d} deep" for w in WIDTHS for d in DEPTHS]); a.set_title("dug over" if k == "dug" else "left alone", fontsize=9, color=INK); a.grid(axis="x", visible=False)
        a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax[0].set_ylabel("largest level pull (N)"); f.legend(*ax[0].get_legend_handles_labels(), loc="upper center", ncols=2, bbox_to_anchor=(.5, 1.0)); f.subplots_adjust(left=.075, right=.965, top=.83, bottom=.19, wspace=.05); save(f, "fig_pulls")
    f, a = plt.subplots(figsize=(3.4, 2.7)); M = log["main"]; ks = list(R["strip"]); n = len(ks)     # figure 2: the answer
    a.axvspan(1 / MARGIN, MARGIN, color="#efefef", zorder=0); a.axvline(1, color=INK2, lw=1)
    a.axvline(pj["core_over_out"], color=INK2, lw=1, ls=(0, (4, 3))); a.scatter([np.exp(R["strip"][s]) for s in ks], [n - i for i in range(n)], s=26, color=ORANGE, marker="^", zorder=3)
    a.plot([M["low"], M["high"]], [0, 0], color=INK, lw=2); a.scatter([M["ratio"]], [0], s=44, color=INK, marker="D", zorder=4); a.set_yticks([n - i for i in range(n)] + [0], [f"strip {s}" for s in ks] + ["all (95 %)"])
    a.set_xscale("log"); lo = min([.55] + [np.exp(v) * .9 for v in R["strip"].values()]); hi = max([1.6] + [np.exp(v) * 1.1 for v in R["strip"].values()] + [M["high"] * 1.05]); a.set_xlim(min(lo, M["low"] * .95), hi); t = [q for q in (.4, .6, .8, 1, 1.25, 1.5, 2, 3) if a.get_xlim()[0] <= q <= hi]; a.set_xticks(t, [f"{q:g}" for q in t]); a.minorticks_off()
    a.set_ylim(-.6, n + 1.1); a.text(pj["core_over_out"] * .985, n + 1.0, "only the\ncore counts", fontsize=6.5, color=INK2, ha="right", va="top"); a.text(1.015, n + 1.0, "outside\nwidth counts", fontsize=6.5, color=INK2, va="top"); a.set_xlabel("pull of screw / pull of peg, level"); a.grid(axis="y", visible=False); f.subplots_adjust(left=.21, right=.935, top=.97, bottom=.17); save(f, "fig_ratio")
    f, a = plt.subplots(figsize=(3.4, 2.9)); C = [q for q in log["cells"] if q["peg"]]              # figure 3: formulas
    v = [q[k] for q in C for k in ("hansen", "broms", "peg")]; l = [min(v) * .7, max(v) * 1.5]; a.plot(l, l, color=INK2, lw=1)
    for k, c, m, n in (("hansen", BLUE, "o", "Brinch Hansen"), ("broms", ORANGE, "s", "Broms")): a.scatter([q[k] for q in C], [q["peg"] for q in C], s=28, color=c, marker=m, edgecolor="white", linewidth=.5, zorder=3, label=n)
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(l); a.set_ylim(l); a.set_xlabel("calculated before the test (N)"); a.set_ylabel("measured, plain pegs (N)"); a.legend(loc="lower right")
    for x in (a.xaxis, a.yaxis): x.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    f.subplots_adjust(left=.15, right=.935, top=.97, bottom=.16); save(f, "fig_formulas")
    f, ax = plt.subplots(1, 3, figsize=(7, 2.1))                                    # figure 4: the soil
    for a, (k, t) in zip(ax, (("water", "water (% of dry mass)"), ("density", "dry density (g/mL)"), ("rod", "depth of dropped rod (mm)"))):
        for i, s in enumerate(STATES): v = [q[k] for q in S if q["state"] == s]; a.scatter(v, i + np.linspace(-.15, .15, len(v)), s=22, color=INK2, zorder=3); a.plot([np.mean(v)] * 2, [i - .28, i + .28], color=INK, lw=1.6)
        a.set_yticks([0, 1], ["dug over", "left alone"] if a is ax[0] else ["", ""]); a.set_ylim(-.5, 1.5); a.set_xlabel(t); a.grid(axis="y", visible=False)
    f.subplots_adjust(left=.09, right=.965, top=.95, bottom=.24, wspace=.1); save(f, "fig_soil")
def write(log, out, inv):
    tag = r"\invented{%s}" if inv else "%s"; t = lambda s: tag % s; M, s = log["main"], log["side"]; e = lambda q, f=np.exp: f"{f(q['mean']):.2f} ({f(q['low']):.2f} to {f(q['high']):.2f})"; same = lambda x: x; pv = lambda p: "$<$0.001" if p < .001 else f"{p:.3f}"
    N = dict(resRatio=f"{M['ratio']:.2f}", resCI=f"{M['low']:.2f} to {M['high']:.2f}", resP=pv(M["p"]), resFlip=pv(M["p_signflip"]), resVerdict=log["verdict"], resStrips=M["strips"], resUsed=log["used"], resPlanned=log["planned"], resOut=sum(log["left_out"].values()), resNever=log["never"], resLimit=log["limit"],
             resReader="not known" if log["reader_sd_kg"] is None else f"{log['reader_sd_kg']*1000:.0f} g", resHansen=f"{log['peg / hansen']:.2f}", resBroms=f"{log['peg / broms']:.2f}", resInRange="%d of %d" % tuple(log["pegs_in_range"]))
    for k, n, f in (("left / dug", "resState", np.exp), ("state x shape", "resInter", np.exp), ("up screw / peg", "resUp", np.exp), ("depth exponent", "resDepthExp", same), ("width exponent", "resWidthExp", same)): N[n] = e(s[k], f) if k in s else "not known"
    open(os.path.join(out, "numbers.tex"), "w").write("% made by analyse.py, do not edit\n" + "".join(f"\\renewcommand{{\\{k}}}{{{t(v)}}}\n" for k, v in N.items()))
    b = lambda v, n, d: "--" if v is None else t(f"{v:.1f}") + f" ({n}; {'--' if d is None else f'{d:.2f}'})"
    open(os.path.join(out, "table_pulls.tex"), "w").write("".join(f"{'dug over' if q['state']=='dug' else 'left alone'} & {q['width']} & {q['depth']} & {q['best']:.0f} ({q['low']:.0f}--{q['high']:.0f}) & {b(q['peg'], q['peg_n'], q['peg_sd'])} & {b(q['screw'], q['screw_n'], q['screw_sd'])} \\\\\n" for q in log["cells"]))
    open(os.path.join(out, "table_soil.tex"), "w").write("".join(f"{n} & {t('%.0f' % a[0])} ({a[1]:.0f}) & {t('%.2f' % c[0])} ({c[1]:.2f}) & {t('%.0f' % d[0])} ({d[1]:.0f}) \\\\\n" for k, n in (("dug", "dug over"), ("left", "left alone")) for a, c, d in [[log["soil"][k][x] for x in ("water", "density", "rod")]]))
    json.dump(log, open(os.path.join(out, "results.json"), "w"), indent=1, default=float)
    z = [("# INVENTED DATA. Not a result\n" if inv else "# Results\n"), f"Verdict by the rule fixed before the test: **{log['verdict']}**\n", *(f"- {k}: {v}" for k, v in N.items())]; open(os.path.join(out, "RESULTS.md"), "w").write("\n".join(z).replace("$<$", "<") + "\n")
def run(folder, out, draw=True):
    log = {}; T, inv = load(folder); P = pulls(T, log); R = sums(P, log); S = soil(T, log); log["invented"] = inv
    if out: os.makedirs(out, exist_ok=True); draw and figs(P, R, S, log, out, inv); write(log, out, inv)
    return log
if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    l = run(*sys.argv[1:]); print(("INVENTED DATA. " if l["invented"] else "") + l["verdict"]); print(json.dumps({k: l[k] for k in ("main", "side", "left_out", "limit", "peg / hansen", "peg / broms", "scale_slope", "scale_zero", "reader_sd_kg")}, indent=1, default=float))
