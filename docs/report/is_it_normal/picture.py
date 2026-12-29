"""Where would our numbers land?   python picture.py [my_pulls.csv]
Every pull of a small thing that others measured (pulls_of_others.csv), on one common scale, with our own guesses (predictions.csv) as boxes. Without a file it looks for my_pulls.csv where after_a_test.py keeps it (docs/report/predictions).
Scale: force / (weight of a cubic metre of soil x depth x depth x width). Then a small and a big thing can stand in one picture. It works for loose grains. In soil that sticks it is rough: small things look stronger there."""
import csv, json, os, statistics as st, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle; from matplotlib.lines import Line2D
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../.."); PRED = ROOT + "/docs/report/predictions/"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11}); INK, SOFT, GREY, BLUE, BOX = "#111111", "#555555", "#77756e", "#2a78d6", "#cfe0f7"
WEIGHT = {"dry sand": 15.5, "damp sand": 17., "dug bed": 12.5, "settled soil": 16., "firm lawn": 16.5, "filled": 14.}                            # kN/m3, the middle of kedge/soil/stick.py; filled: test_days/bucket/walls.py
SIZE = {"thick stick": (25, 80), "long screw": (25, 80), "middle stick": (18, 80), "wide screw": (36.4, 55), "thin stick": (13, 64.7), "dart's drill": (13, 64.7)}      # width, depth in mm, from anchor_tests/pieces.py
PANEL = (("level", "loose dry sand and grains", ("dry sand", "dry grains")), ("level", "soil that sticks, damp sand", ("damp sand", "sticky soil", "wet clay")), ("up", "loose dry sand and grains", ("dry sand", "dry grains")), ("up", "soil that sticks", ("damp sand", "sticky soil", "wet clay")))
MARK = {"Christensen": ("s", "wooden sticks 5 cm"), "Jugdernamjil and others": ("o", "steel pipe and bar 1.6 cm"), "Albert and others": ("x", "thin rods, held stiff"), "Spike anchor, Earth and Space": ("^", "spike of a small rover (open: still held)"), "Swick": ("P", "steel blades, held stiff"), "University of Idaho students, for NASA": ("D", "augers 4 to 10 cm"), "Houette and others": ("v", "printed root models"), "Root type anchor": ("d", "growing tubes"), "Li, Tolley, Gravish": ("*", "soft digging robot")}
def scaled(kg, piece, soil): w, d = SIZE[piece]; return kg * 9.81 / (WEIGHT[soil] * 1e3 * (d / 1e3) ** 2 * w / 1e3)
def others(): return [dict(r, x=float(r["depth_mm"]) / float(r["width_mm"]), y=float(r["scaled"])) for r in csv.DictReader(open(H + "/pulls_of_others.csv", encoding="utf-8")) if r["scaled"]]
def guesses():
    """our guesses that still stand: (direction, piece, soil, best, low, high) in kg"""
    R = list(csv.DictReader(open(PRED + "predictions.csv", encoding="utf-8"))); old = {r["replaces"] for r in R}; o = []
    for r in R:
        if r["id"] in old or r["unit"] != "kg": continue
        for p in SIZE:
            k = p.replace(" ", "_").replace("'", "")
            if r["id"] == "BUCKET-" + k: o.append(("up", p, "filled", *(float(r[q]) for q in ("best", "low", "high"))))
            for s in WEIGHT:
                if r["id"] == f"GARDEN-{k}-{s.replace(' ', '_')}": o.append(("level", p, s, *(float(r[q]) for q in ("best", "low", "high"))))
    return o
def mine(fn):
    """middle of our own usable pulls: {(direction, piece, soil): (kg, number)}, read by the garden program itself"""
    sys.path.insert(0, ROOT + "/docs/next_version/anchor_tests/first_numbers"); import from_phone as F; t = F.split_paste(open(fn, encoding="utf-8-sig").read()); fake = F.is_fake(open(fn, encoding="utf-8-sig").read(), os.path.basename(fn)); o = {}
    for way, text in (("level", t["level"]), ("up", t["up"])):
        for p in F.clean(text, way == "up")[0] if text and text.strip() else (): 
            if p["piece"] in SIZE: o.setdefault((way, p["piece"], p["soil"]), []).append(p["kg"])
    return {k: (st.median(v), len(v)) for k, v in o.items()}, fake
