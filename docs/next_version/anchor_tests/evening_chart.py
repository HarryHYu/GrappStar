"""EVENING_CHART.pdf: one A4 page to fill in with a pencil after 12 rounds in the same ground, at least 8 whole, never after day one. Our guesses (prediction.json) stand behind it in light grey.  python evening_chart.py"""
import json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
H = os.path.dirname(os.path.abspath(__file__)); G = 9.81; plt.rcParams.update({"font.family": "Liberation Sans", "pdf.fonttype": 42})
MAIN = (("thick stick", "thick_stick", 15), ("long screw", "long_screw", 15), ("middle stick", "middle_stick", 15))
LATER = (("long screw", "long_screw", 15), ("wide screw", "wide_screw", 15), ("thin stick", "thin_stick", 5), ("dart's drill", "dart_drill", 5), ("tent peg", "tent_peg", 6))
SOIL, OTHER, TOP = "loam_settled", (("dry sand", "sand_dry"), ("damp sand", "sand_damp"), ("dug bed", "bed_dug"), ("firm lawn", "lawn_hard")), 16
def panel(ax, pieces, rounds, P):
    n = len(rounds); gap = 1.0
    for k in range(TOP * 2 + 1): ax.plot([0, len(pieces) * (n + gap) - gap], [k / 2] * 2, color="#b5b5b5" if k % 2 == 0 else "#dedede", lw=.6 if k % 2 == 0 else .4, zorder=2)
    for i, (name, key, stop) in enumerate(pieces):
        x = i * (n + gap); q = {a: v / G for a, v in P["pieces"][key][SOIL].items() if a in ("best", "low", "high")}
        ax.add_patch(Rectangle((x, q["low"]), n, min(q["high"], TOP) - q["low"], fc="#e4e4e4", ec="none", zorder=1)); ax.plot([x, x + n], [q["best"]] * 2, color="#9a9a9a", lw=2, zorder=3)
        ax.plot([x, x + n], [stop] * 2, color="k", lw=1.6, ls=(0, (4, 2)), zorder=4); ax.text(x + n / 2, stop + .12, f"stop {stop}", ha="center", va="bottom", fontsize=8, zorder=5)
        for j, r in enumerate(rounds): ax.plot([x + j + .5] * 2, [0, TOP], color="#cfcfcf", lw=.4, zorder=2); ax.text(x + j + .5, -.15, str(r), ha="center", va="top", fontsize=7.5)
        ax.add_patch(Rectangle((x, 0), n, TOP, fc="none", ec="k", lw=1, zorder=4)); ax.text(x + n / 2, TOP + .2, name, ha="center", va="bottom", fontsize=11, fontweight="bold")
        if n == 12: ax.plot([x + 6] * 2, [0, TOP], color="k", lw=.7, zorder=4); ax.text(x + 3, -.75, "day one", ha="center", va="top", fontsize=8); ax.text(x + 9, -.75, "day two", ha="center", va="top", fontsize=8)
    for k in range(0, TOP + 1): ax.text(-.25, k, str(k), ha="right", va="center", fontsize=8.5)
    ax.set_xlim(-1.4, len(pieces) * (n + gap) - gap + .1); ax.set_ylim(-1.5, TOP + 1.1); ax.axis("off")
def main():
    P = json.load(open(H + "/prediction.json")); fig = plt.figure(figsize=(11.69, 8.27)); T = lambda x, y, t, **k: fig.text(x, y, t, **{"va": "top", "fontsize": 9.6, "linespacing": 1.28, **k})
    T(.03, .975, "What the garden day will show", fontsize=18, fontweight="bold")
    T(.03, .932, "The answer comes after 12 rounds, not earlier. At least 8 of them whole. Same ground. One pencil dot for every pull that counts, over its round. Stopped at the limit: an arrow up.")
    T(.03, .908, "Grey = our guess for settled soil, made before any pull: line = best guess, field = likely range. Calculated, nobody has pulled one yet.")
    T(.745, .975, "Date: ______________  Soil: ______________", fontsize=9.6)
    a, b = fig.add_axes([.02, .325, .555, .555]), fig.add_axes([.595, .325, .39, .555]); panel(a, MAIN, range(1, 13), P); panel(b, LATER, range(16, 21), P)
    a.text(-1.3, TOP + .3, "kg", fontsize=9.5, va="bottom"); b.text(12.4, -.75, "later day, tent peg only if you have one", ha="center", va="top", fontsize=8)
    T(.03, .305, "Read it in three minutes", fontsize=12.5, fontweight="bold")
    T(.03, .275, "1. Middle line. Count the dots of a piece from below. The one in the middle is its middle\n    (12 dots: between the 6th and the 7th). Draw a short line there.\n"
      "2. Our sums. Middle line outside the grey field: our sums are wrong. That is a good result too.\n"
      "3. The question. Go round by round and count:")
    y = .178
    for t in ("Long screw higher than the THICK stick in ____ of ____ rounds", "Long screw higher than the MIDDLE stick in ____ of ____ rounds", "Thick stick higher than the MIDDLE stick in ____ of ____ rounds"): T(.05, y, t, fontsize=10.5); y -= .034
    T(.03, .07, "After day one: no answer, only how many rounds are whole: ____. After 12 rounds: clearly higher\n= in 10 of 12, 10 of 11, 9 of 10, 8 of 9 or 8 of 8. Clearly lower: the other way round. Luck alone: at most 1 of 25.\nBoth stopped at the limit: leave this round out.")
    T(.60, .305, "What it means", fontsize=12.5, fontweight="bold")
    T(.60, .275, "Clearly higher than the middle stick: a screw, turned in, holds more than\na stick as thick as its core, hammered in. Lower than the thick stick: less\nthan a stick of its full width.\nNothing clear: write “not decided”, never “the same”. This is a first\nlook. The page decides after round 12: finished, stop, or 8 more rounds.")
    T(.60, .174, "Not settled soil? Draw our best guess in yourself (kg):", fontweight="bold")
    N = [("", *[o[0] for o in OTHER])] + [(n, *[f"{P['pieces'][k][s]['best'] / G:.1f}" if P['pieces'][k][s]['best'] / G < 9.95 else f"{P['pieces'][k][s]['best'] / G:.0f}" for _, s in OTHER]) for n, k, _ in (*MAIN, *LATER[1:])]
    for i, r in enumerate(N):
        for j, c in enumerate(r): T(.60 + (0 if j == 0 else .035 + .073 * j), .138 - .0168 * i, c, va="baseline", fontsize=8.8, fontweight="bold" if i == 0 else "normal")
    fig.savefig(H + "/EVENING_CHART.pdf", metadata={"CreationDate": None, "Title": "What the garden day will show"}); plt.close(fig)
if __name__ == "__main__": main(); print("EVENING_CHART.pdf")
