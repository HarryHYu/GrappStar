#!/usr/bin/env python3
"""The sums and figures of the cart paper. Nobody has pulled a cart yet.
    python3 cart.py power                 how many rounds: two ways, prints power.txt
    python3 cart.py pretend               writes pretend/PRETEND_pulls.csv, invented numbers, to try the program
    python3 cart.py setup                 draws fig_setup, the only figure without data
    python3 cart.py empty                 writes my_pulls.csv with empty boxes and, for the table, the drawn order
    python3 cart.py analyse FILE OUT      figures, numbers.tex and RESULTS.txt from a table of pulls
    python3 cart.py from-sand SAND OUT 5.0   makes that table from the file of the sand day (sand_short.csv); 5.0 = what cart and load weighed, kg
A FILE with PRETEND in its name, or with the word in its notes, gets the word PRETEND on every figure and beside every number.
Columns: cart, round, place (at the table 1 or 2, outside 1 to 3 in the printed order), kind (blocked, free), peak, end, weight (same unit as peak), thread (what the guide eats, 1 outside), limit (1 = stopped at the limit), left_out (reason or empty), note"""
import csv, itertools, math, os, sys
import numpy as np
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__))
ROUNDS = {"table": 8, "outdoor": 6}; ORDER = {"table": "FFFBBFBB", "outdoor": None}         # which kind comes first, as drawn on the test sheet. Outside the order of each round is printed (SAND_DAY, page 1: LFT TFL FLT TLF LFT TFL), and place is 1 to 3: a third kind, wheels turned by a helper, is pulled in the same rounds
GUESS = {("table", "blocked"): (1.4, .9, 2.5), ("table", "free"): (.7, .3, 1.3), ("table", "ratio"): (2., 1.2, 3.5), ("outdoor", "blocked"): (1., .7, 1.9), ("outdoor", "free"): (.55, .25, 1.1), ("outdoor", "ratio"): (1.8, 1.1, 3.2)}
WEIGHT, THREAD, NAME = {"table": 185., "outdoor": 5.}, {"table": 1.3, "outdoor": 1.}, {"table": "Table, 185 g, salt", "outdoor": "Outside, 5 kg, sand"}
COLS = "cart,round,place,kind,peak,end,weight,thread,limit,left_out,note".split(",")

def power_t(n, scatter, factor, a):
    """chance that a paired t test over n rounds sees the factor. scatter = sd of ln(pull) of single pulls"""
    se = scatter * 2 ** .5 / n ** .5; t = stats.t.ppf(1 - a / 2, n - 1); return stats.nct.sf(t, n - 1, math.log(factor) / se)
def power_sim(n, scatter, factor, a, N=40000, rng=np.random.default_rng(5)):
    d = rng.normal(math.log(factor), scatter, (N, n)) - rng.normal(0, scatter, (N, n)); t = d.mean(1) / (d.std(1, ddof=1) / n ** .5); return float((t > stats.t.ppf(1 - a / 2, n - 1)).mean())
def power():
    o = ["CALCULATED. Chance to see that free wheels need less, paired t test on ln(blocked / free), per cart.", "First number: formula. Second: 40000 invented tests. Level 2.5 % (the strict step of Holm for two carts), in brackets 5 %.", "",
         "rounds  scatter   true factor 1.3        1.6              2.0           95 % range of the ratio: times or divided by"]
    for n in (5, 6, 8, 10, 12):
        for s in (.2, .3, .4):
            o.append(f"{n:4d}    {100*s:3.0f} %   " + "   ".join(f"{100*power_t(n,s,f,.025):3.0f} {100*power_sim(n,s,f,.025):3.0f} ({100*power_t(n,s,f,.05):3.0f}) %" for f in (1.3, 1.6, 2.)) + f"    {math.exp(stats.t.ppf(.975, n-1)*s*2**.5/n**.5):.2f}")
    o += ["", f"Blocked higher in 7 or 8 of 8 rounds by luck alone: {100*9/256:.1f} %. In 6 of 6: {100/64:.1f} %"]
    rng = np.random.default_rng(3); d = rng.normal(0, .3 * 2 ** .5, (200000, 16)); p = lambda x: 2 * stats.t.sf(abs(x.mean(1) / (x.std(1, ddof=1) / x.shape[1] ** .5)), x.shape[1] - 1)
    a, b = p(d[:, :8]) < .05, p(d) < .05; o.append(f"False alarms at 5 %: 8 rounds {100*a.mean():.1f} %; look after 8, add 8 if not clear, look again {100*(a | b).mean():.1f} %. So no rounds are added.")
    return "\n".join(o)