def draw(own, fake, fn, rows=2, report=False):
    """rows=1: only the level pulls, for the student page; report: smaller sheet with bigger letters, no title, for the long report"""
    O, G = others(), guesses(); f, A = plt.subplots(rows, 2, figsize=(9.4, 4.7) if report else (12.4, 10.2 if rows == 2 else 5.5), squeeze=False); used = {}
    for a, (way, title, soils) in zip(A.ravel(), PANEL):
        for r in O:
            if r["direction"] == way and r["soil_class"] in soils: m, n = MARK[r["who"]]; used[r["who"]] = 1; a.scatter([r["x"]], [r["y"]], marker=m, s=46 if m != "*" else 90, facecolor=GREY if m == "x" else "none" if r["at_least"] else GREY, edgecolor=GREY if r["at_least"] else "white" if m != "x" else None, linewidth=1.3 if r["at_least"] or m == "x" else .6, zorder=3)
        for w, p, s, b, lo, hi in G:
            if w != way or (s == "dry sand") != (soils[0] == "dry sand"): continue
            if s in ("dug bed", "firm lawn") or p in ("long screw", "dart's drill"): continue                                    # the same place as the stick of the same width
            x = SIZE[p][1] / SIZE[p][0]; q = {"damp sand": .965, "settled soil": 1.04}.get(s, 1.); y0, y1, yb = (max(scaled(v, p, s), .05) for v in (lo, hi, b)); a.add_patch(Rectangle((x * q / 1.03, y0), x * q * .06, y1 - y0, fc=BOX, ec=BLUE, lw=1, hatch="///" if s == "damp sand" else None, zorder=2)); a.scatter([x * q], [yb], s=60, facecolor="white", edgecolor=BLUE, linewidth=1.8, zorder=5)
            if s != "damp sand":                                                                                                 # the name stands below, each at its own height, with a thin line up to its box
                foot = min(scaled(l, p2, s2) for w2, p2, s2, _, l, _ in G if w2 == way and p2 == p and (s2 == "dry sand") == (s == "dry sand") and s2 not in ("dug bed", "firm lawn")); yt = foot * {"wide screw": .72, "thick stick": .75, "middle stick": .45, "thin stick": {"dry sand": .12, "settled soil": .215}.get(s, .2)}[p]
                a.plot([x, x], [yt * 1.12, foot * .96], color=SOFT, lw=.8, zorder=1); a.text(x, yt, p, ha="center", va="top", fontsize=9.5, color=INK, zorder=6, bbox=dict(fc="white", ec="none", pad=.5 if report else 1))
        for (w, p, s), (kg, n) in own.items():
            if w == way and (s == "dry sand") == (soils[0] == "dry sand"): a.scatter([SIZE[p][1] / SIZE[p][0]], [scaled(kg, p, s)], s=120, facecolor=BLUE, edgecolor="white", linewidth=1.5, zorder=7)
        a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(.35, 45); a.set_ylim(.055 if report else .1, 250); a.set_xticks([.5, 1, 2, 5, 10, 20], ["0.5", "1", "2", "5", "10", "20"]); a.set_yticks([.1, 1, 10, 100], ["0.1", "1", "10", "100"]); a.minorticks_off(); a.grid(color="#e6e4de", lw=.8, zorder=0); a.set_axisbelow(True); a.spines[["top", "right"]].set_visible(False); a.tick_params(colors=SOFT)
        a.set_title(f"Pulled {'level' if way == 'level' else 'straight up'}, {title}", loc="left", fontsize=12, fontweight="bold", color=INK)
    for a in A[-1]: a.set_xlabel("how slim: depth divided by width", color=SOFT)
    for a in A[:, 0]: a.set_ylabel("strength on the common scale", color=SOFT)
    h = [Line2D([], [], color=GREY, marker=MARK[k][0], lw=0, ms=7, mfc="none" if "held" in MARK[k][1] and k[0] == "S" and k != "Swick" else GREY, label=MARK[k][1]) for k in MARK if k in used] + [plt.Rectangle((0, 0), 1, 1, fc=BOX, ec=BLUE, label="our guess, dry sand or settled soil" if rows == 1 else "our guess, dry sand, settled soil, bucket"), plt.Rectangle((0, 0), 1, 1, fc=BOX, ec=BLUE, hatch="///", label="our guess, damp sand"), Line2D([], [], color=BLUE, marker="o", mfc="white", lw=0, ms=8, mew=1.8, label="our best guess" if report else "best guess: your middle pull goes near here"), Line2D([], [], color=BLUE, marker="o", lw=0, ms=10, label="our middle pull, measured" if report else "your middle pull" if own else "your middle pull (none yet)")][:None if own or not report else -1]
    f.legend(handles=h, loc="lower center", ncol=3 if report else 4, frameon=False, fontsize=10); report and f.suptitle("Higher: holds more for its size. Grey: pulled by others. Blue: our guesses, never pulled.", x=.02, y=.99, ha="left", fontsize=12, fontweight="bold"); report or f.suptitle("Grey: pulls that others measured. Blue: our guesses, nothing of ours is measured yet" if not own else "Grey: pulls that others measured. Blue boxes: our guesses. Blue dots: your middle pulls", x=.065, y=.985, ha="left", fontsize=14, fontweight="bold"); f.tight_layout(rect=(0, .1 if rows == 2 else .22 if report else .18, 1, 1), h_pad=2)
    if fake: f.text(.5, .5, "INVENTED NUMBERS", fontsize=60, color="#c1121f", alpha=.25, ha="center", va="center", rotation=25)
    f.savefig(fn, dpi=150); plt.close(f)
