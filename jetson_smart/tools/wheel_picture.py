"""pictures/8_which_wheel.png: measured wheels, the rule, and our wheels.   python tools/wheel_picture.py   (needs matplotlib)"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, HERE)
from smart_rover.sim.which_wheel import MEASURED, fit, load, shape  # noqa: E402

c, _ = fit()
f, a = plt.subplots(figsize=(10.5, 4.8))
x = np.linspace(.15, 5.1, 300)
for r, col, name in ((0, "#7a7a7a", "smooth"), (.03, "#2a78d6", "low ribs"), (.10, "#0b8a4a", "high ribs")):
    y = np.dot(shape(r), c[:3]) - c[3] * np.log(x)
    end = {0: 1.45, .03: 5.0, .10: .6}[r]                                      # so far others have measured
    a.plot(x[x <= end], y[x <= end], color=col, lw=2.4)
    a.plot(x[x >= end], y[x >= end], color=col, lw=2, ls=(0, (4, 3)))
    a.text(5.16, y[-1], name, color=col, va="center", fontsize=11)
for _, D, b, h, N, p in MEASURED:
    col = "#7a7a7a" if h == 0 else "#0b8a4a" if h / D > .06 else "#2a78d6"
    a.plot(load(D, b, N), p, "o", ms=9, color=col, mec="white", mew=1.5, zorder=3)
a.axhline(0, color="#333", lw=1)
a.text(1.6, -.085, "Below 0 it can't even drive on the level", fontsize=10, color="#333")
for name, D, b in (("15 cm high\n5 cm wide", 150, 50), ("9.5 cm high\n5 cm wide", 95, 50), ("9.5 cm high\n1.4 cm wide\n(printed cart)", 95, 14)):
    n = load(D, b, 3 * 9.81 / 4)
    a.axvline(n, color="#d9822b", lw=1.2, zorder=0)
    a.text(n + .04, .58, name, color="#a85d10", fontsize=10, va="top")
a.set_xlim(.1, 5.8)
a.set_ylim(-.12, .6)
a.set_xlabel("load: weight on the wheel, divided by width x height x height (and the weight of sand)", color="#444")
a.set_ylabel("push, share of the weight", color="#444")
a.set_title("Dots: measured by others in dry sand. Lines: our rule, dashed where nobody measured. Orange: a 3 kg rover", loc="left", fontsize=11)
a.grid(color="#ececec")
a.set_axisbelow(True)
for s in a.spines.values():
    s.set_visible(False)
f.tight_layout()
f.savefig(os.path.join(HERE, "pictures", "8_which_wheel.png"), dpi=130)
