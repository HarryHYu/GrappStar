"""How warm does the plain motor plate get, from the motor through the black cover, and from the shaft that rubs in its hole? Behind ../MOTOR_PLATE.md.
   cd GrappStar; kedge/.venv/bin/python -B docs/review/attack_launcher/evidence/plate_heat.py
Sizes from the drawing (cad/parts/motor.py): cover 25.5 mm thick from the gearbox's edge to the plate, 75 mm across, plate 8 mm, hole 20.5 mm. Everything about heat is GUESSED, so three sets: cool, middle, warm.
On the warm side on purpose: the cover counts as solid black plastic, the plate gives no heat to its sides."""
import math, os, sys, types
import numpy as np
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../.."); m = types.ModuleType("model"); m.H = R + "/docs/rover/sums"; sys.modules["model"] = m; sys.path.insert(0, m.H)
import power as PW  # noqa: E402
SETS = {"cool": dict(C=600, K=.40, kb=.25, kp=.15, mu=.12, h=10), "middle": dict(C=470, K=.25, kb=.40, kp=.18, mu=.15, h=8), "warm": dict(C=330, K=.15, kb=.70, kp=.22, mu=.25, h=6)}
RC, A, U = 1.7e6, math.pi * .0375 ** 2, 2 * math.pi * .0375          # J/m3K of both plastics; cover's area and rim
def through(q, on, end, dT0=0.0):
    """warmer than the air: metal, plate's back (touches the cover), plate's front; W from the motor for `on` s, then it rests. dT0: metal held at this all the time (many missions)"""
    dx = .0005; nb, n = 51, 67; k = np.where(np.arange(n) < nb, q["kb"], q["kp"]); T = np.zeros(n); Tm = dT0; dt = .15; out = []; km = 2 * k[1:] * k[:-1] / (k[1:] + k[:-1]); best = [0, 0, 0]
    for i in range(int(end / dt)):
        w = q["W"] if i * dt < on else 0; Tm += (0 if dT0 else dt * (w - q["K"] * Tm) / q["C"]); f = np.zeros(n + 1); f[0] = q["kb"] * (Tm - T[0]) / (dx / 2); f[1:-1] = km * (T[:-1] - T[1:]) / dx; f[-1] = q["h"] * T[-1]
        T = T + dt / RC * ((f[:-1] - f[1:]) / dx - q["h"] * T * U / A)
        best = [max(a, b) for a, b in zip(best, (Tm, T[nb], T[-1]))]
        if abs(i * dt - on) < dt / 2: out = [Tm, T[nb], T[-1]]
    return out, best
def hole(q, N, w, on):
    """the hole's loaded half: rubbing heat, half into the plate, round the hole outwards"""
    P = q["mu"] * N * .010 * w; dr = .0004; r = .01025 + dr * (np.arange(90) + .5); T = np.zeros(90); dt = .2; area = math.pi * .01025 * .0095
    for i in range(int(on / dt)):
        f = np.zeros(91); f[0] = P / 2 / area * .01025; f[1:-1] = q["kp"] * (r[:-1] + dr / 2) * (T[:-1] - T[1:]) / dr; T = T + dt / RC * (f[:-1] - f[1:]) / (r * dr)
    return P, T[0], T[int(.003 / dr)]
if __name__ == "__main__":
    for T, NF in ((40, 127.9), (50, 159.8)):          # N on the rope; N on the plate's hole: motor_chain.json, R_front
        t, e, qh, i, v = PW.wind(PW.MOT["guess"], 2.2, T); w = v / .027 / 1.5 * 2.75
        for nm, q in SETS.items():
            q = dict(q, W=qh / t)
            for mins in (3.5, 10):
                o, b = through(q, mins * 60, mins * 60 + 3600); P, h0, h3 = hole(q, NF, w, mins * 60)
                print(f"{T} N {nm:6s} {mins:4.1f} min: motor +{o[0]:3.0f}; plate where the cover touches +{o[1]:4.1f} now, +{b[1]:4.1f} at most in the hour after; hole's wall +{h0:3.0f} by {P:.2f} W of rubbing, 3 mm deeper +{h3:3.0f}")
    for nm, q in SETS.items():
        for d in (27, 60):
            o, b = through(dict(q, W=0), 4 * 3600, 4 * 3600 + 1, d); print(f"motor held {d} K over the air for 4 hours, {nm:6s}: plate at the cover +{b[1]:.0f}, its front +{b[2]:.0f}")
    print("the hole again and again: seconds of pull at 50 N, minutes of rest, 8 times: hottest wall of the last round")
    for nm, q in SETS.items():
        for on, rest in ((50, 1), (50, 3), (50, 5), (210, 5), (210, 10)):
            P = q["mu"] * 159.8 * .010 * 2.79; dr = .0004; r = .01025 + dr * (np.arange(200) + .5); T = np.zeros(200); dt = .2; area = math.pi * .01025 * .0095; top = 0
            for i in range(int(8 * (on + rest * 60) / dt)):
                f = np.zeros(201); f[0] = (P / 2 / area * .01025) if (i * dt) % (on + rest * 60) < on else 0; f[1:-1] = q["kp"] * (r[:-1] + dr / 2) * (T[:-1] - T[1:]) / dr
                T = T + dt / RC * ((f[:-1] - f[1:]) / (r * dr) - 2 * q["h"] * T / .008); top = max(top, T[0]) if i * dt > 7 * (on + rest * 60) else 0          # both faces of the plate give heat to the air
            print(f"  {nm:6s} {on:3d} s pull, {rest:2d} min rest: +{top:.0f}")