def bands():
    """what the others' pulls would be for our sizes, kg: middle half and all of them, for things about as slim as ours (depth 2 to 12 widths). A few sources only, so no more than a rough yardstick"""
    O = others(); o = {}
    for way, name, soils in (("level", "dry sand", ("dry sand", "dry grains")), ("level", "sticks", ("sticky soil",)), ("up", "dry sand", ("dry sand", "dry grains")), ("up", "sticks", ("sticky soil",))): v = [r["y"] for r in O if r["direction"] == way and r["soil_class"] in soils and 1.9 <= r["x"] <= 13 and not r["at_least"]]; o[way, name] = (len(v), len({r["who"] for r in O if r["direction"] == way and r["soil_class"] in soils and 1.9 <= r["x"] <= 13}), *(float(np.percentile(v, q)) for q in (0, 25, 50, 75, 100)))
    return o
if __name__ == "__main__":
    fn = sys.argv[1] if len(sys.argv) > 1 else PRED + "my_pulls.csv"; own, fake = mine(fn) if os.path.exists(fn) else ({}, False); out = H + "/where_numbers_land.png" if not fake else os.path.join(os.path.dirname(os.path.abspath(fn)), "INVENTED_where_numbers_land.png"); draw(own, fake, out); print(out)
    B = bands(); print("others, scaled:", {k: [round(x, 2) for x in v] for k, v in B.items()}); G = guesses(); print("\nour guess in kg | the same on the common scale | what the others' numbers would be for this piece, kg (lowest, middle half, highest)")
    for w, p, s, b, lo, hi in G: q = B[w, "dry sand" if s == "dry sand" else "sticks"]; k = 1 / scaled(1, p, s); print(f"{w:5s} {p:13s} {s:13s} {b:5.1f} ({lo:.1f} to {hi:.1f}) | {scaled(b,p,s):5.1f} ({scaled(lo,p,s):.1f} to {scaled(hi,p,s):.1f}) | {q[2]*k:.1f}, {q[3]*k:.1f} to {q[5]*k:.1f}, {q[6]*k:.1f}")
    for (w, p, s), (kg, n) in own.items(): print(f"YOURS {w} {p}, {s}: middle {kg:.1f} kg of {n} pulls, {scaled(kg, p, s):.1f} on the common scale" + (" (INVENTED)" if fake else ""))
