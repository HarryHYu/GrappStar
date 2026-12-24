"""Figure 2 of the paper: force against own mass. Reads ../anchors_table.csv, writes ../paper/fig_anchors.pdf and ../anchors.png.
Checks first that kg and N agree with what the source printed (second way of converting: g = 9.80665, 16 oz to the lb)."""
import csv, os, re
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); B, I, I2, G = "#0b4a8f", "#191919", "#333333", "#aaaaaa"
R = list(csv.DictReader(open(os.path.join(H, "..", "anchors_table.csv")))); g = 9.80665; LB = 16 * .028349523125
for r in R:
    m, F = float(r["own_mass_kg"]), float(r["force_N"]); r["m"], r["F"] = m, F; r["lo"], r["hi"] = (float(r[k] or F) for k in ("low_N", "high_N"))
    v, u = re.match(r"(?:about )?([\d.]+) (oz|lb|g)\b", r["mass_as_printed"]).groups(); want = float(v) * {"oz": LB / 16, "lb": LB, "g": .001}[u]
    if "coins" not in r["mass_as_printed"]: assert abs(m / want - 1) < .005, (r["name"], m, want)
    if r["force_as_printed"].endswith(" lb"):
        q = [float(x) for x in r["force_as_printed"][:-3].split(",")]; assert abs(F / (sum(q) / len(q) * LB * g) - 1) < .001, r["name"]
    assert r["lo"] <= F <= r["hi"], r["name"]
plt.rcParams.update({"font.size": 7.6, "font.family": "sans-serif", "pdf.fonttype": 42}); f, a = plt.subplots(figsize=(7, 4.1)); X, Y = (.008, 95), (2.4, 2e5)
a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(*X); a.set_ylim(*Y); f.subplots_adjust(left=.098, right=.995, top=.985, bottom=.1)
ang = np.degrees(np.arctan2(*(a.transData.transform((1, 1)) - a.transData.transform((.1, .1)))[::-1]))
for k in (100, 1000, 10000):
    a.plot(X, [k * x for x in X], color=G, lw=.8, zorder=0); x = {100: 1.9, 1000: .37, 10000: .036}[k]
    a.text(x, k * x * 1.13, f"{k:,} N for each kg".replace(",", " "), rotation=ang, rotation_mode="anchor", color=I2, fontsize=7.4)
for r in R:
    c = B if r["state"] == "calculated" else I; mk = "^" if r["direction"] == "up" else "D" if r["name"].startswith("Fortress") else "s" if r["kind"] == "boat anchor" and r["mass_as_printed"].endswith("weighed") else "o"; hol = r["state"] == "calculated"
    if r["hi"] > r["lo"]: a.plot([r["m"]] * 2, [r["lo"], r["hi"]], color=c, lw=.8, ls=(0, (2, 1.5)) if hol else "-", zorder=2, alpha=1 if r["kind"] != "boat anchor" else .35)
    a.scatter(r["m"], r["F"], s=30, marker=mk, facecolor="white" if hol else I, edgecolor=c, lw=1.1, zorder=3)
def t(n, x, y, s, ha="left", c=I): r = next(r for r in R if r["name"] == n); a.text(r["m"] * x, r["F"] * y, s, ha=ha, va="center", color=c, linespacing=1.05)
t("Tent stake, loam", 1.13, 1.1, "tent stake,\nloam"); t("Tent stake, sandy soil", 1.13, 1, "tent stake,\nsandy soil"); t("Soft burrowing robot", .87, .9, "digging\nrobot, loose\ngrains", "right")
t("Small screw auger", .87, 1.5, "small screw auger, tamped\ncrushed granite, 0.3 m deep", "right"); t("Thrown plough", 1.17, .74, "thrown plough, dry sand"); t("Root-like device", 1.17, 1.02, "growing root,\nloose soil")
t("Hammered earth anchor (Duckbill 138)", .87, 1, "hammered earth anchor,\nclay, 3 m deep", "right"); t("Mantus dinghy", 1.17, 1, "dinghy anchor, soft mud"); t("Mantus 45", 1.2, .92, "boat anchor,\nsoft mud")
for x, y, s, h in ((8.6, 1700, "boat anchors, sand,\n2000 (dots)", "right"), (7.3, 3.8e4, "4 light boat anchors,\nsand, 1990, by their\nmaker (diamonds)", "right"), (27, 1.3e4, "6 boat anchors,\nsand, 1990\n(squares)", "left")): a.text(x, y, s, ha=h, va="center", color=I, linespacing=1.05)
t("Our dart, loam", 1.15, .74, "our dart, loam", c=B); t("Our dart, dry sand", 1.15, 1, "our dart, dry sand", c=B); t("Our light scoop, dry sand", .87, .4, "our light scoop,\ndry sand", "right", B); t("Our screw fork, dry sand", 1, .5, "our screw fork,\ndry sand", "center", B)
for p, q, s, h in (((.133, 106), (.122, 225), "our screw fork,\nloam", "right"), ((.14, 69), (.165, 215), "our scoop, dry sand", "left")): a.annotate(s, p, q, color=B, ha=h, va="center", arrowprops=dict(arrowstyle="-", color=B, lw=.6, shrinkB=1))
a.set_xlabel("own mass of the part in the ground (kg)", color=I); a.set_ylabel("force it held (N)", color=I); a.xaxis.set_major_formatter(lambda x, _: f"{x:g}"); a.yaxis.set_major_formatter(lambda y, _: f"{y:,.0f}".replace(",", " "))
a.minorticks_off(); a.tick_params(length=2.5, color=I2, labelcolor=I)
for s in ("top", "right"): a.spines[s].set_visible(False)
for s in ("left", "bottom"): a.spines[s].set_color(I2)
for i, (mk, c, fc, s) in enumerate((("o", I, I, "measured, pulled level"), ("^", I, I, "measured, pulled up"), ("o", B, "white", "our own designs: calculated, never tested"))):
    y = 1.15e5 / 1.55 ** i; a.scatter(.0105, y, s=30, marker=mk, facecolor=fc, edgecolor=c, lw=1.1); a.text(.0122, y, s, va="center", color=I)
f.savefig(os.path.join(H, "..", "paper", "fig_anchors.pdf")); f.savefig(os.path.join(H, "..", "anchors.png"), dpi=220)
M = [r for r in R if r["state"] == "measured"]; print(len(M), "measured,", len(R) - len(M), "calculated. Force for each kg:")
for r in sorted(R, key=lambda r: -r["F"] / r["m"]): print(f"{r['F'] / r['m']:8.0f}  {r['state'][:4]}  {r['name']}")
