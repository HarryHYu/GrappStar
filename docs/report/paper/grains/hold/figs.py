"""figures of RESULT.md out of runs/*.csv"""
import os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import importlib.util as iu; _s = iu.spec_from_file_location("sm", "sum.py"); _m = iu.module_from_spec(_s); _s.loader.exec_module(_m); one = _m.one
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False}); A = (35, 45, 50, 70); UP = (0, 5, 20, 30); C = {35: "#7fb2e5", 45: "#3d87c9", 50: "#d1495b", 70: "#1d3f66"}
def T(n, k=15):
    r = np.genfromtxt(f"runs/{n}.csv", delimiter=",", names=True); v = np.convolve(r["rope_N"], np.ones(2*k+1)/(2*k+1), "valid"); return r["way_mm"][k:-k], v
def h(n): return one(f"runs/{n}.csv")["high3"] if os.path.exists(f"runs/{n}.log") else np.nan
f, ax = plt.subplots(2, 2, figsize=(11, 7.4), dpi=90, layout="constrained", sharex=True)
for i, (s, t, o, lo, hi) in enumerate((("moist", "Moist soil, 5 kPa", 38, 20, 60), ("sand", "Dry sand, medium", 6, 3, 14))):
    for j, (p, q) in enumerate(((100, "drills fully in"), (50, "drills half in"))):
        a = ax[i, j]
        for an in A:
            q3 = [T(f"{s}_a{an}_p{p}_r5_s{k}") for k in (1, 2, 3) if os.path.exists(f"runs/{s}_a{an}_p{p}_r5_s{k}.log")]; n = min(len(x) for x, _ in q3); Y = np.array([y[:n] for _, y in q3]); a.plot(q3[0][0][:n], Y.mean(0), c=C[an], lw=2, label=f"{an}°")
            if len(q3) > 1: a.fill_between(q3[0][0][:n], Y.min(0), Y.max(0), color=C[an], alpha=.16, lw=0)
        if p == 100: a.axhspan(lo, hi, color="#999", alpha=.13, lw=0); a.axhline(o, c="#777", ls="--", lw=1); a.text(25.8, o, "our own sum, 50°", ha="right", va="bottom", color="#555", fontsize=9)
        a.set(title=f"{t}, {q}", ylim=(0, None), xlim=(0, 26), ylabel="pull in the rope (N)" if j == 0 else "", xlabel="way of the rope (mm)" if i else ""); a.legend(title="drill angle", fontsize=9, title_fontsize=9, frameon=False, loc="upper left" if (i, j) == (0, 0) else "best")
f.suptitle("Pull against way, rope 5° upward, simulated. Shaded: lowest to highest of three soil fillings"); f.savefig("out/force_way.png"); plt.close(f)
f, ax = plt.subplots(2, 2, figsize=(10, 7), dpi=90, layout="constrained")
for i, (s, t) in enumerate((("moist", "Moist soil"), ("sand", "Dry sand"))):
    for j, (p, q) in enumerate(((100, "fully in"), (50, "half in"))):
        a = ax[i, j]; M = np.array([[h(f"{s}_a{an}_p{p}_r{u}_s1") for u in UP] for an in A]); a.imshow(M, cmap="YlGnBu", aspect="auto", vmin=0, vmax=np.nanmax(M) * 1.25, origin="lower")
        for y in range(4):
            for x in range(4): a.text(x, y, "" if np.isnan(M[y, x]) else (f"{M[y, x]:.0f}" if s == "moist" else f"{M[y, x]:.1f}"), ha="center", va="center", color="w" if M[y, x] > .72 * np.nanmax(M) * 1.25 else "k", fontsize=12)
        a.set(title=f"{t}, {q}", xticks=range(4), xticklabels=[f"{u}°" for u in UP], yticks=range(4), yticklabels=[f"{an}°" for an in A], xlabel="rope above the ground" if i else "", ylabel="drill angle" if j == 0 else ""); a.spines[:].set_visible(False); a.tick_params(length=0)
f.suptitle("Highest pull in N, simulated, one soil filling per number"); f.savefig("out/angles.png"); plt.close(f)
R = [("Dart as it is", ""), ("Body can not tip", "_lock"), ("Body can not tip and\ndoes not touch the ground", "_lock_nobody"), ("Dart weighs 1 kg", "_m1000"), ("Rope 5 mm above the ground,\nnot 18 mm", "_ropez5"), ("Drills turn inward, 100 a minute", "_rpm-100"), ("Drills turn inward, 400 a minute", "_rpm-400"), ("Drills turn outward, 100 a minute", "_rpm100"), ("Drills turn outward, 400 a minute", "_rpm400")]
f, ax = plt.subplots(1, 2, figsize=(11, 4.6), dpi=90, layout="constrained", sharey=True)
for a, s, t in zip(ax, ("moist", "sand"), ("Moist soil", "Dry sand")):
    v = [h(f"{s}_a50_p100_r5" + (e or "_s1")) for _, e in R]; a.barh(range(len(R)), v, color=["#d1495b"] + ["#3d87c9"] * (len(R) - 1)); a.set_ylim(len(R) - .5, -.5); a.set_yticks(range(len(R)), [r[0] for r in R]); a.axvline(v[0], c="#777", ls="--", lw=1); a.set(title=t, xlabel="highest pull (N)", xlim=(0, np.nanmax(v) * 1.15)); a.tick_params(axis="y", length=0)
    for i, q in enumerate(v): a.text(q, i, f" {q:.0f}" if s == "moist" else f" {q:.1f}", va="center")
f.suptitle("What helps and what does not: drills 50°, fully in, rope 5° upward, simulated"); f.savefig("out/what_helps.png"); plt.close(f)
