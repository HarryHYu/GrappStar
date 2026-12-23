"""After the rear wheels lift: how much rope and how many seconds until the rover falls on its nose; and what the pull does meanwhile."""
import math, json, numpy as np
import pull as PU
from model import H
v = 50.0      # mm/s, winch under load (power.py: 4.5 to 5.4 cm/s)
out = {}
for mr, wb in ((3, 300.), (5, 200.), (5, 300.), (5, 400.), (10, 300.), (15, 300.)):
    s = PU.setup(mr, wb=wb); a, hc = s["xf"] - s["c"][0], s["c"][2] - s["zg"]; n0 = np.array([s["over"], s["h"]]); far = np.array([4000. + s["over"], 20.])
    def at(q):
        c, k = math.cos(q), math.sin(q); n = np.array([n0[0] * c + n0[1] * k, n0[1] * c - n0[0] * k]); g = -a * c + hc * k; d = far - n; L = np.linalg.norm(d); d = d / L
        lev = n[1] * d[0] - n[0] * d[1]; return s["m"] * 9.81 * (-g) / lev, L, n
    qe = math.atan2(a, hc); L0 = at(0)[1]; r = {}
    for deg in (0, 5, 10, 20): T, L, n = at(math.radians(deg)); r[deg] = (round(T, 1), round(L0 - L), round(wb * math.sin(math.radians(deg))))
    rope = L0 - at(qe)[1]; out[f"{mr}_{wb:.0f}"] = dict(falls_at_deg=round(math.degrees(qe)), rope_mm=round(rope), s=round(rope / v, 1), steps=r)
    print(f"rover {mr} kg wheel base {wb:.0f}: falls over by itself at {math.degrees(qe):.0f} deg, after {rope:.0f} mm of rope = {rope/v:.1f} s;  deg: (pull N, rope mm, rear wheels up mm)", r)
json.dump(out, open(H + "/tipover.json", "w"), indent=1)
