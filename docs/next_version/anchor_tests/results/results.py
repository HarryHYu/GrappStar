"""Your pulls as one picture and three sentences, the same as on the phone page.
   python3 results.py my_pulls.csv [--up my_pulls_up.csv] [--pair "long screw/thick stick"] [--soil "settled soil"]
Writes beside the table: my_pulls_slide.png, my_pulls_A4.png, my_pulls_phone.png and my_pulls_sentences.txt. Needs matplotlib.
Reading, sums and rules come from ../analyse.py, unchanged. The predictions come from the prediction files beside it, made before any pull."""
import argparse, json, os, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from garden_analyse import hour, ALL, G, PIECES, SOILS, PAIRS, MAIN, SCOOPS, ENOUGH, PLANNED, compare, early, ended, rounds_words, level, next_step, two_steps, prediction, read, report
P = prediction(); ASK_FIRST = (1, 0, 2, 3, 4, 5); f2 = lambda x: f"{x:.2f}"
good = lambda p: p["end"] in ("out", "limit")


def model(pulls, invented, soil, pair=None, stopped=()):
    here = [p for p in pulls if p["soil"] == soil]; here = [p for p in here if p not in hour(here)] or here
    if e := early(here, soil in stopped):                    # before 12 rounds, 8 of them whole: how many pulls, and nothing that shows a tendency
        n = {x: sum(p["piece"] == x and good(p) for p in here) for x in ALL}; k = ", ".join(f"{x} {v}" for x, v in n.items() if v)
        return dict(invented=invented, soil=soil, early=True, pair=list(pair or PAIRS[ASK_FIRST[0]]), rows=[], ratio=None, rounds=0, line=e, sentences=[f"In {soil}, pulled level: {e}", f"Pulls kept: {k or 'none'}."])
    order = [PAIRS[i] for i in ASK_FIRST]
    a, b = pair or next((x for x in order if "ratio" in compare(here, *x)), order[0]); here = two_steps(here)[0] if level(a, b) == 97 else here; c = compare(here, a, b); q = P["ratios"][f"{PIECES[a]}/{PIECES[b]}"][SOILS[soil]]; rows = []
    for n in ALL:
        g = sorted((p for p in here if p["piece"] == n and good(p)), key=lambda p: p["round"]); r = P["pieces"][ALL[n]][SOILS[soil]]
        if not g: continue
        mid = f2(st.median(p["kg"] for p in g)) if len(g) >= ENOUGH else None
        rows.append(dict(piece=n, dots=[[f2(p["kg"]), p["end"]] for p in g], pulls=len(g), middle=mid, label=f"middle {mid} kg" if mid else "too few for a middle", band=[f2(r["low"] / G), f2(r["high"] / G)], best=f2(r["best"] / G)))
    done = "ratio" in c; alone = not pair and not c["rounds"] and not c["lost"]; mid = {r["piece"]: r["middle"] for r in rows}
    if done:
        clear = c["low"] > 1 or c["high"] < 1
        S = [f"In {soil}, pulled level, the {a} held {f2(c['ratio'])} times as much as the {b} ({c['rounds']} rounds, middle pulls {mid[a]} and {mid[b]} kg).",
             f"The true value probably lies between {f2(c['low'])} and {f2(c['high'])} ({level(a, b)} % range): {'a clear difference' if clear else 'no clear difference, and that is no proof that they are equal'}. Predicted before the test: {f2(q['best'])} ({f2(q['low'])} to {f2(q['high'])})." + (f" {c['lost']} more rounds ended at a stop number and are not in this ratio." if c["lost"] else "")]
    elif alone:                                              # nothing was pulled as a pair: say the middles, compare nothing
        m = [x for x in rows if x["middle"]]; S = [f"In {soil}, pulled level, the middle pulls were: " + ", ".join(f"{x['piece']} {x['middle']} kg ({x['pulls']} pulls)" for x in m) + "." if m else f"In {soil} no piece has {ENOUGH} pulls yet.", "None of the four planned pairs was pulled, so there is no verdict on which one holds more." + (" A scoop digs in or skates: look at the dots, not only at the middle." if any(x["piece"] in SCOOPS for x in m) else "")]
    else:
        S = [f"In {soil} there are {c['rounds']} complete rounds of {a} and {b} so far" + (f", and {c['lost']} that ended at a stop number" if c["lost"] else "") + ".", f"That is too few to say which one holds more: under {PLANNED} rounds there is no verdict."]
    S.append("It does not show what happens in another garden, on another day or with another size, and it is no number for the whole dart.")
    line = f"{a} / {b}: {f2(c['ratio'])} times ({level(a, b)} % range {f2(c['low'])} to {f2(c['high'])}, {c['rounds']} rounds)" if done else "None of the four planned pairs was pulled: no verdict" if alone else f"{a} / {b}: {c['rounds']} complete rounds, no verdict under {PLANNED}"
    return dict(invented=invented, soil=soil, early=False, pair=[a, b], rows=rows, ratio=[f2(c[k]) for k in ("ratio", "low", "high")] if done else None, rounds=c["rounds"], line=line, sentences=S)


