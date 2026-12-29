"""forecast.json -> forecast.csv, forecast.svg and the ten-try counts.   python report.py"""
import json, math
import numpy as np
from scipy.stats import mannwhitneyu, fisher_exact
R = json.load(open("forecast.json")); M = 2.0
LINE = {.05: "low", .18: "middle", .40: "high"}; WH = {"rolling freely": "turning", "taped": "taped", "driven slowly": "driven", "driven fast": "fast"}
G = {}
for o in R: G.setdefault((LINE[o["h"]], WH[o["wheels"]]), []).append(o)
rows = ["line,wheels,pull_share,result,spread,note"]
for (l, w), g in G.items():
    s = np.array([o["kg"] / M for o in g]); tips = sum(o["end"] == "tipped" for o in g)
    note = f"SIMULATION, sand as a force law (no grains), {len(g)} runs, tips in {tips}; LAUNCH car (2 kg, axles 22 cm, radius 4.6, hole 4.6 pressed)"
    rows.append(f'{l},{w},{np.median(s):.2f},{"tips" if tips > len(g) / 2 else "free"},{s.min():.2f} to {s.max():.2f},"{note}"')
open("forecast.csv", "w").write("\n".join(rows) + "\n")
print("\n".join(r.split(',"')[0] for r in rows))
# ten tries a side: how often does the difference show (p < 0.05), with 15 % scatter added for hand, scale and sand
rng = np.random.default_rng(1)
def seen(a, b, n=2000):
    A, B = G[a], G[b]; hit = tip = 0
    for _ in range(n):
        i, j = rng.integers(0, len(A), 10), rng.integers(0, len(B), 10)
        x = [A[k]["kg"] * math.exp(rng.normal(0, .15)) for k in i]; y = [B[k]["kg"] * math.exp(rng.normal(0, .15)) for k in j]
        hit += mannwhitneyu(x, y).pvalue < .05
        ta, tb = sum(A[k]["end"] == "tipped" for k in i), sum(B[k]["end"] == "tipped" for k in j)
        tip += fisher_exact([[ta, 10 - ta], [tb, 10 - tb]])[1] < .05
    return 100 * hit / n, 100 * tip / n
for a, b in ((("low", "turning"), ("high", "turning")), (("low", "turning"), ("low", "taped")), (("low", "turning"), ("middle", "turning")), (("middle", "turning"), ("high", "turning")),
             (("low", "turning"), ("low", "driven")), (("middle", "turning"), ("middle", "taped"))):
    print(a, b, "seen in pull %.0f%%, in tipping %.0f%%" % seen(a, b))
# figure: one row per case, dot = median, bar = 80 of 100 (scatter of 15 % added); filled = comes free, open = tips
W, H = 700, 330; X = lambda v: 150 + (math.log10(v) - math.log10(.15)) / (math.log10(4) - math.log10(.15)) * 520
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Liberation Sans, Arial" font-size="12"><rect width="{W}" height="{H}" fill="#fff"/>',
     '<text x="10" y="18" font-size="14">Highest pull ÷ weight (simulation). Filled: comes free. Open: tips over the front wheels.</text>']
for v in (.2, .5, 1, 2, 4): s.append(f'<path d="M{X(v):.0f} 30V295" stroke="#ccc"/><text x="{X(v):.0f}" y="312" text-anchor="middle">{v:g}</text>')
y = 45
for l in ("low", "middle", "high"):
    for w in ("turning", "driven", "taped"):
        g = G[(l, w)]; x = np.array([o["kg"] / M for o in g]) * np.exp(rng.normal(0, .15, len(g)))
        a, m, b = np.percentile(x, (10, 50, 90)); m = np.median([o["kg"] / M for o in g]); tips = sum(o["end"] == "tipped" for o in g) > 20
        s.append(f'<text x="140" y="{y+4}" text-anchor="end">{l}, {w}</text><path d="M{X(a):.0f} {y}H{X(b):.0f}" stroke="#000" stroke-width="2"/><circle cx="{X(m):.0f}" cy="{y}" r="6" fill="{"#fff" if tips else "#000"}" stroke="#000" stroke-width="2"/>')
        y += 26
    y += 8
s.append('<text x="150" y="328">Not drawn: wheels spinning fast (pull about 0). Bars: 80 of 100, with 15 % scatter added.</text></svg>')
open("forecast.svg", "w").write("".join(s).replace('viewBox="0 0 700 330" width="700" height="330"', 'viewBox="0 0 700 338" width="700" height="338"').replace('<rect width="700" height="330"', '<rect width="700" height="338"'))