def pretend():
    rng = np.random.default_rng(20); rows = []
    for c, first in (("table", ORDER["table"]), ("outdoor", "BFBBFF")):                      # outside: an invented draw
        for r, k in enumerate(first, 1):
            bed = rng.normal(0, .1)
            for place, kind in enumerate(("blocked", "free") if k == "B" else ("free", "blocked"), 1):
                x = GUESS[c, kind][0] * (.9 if c == "table" else 1.1) * math.exp(bed + rng.normal(0, .22)) * WEIGHT[c] * THREAD[c]; stop = {"table": 650, "outdoor": 15}[c]
                rows.append(dict(cart=c, round=r, place=place, kind=kind, peak=round(min(x, stop), 0 if c == "table" else 1), end="" if c == "table" else round(x * rng.uniform(.65, .9), 1), weight=WEIGHT[c], thread=THREAD[c], limit=int(x >= stop), left_out="", note="PRETEND, invented by a program"))
    os.makedirs(os.path.join(H, "pretend"), exist_ok=True); save(os.path.join(H, "pretend", "PRETEND_pulls.csv"), rows)
def empty():
    f = os.path.join(H, "my_pulls.csv")
    if os.path.exists(f): sys.exit("my_pulls.csv is there already. It is not touched.")
    save(f, [dict(cart=c, round=r, place=p if c == "table" else "", kind=k, peak="", end="", weight="", thread="" if c == "table" else 1, limit=0, left_out="", note="") for c, o in (("table", ORDER["table"]), ("outdoor", "B" * ROUNDS["outdoor"])) for r, x in enumerate(o, 1) for p, k in enumerate(("blocked", "free") if x == "B" else ("free", "blocked"), 1)])
def save(f, rows):
    with open(f, "w", newline="") as h: w = csv.DictWriter(h, COLS, lineterminator="\n"); w.writeheader(); w.writerows(rows)

def gm(x):
    """geometric mean and 95 % range"""
    x = np.log(x); n = len(x); q = stats.t.ppf(.975, n - 1) * x.std(ddof=1) / n ** .5; return tuple(float(v) for v in np.exp([x.mean(), x.mean() - q, x.mean() + q]))
