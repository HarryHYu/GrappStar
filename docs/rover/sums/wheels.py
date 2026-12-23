"""What do slowly turning wheels give on loose sand? Own estimate, not measured on this rover. Replaces the 40 percent rule, which is for tracks only.
A) formula: Bekker sinkage and drag, Janosi and Hanamoto shear, small smooth wheel; B) measured: a rover wheel at 35 N on three sands
(arXiv 2202.08495, figure 11, read off the plot): net pull 1.5 to 5.5 N at slip 0.2 to 0.3, 7.6 to 9.9 N at slip 0.8."""
import json, math, numpy as np
import pull as PU
from model import H
rng = np.random.default_rng(1); G0 = 9.81
def wheel(W, D, b, slip, c, phi, K, n, kc, kphi):
    """thrust and rolling drag as shares of the wheel's load"""
    k = kc / b + kphi; z = (3 * W / ((3 - n) * b * k * math.sqrt(D))) ** (2 / (2 * n + 1)); z = min(z, .45 * D)
    drag = b * k * z ** (n + 1) / (n + 1); L = D / 2 * math.acos(1 - 2 * z / D); x = slip * L / K
    return (c * b * L + W * math.tan(math.radians(phi))) * (1 - (1 - math.exp(-x)) / x) / W, drag / W, z / D
def many(N=4000, load=(22., 52.), slip=(.17, .38)):
    r = [wheel(rng.uniform(*load), rng.uniform(.07, .14), rng.uniform(.03, .06), rng.uniform(*slip), rng.uniform(0, 1000), rng.uniform(26, 34), rng.uniform(.010, .025), rng.uniform(.9, 1.1), rng.uniform(0, 2000), 10 ** rng.uniform(5.9, 6.4)) for _ in range(N)]
    r = np.array(r); q = lambda a: [round(float(v), 2) for v in np.percentile(a, (10, 50, 90))]; return dict(thrust=q(r[:, 0]), drag=q(r[:, 1]), net=q(r[:, 0] - r[:, 1]), sinks_in_part_of_diameter=q(r[:, 2]))
def need(s, d, sl, front, rear):
    """rope pull (N) straight ahead; front, rear: net push of the wheels as a share of their load (minus = drag)"""
    W = s["m"] * G0; g = PU.grav(sl) * W; t = PU.rope_dir(s, d, 0.); wb = s["xf"] - s["W"][2][0]; pf = np.array([s["xf"], 0, s["zg"]]); c, R = s["c"].copy(), PU.ROPE.copy(); c[1] = R[1] = 0; g[1] = 0; t[1] = 0
    def rest(T):
        rr = max(0., -(np.cross(c - pf, g)[1] + np.cross(R - pf, t * T)[1]) / wb); ff = -(g[2] + t[2] * T) - rr; return t[0] * T + g[0] + front * ff + rear * rr
    if rest(0) >= 0: return 0.
    a, b = 0., 2000.
    for _ in range(60):
        m = (a + b) / 2
        if rest(m) < 0: a = m
        else: b = m
    return b
if __name__ == "__main__":
    out = dict(formula_slow=many(), formula_spinning=many(slip=(.7, .9)), measured_net=dict(slip_02_03=[round(1.5 / 35, 2), round(5.5 / 35, 2)], slip_08=[round(7.6 / 35, 2), round(9.9 / 35, 2)])); print(json.dumps(out, indent=0))
    SAND, DUG = (0., -.25, .15), (-.4, -.5, -.25)           # middle, worst, best: net push of slowly turning wheels, share of the load
    print("check, freely rolling wheels 0.3:", round(need(PU.setup(5.), 4., 0, -.3, -.3)), "N (pull.py says", round(PU.need(PU.setup(5.), 4., .3, 0)), "N)")
    for mr in (3, 5, 10, 15):
        for sl in (0, 10, 20):
            s = PU.setup(mr); t = float(PU.tip(s, 4., sl=sl)[0]); f = lambda q: [round(need(s, 4., sl, p, p)) for p in q]
            out[f"{mr}_{sl}"] = r = dict(tips=round(t), two_thirds=round(2 * t / 3), dead_sand=round(need(s, 4., sl, -.3, -.3)), turning_sand=f(SAND), dead_dug=round(need(s, 4., sl, -.6, -.6)), turning_dug=f(DUG), only_rear_turning_sand=[round(need(s, 4., sl, -.3, p)) for p in SAND]); print(mr, "kg", sl, "deg", r)
    json.dump(out, open(H + "/wheels.json", "w"), indent=1)
