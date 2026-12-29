"""reads the json files of scale_grains.py -> results.csv, shear.csv, exponents.txt, figures fig1 to fig4. All simulated."""
import json, glob, math, csv, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = {f[:-5]: json.load(open(f)) for f in glob.glob("*.json")}
P = {k: o for k, o in R.items() if "peak_N" in o and k not in ("t6a", "XX", "test_moon")}; S = {k: o for k, o in R.items() if "tau_peak" in o and k != "s0" and k[0] not in "ab"}
STICK = lambda o: math.pi * o["gamma"] / (o["d"] / 1000)                          # pull of one contact / grain diameter^2 (Pa), as in film/spirit
def soil(k, o): return "medium" if o["pack"][0] in "MN" else "loose" if o["pack"][0] == "L" else "dense"
cols = ["name", "soil", "whole_dart_free", "size", "gravity", "stick_k_Pa", "grain_mm", "grains", "way_mm", "speed_m_s", "peak_N", "peak_at_mm", "late_N", "late_sd_N", "peak_over_weight", "solid_share", "friction", "rolling", "friction_on_plastic", "friction_while_settling", "E_Pa", "dt_s", "steps", "seconds"]
with open("results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for k, o in sorted(P.items(), key=lambda q: (soil(*q), -int(q[1].get("free", 0)), q[1]["g"], q[1]["size"], q[1]["gamma"])):
        w.writerow([k, soil(k, o), int(o.get("free", 0)), o["size"], o["g"], round(STICK(o)), round(o["d"], 2), o["n"], round(o["way"] * o["size"], 1), o["v"], round(o["peak_N"], 3), round(o["peak_way_mm"], 1), round(o["late_N"], 3), round(o["late_sd"], 3), round(o["peak_N"] / (o["bulk"] * o["g"] * o["depth_m"] ** 3), 2), round(o["solid"], 4), o["mu"], o["roll"], o["mus"], o["packmu"], o["E"], "%.3g" % o["dt"], o["steps"], o["seconds"]])
with open("shear.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["name", "pack", "stick_k_Pa", "pressure_Pa", "peak_Pa", "late_Pa", "plate_rises_grains", "friction", "rolling", "grains"])
    for k, o in sorted(S.items(), key=lambda q: (q[1]["pack"], q[1]["gamma"], q[1]["p"])): w.writerow([k, o["pack"], round(STICK(o)), o["p"], round(o["tau_peak"]), round(o["tau_late"]), round(o["rise"], 2), o["mu"], o["roll"], o["n"]])
out = []; say = lambda s: (print(s), out.append(s))
def power(names, x):
    n = [k for k in names if k in P]; r = []
    if len({P[k][x] for k in n}) < 2: return None
    X = np.log([P[k][x] for k in n]); 
    for q in ("peak_N", "late_N"):
        Y = np.log([P[k][q] for k in n]); m, b = np.polyfit(X, Y, 1); s = math.sqrt(((Y - m * X - b) ** 2).sum() / max(1, len(X) - 2) / ((X - X.mean()) ** 2).sum()) if len(X) > 2 else float("nan"); r.append((m, s))
    return n, r
def show(t, names, x):
    q = power(names, x)
    if q: say(f"{t}: peak {q[1][0][0]:.2f} +- {q[1][0][1]:.2f}, late {q[1][1][0]:.2f} +- {q[1][1][1]:.2f}   from " + ", ".join(f"{P[k][x]:g}: {P[k]['peak_N']:.3g} N" for k in sorted(q[0], key=lambda k: P[k][x])))
def pick(free, stick, soil_, x, g=None, size=None):
    return [k for k, o in P.items() if int(o.get("free", 0)) == free and soil(k, o) == soil_ and (abs(STICK(o) - stick) < 0.05 * stick + 1) and (g is None or o["g"] == g) and (size is None or o["size"] == size) and k[0] not in "VKU" and "light" not in k]
say("Hold grows with gravity to the power (dense grains):")
for st in sorted({round(STICK(o), -2) for o in P.values() if o["g"] < 9}):
    for fr in (1, 0): show(f"  k {st:.0f} Pa, {'whole dart' if fr else 'pair held straight'}", pick(fr, st, "dense", "g", size=1.0), "g")
say("Hold grows with size to the power (Earth):")
for so in ("dense", "medium"):
    for st in sorted({round(STICK(o), -2) for o in P.values() if o["size"] > 1}):
        for fr in (1, 0): show(f"  {so}, k {st:.0f} Pa, {'whole dart' if fr else 'pair held straight'}", pick(fr, st, so, "size", g=9.81), "size")
say("Hold grows with size to the power (Moon):"); show("  medium, k 1500 Pa, whole dart", pick(1, 1482, "medium", "size", g=1.62), "size")
say("Hold grows with gravity to the power (medium grains):"); [show(f"  k {st} Pa, whole dart", pick(1, st, "medium", "g", size=1.0), "g") for st in (0, 1482)]
open("exponents.txt", "w").write("\n".join(out) + "\n")
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
C = ["#2a6f97", "#d1793a", "#5b8c5a", "#8a5a99", "#444"]
def mean_by(names, x, q="peak_N"): d = {}; [d.setdefault(P[k][x], []).append(P[k][q]) for k in names]; X = sorted(d); return X, [np.mean(d[i]) for i in X], d
f, a = plt.subplots(figsize=(6.4, 4.2)); G = 0
for st, lab in ((0, "dry, clean grains"), (474, "a little sticky (0.1 to 0.3 kPa)"), (1482, "sticky like Moon dust (0.4 to 1 kPa)"), (2964, "stickier (0.6 to 1.7 kPa)")):
    n = pick(1, st, "dense", "g", size=1.0)
    if len({P[k]["g"] for k in n}) > 1: X, Y, d = mean_by(n, "g"); a.plot(X, Y, "-", c=C[G], label=lab); [a.plot([x] * len(d[x]), d[x], "o", c=C[G], ms=5) for x in X]; G += 1
a.set(xscale="log", yscale="log", xlabel="gravity (m/s²)", ylabel="best pull of the rope (N)", title="The same dart on Moon, Mars and Earth (simulated)"); a.set_xticks([1.62, 3.71, 9.81], ["Moon 1.62", "Mars 3.71", "Earth 9.81"]); a.minorticks_off(); a.set_yticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"]); a.legend(fontsize=8); f.tight_layout(); f.savefig("fig1_gravity.png", dpi=130)
f, a = plt.subplots(figsize=(6.4, 4.2)); G = 0
for so, st, lab in (("medium", 9010, "garden soil, settled and moist (3 to 5 kPa)"), ("medium", 5000, "softer garden soil"), ("medium", 15000, "firmer garden soil"), ("dense", 11855, "sticky and densely packed"), ("dense", 0, "dry, dense"), ("medium", 0, "dry, medium")):
    n = pick(1, st, so, "size", g=9.81)
    if len({P[k]["size"] for k in n}) > 1: X, Y, d = mean_by(n, "size"); a.plot(X, np.array(Y) / 9.81, "o-" if "dry" not in lab else "o--", c=(C + ["#999"])[G], label=lab, ms=4); G += 1
a.plot([1, 2.5, 4], [2.7, 19, 53], "k^:", label="our own sums, garden soil"); a.fill_between([1, 2, 2.5, 3, 4], [1.6, 7, 11, 17, 32], [3.9, 17, 26, 39, 72], color="k", alpha=.08)
a.set(xscale="log", yscale="log", xlabel="as long as today's dart", ylabel="best pull of the rope (kg)", title="Bigger darts on Earth (simulated)"); a.set_xticks([1, 1.5, 2.5, 4], ["1", "1.5", "2.5", "4"]); a.set_yticks([.5, 1, 2, 5, 10, 20, 50, 100], ["0.5", "1", "2", "5", "10", "20", "50", "100"]); a.minorticks_off(); a.legend(fontsize=7.5); f.tight_layout(); f.savefig("fig2_size.png", dpi=130)
f, ax = plt.subplots(1, 2, figsize=(8.6, 3.6))
for k, lab, c in (("P5a", "pair held straight", C[4]), ("F5a", "whole dart, free", C[1])):
    if k in P: q = np.genfromtxt(k + ".csv", delimiter=",", skip_header=1); s = np.convolve(q[:, 1], np.ones(5) / 5, "same"); ax[0].plot(q[2:-2, 0], s[2:-2], c=c, label=lab)
for k, lab, c in (("P5_10", "pair held straight", C[4]), ("F5_10w", "whole dart, free", C[1])):
    if k in P: q = np.genfromtxt(k + ".csv", delimiter=",", skip_header=1); s = np.convolve(q[:, 1], np.ones(5) / 5, "same"); ax[1].plot(q[2:-2, 0], s[2:-2], c=c, label=lab)
ax[0].set(title="Dry grains", xlabel="way of the pull (mm)", ylabel="pull (N)"); ax[1].set(title="Sticky grains (1.2 to 3 kPa)", xlabel="way of the pull (mm)"); [z.legend(fontsize=8) for z in ax]; f.suptitle("A free dart rides up and holds far less (Earth, simulated)", fontsize=11); f.tight_layout(); f.savefig("fig3_free_or_held.png", dpi=130)
