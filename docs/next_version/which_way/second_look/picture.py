"""three_bars.png: how far each input moves "none".   python picture.py   (after bridge.py)"""
import json, os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(H+"/bars.json")); R = {r[0].split(":")[0]: r for r in d["rows"]}
W = (("the scoop digs in", "Does the scoop dig in?\n100 or 10 of 100 times\ncalculated from a guess"), ("pull with turning wheels", "Pull with turning wheels\n0.2 or 0.6 of the weight\nguess, limits measured by others"), ("scoop holds", "What the scoop holds\n40 % more or 30 % less\ncalculated"))
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 12, "text.color": "#191919"}); f, a = plt.subplots(figsize=(8, 3.3), dpi=200)
for i, (k, t) in enumerate(W):
    lo, hi = R[k][1:3]; a.barh(i, hi-lo, left=lo, height=.34, color="#2370cd", lw=0); a.text(lo-1, i, f"{lo:.0f}", ha="right", va="center"); a.text(hi+1, i, f"{hi:.0f}", va="center"); a.text(27, i, t, ha="right", va="center", fontsize=11, linespacing=1.3)
a.axvline(d["base"], color="#191919", lw=1, ls=(0, (4, 3))); a.text(d["base"], -.52, f"  now {d['base']:.0f}", ha="left"); a.set_xlim(30, 100); a.set_ylim(2.5, -.75); a.set_yticks([]); a.set_xticks([40, 60, 80, 100]); a.tick_params(length=0, colors="#555"); a.set_xlabel("of 100 imagined places: our tests say \"build no machine\"", color="#555")
for s in a.spines.values(): s.set_visible(False)
f.savefig(H+"/three_bars.png", bbox_inches="tight", facecolor="white")