def analyse(rows):
    """per cart: shares, ratio, tests. A round counts only with both pulls"""
    R = {}
    for c in ORDER:
        mine = [r for r in rows if r["cart"] == c and r["peak"] != ""]; good = {(int(r["round"]), r["kind"]): r for r in mine if not r["left_out"]}
        if len(good) != sum(not r["left_out"] for r in mine): sys.exit(f"{c}: a round has two pulls of one kind that both count. Mark the spoiled one in left_out.")
        rn = sorted({k[0] for k in good if (k[0], "blocked") in good and (k[0], "free") in good}); share = lambda r, w="peak": float(r[w]) / (float(r["weight"]) * float(r["thread"]))
        if len(rn) < 5: R[c] = dict(n=len(rn), had=sorted({(int(r["round"]), r["kind"]) for r in mine})); continue
        b, f = (np.array([share(good[i, k]) for i in rn]) for k in ("blocked", "free")); d = np.log(b / f); p = float(stats.ttest_1samp(d, 0).pvalue) if d.std() > 0 else 1.
        flips = [abs(np.dot(s, d)) >= abs(d.sum()) - 1e-12 for s in itertools.product((1, -1), repeat=len(d))]
        e = {k: gm([share(good[i, k], "end") for i in rn]) for k in ("blocked", "free")} if all(good[i, k]["end"] != "" for i in rn for k in ("blocked", "free")) else None
        first = np.array([1 if int(good[i, "blocked"]["place"]) < int(good[i, "free"]["place"]) else -1 for i in rn])
        R[c] = dict(n=len(rn), rounds=rn, b=b, f=f, blocked=gm(b), free=gm(f), ratio=gm(b / f), higher=int((b > f).sum()), p=p, flip=float(np.mean(flips)), limits=sum(int(good[i, k]["limit"]) for i in rn for k in ("blocked", "free")), limit_rounds=sum(any(int(good[i, k]["limit"]) for k in ("blocked", "free")) for i in rn),
                    out=[(r["round"], r["kind"], r["left_out"]) for r in mine if r["left_out"]], end=e, first=float(np.exp(np.mean(d[first == 1]) - np.mean(d[first == -1]))) if len(set(first)) == 2 else None, scatter=float(d.std(ddof=1) / 2 ** .5))
    done = sorted((c for c in R if "p" in R[c]), key=lambda c: R[c]["p"]); top = 0
    for i, c in enumerate(done):                                                                # Holm for two carts. With one cart: nothing to correct, and the paper says that only one was pulled
        top = max(top, min(1, R[c]["p"] * (len(done) - i))); r = R[c]; r["holm"] = top; lo = r["ratio"][0] < 1; wins = max(r["higher"], int((r["b"] < r["f"]).sum()))
        clear = top < .05 if r["limit_rounds"] < 2 else 2 * float(stats.binom.sf(wins - 1, r["n"], .5)) * len(done) < .05                      # two or more rounds at the limit: only the count of rounds may speak
        r["verdict"] = ("free wheels needed more" if lo else "free wheels needed less") if clear else "not decided"
    return R