def up_line(pulls):
    R = {}
    for p in pulls:
        if good(p): R.setdefault((p["soil"], p["round"]), {})[p["piece"]] = p["kg"]
    v = [r for r in R.values() if r.get("thick stick") and r.get("long screw")]
    if v and len(v) < 3: return "Pulled straight up: " + rounds_words(len(v), 3)
    return f"Pulled straight up, the long screw held more than the thick stick in {sum(r['long screw'] > r['thick stick'] for r in v)} of {len(v)} rounds." if v else None


SIZES = dict(slide=(1600, 900, 30), A4=(2008, 1240, 36), phone=(1080, 1350, 34))
def picture(M, size, fn):
    import logging, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.rcParams["font.family"] = ["Arial", "Liberation Sans", "DejaVu Sans"]; W, H, F = SIZES[size]; narrow = size == "phone"; INK, SOFT, BLUE, BAND = "#111111", "#555555", "#257de0", "#d5d3cc"; pt = 72 / 100
    f = plt.figure(figsize=(W / 100, H / 100)); a = f.add_axes([0, 0, 1, 1]); a.set_xlim(0, W); a.set_ylim(H, 0); a.axis("off"); X0, X1 = (50, W - 50) if narrow else (8.6 * F, W - 9.4 * F); y0, y1 = (5.9 if M["invented"] else 4.4) * F, H - 5.4 * F
    end = max(v for r in M["rows"] for v in [*(float(d[0]) for d in r["dots"]), min(float(r["band"][1]), 20)]) * 1.06; X = lambda v: X0 + (X1 - X0) * v / end; h = (y1 - y0) / len(M["rows"])
    def T(x, y, s, ha="left", fs=F, c=INK, w="normal", **k): a.text(x, y, s, ha=ha, va="baseline", fontsize=fs * pt, color=c, fontweight=w, **k)
    def dot(x, y, s, end_): a.scatter([x], [y], s=(2 * s * pt) ** 2 * (1.15 if end_ == "limit" else 1), marker=">" if end_ == "limit" else "o", facecolor="white" if end_ == "limit" else BLUE, edgecolor=BLUE if end_ == "limit" else "white", linewidth=2, zorder=4)
    y = 1.6 * F
    if M["invented"]: T(W / 2, y, "INVENTED DATA, NOT A MEASUREMENT", "center", F * 1.1, "#b3261e", "bold"); y += 1.5 * F
    T(40, y, f"Pulled level in {M['soil']}", fs=F * 1.2, w="bold"); l, g, x = y + 1.45 * F, F * .8, 40
    a.add_patch(Rectangle((x, l - g * .75), g * 1.6, g * .8, color=BAND, lw=0)); T(x + g * 2, l, "predicted before", fs=g, c=SOFT); x += g * 10; dot(x, l - g * .33, F * .24, "out"); T(x + g * .7, l, "one pull", fs=g, c=SOFT); x += g * 5.6; dot(x, l - g * .33, F * .24, "limit"); T(x + g * .8, l, "stopped", fs=g, c=SOFT); x += g * 5.4; a.plot([x, x], [l - g * .85, l + g * .25], color=INK, lw=F * .16 * pt, solid_capstyle="butt"); T(x + g * .5, l, "middle", fs=g, c=SOFT)
    step = next((s for s in (.05, .1, .2, .5, 1, 2, 5) if end / s <= 8), 5); i = 0
    while i * step <= end: a.plot([X(i * step)] * 2, [y0, y1], color="#e4e4e4", lw=1.4, zorder=1); T(X(i * step), y1 + 1.2 * F, f"{round(i * step, 2):g}", "center", F * .85, SOFT); i += 1
    for i, r in enumerate(M["rows"]):
        c = y0 + h * (i + (.66 if narrow else .5)); b = min(h * .4, F * 1.7); lo, hi = (X(min(float(v), end)) for v in r["band"]); a.add_patch(Rectangle((lo, c - b / 2), hi - lo, b, color=BAND, lw=0, zorder=2))
        for k, d in enumerate(r["dots"]): dot(X(float(d[0])), c + b * .27 * ((k % 3) - 1), F * .26, d[1])
        if r["middle"]: a.plot([X(float(r["middle"]))] * 2, [c - b * .78, c + b * .78], color=INK, lw=F * .16 * pt, solid_capstyle="butt", zorder=5)
        n = f"{r['pulls']} pull{'' if r['pulls'] == 1 else 's'}"
        if narrow: T(X0, c - b * .5 - F * .75, r["piece"], w="bold"); T(X1, c - b * .5 - F * .75, f"{r['label']}, {n}", "right", F * .85, SOFT)
        else: T(X0 - F * .7, c + F * .35, r["piece"], "right", w="bold"); T(X1 + F * .5, c - F * .1, r["label"], fs=F * .85); T(X1 + F * .5, c + F * .95, n, fs=F * .75, c=SOFT)
    T((X0 + X1) / 2, y1 + 2.5 * F, f"kg in the first 5 cm, ploughs{' and scoop' if any(r['piece'] in SCOOPS for r in M['rows']) else ''} after 60 cm of dragging" if any(MAIN[r["piece"]] == "late" for r in M["rows"]) else "highest pull in the first 5 cm, kg", "center", F * .85, SOFT); T(40, H - 1.1 * F, M["line"], fs=F * .84 if narrow else F, w="bold")
    if M["invented"]: T(W / 2, (y0 + y1) / 2, "INVENTED", "center", F * 3.4, "#b3261e", "bold", alpha=.2, rotation=18, zorder=9)
    f.savefig(fn, dpi=100, facecolor="white"); plt.close(f)
    if M["invented"] and fn.lower().endswith(".png"): __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../../testkit")); from stamp import stamp; stamp(fn)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("table"); a.add_argument("--up"); a.add_argument("--pair"); a.add_argument("--soil", choices=list(SOILS)); a.add_argument("--json", action="store_true", help="only print what the picture shows (for the test)"); o = a.parse_args()
    try: pulls, inv = read(o.table); stopped = ended(o.table); up, inv2 = read(o.up) if o.up else ([], False)
    except ValueError as e: sys.exit(f"Please look at the table, {e}")
    if not pulls: sys.exit("The table is empty.")
    pair = tuple(o.pair.split("/")) if o.pair else None; soils = [s for s in SOILS if any(p["soil"] == s and good(p) for p in pulls)]
    if pair and pair not in PAIRS: sys.exit("--pair must be one of: " + ", ".join("/".join(p) for p in PAIRS))
    if o.soil: soils = [s for s in soils if s == o.soil]
    if not soils: sys.exit("No good pull for that soil.")
    M = [model(pulls, inv or inv2, s, pair, stopped) for s in soils]
    if o.json: print(json.dumps(dict(models=M, up=up_line(up), report=report(pulls, P, inv or inv2, stopped)))); return
    base = os.path.splitext(o.table)[0]; t = ["INVENTED DATA, NOT A MEASUREMENT\n"] if inv or inv2 else []
    for m in M:
        for z in SIZES if not m["early"] else (): picture(m, z, f"{base}{'_' + m['soil'].replace(' ', '_') if len(M) > 1 else ''}_{z}.png")
        t.append("\n".join(f"{i}. {s}" for i, s in enumerate(m["sentences"], 1)) + "\n"); n = None if m["early"] else next_step([p for p in pulls if p["soil"] == m["soil"]]); t += [n + "\n"] if n else []
    if o.up and up_line(up): t.append(up_line(up) + "\n")
    t = "\n".join(t); open(base + "_sentences.txt", "w").write(t); print(t)
if __name__ == "__main__": main()
