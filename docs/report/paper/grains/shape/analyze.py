"""results.csv and the figures from the run files. python analyze.py RUNFOLDER"""
import sys, glob, csv, re, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import drill as D
run = sys.argv[1]; R = {os.path.basename(f)[:-6]: next(csv.DictReader(open(f))) for f in sorted(glob.glob(run + "/out/*_r.csv"))}
keys = list(next(iter(R.values())).keys()); shape_keys = ["pitch", "D", "core", "starts", "taper", "tipD", "tip_len", "crest", "root"]
def split(n):
    m = re.match(r"(.+?)_(b\d|fine\d*|dry\d*|hard\d*)$", n); return (m[1], m[2]) if m else (n, "b1")
with open(HERE + "/results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["run", "shape", "soil"] + shape_keys + keys)
    for n, r in R.items():
        s, soil = split(n); p = D.params(s)
        if soil.startswith("fine"): r["dfine"] = "0.0014"      # the grain size is set by the soil bed, the drill run does not know it
        w.writerow([n, s, soil] + [p[k] for k in shape_keys] + [r[k] for k in keys])
def runs(s, soils=("b1", "b2", "b3")): return [R[f"{s}_{b}"] for b in soils if f"{s}_{b}" in R]
shapes = sorted({split(n)[0] for n in R if split(n)[1][0] == "b"}, key=lambda s: np.mean([float(r["turns_end"]) for r in runs(s)]))
def bars(key, label, name, scale=1.0):
    fig, ax = plt.subplots(figsize=(8, 0.33 * len(shapes) + 1.2))
    for i, s in enumerate(shapes):
        v = [float(r[key]) * scale for r in runs(s)]; ax.barh(i, np.mean(v), color="#e8892f" if s == "today" else "#4a7db5", alpha=0.75); ax.plot(v, [i] * len(v), "k.", ms=5)
    ax.set_yticks(range(len(shapes)), shapes); ax.invert_yaxis(); ax.set_xlabel(label); ax.set_title("SIMULATED, not measured. Dots: each soil bed", fontsize=9); ax.grid(axis="x", alpha=0.3); fig.tight_layout(); fig.savefig(f"{HERE}/{name}", dpi=110); plt.close(fig)
bars("turns_end", "turns until the point is 45 mm in along the drill (less is better), 1.3 N push", "fig1_turns.png")
bars("hold_peak_N", "largest horizontal pull in the first 7 mm, one drill, N (more is better)", "fig2_hold.png")
fig, ax = plt.subplots(figsize=(8, 4.2))
for s, c in (("today", "#e8892f"), ("P3_d18_p20", "#1f5f99"), ("P4_d20_p20", "#7ab0d8"), ("P2_d18_p16", "#4c9a52")):
    t = [q for q in csv.reader(open(f"{run}/out/{s}_b1_t.csv")) if q[0] == "in"]; ax.plot([float(q[2]) for q in t], [float(q[3]) for q in t], label=s, color=c, lw=2.2 if s in ("today", "P3_d18_p20") else 1.3)
ax.set_xlabel("turns of the motor"); ax.set_ylabel("depth along the drill, mm"); ax.legend(fontsize=8); ax.grid(alpha=0.3); ax.set_title("SIMULATED (soil bed 1, 1.3 N push)", fontsize=9); fig.tight_layout(); fig.savefig(HERE + "/fig3_depth.png", dpi=100); plt.close(fig)
for s in shapes:
    rs = runs(s); g = lambda k, m=1: [float(r[k]) * m for r in rs]
    print(f"{s:14s} turns {np.mean(g('turns_end')):.2f} {['%.2f' % v for v in g('turns_end')]}  d@1 {np.mean(g('depth_1turn_mm')):.1f}  hold {np.mean(g('hold_peak_N')):.2f} {['%.2f' % v for v in g('hold_peak_N')]}  torque peak {np.mean(g('torque_peak_Nm', 1000)):.1f}")
