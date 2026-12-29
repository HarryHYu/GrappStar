"""Collects the runs of both methods: second_method.csv and the four figures. Every number is SIMULATED or CALCULATED, none is measured on the dart."""
import json, os, csv, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#888", "text.color": "#222", "axes.labelcolor": "#222"})
ALL = json.load(open("runs.json")) if os.path.exists("runs.json") else {}
def load(n):
    """a fresh run in out/ wins, otherwise the stored one"""
    try: return json.loads(open(f"out/{n}.json").read().strip().splitlines()[-1])
    except Exception: return ALL.get(n)
def hold(q, a=3, b=14):
    """the hold: largest mean over 3 mm of way, between 3 and 14 mm (the first 3 mm are left out: dart settling)"""
    p = np.array(q["per_mm"][a:b]); return float(max(p[i:i + 3].mean() for i in range(len(p) - 2)))
def rft():
    R = {}
    for r in csv.DictReader(open("rft_hold.csv")): R.setdefault((r["soil"], int(r["rope_deg"])), {})[float(r["scale"])] = float(r["hold_N_soil_filled_thread"])
    return R
SO = [("dry loose sand", "loose", (3, 4, 5), 0), ("dry firm sand", "firm", (5, 6, 8), .15), ("damp sand", "damp", (10, 14, 19), 1.25), ("dug bed", "bed", (12, 17, 23), 2), ("settled moist loam", "loam", (26, 38, 53), 5)]   # old sums: kedge/soil/SOIL_CHECK.md 3.4
SEC = dict(loose=(7, 8, 9), firm=None, damp=(10, 15, 41), bed=(12, 28, 74), loam=(23, 67, 179))                                                              # second old sum at 60 mm: hold.txt
if __name__ == "__main__":
    R = rft(); rows = []
    for nm, k, old, c in SO:
        r = R[(nm, 6)]; s = sorted(q for q in r if q < 1); q = load(f"dart_{k}_r6"); m = hold(q) if q else float("nan"); rows.append((nm, c, [r[x] for x in s], r[1.0], m, old)); print(f"{nm:20s} RFT scaled {r[s[0]]:.1f} / {r[s[1]]:.1f} / {r[s[2]]:.1f}, raw {r[1.0]:.0f} | soil program {m:.1f} | old {old}")
    print("\nrope angle, soil program:"); 
    for k in ("loose", "damp", "loam"): print(" ", k, {a: round(hold(q), 1) for a in (0, 6, 15, 30) if (q := load(f"dart_{k}_r{a}"))})
    print("\nchecks:"); 
    for n in sorted(k for k in ALL if k.startswith(("chk", "wet", "c_", "ring"))):
        q = load(n)
        if q: print("  %-18s c %.2f phi %.0f dx %.0f mu %.2f v %.2f: %.1f N" % (n, q["c"], q["phi"], q["dx"], q["mu"], q["v"], hold(q)))
    for n in ("lug_10", "lug_20", "lug_30", "lug_40", "chi_90_fine", "chi_60", "chi_45"):
        q = load(n)
        if q: print("  %-18s at 2 to 5 mm %.2f, end %.2f N" % (n, np.mean(q["per_mm"][2:5]), np.mean(q["per_mm"][-3:])))
    with open("second_method.csv", "w") as f:
        w = csv.writer(f); w.writerow("ground,c_kPa,force_theory_low_N,force_theory_middle_N,force_theory_high_N,force_theory_unscaled_N,soil_program_N,old_sum_10pct_N,old_sum_middle_N,old_sum_90pct_N,all_simulated_or_calculated".split(","))
        for nm, c, s, raw, m, old in rows: w.writerow([nm, c, *[int(q * 10) / 10 for q in s], int(raw * 10) / 10, int(m * 10) / 10, *old, "yes"])
    # 1: the methods side by side
    fig, ax = plt.subplots(figsize=(7.6, 4.4)); 
    for i, (nm, c, s, raw, m, old) in enumerate(rows):
        y = len(rows) - 1 - i; ax.plot([old[0], old[2]], [y + .24] * 2, color="#999", lw=3, solid_capstyle="round"); ax.plot(old[1], y + .24, "s", ms=8, color="#999", mec="w"); ax.plot(m, y, "o", ms=10, color="#111", mec="w"); ax.plot([s[0], s[2]], [y - .24] * 2, color="#2a78d6", lw=3, ls=(0, (2, 1.2))); ax.plot(s[1], y - .24, "^", ms=9, color="#2a78d6", mec="w")
        ax.text(m * 1.09, y, f"{int(m)}", va="center", fontsize=9, weight="bold"); ax.text(old[2] * 1.06, y + .24, f"{old[1]}", va="center", fontsize=8.5, color="#555"); ax.text(s[2] * 1.06, y - .24, f"{int(s[1])}", va="center", fontsize=8.5, color="#555")
    ax.set_xscale("log"); ax.set_xlim(2, 120); ax.set_xticks([2, 5, 10, 20, 50, 100]); ax.set_xticklabels(["2", "5", "10", "20", "50", "100"]); ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1]); ax.grid(axis="x", color="#e5e5e5", lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0); ax.set_xlabel("simulated or calculated hold in N, drills all the way in, rope 6 degrees up (log scale)")
    h = [plt.Line2D([], [], color="#999", marker="s", lw=3, label="old sum: middle, 8 of 10 soils"), plt.Line2D([], [], color="#111", marker="o", ls="", ms=9, label="soil program (b)"), plt.Line2D([], [], color="#2a78d6", marker="^", lw=3, ls=(0, (2, 1.2)), label="force theory (a), scaled: low, middle, high")]
    ax.legend(handles=h, frameon=False, fontsize=8.5, loc="upper right"); fig.tight_layout(); fig.savefig("compare.png", dpi=130); plt.close(fig)
    # 2: force along the way; right: the same loam, started with the drills only part of the way in, tail up
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.7), sharey=True); A = [("dart_loam_r6", "moist loam", "-", "#111"), ("dart_bed_r6", "dug bed", "--", "#333"), ("dart_damp_r6", "damp sand", "-.", "#555"), ("dart_firm_r6", "dry firm sand", (0, (1, 1)), "#777"), ("dart_loose_r6", "dry loose sand", "-", "#999")]
    Q = [("dart_loam_r6", "46 mm deep", "-", "#111"), ("tilt5_loam", "38 mm", "--", "#2a78d6"), ("tilt10_loam", "29 mm", "-.", "#555"), ("tilt16_loam", "18 mm", (0, (1, 1)), "#111")]
    for ax, L, xm, gap in ((axs[0], A, 21, 2.3), (axs[1], Q, 52, 2.3)):
        ends = []
        for n, nm, ls, col in L:
            q = load(n)
            if not q: continue
            p = np.array(q["per_mm"]); p = np.convolve(np.r_[p[0], p, p[-1]], np.ones(3) / 3, "valid"); ax.plot(np.arange(len(p)) + .5, p, ls=ls, color=col, lw=2); ends.append([p[-1], nm, len(p)])
        ends.sort(); y = -9
        for e, nm, x in ends: y = max(e, y + gap); ax.text(x + .3, y, nm, va="center", fontsize=8.5)
        ax.set_xlim(0, xm); ax.set_ylim(0); ax.grid(axis="y", color="#e5e5e5", lw=.8); ax.set_xlabel("way of the rope end in mm")
    axs[0].set_title("drills all the way in", fontsize=10, loc="left"); axs[1].set_title("moist loam, tips this deep at the start", fontsize=10, loc="left"); axs[0].set_ylabel("simulated pull in N"); fig.tight_layout(); fig.savefig("pull_way.png", dpi=130); plt.close(fig)
    # 3: map
    pts = sorted([(q["c"], hold(q)) for n in ("c_0.4", "c_1", "c_2.5", "dart_loam_r6", "c_8", "c_12", "c_20") if (q := load(n))]); print("\nhold against cohesion, phi 30, 16 kN/m3:", [(a, round(b, 1)) for a, b in pts])
    if len(pts) > 4:
        cx = np.array([.5, 1, 2, 3, 4, 5, 6]); my = [("dry summer\n(x 3.3, guessed)", 3.3), ("some dry days\n(x 1.1)", 1.1), ("moist\n(x 1)", 1.0), ("after long rain\n(x 0.65)", .65)]
        F = lambda c: np.interp(c, *zip(*pts)); Z = np.array([[F(c * f) for c in cx] for _, f in my]); cm = LinearSegmentedColormap.from_list("b", ["#f2f7fd", "#9ec5f4", "#3987e5", "#184f95", "#0d2a52"])
        fig, ax = plt.subplots(figsize=(7.6, 3.7)); im = ax.imshow(Z, origin="lower", cmap=cm, aspect="auto", vmin=0, vmax=max(80, Z.max()))
        for i, (_, f) in enumerate(my):
            for j, c in enumerate(cx):
                ax.text(j, i, f"{int(Z[i, j])}", ha="center", va="center", color="w" if Z[i, j] > .42 * im.get_clim()[1] else "#111", weight="bold")
                if c * f > 7.5: ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fill=False, hatch="//", ec="#bbb", lw=0))
        ax.set_xticks(range(len(cx))); ax.set_xticklabels([f"{c:g}" for c in cx]); ax.set_yticks(range(len(my))); ax.set_yticklabels([a for a, _ in my], fontsize=9); ax.set_xlabel("strength of the soil when moist: cohesion in kPa (friction angle 30 degrees)"); ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
        cb = fig.colorbar(im, ax=ax, pad=.02); cb.set_label("simulated hold in N"); cb.outline.set_visible(False); fig.text(.01, .012, "Striped: motor stops first (force theory). All cells: drills set all the way into unhurt soil. Not for clean sand.", fontsize=8, color="#444"); fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig("map.png", dpi=130); plt.close(fig)
        with open("map.csv", "w") as f: w = csv.writer(f); w.writerow(["moisture", "factor_on_cohesion"] + [f"c_moist_{c:g}_kPa" for c in cx]); [w.writerow([a.split("\n")[0], f_, *[int(q * 10) / 10 for q in z]]) for (a, f_), z in zip(my, Z)]
    # 4: drilling in
    D = list(csv.DictReader(open("rft_drill.csv"))); fig, ax = plt.subplots(figsize=(7.2, 3.6)); y0 = -9
    for nm, h, mk, col, ls in (("settled moist loam", "0.9", "s", "#111", "-"), ("settled moist loam", "0.6", "^", "#111", "--"), ("settled moist loam", "0.4", "D", "#555", "-."), ("dug bed", "0.3", "o", "#2a78d6", "-")):
        q = [r for r in D if r["soil"] == nm and r["hardness_MPa"] == h and r["push_N"] == "0.46"]; x = [float(r["angle_deg"]) for r in q]; y = [float(r["thread_grips_mm_along_drill"]) for r in q]; ax.plot(x, y, marker=mk, ms=7, mec="w", color=col, lw=2, ls=ls); ax.text(92, y[-1], f"{nm}, {h} MPa", va="center", fontsize=9)
    ax.set_xlim(25, 122); ax.set_ylim(0, 66); ax.set_yticks([0, 20, 40, 60]); ax.set_xticks([27, 40, 50, 60, 75, 90]); ax.grid(axis="y", color="#e5e5e5", lw=.8); ax.set_xlabel("drill against the ground in degrees"); ax.set_ylabel("simulated way in, mm along the drill\n(60 = all in)"); ax.set_title("Kindest case: the thread grips from the first millimetre, then the motor's limit stops it", fontsize=9.5, loc="left"); fig.tight_layout(); fig.savefig("drill_in.png", dpi=130)
