"""Table "may pull" in 5.3b: smaller of two thirds of the tipping pull and 30 N (80 percent of 38 N); battery over the rear wheels, dart 4 m."""
import io, contextlib, json, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import better as B
import pull as PU
from wheels import need
from model import H
out = {}
V = {"middle": {}, "9 cm back": dict(front=90.), "sticks": dict(stick=200.)}
for mr in (3., 5., 10.):
    for sl in (0, 10):
        r = {}
        for k, kw in V.items():
            s = B.state(mr, **kw); t = B.tip(s, 4., sl); r[k] = dict(tips=round(t, 1), may=round(min(2 * t / 3, 30.4), 1), needs=[round(need(s, 4., sl, p, p)) for p in (0., .15, -.25)], dug=[round(need(s, 4., sl, p, p)) for p in (-.4, -.25, -.5)])
        out[f"{mr:.0f}_{sl}"] = r; print(mr, sl, r)
s = PU.setup(5.); W = s["m"] * 9.81; wb = s["xf"] - s["W"][2][0]; g = PU.grav(0) * W; t = PU.rope_dir(s, 4., 0.); pf = np.array([s["xf"], 0, s["zg"]]); c, R = s["c"].copy(), PU.ROPE.copy(); c[1] = R[1] = 0; g[1] = t[1] = 0
print("rear axle load:", {T: round(float(-(np.cross(c - pf, g)[1] + np.cross(R - pf, t * T)[1]) / wb), 1) for T in (0, 15, 25, 27)})
json.dump(out, open(H + "/maypull.json", "w"), indent=1)
