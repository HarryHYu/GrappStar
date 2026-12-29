"""One drill at 50 degrees: method (a) and the old sum (kedge/soil/stick.py, as in docs/next_version/drill_bite/pull_there). Writes one_a_old.json"""
import sys, os, json, math; import numpy as np; from rft import *; from runs_one import G
ROOT = os.environ.get("GS_REPO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."); sys.path.insert(0, os.path.join(ROOT, "kedge", "soil")); from stick import press
H = drill("hull"); prof = np.array(json.load(open(os.path.join(ROOT, "kedge/soil/geom.json")))["profile_from_tip__crest_r__core_r"]); S50 = math.sin(math.radians(50))
def a_hold(so, L):
    """the drill in balance: cord at the ground, level; unknown: direction of the way, turning, pull"""
    th = 50; X0 = (.08, 0.0); r = (.10263 - L) ; piv = (.08 - r * math.cos(math.radians(th)), r * S50); best = []
    def f(u):
        F = np.array(wrench(H, so, (math.cos(u[0]) * math.cos(u[1]), math.sin(u[0]) * math.cos(u[1]), math.sin(u[1]) / .03), X0, th, piv)) / 2; return [F[0] + 10 * u[2], F[1] - .06, F[2] / .02]
    for a in (-.3, .1, .4, .8, 1.1, 1.4):
        for b in (.05, .2, .5, .8, 1.3):
            for t in (.05, .3, 1):
                q = least_squares(f, (a, b, t), x_scale=(.3, .3, .3), max_nfev=60)
                if max(abs(np.array(q.fun))) < .03 * max(.3, 10 * abs(q.x[2])) and q.x[2] > 0: best.append(q.x[2] * 10)
    return min(best) if best else float("nan")
def old(so, L, top, n=60):
    """short stick that may turn over: pull() of pull_there/pull.py with 50 instead of 45 degrees; so: c Pa, phi, g N/m3"""
    h = L * S50 - top
    if h < .001: return 0.
    z = (np.arange(n) + .5) * h / n; w = lambda q: float(2e-3 * np.interp((L - q / S50) * 1e3, prof[:, 0], prof[:, 1])); e = .006 + top
    p = np.array([press(a, w(a + top), so["c"], so["phi"], so["rho"] * g, "hansen") for a in z]) * h / n * 1.1 * .85 * (1.2 if so["c"] < 400 else 1); P = np.r_[0, np.cumsum(p)]; M = np.r_[0, np.cumsum(p * (z + e))]; i = int(np.searchsorted(M, M[-1] / 2)); return max(0., 2 * P[i] - P[-1])
if __name__ == "__main__":
    R = {}
    for nm, V in G.items():
        k = (.17, .30, .55) if "dry" in nm else (.17, .25, .35)
        for L in (30, 40, 50, 60):
            q = [S(*v) for v in V]; R[f"{nm}|{L}"] = dict(a=[a_hold(dict(s, k=kk), L / 1e3) for s, kk in zip(q, k)], old=[old(q[0], L / 1e3, .02), old(q[1], L / 1e3, .01), old(q[2], L / 1e3, 0)]); print(nm, L, "a", [round(float(x), 2) for x in R[f"{nm}|{L}"]["a"]], "old", [round(float(x), 2) for x in R[f"{nm}|{L}"]["old"]], flush=True)
    json.dump(R, open("one_a_old.json", "w"), default=float)
