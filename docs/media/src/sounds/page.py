"""The shot for the home page, in real time: the same building blocks as b_shot, but nothing is slowed down. The page starts the clip a quarter of a second before the last tooth
lets go; everything else happens at the moments of the calculation. No air and no landing in it: the clip is heard on its own, and the page goes on to the landing by itself."""
import numpy as np
from . import cues as C, lib as L
from .lib import SR, coil, conv, creak, db, hp, hump, knock, mesh, motor, resample, rng, rush, slow, smooth, soil, teeth, thump, tvnoise, unit
from .tracks import WORM, big_bodies, hull, mix, speed
WAIT, SHOT, TAIL = 0.25, 1.2, 1.0


def times():
    """seconds from the start of the clip"""
    m = C.Mission(); e = m.ev; t = np.linspace(e["release"], e["release"] + 0.4, 40001); x = np.interp(t, m.t, m.J["launch_carriage"]); f = np.linspace(e["fire3"], e["release"], 20001); g = np.interp(f, m.t, m.J["winch_collar_slide"]); k = np.interp(f, m.t, m.J["launch_drive"]); hit = [q for q, d in C.crossings(t, x, [0.0]) if d < 0]; z = lambda v: float(v - e["release"] + WAIT)
    return m, dict(motor=z(e["fire3"]), drum_free=z(f[np.argmax(g < -5.3)]), sleeve=z(f[np.argmax(k > k[0] + 0.5)]), release=z(e["release"]), stop=z(hit[0]), dart_free=z(e["sep"]), second=z(hit[1]))


def shot():
    m, T = times(); n = int((SHOT + TAIL) * SR); t = np.arange(n) / SR; r = rng("shot, home page"); tm = m.ev["release"] - WAIT + t; J = lambda k: np.interp(tm, m.t, m.J[k]); B = big_bodies(); X = np.zeros((n, 2)); R, S, S2, D = T["release"], T["stop"], T["second"], T["dart_free"]
    put = lambda a, y, d, p=0.0: L.add(X, a, L.place(L.peak(y, d), p)); low = mix((B["wall"], 1.0), (B["whole"], 0.8), (B["rail"], 0.6))
    def run(y, d, p=0.0): X[:] += L.place(L.loud(y, d), p)
    # the motor runs already and stops a moment after the shot; its white wheel and the small gear
    wheel = J("motor_wheel"); w = smooth(np.abs(speed(wheel, 0.02)) / 360, 0.012); on = np.minimum(1, t / 0.03); run(conv(motor(w * WORM, r, 12, 1, 37.5, tone=1.5, hiss=0.7), L.wiper_case()) * on, -33, -0.15); run(mesh(teeth(wheel, 16, 0.7, r, ref=12.0), mix((B["gear"], 1.0), (B["stand"], 0.9)), r, 0.0005) * on, -37, -0.15)
    put(T["drum_free"], knock(0.0005, mix((B["drum"], 1), (B["small"], 0.6), (B["stand"], 0.5)), r), -23, -0.1); put(T["sleeve"], knock(0.0008, low, r), -19, 0.0); put(T["sleeve"] + 0.006, creak(0.05, r, 90, 160, B["wall"]), -25, 0.05)          # the shaft takes the big gear along, the plastic under full load gives a little
    # the last tooth slides off; three springs let go
    y = np.zeros(int(0.5 * SR)); L.add(y, 0, knock(0.00020, mix((B["gear"], 1.0), (B["sled"], 1.0), (B["wall"], 0.6)), r, 0.4)); L.add(y, 0.0021, knock(0.00055, low, r, 0.3), 1.5); put(R, y, -7.5, -0.1)
    for j, dt in enumerate((0, 0.004, 0.007)): y = coil(1.5, r, t60=0.75, pitch=1 + 0.013 * (j - 1)); put(R + dt, hp(y, 110) * np.minimum(1, np.arange(len(y)) / (0.002 * SR)), -14, 0.15 * (j - 1))
    v = np.abs(speed(J("launch_carriage"), 0.002)); v = np.where((t > R) & (t < S), v / v.max(), 0); run(tvnoise(n, r, lambda f, q: hump(f, 1500.0, 6, 8)) * smooth(v, 0.002) ** 1.5, -22)          # 50 ms of sliding
    # the sled in the rubber, twice; hooks and pins rattle
    rub = unit(L.body([150, 225, 320, 440, 600, 840], [0.10, 0.085, 0.07, 0.05, 0.035, 0.025], [1, -0.9, 0.8, -0.6, 0.4, 0.25], 0.12))
    for a, d in ((S, 0), (S2, -9)):
        put(a, knock(0.0009, mix((B["sled"], 1.0), (B["rail"], 0.7), (rub, 0.5)), r, 0.3), -2.5 + d); put(a + 0.001, knock(0.0036, mix((rub, 1.0), (B["whole"], 1.2)), r, 0.05), -1 + d); put(a, thump(105, 0.15, r, 0.15), -4 + d); put(a + 0.003, hp(coil(1.1, r, t60=0.55), 110), -15 + 0.8 * d, 0.1); y = np.zeros(int(0.35 * SR)); j = 0.012
        while j < 0.20: L.add(y, j, knock(0.0003, mix((B["lever"], 1), (B["small"], 0.8)), r), (1 - j / 0.21) * r.uniform(0.3, 1)); j += r.uniform(0.010, 0.026)
        put(a, y, -19 + d, 0.05)
    Y = soil(smooth(np.where(t > S, 210 * np.exp(-np.maximum(t - S, 0) / 0.12), 0), 0.003), r, 0.4, 0, 0.35, 1.8, 0.4, 0.3); X += Y * db(-24) / np.abs(Y).max()          # crumbs jump on the ground plate
    # the dart is off: air that goes away to the right; the line hisses off the drum, 43 turns a second, fewer as the dart gets slower
    go = np.interp(t, [R, S, D, D + 0.10, SHOT, SHOT + 0.8], [0, 0.85, 1.0, 0.95, 0.45, 0]); y = rush(7.24 * go, r, c0=470.0); y = L.loud(y, -31); X += L.place(y, np.interp(t, [D, D + 0.5], [0.05, 0.8]))
    ln = smooth(np.interp(t, [R, S, 0.9, SHOT, SHOT + 0.75], [0, 1, 0.8, 0.65, 0]), 0.01); ph = 2 * np.pi * np.cumsum(ln * 43) / SR; A = 1 + 0.42 * np.sin(ph) + 0.16 * np.sin(2 * ph + 1.1); q = t[::200]; run(tvnoise(n, r, lambda f, s: hump(f, 900 + 1300 * np.interp(s, q, ln[::200]), 6.5, 9.0)) * ln ** 1.5 * A, -37, -0.05)
    X = L.in_place(X, L.field()); e = int(0.5 * SR); X[-e:] *= (np.cos(np.linspace(0, np.pi / 2, e)) ** 2)[:, None]; X = np.stack([hp(X[:, h], 62) for h in (0, 1)], -1); X, held = L.limit(X * db(-18.0 - L.loudness(X)), -2.0); return L.ends(X, 0.004, 0.05), held, T