def figures(R, out, fake):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666", "text.color": "#191919", "pdf.fonttype": 42}); BL, OR, GR = "#257de0", "#c4500a", "#666666"
    def done(fig, n):
        if fake:
            for x in np.linspace(.3, .78, 1 if fig.get_figwidth() < 4 else 2): fig.text(x if fig.get_figwidth() > 4 else .64, .55, "PRETEND", fontsize=30, color="#B00020", alpha=.28, rotation=18, ha="center", va="center", weight="bold")
            fig.text(.995, .995, "PRETEND DATA. Nobody pulled this.", color="#B00020", ha="right", va="top", fontsize=8, weight="bold")
        for e in ("pdf", "png"): fig.savefig(os.path.join(out, f"{n}.{e}"), dpi=200)
        if fake: __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../testkit")); from stamp import stamp; stamp(os.path.join(out, f"{n}.png"), "PRETEND")
        plt.close(fig)
    def log(ax, t, y=True): a = ax.yaxis if y else ax.xaxis; (ax.set_yscale if y else ax.set_xscale)("log"); a.set_major_locator(FixedLocator(t)); a.set_minor_locator(NullLocator()); a.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    C = [c for c in R if "ratio" in R[c]]
    none = lambda c: f"{R[c]['n']} of {ROUNDS[c]} rounds: too few, no result" if R.get(c, {}).get("had") else "not pulled"
    fig, A = plt.subplots(1, 2, figsize=(7, 3.1), sharey=bool(C) and len(C) == len(ORDER))                                                                                  # every pull
    for a, c in zip(A, ORDER):
        a.set_title(NAME[c], fontsize=9.5, loc="left", pad=8); a.set_xlim(-.55, 1.6); a.set_xticks([0, 1], ["locked", "free"]); a.set_ylim(.2, 3.6); log(a, (.25, .5, 1, 2, 3)); a.tick_params(length=0); a.yaxis.grid(True, color="#e6e6e6"); a.set_axisbelow(True)
        if c not in C:                                                        # no result: what was pulled, and nothing that shows which was more
            a.set_yscale("linear"); a.set_ylim(.4, ROUNDS[c] + 1.4); a.set_yticks(range(1, ROUNDS[c] + 1), [f"round {i}" for i in range(1, ROUNDS[c] + 1)] if not C else []); a.yaxis.grid(False)
            for i in range(1, ROUNDS[c] + 1):
                for x, k in ((0, "blocked"), (1, "free")): a.plot([x], [i], "s", ms=7, mec="#191919", mfc="#191919" if (i, k) in R.get(c, {}).get("had", []) else "white")
            a.text(.5, ROUNDS[c] + .9, none(c), ha="center", fontsize=8.5); continue
        r = R[c]
        for x, y in zip(r["b"], r["f"]): a.plot([0, 1], [x, y], color="#b9b9b9", lw=.9, zorder=1)
        for x, k, v, col, m in ((0, "blocked", r["b"], BL, "o"), (1, "free", r["f"], OR, "s")):
            g = r[k]; a.plot([x] * len(v), v, m, ms=5, mfc="white", mec=col, mew=1.2, zorder=3); s = -.24 if x == 0 else .24; a.errorbar([x + s], [g[0]], [[g[0] - g[1]], [g[2] - g[0]]], fmt=m, ms=7, color=col, capsize=3, lw=1.6, zorder=4); a.text(x + s * 1.35, g[0], f"{g[0]:.2f}", va="center", ha="right" if x == 0 else "left", weight="bold")
    A[0].set_ylabel("highest pull / weight of the cart" if C else ""); fig.subplots_adjust(.085, .1, .99, .84, .06 if len(C) == len(ORDER) else .16); done(fig, "fig_pulls")
    fig, a = plt.subplots(figsize=(3.5, 2.3)); y = 0; L = []                                                                                    # the ratio
    for c in ORDER:
        lo, hi = GUESS[c, "ratio"][1:]; a.barh([y], [hi - lo], left=[lo], height=.62, color="#e3e3e3", zorder=0); L.append((y, NAME[c].replace(", ", "\n", 1)))
        if c in C: r = R[c]; q = r["ratio"]; a.plot(r["b"] / r["f"], y + np.linspace(-.17, .17, r["n"]), "o", ms=3.6, mfc="white", mec=GR, mew=.9, zorder=2); a.errorbar([q[0]], [y], xerr=[[q[0] - q[1]], [q[2] - q[0]]], fmt="D", ms=6, color="#191919", capsize=3.5, lw=1.8, zorder=4)
        else: a.text(2.1, y, none(c).replace(': ', ':\n'), ha="center", va="center", fontsize=7.5)
        y -= 1
    a.axvline(1, color="#191919", lw=.9, ls=(0, (4, 3))); log(a, (.5, 1, 2, 4), False); a.set_xlim(.45, 5); a.set_ylim(-1.6, .6); a.set_yticks([v[0] for v in L], [v[1] for v in L]); a.tick_params(axis="y", length=0); a.set_xlabel("pull locked / pull free"); fig.subplots_adjust(.29, .2, .97, .9); done(fig, "fig_ratio")
    fig, a = plt.subplots(figsize=(3.5, 2.3)); r = R.get("outdoor", {})                                                                         # from the peak to the end of the 40 cm
    if r.get("end"):
        for k, col, m, s in (("blocked", BL, "o", -.04), ("free", OR, "s", .04)):
            v = [r[k], r["end"][k]]; a.errorbar([s, 1 + s], [q[0] for q in v], [[q[0] - q[1] for q in v], [q[2] - q[0] for q in v]], fmt=m + "-", color=col, ms=6, capsize=3, lw=1.6); a.text(1.12, v[1][0], "locked" if k == "blocked" else k, color=col, va="center", weight="bold")
    else: a.text(.5, .8, none("outdoor") if not r.get("ratio") else "no pull at the end was noted", ha="center", fontsize=8.5)
    a.set_xlim(-.3, 1.6); a.set_ylim(0, max(1.6, 1.1 * r["blocked"][2] if r.get("end") else 0)); a.set_xticks([0, 1], ["highest", "at the end, 40 cm"]); a.tick_params(axis="x", length=0); a.yaxis.grid(True, color="#e6e6e6"); a.set_axisbelow(True); a.set_ylabel("pull / weight, 5 kg cart"); fig.subplots_adjust(.16, .12, .98, .88); done(fig, "fig_end")

def setup():
    """the drawing of the test, no data in it. Sizes of the 5 kg cart in mm: wheels 95 high, axles 196 apart"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42}); fig, A = plt.subplots(1, 2, figsize=(7, 1.3)); INK = "#191919"
    for a, k in zip(A, ("Locked: the pins stay in", "Free: the pins are pulled out after the cart is sunk")):
        a.add_patch(Rectangle((-120, -160), 640, 160, color="#efe3c8", zorder=0)); a.plot([-120, 520], [0, 0], color="#a08c5a", lw=1.2, zorder=1); a.set_title(k, fontsize=9, loc="left", pad=6)
        a.add_patch(FancyBboxPatch((-45, 4), 286, 10, boxstyle="round,pad=2", fc="#d5d5d5", ec=INK, lw=.9, zorder=4))
        for x in (5, 75, 145): a.add_patch(Rectangle((x, 17), 46, 62, fc="#cfe3fa", ec=INK, lw=.8, zorder=4))
        for x in (0, 196):
            a.add_patch(Circle((x, 0), 47.5, fc="white", ec=INK, lw=1.3, zorder=3)); a.add_patch(Circle((x, 0), 5, fc=INK, zorder=5))
            if k[0] == "L": a.plot([x + 24], [-20], "o", ms=6, color="#B00020", zorder=6)
            else: a.plot([x + 24], [-20], "o", ms=6, mfc="white", mec="#B00020", zorder=6); t = np.linspace(-2.6, -1.0, 30); a.plot(x + 33 * np.cos(t), 33 * np.sin(t), color="#B00020", lw=1.1, zorder=6); a.annotate("", (x + 33 * math.cos(-2.75), 33 * math.sin(-2.75)), (x + 33 * math.cos(-2.6), 33 * math.sin(-2.6)), arrowprops=dict(arrowstyle="-|>", color="#B00020", lw=1), zorder=6)
        a.annotate("", (470, 5), (243, 5), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.3), zorder=5); a.text(518, 14, "level pull, 1 cm a second", ha="right", fontsize=7.5); a.text(98, 48, "load", fontsize=7, ha="center", va="center", zorder=7); a.text(290, -62, "loosened dry sand,\nup to the middle\nof the axles", va="center"); a.set_xlim(-120, 520); a.set_ylim(-105, 92); a.set_aspect("equal"); a.axis("off")
    fig.subplots_adjust(.01, .01, .99, .86, .04)
    for e in ("pdf", "png"): fig.savefig(os.path.join(H, f"fig_setup.{e}"), dpi=200)

SHEET_ORDER = ("LFT", "TFL", "FLT", "TLF", "LFT", "TFL")            # the printed order of sand morning 1, rounds 1 to 6 (SAND_DAY, page 1): locked, free, turned

def from_sand(text, weight):
    """the locked and free pulls of the sand day as rows of the cart paper. Turned wheels are not part of its main claim"""
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]; fake = any(w in text.upper() for w in ("PRETEND", "INVENTED")); rows = []
    for q in csv.DictReader(lines):
        kind = {"cart locked": "blocked", "cart free": "free"}.get(q["piece"].strip().lower())
        if not kind: continue
        r, end = int(q["round"]), q["end"].strip().lower()
        if r > len(SHEET_ORDER): continue                              # rounds 7 on are morning 2, with the scoop
        place = SHEET_ORDER[r - 1].index("L" if kind == "blocked" else "F") + 1
        rows.append(dict(cart="outdoor", round=r, place=place, kind=kind, peak=q["kg_first_5cm"], end=q["kg_60_to_120cm"], weight=weight, thread=1, limit=int(end == "limit"), left_out="" if end in ("out", "limit") else end, note="PRETEND" if fake else q.get("note", "")))
    return rows

def main(a):
    if a[:1] == ["power"]: t = power(); print(t); open(os.path.join(H, "power.txt"), "w").write(t + "\n")
    elif a[:1] == ["pretend"]: pretend()
    elif a[:1] == ["empty"]: empty()
    elif a[:1] == ["setup"]: setup()
    elif a[:1] == ["from-sand"] and len(a) == 4:
        rows = from_sand(open(a[1], encoding="utf-8-sig").read(), float(a[3].replace(",", ".")))
        if os.path.exists(a[2]): sys.exit(f"{a[2]} is there already. It is not touched.")
        save(a[2], rows); print(f"{len(rows)} pulls written to {a[2]}. The table pulls in salt are not on the sand sheet: add them by hand, or leave the table empty.")
    elif a[:1] == ["analyse"] and len(a) == 3:
        rows = list(csv.DictReader(open(a[1], encoding="utf-8"))); fake = "PRETEND" in os.path.basename(a[1]) + a[2].upper() or any("PRETEND" in r["note"].upper() for r in rows); R = analyse(rows); os.makedirs(a[2], exist_ok=True); figures(R, a[2], fake)
        w = "pretend" if fake else "raw"; T, O = [], ["PRETEND DATA. NOT MEASURED."] if fake else []; q = lambda v: f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f})"; put = lambda n, v: T.append(f"\\renewcommand{{\\{n}}}{{\\{w}{{{v}}}}}")
        if not any("ratio" in R[c] for c in R): T.append("\\def\\noresult{}")
        for c, s in (("table", "T"), ("outdoor", "O")):
            r = R[c]; put("n" + s, r["n"])
            if "ratio" not in r: O.append(f"{c}: {r['n']} whole rounds. Under 5: no result."); continue
            for k, n in (("blocked", "Blk"), ("free", "Fre"), ("ratio", "Rat")): put("r" + n + s, q(r[k]))
            put("rWin" + s, f"{r['higher']} of {r['n']}"); put("rP" + s, f"{r['holm']:.3f}" if r["holm"] >= .001 else "under 0.001"); put("rVer" + s, r["verdict"]); put("rLim" + s, r["limits"]); put("rSca" + s, f"{100 * r['scatter']:.0f}")
            O += [f"{NAME[c]}: {r['n']} rounds", f"  blocked {q(r['blocked'])}  free {q(r['free'])}  of the weight", f"  blocked / free {q(r['ratio'])}, blocked higher in {r['higher']} of {r['n']}", f"  p {r['p']:.4f}, after Holm {r['holm']:.4f}, sign flips {r['flip']:.4f}", f"  verdict by the fixed rule: {r['verdict']}", f"  at the limit {r['limits']}, left out {r['out'] or 'none'}, scatter of one pull {100 * r['scatter']:.0f} %, order: ratio when blocked came first / second {r['first']:.2f}" if r["first"] else ""]
            if r["end"]: O.append(f"  at the end: blocked {q(r['end']['blocked'])}, free {q(r['end']['free'])}"); put("rEndB", q(r["end"]["blocked"])); put("rEndF", q(r["end"]["free"]))
        open(os.path.join(a[2], "numbers.tex"), "w").write("\n".join(T) + "\n"); open(os.path.join(a[2], "RESULTS.txt"), "w").write("\n".join(O) + "\n"); print("\n".join(O))
    else: sys.exit(__doc__)
if __name__ == "__main__": main(sys.argv[1:])
