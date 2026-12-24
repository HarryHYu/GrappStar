"""The sound of every film: takes the moments and speeds out of cues.py and the sounds out of lib.py. Every function gives two channels that are TAIL seconds longer
than its film (so that a sound may ring on under the next picture in the cuts), without the air or room tone, which film() adds.

About speed. Most films do not run at the real speed (README, table of the films). The moment of every sound comes from the picture. How high it sounds lies between the real machine
and the picture: a motor shown 8 times faster is played about 3 times higher, not 8 times; the shot, shown 35 times slower, is played 2.6 times slower and lower, the way a fast
camera with a microphone is made audible.

Loudness inside a film is written down in dB, like on a mixing desk: put() for one event (its peak), run() for something that goes on (its loud parts, 20 ms)."""
import json
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from . import cues as C
from . import lib as L
from .lib import SR, add, body, click, coil, conv, creak, db, env, hp, hump, knock, lp, mesh, motor, place, plate, resample, rng, rush, screw, slow, smooth, soil, string, teeth, thump, tvnoise, unit
TAIL = 1.0
WORM = 50                      # teeth of the white wheel: not measured yet, wheels of this size (55 mm) have 40 to 60
RATIO, POLES, PINION = 150.0, 6, 10          # gear motor of a drill, 12 V, 100 turns a minute: 1:150 on a 15000 motor (common; not measured), pushes for each turn, teeth of its first gear
OUT = ("a_draw", "b_shot", "c_flight", "d_righting", "e_drills", "f_pull", "g_home", "o_scoop_cut", "p_drill_cut", "r_two_grounds", "s_lay_scoop", "u_turned_pull")
_NOW = {}                      # first version of a film -> the version that is being made (f_pull -> f_pull2)
BEST = dict(a_draw="c", b_shot="c", e_drills="b")                                      # the variant that is used; sound.py compare shows all three


class Desk:
    def __init__(s, name, kind=None): s.F = C.Film(_NOW.get(name, name)); s.n = int(s.F.n / C.FPS * SR + TAIL * SR); s.t = np.arange(s.n) / SR; s.r = rng(name); s.X = np.zeros((s.n, 2)); s.log = []
    def put(s, at, x, d, p=0.0, lead=0.0):
        """one event: peak at d dB, side p; lead: how far inside x the moment itself is"""
        add(s.X, at - lead, place(L.peak(x, d), p))
    def run(s, x, d, p=0.0): x = L.loud(x[: s.n], d); s.X[: len(x)] += place(x, p if np.isscalar(p) else p[: len(x)])
    def run2(s, Y, d): g = L.loud(Y.mean(1), d); k = np.abs(Y.mean(1)).max(); s.X[: len(Y)] += Y * (np.abs(g).max() / k if k > 0 else 0)
    def mark(s, at, w): s.log.append((float(at), w))
    def noise(s, colour, up=1.0): return tvnoise(s.n, s.r, colour) * up


def speed(x, sec=0.006): return smooth(np.gradient(x) * SR, sec)
def scene(p, o): return (np.asarray(p, float) - np.asarray(o, float)) / 1000.0
def first(c, t, other=0.0): i = np.nonzero(c)[0]; return float(t[i[0]]) if len(i) else other
def at_(q, t, x): return np.interp(q, t[::200], x[::200])                               # a line read at the times of tvnoise


# ------------------------------------------------------------------------------------------------ bodies used again and again
def big_bodies():
    r = rng("bodies"); P = lambda a, b, h, m, n, lose: unit(body(*plate(a, b, h, m, n, r, lose)))
    B = dict(wall=P(0.254, 0.227, 0.009, "PLA", 34, 0.08), rail=P(0.42, 0.10, 0.010, "PLA", 28, 0.08), gear=P(0.115, 0.115, 0.012, "PLA", 16, 0.05), row=P(0.070, 0.070, 0.012, "PLA", 12, 0.05), small=P(0.045, 0.045, 0.020, "PPA-CF", 6, 0.06), sled=P(0.273, 0.042, 0.010, "PPA-CF", 20, 0.06), stand=P(0.189, 0.138, 0.009, "PLA", 30, 0.09), deck=P(0.239, 0.227, 0.008, "PLA", 32, 0.10), lever=P(0.058, 0.038, 0.004, "PLA", 12, 0.04), drum=P(0.063, 0.063, 0.006, "PPA-CF", 14, 0.04))
    q = np.array([88, 131, 178, 243, 335, 470, 640.0]); B["whole"] = unit(body(q, [0.10, 0.085, 0.07, 0.055, 0.045, 0.035, 0.028], [0.8, -1.0, 0.9, -0.7, 0.6, -0.4, 0.3], 0.13)); return B


def mix(*p):
    y = np.zeros(max(len(q[0]) for q in p))
    for x, g in p: y[:len(x)] += g * x
    return y


def hull():
    """the hollow body of the dart: a stiff printed frame with thin covers, 254 g, batteries inside"""
    r = rng("hull"); return unit(mix((unit(body(*plate(0.141, 0.052, 0.0028, "PPA-CF", 24, r, 0.09))), 1.0), (unit(body([230, 340, 470, 620], [0.045, 0.04, 0.03, 0.025], [0.8, -1, 0.7, 0.5], 0.06)), 0.8)))


# ------------------------------------------------------------------------------------------------ a the draw
def a_draw(kind=None):
    """24 steps. Forward: the motor takes up its play, the big gear pushes the sled one tooth further against the springs; then back: the collar drops into the drum and winds up the
    slack. kind a: everything as fast as in the picture, motor too; b: motor at its real height; c: between (used)"""
    kind = kind or BEST["a_draw"]; D = Desk("a_draw", kind); F, n, t, r, o = D.F, D.n, D.t, D.r, (-66.0, 144.5, C.GZ - 22); P = C.places(); B = big_bodies(); fast = (F.e["cocked"] - F.e["cock0"]) / 5.4; high = dict(a=fast, b=1.0, c=fast ** 0.5)[kind]; pan = lambda k: F.pan(scene(P[k], o))[0]
    wheel, main, drive, sled, slide, lev = (F.J(k, t) for k in ("motor_wheel", "drum_main", "launch_drive", "launch_carriage", "winch_collar_slide", "winch_idx_lever")); vw = speed(wheel) / 360; vd = speed(drive, 0.004); pull = 4.0 + 0.114 * (24 + sled); force = pull / 34.2; draws = smooth((vd > 60) * force, 0.005); load = 0.28 + 0.72 * draws + 0.10 * (vw > 0)
    # the motor: slower and rougher under load; no sound of a motor stops at once, so its case rings on
    w = smooth(np.abs(vw) / fast * WORM * high * (1 - 0.30 * draws), 0.004); D.run(conv(motor(w, r, 12, 1, 37.5 * high, tone=1.0, hiss=0.8), L.wiper_case()) * (0.45 + 0.75 * load), dict(a=-23, b=-29, c=-27)[kind], pan("motor_gearbox"))
    # the gears, tooth by tooth
    D.run(mesh(teeth(wheel, 16, load, r, ref=60.0), mix((B["gear"], 1.0), (B["stand"], 0.8)), r, 0.00032), -28, pan("motor_pinion")); D.run(mesh(teeth(main, 30, 0.35 + 0.5 * (vw > 0), r, ref=40.0) + 0.7 * teeth(main + 5.0, 30, 0.35 + 0.4 * (vw > 0), r, ref=40.0), mix((B["row"], 1.0), (B["stand"], 0.6)), r, 0.00030), -35, pan("winch_idler_2"))
    fw = [q for q in C.runs(t, vw, 0.6) if q[2] < 0]; bk = [q for q in C.runs(t, vw, 0.6) if q[2] > 0]; seat = mix((B["wall"], 1.0), (B["whole"], 0.75), (B["rail"], 0.6), (B["gear"], 0.4)); take = mix((B["wall"], 0.8), (B["small"], 0.5), (B["stand"], 0.5))
    for a, b, _ in fw + bk: D.mark(a, "motor on")
    for a, b, _ in fw:
        k = slice(int(a * SR), int(b * SR) + 1); go = np.nonzero(drive[k] > drive[k.start] + 0.4)[0]; f = float(force[k.stop - 1]); v = 1.2 * r.standard_normal()
        if not len(go): continue
        s, e = a + go[0] / SR, b - 0.004; D.mark(s, "sled moves"); D.put(s, knock(0.00034, take, r, 0.3), -20 + 11 * f + v, pan("launch_sleeve")); D.put(e, knock(0.00062, seat, r, 0.2), -14 + 12 * f + v, pan("launch_big_gear")); D.put(e + 0.0016 + 0.001 * r.random(), knock(0.00022, mix((B["gear"], 1), (B["sled"], 0.8)), r, 0.4), -21 + 9 * f + v, pan("launch_carriage"))          # the shaft takes the sleeve along; the sled stops, held by the backstop; the tooth settles in the rack
        f1 = L.side_note(float(pull[k.stop - 1]) / (0.189 + sled[k.stop - 1] / 1000)) * high ** 0.5; h = np.arange(6, 26); q = unit(body(f1 * h * (1 + 0.002 * r.standard_normal(len(h))), 0.36 / (1 + (h / 10.0) ** 1.3), r.choice([-1, 1], len(h)) / (h / 6.0) ** 0.8, 0.30)); D.put(e, knock(0.0009, q, r), -31 + 9 * f + v, pan("launch_carriage")); D.put(e, coil(0.30, r, t60=0.22), -33 + 9 * f + v, pan("launch_rail_front"))          # the pulled springs answer, a little higher every time
        if f > 0.62 and r.random() < 0.75: D.put(s + 0.004, creak(r.uniform(0.028, 0.045), r, 120, 210, B["wall"]), -30 + 10 * f, pan("launch_side_r"))
    for a, b, _ in bk: k = slice(int(a * SR), int(b * SR) + 1); s = a + first(slide[k] > -0.25, t, 0.02); v = 1.4 * r.standard_normal(); D.mark(s, "collar in"); D.put(s, knock(0.00026, mix((B["drum"], 1.0), (B["small"], 0.5), (B["stand"], 0.5)), r, 0.3), -17.5 + v, pan("winch_drum")); D.put(b - 0.003, knock(0.0007, B["stand"], r), -20 + v, pan("winch_drum"))
    for i in np.nonzero((lev[1:] > -0.35) & (lev[:-1] <= -0.35))[0]: D.put(i / SR, knock(0.0002, B["lever"], r), -26 + r.standard_normal(), pan("winch_sw_index"))
    D.run(D.noise(lambda f, q: hump(f, 1100.0, 7, 9)) * smooth(np.clip(vd / 900.0, 0, 1) * force, 0.004), -36, pan("launch_carriage")); s = fw[-1][1] + 0.12; D.put(s, creak(0.10, r, 48, 80, mix((B["wall"], 1), (B["rail"], 1))), -25, pan("launch_side_r")); D.put(s + 0.21, creak(0.05, r, 60, 70, B["wall"]), -30, pan("launch_side_r"))          # drawn, still: the plastic settles
    return D


# ------------------------------------------------------------------------------------------------ b the shot
def b_shot(kind=None):
    """the motor takes up the play, the last tooth lets go (release), the springs pull the sled, it meets the two rubber rings, bounces once, the dart slides out, the drum runs.
    kind a: sounds as in real life, short; b: slowed down as much as the picture (35 times); c: 2.6 times (used)"""
    D = Desk("b_shot", kind); F, t, o, P = D.F, D.t, (-66.0, 144.5, C.GZ - 22), C.places(); pan = lambda k: F.pan(scene(P[k], o))[0]; g = np.arange(0, D.n / SR + 0.02, 0.02); return let_go(D, kind or BEST["b_shot"], pan, np.interp(t, g, [F.pan(scene((F.m.dart(q) @ [80, 0, 0, 1])[:3], o))[0] for q in F.tm(g)]))


def let_go(D, kind, pan, px, t0=0.0, air=0.0, start=True, stop=None):
    """the shot itself. pan: side of a part, px: side of the dart, t0: film second before which nothing of it happens (j_gears shows the draw first), air: dB for the dart's air.
    start=False: motor, collar and the first play are made elsewhere; stop: film second at which the drum stands still and the dart is out of the picture (m_glass_launcher). kind may be a number: so many times slower"""
    F, n, t, r = D.F, D.n, D.t, D.r; B = big_bodies(); K = dict(a=1.0, b=35.0, c=2.6).get(kind, kind); S = lambda x: resample(x, K); on = t >= t0; i0 = int(t0 * SR); rate = np.gradient(F.tm(t)) * SR; sp = pan("launch_carriage"); live = smooth(np.where(rate > 5, 0.0, 1.0), 0.005)          # a jump in time: nothing to hear
    sled, wheel = F.J("launch_carriage", t), F.J("motor_wheel", t); T = {k: F.at(F.e[k]) for k in ("fire3", "release", "home", "sep")}; gone = 1.0 if stop is None else smooth(np.interp(t, [stop, stop + 0.15], [1, 0]), 0.02)
    low = mix((B["wall"], 1.0), (B["whole"], 0.8), (B["rail"], 0.6))
    if start:
        D.mark(T["fire3"], "motor starts")
        # the motor: its height follows the picture only half way, so when time slows down at the release it sinks away under everything
        q = smooth(rate, 0.09); real = np.minimum(np.abs(speed(wheel, 0.03)) / 360 / np.maximum(smooth(rate, 0.05), 1e-4), 0.80) * WORM; w = smooth(real, 0.03) * q ** 0.45; D.run(conv(motor(w, r, 12, 1, 25.0, tone=1.2, hiss=0.6), L.wiper_case()) * smooth(np.clip(q / 0.28, 0, 1) ** 0.8, 0.02) * live, -31, pan("motor_gearbox")); D.run(mesh(teeth(wheel, 16, 0.7, r, ref=12.0), mix((B["gear"], 1.0), (B["stand"], 0.9)), r, 0.0008) * np.clip(q / 0.28, 0.10, 1) * live, -34, pan("motor_pinion"))
        a = first((F.J("winch_collar_slide", t) < -5.3) & on, t, 1.05); D.mark(a, "drum free"); D.put(a, S(knock(0.0005, mix((B["drum"], 1), (B["small"], 0.6), (B["stand"], 0.5)), r)), -21, pan("winch_drum")); x = F.J("launch_drive", t); a = first((x > x[i0] + 0.5) & on, t); D.put(a, S(knock(0.0008, low, r)), -17, pan("launch_sleeve")); D.put(a + 0.015, S(creak(0.06, r, 70, 130, B["wall"])), -23, pan("launch_side_r"))
    # release: the tip of the last tooth slides off the rack
    y = np.zeros(int(0.5 * SR)); add(y, 0, knock(0.00020, mix((B["gear"], 1.0), (B["sled"], 1.0), (B["wall"], 0.6)), r, 0.4), 1.0); add(y, 0.0021, knock(0.00055, low, r, 0.3), 1.5); D.put(T["release"], S(y), -4.5, pan("launch_big_gear")); D.mark(T["release"], "release")
    # three springs let go: each a chain of 114 turns; its waves slide down, slowed like the picture but not as much
    kc = max(1.0, min(K, 35) / 1.25)
    for j, (dt, p) in enumerate(((0.0, sp - 0.05), (0.011, sp + 0.06), (0.019, sp + 0.02))): y = coil(min(2.6, 1.2 * kc), r, t60=0.75 * kc, pitch=(1 / kc) * (1 + 0.013 * (j - 1))); D.put(T["release"] + dt, hp(y, 95) * np.minimum(1, np.arange(len(y)) / (0.004 * SR)), -10, p)
    # the sled runs: plastic on plastic, faster and faster, and the pull of the springs under it
    v = np.abs(speed(sled, 0.012)); v = v / v[i0: int(T["home"] * SR)].max(); run = smooth(np.where((t < T["home"] + 0.01) & on, v, 0), 0.02); D.run(D.noise(lambda f, q: hump(f, 260 + 900 * at_(q, t, run) ** 1.3, 7.0, 7.5)) * run ** 1.7 * np.exp(0.25 * slow(n, 0.035, r)), -35, sp); D.run(D.noise(lambda f, q: hump(f, 70 + 75 * at_(q, t, run), 10.0, 10.0)) * run ** 1.3, -32, sp)
    # rubber stop: first a slap, then the long soft push (13 ms in real life), the whole launcher moves; the second time much weaker; pins and hooks rattle
    touch = [q for q, d in C.crossings(t, sled, [0.0]) if d < 0 and q > t0]; rub = unit(body([150, 225, 320, 440, 600, 840], [0.10, 0.085, 0.07, 0.05, 0.035, 0.025], [1, -0.9, 0.8, -0.6, 0.4, 0.25], 0.12))
    for a, d in zip(touch[:2], (0.0, -7.0)):
        D.mark(a, "rubber stop" if d == 0 else "second touch"); D.put(a, S(knock(0.0009, mix((B["sled"], 1.0), (B["rail"], 0.7), (rub, 0.5)), r, 0.3)), -8 + d, 0.8 * sp); D.put(a + 0.002, S(knock(0.0042, mix((rub, 1.0), (B["whole"], 1.2)), r, 0.05)), -4 + d, 0.6 * sp); D.put(a, S(thump(92 * K ** 0.62, 0.13, r, 0.15)), -7 + d, 0.4 * sp); D.put(a + 0.004, hp(coil(min(2.0, 0.9 * kc), r, t60=0.55 * kc, pitch=1 / kc), 95), -12 + 0.8 * d, sp); y = np.zeros(int(0.3 * SR)); j = 0.012
        while j < 0.16: add(y, j, knock(0.0003, mix((B["lever"], 1), (B["small"], 0.8)), r), (1 - j / 0.17) * r.uniform(0.3, 1)); j += r.uniform(0.010, 0.026)
        D.put(a, S(y), -19 + d, sp)
    for k in ("launch_sw_seated_lever", "launch_sw_home_lever"): x = F.J(k, t); D.put(first((np.abs(x - x[i0]) > 0.4) & on, t), S(knock(0.0002, B["lever"], r)), -25, pan("launch_rail_front"))
    # the line leaves the drum: the drum turns 43 times a second in real life, once in a second of the picture; the braid hisses, and every turn has its own hump
    line = np.interp(t, [0, T["release"], T["home"], n / SR], [0, 0, 1, 1]) ** 1.4 * (1 - 0.22 * np.clip((t - T["home"]) / 3, 0, 1)) * gone; ph = 2 * np.pi * np.cumsum(line * 43.0 * 0.022) / SR; A = 1 + 0.42 * np.sin(ph) + 0.16 * np.sin(2 * ph + 1.1) + 0.10 * np.sin(9 * ph + 0.3); D.run(D.noise(lambda f, q: hump(f, 900 + 1100 * at_(q, t, line * A), 6.5, 9.0)) * line * A * np.exp(0.2 * slow(n, 0.02, r)), -40, pan("winch_drum"))
    h = 2 * np.pi * np.cumsum(46.0 * np.maximum(line, 0.02) ** 0.8 * (1 + 0.006 * slow(n, 0.1, r))) / SR; D.run(sum(a * np.sin(k * h + p) for k, a, p in ((2, 1.0, 0), (3, 0.8, 1), (4, 0.55, 2), (6, 0.35, 0.5), (9, 0.16, 3))) * line * (1 + 0.25 * np.sin(ph)) * (1 + 0.3 * slow(n, 0.03, r)), -39, pan("winch_drum"))
    # the dart: free of the yoke when the sled stops, out of the half pipe a little later, then only air
    D.mark(T["sep"], "dart leaves"); D.run(D.noise(lambda f, q: hump(f, 1100.0, 7.0, 8.0)) * smooth(np.interp(t, [T["home"], T["home"] + 0.03, T["sep"] - 0.05, T["sep"] + 0.03], [0, 1, 0.8, 0]), 0.02), -33, float(np.interp(T["sep"], t, px))); go = np.interp(t, [T["home"] - 0.3, T["sep"], T["sep"] + 0.5, T["sep"] + 1.7, n / SR], [0, 0.75, 1.0, 0.62, 0.40]) * gone; D.run(rush(7.24 * go, r, c0=430.0), -36 + air, np.clip(px, -1, 1.1))
    return D


# ------------------------------------------------------------------------------------------------ c the flight
def c_flight(kind=None):
    """6 times slower than real. Air round the dart, the line fluttering behind it, the launcher's drum left behind, the ground coming nearer"""
    D = Desk("c_flight"); F, n, t, r, fl = D.F, D.n, D.t, D.r, D.F.F; end = int(F.sec * SR); tm = np.minimum(F.tm(t), fl.T); W = np.hypot(fl.W[:, 0], fl.W[:, 1]); g = np.arange(len(W)) * 1e-4; v = np.interp(tm, g, W); h = np.maximum(np.interp(tm, g, fl.P[:, 1] - fl.P[-1, 1] + fl.drop), 0.03); D.mark(t[np.argmax(h[:end])], "highest point")
    close = 1 + 0.35 * np.exp(-h / 0.35); a, b, c = (rush(v, r, 400.0) * close for _ in range(3)); a = a + 0.22 * np.interp(t - (np.sqrt(0.36 + 4 * h * h) - 0.6) / 343.0, t, lp(a, 1800, 1)); q = (np.clip(0.35 * slow(n, 0.55, r), -1, 1) * 0.6 + 1) * np.pi / 4; D.run2(np.stack([a * np.cos(q) + 0.4 * b, a * np.sin(q) + 0.4 * c], -1), -20)          # the air; a little of it comes back from the ground, sooner the lower the dart is
    f = np.clip(0.45 + 0.55 * np.sin(2 * np.pi * np.cumsum(7.5 + 2.2 * slow(n, 0.45, r)) / SR + 0.8 * slow(n, 0.12, r)), 0, 1) ** 1.6 * np.exp(0.35 * slow(n, 0.16, r)); D.run(D.noise(lambda f, q: hump(f, 1750.0, 8.0, 8.5)) * f * (v / 7) ** 2 * env(n, [(0, 0.35), (1.2, 0.8), (5, 1.0), (6, 1.0)]), -34, -0.45); D.run(D.noise(lambda f, q: hump(f, 150.0, 9, 8)) * env(n, [(0, 1.0), (0.8, 0.5), (2.2, 0.12), (3.5, 0.0), (6, 0)]) * (1 + 0.35 * np.sin(2 * np.pi * 7.2 * t)), -28, -0.5)
    D.X[end:] *= np.exp(-np.arange(n - end) / (0.10 * SR))[:, None]; return D


# ------------------------------------------------------------------------------------------------ d on its back, and over
def burst(r, crumbs, die, sec=0.3, **k): j = np.arange(int(sec * SR)) / SR; return soil(crumbs * np.exp(-j / die), r, **k)


def put_soil(D, at, Y, d): add(D.X, at, Y * (db(d) / (np.abs(Y).max() + 1e-9)))


def d_righting(kind=None, name="d_righting", G=None, T=dict(air=0.05, on=1.30, dig=(1.40, 1.42, 5.45), strain=[1.3, 1.5, 5.3, 5.7, 6.3, 6.4, 8.5], end=8.7)):
    """comes in at 7 m/s, hits the soil, tumbles, lies on its back; the leg pushes, soil gives way under it, the dart falls over, rocks twice, the leg folds back. T: moments of the landing G, s"""
    D = Desk(name); F, n, t, r = D.F, D.n, D.t, D.r; G = G or C.Landing(); tm = F.tm(t); at = lambda x: np.interp(tm, G.t, x); rate = np.gradient(tm) * SR; H = hull(); slip = np.zeros(n); on = np.zeros(n)
    for k in ("nose", "tail"): c = 1 / (1 + np.exp((at(G.h[k]) - 0.006) / 0.0015)); slip += c * at(G.slip[k]); on = np.maximum(on, c)
    q = 900 * np.clip(slip * np.clip(rate, 0, 1.3) ** 0.6, 0, 3.0) ** 0.75 * np.clip(at(gaussian_filter1d(G.push, 0.8)) / 9.81 * on, 0, 6) ** 0.5; D.run2(soil(smooth(q, 0.004), r, 0.45, 0.0, 0.22, 2.0, 0.35, 0.4), -23)          # the hull slides and rolls on the soil
    pk, _ = find_peaks(G.push, height=38, distance=6); last = -1.0
    for i, a in zip(pk, np.interp(G.t[pk], F.pts[:, 1], F.pts[:, 0])):                      # every blow of the ground, louder with the speed that is lost
        if G.t[i] > T["end"] or a - last < 0.03: continue
        g = min(G.push[i] / 260.0, 1.5); d = 9 * np.log10(g); last = a; a -= 0.002; D.put(a, thump(r.uniform(88, 118), 0.15 + 0.05 * min(g, 1), r, 0.6), -17 + d); D.put(a, knock(0.0010 - 0.0004 * min(g, 1), H, r, 0.3), -15 + d, r.uniform(-0.2, 0.2)); put_soil(D, a, burst(r, 1700, 0.040, wet=0.42, spread=0.35, big=1.8, rub=0.3, low=0.2), -15 + 0.8 * d)
        if g > 0.25: D.mark(a, "blow")
    # the leg motor: a small worm gear motor inside the dart
    leg = at(G.leg); vl = np.abs(speed(leg, 0.03)); run = smooth(np.clip(np.where(t > F.at(T["on"]), vl, 0) / 14.0, 0, 3.4) ** 0.55 * (vl > 4), 0.03); strain = np.interp(tm, T["strain"], [0.5, 1.0, 1.0, 0.25, 0.25, 0.35, 0.35]); w = 132.0 * run * (1 - 0.14 * strain); D.run(lp(conv(motor(w, r, POLES, 1, 132.0, tone=1.1, hiss=0.5) + 0.35 * motor(w, r, 23, 1, 132.0, tone=0, hiss=0), L.n20_case()), 3600, 1), -30, 0.05)
    a, b = F.at(T["dig"][1]), float(t[np.nonzero(leg > 1.2)[0][-1]]); q = ((tm > T["dig"][0]) & (tm < T["dig"][2])) * 70 * np.exp(1.3 * slow(n, 0.10, r) - 0.4) * np.clip(vl / 14.0, 0, 1.5); D.run2(soil(smooth(q, 0.02), r, 0.55, -0.1, 0.12, 1.7, 0.9, 0.3), -24); put_soil(D, a, burst(r, 900, 0.04, wet=0.5, pan=-0.1, spread=0.12, big=1.9, rub=0.3, low=0.6), -21); D.mark(a, "leg in the soil")
    y, s = click((0.130, 0.036, 0.006), "PPA-CF", H, r, 0.8); D.put(b, y, -12, 0.05, s); D.mark(b, "leg folded"); D.run(rush(np.where(tm < T["air"], at(G.v), 0), r, 380.0), -24, -0.25); return D


def d_righting2(kind=None):
    """the landing worked out with the dart's program 4.8: the same sounds at its own moments, and after the leg the two arms, which turn the dart upright"""
    G = C.Landing(os.path.join(C.SRC, "data", "landing_v48.json")); D = d_righting(kind, "d_righting2", G, dict(air=0.004, on=1.63, dig=(1.66, 1.68, 4.45), strain=[1.55, 1.75, 4.15, 4.45, 5.2, 5.3, 7.6], end=10.0)); F, t, r = D.F, D.t, D.r; pod = np.interp(F.tm(t), G.t, G.pod); vp = np.abs(speed(pod, 0.03)) * (F.tm(t) > 8.3); H = hull()
    arm_motor(D, 95.0 * smooth(np.clip(vp / 9.0, 0, 1.6) ** 0.5 * (vp > 0.8), 0.04), -31); a, b = F.at(8.5), F.at(9.68); y, s = click((0.034, 0.019, 0.012), "PPA-CF", H, r, 0.7); D.put(a, y, -20, 0, s); D.put(b, knock(0.0014, H, r), -21); D.mark(a, "arms push"); D.mark(b, "upright"); return D


# ------------------------------------------------------------------------------------------------ e the drills
def anchor_scene(name, kind=None): D = Desk(name, kind); c = D.F.m.dart(D.F.e["tension40"] if name != "e_drills" else D.F.e["anchored"]) @ [75, 0, 0, 1]; D.F.o = (c[0], c[1], C.GZ); return D


def drill_in(F, t, side):
    """how deep a drill is in the ground (mm along it) and where its hole is (scene)"""
    q = t[::256]; tm = F.tm(q); a = np.interp(tm, F.m.t, F.m.J["dart_pod_" + side]); S = np.zeros(len(q)); y = 23.0 if side == "L" else -23.0; P = None
    for i, (b, c) in enumerate(zip(tm, a)):
        M = F.m.dart(b); g = np.radians(c); p = (M @ [50.0, y, 11.0, 1])[:3]; e = (M @ [50.0 + 102.6 * np.cos(g), y, 11.0 - 102.6 * np.sin(g), 1])[:3]; hz, tz = p[2] - C.GZ, e[2] - C.GZ - 6.0; S[i] = 0 if tz >= 0 else min(94.0, 102.6 * tz / (tz - hz))
        if i == len(q) // 2: P = scene(e, F.o)
    return np.interp(t, q, S), F.pan(P, F.env["c"] if F.name == "e_drills2" else 0.0)[0]          # e_drills2 shows the drill from near by


def drills(D, kind="b", high=1.0, back=False, d_motor=-30.0, d_soil=-13.0):
    """both drills: motor, its gears, the plastic arm, and the soil the screw cuts, which comes in pushes, one or two for every turn. Returns when the first one touches the soil"""
    F, n, t, r = D.F, D.n, D.t, D.r; turns, top, soft = dict(a=(1.0, 1.0, 0.0), b=(2.0, 1.0, 0.6), c=(0.78, 0.55, 1.0))[kind]; H = hull(); into = []; Y = np.zeros((n, 2)); G = np.zeros((n, 2)); K = np.zeros((n, 2))
    for side, sg in (("L", 1), ("R", -1)):
        ang = F.J("dart_auger_" + side, t); v = np.abs(speed(ang, 0.02)) / 360; inn, pan = drill_in(F, t, side); d = np.clip(inn / 60.0, 0, 1.3); ph = 2 * np.pi * np.cumsum(v) / SR + 0.45 * sg; bite = (0.52 + 0.42 * np.sin(ph) + 0.22 * np.sin(2 * ph + 0.7) + 0.18 * slow(n, 0.12, r)).clip(0.04, 1.5)
        w = v * high * (1 + 0.017 * sg) * RATIO * turns * (1 - 0.08 * d - 0.075 * d * bite); case = L.n20_case(); g = np.zeros(n)
        for k, a in ((0, 0.50), (1, 0.75), (2, 0.6), (3, 0.4)): z = 2 * np.pi * np.cumsum(w * PINION / 2.73 ** k) / SR; g += a * np.sin(z + 0.7 * np.sin(z / PINION) + 0.25 * slow(n, 0.01, r)) * (1 + 0.35 * slow(n, 0.03, r)) * (w / 150.0) ** 1.1          # its small metal gears, each pair 2.7 times slower than the one before
        y = conv(motor(w, r, POLES, 1, 150.0, brush=0.8, tone=1.3, hiss=0.5 * top) + 0.020 * top * g, case) * (0.75 + 0.30 * d * bite); G += place(L.eq(y, [(100, 0), (1500, 0), (3000, -5 - 6 * soft), (6000, -12 - 8 * soft), (12000, -26)]), pan)
        Y += soil(smooth(v * (520 * d ** 0.7 * bite ** 1.7 + 40 * (d > 0.01)) * np.exp(0.5 * slow(n, 0.2, r)), 0.004), r, 0.50, pan, 0.10, 1.75, 0.55, 0.25); K += place(conv(conv(teeth(ang, 9, d * 0.6, r, 0.5, ref=8.0), L.hit(0.0009)), H), pan)          # the arm creaks a little against its stop
        a = first(inn > 0.5, t, None); into.append(a)
        if a is not None and not back: put_soil(D, a, burst(r, 700, 0.05, 0.25, wet=0.3, pan=pan, spread=0.08, big=1.8, rub=0.4, low=0.3), d_soil + 2)
    D.run2(G, d_motor + (0 if soft else 5)); D.run2(Y, d_soil - 7 - 6 * (1 - min(1, soft + 0.4))); D.run2(K, d_soil - 18); return min(into)


def arm_motor(D, w, d): D.run(lp(conv(motor(w, D.r, POLES, 1, 95.0, tone=1.2, hiss=0.5), L.n20_case()), 2800, 1), d)


def e_drills(kind=None):
    """kind a: gear motor at 1:150, bright; b: 1:300, half hidden in the plastic arm (used: least whine, clearest push of every turn); c: lower and quite dark"""
    kind = kind or BEST["e_drills"]; D = anchor_scene("e_drills", kind); F, n, t, r = D.F, D.n, D.t, D.r; into = drills(D, kind); pod = F.J("dart_pod_L", t); vp = np.abs(speed(pod, 0.03)); H = hull(); arm_motor(D, 95.0 * smooth(np.clip(vp / 6.0, 0, 1.6) ** 0.5 * (vp > 0.8), 0.04), -33)
    a, stop, fin = first(vp > 0.8, t), first(pod > 49.55, t), F.at(F.e["anchored"]); y, s = click((0.034, 0.019, 0.012), "PPA-CF", H, r, 0.7); D.put(a, y, -20, 0, s); D.put(stop, knock(0.0014, H, r), -15); D.put(stop + 0.03, creak(0.16, r, 38, 24, H), -20); put_soil(D, fin + 0.02, soil(np.interp(np.arange(int(0.9 * SR)) / SR, [0, 0.03, 0.2, 0.9], [160, 90, 16, 2]), r, 0.4, 0.0, 0.3, 1.7, 0.2, 0.2), -21)
    D.log = [(a, "arms swing"), (F.at(F.e["drills0"]), "drills turn"), (into, "into the soil"), (stop, "arms at the stop"), (fin, "drills stop")]; return D


# ------------------------------------------------------------------------------------------------ f the pull, g home
WHEEL, LUGS = 0.072, 20           # the rover in the second versions: its wheels are WHEEL m from the middle to the outside, with LUGS bars across; six wheels


def rolling(D, x, pan, fade, d):
    """slow wheels on crumbly soil: bar after bar is pressed in, six wheels, never together; the crumbs between two bars break when the next one comes. x: way (m) at every moment"""
    n, r = D.n, D.r; v = np.abs(speed(x, 0.04)); y = np.zeros(n); dens = np.zeros(n); tread = 2 * np.pi * WHEEL / LUGS; loads = (1.0, 0.8, 0.9, 0.7, 0.85, 0.65)
    for i, g in enumerate(loads): ph = np.abs(x - x[0]) / tread + 23.0 * i / 360 * LUGS + 0.31 * i; k = np.nonzero(np.diff(np.floor(ph)))[0]; y[k] += g * r.uniform(0.35, 1.0, len(k)) * np.minimum(v[k] / 0.10, 1.6) ** 0.7; dens += g * (0.25 + np.maximum(np.cos(2 * np.pi * ph), 0) ** 2)
    m = int(0.09 * SR); q = np.arange(m) / SR; press = lp(hp(r.standard_normal(m), 90), 520) * np.minimum(1, q / 0.008) * np.exp(-q / 0.022); s = soil(smooth(v * 480 * dens, 0.004), r, 0.62, pan, 0.22, 2.0, 0.6, 0.25); w = L.loud(conv(y, press), 0); D.run2((L.place(w, pan) * 0.55 + s / (np.sqrt((s ** 2).mean()) + 1e-9) * 0.5) * fade[:, None], d)
    go = np.nonzero(v > 0.01)[0]
    if len(go):                                                                     # the frame of the rover gives a little now and then
        a = go[0] / SR + 0.15; B = big_bodies()
        while a < min(go[-1] / SR, D.F.sec): D.put(a, creak(r.uniform(0.06, 0.14), r, r.uniform(28, 45), r.uniform(35, 60), B["deck"]), d - 1 + r.uniform(-6, 0), pan); a += r.uniform(0.7, 1.5)


def tempo(D, k, t0=0.0):
    """how many times faster than real the picture is while the joint k moves"""
    v = np.abs(speed(D.F.J(k, D.t), 0.02)); on = (v > 0.3 * v[int(t0 * SR):].max()) & (D.t >= t0) & (D.t < D.F.sec); return round(float(np.median(D.F.rate(D.t)[on])), 2) if on.any() else 1.0


def far_machine(D, fast, d, drag=True):
    """the winch of the launcher some metres away: the wiper motor, its gears, and the block that slides over the soil (in the second version: the wheels). High notes get lost on the way"""
    F, n, t, r = D.F, D.n, D.t, D.r; high = fast ** 0.45; B = big_bodies(); wheel, main, rov = F.J("motor_wheel", t), F.J("drum_main", t), F.rover(t); vw = np.abs(speed(wheel, 0.03)) / 360; vr = np.abs(speed(rov, 0.05)) / 1000; pd = np.array([F.pan(scene((q - 60.0, 100.0, 0.0), F.o), i * 4800 / SR) for i, q in enumerate(rov[::4800])]); pan = float(pd[:, 0].mean()) if not F.env.get("CAMS") else np.interp(np.arange(n), np.arange(len(pd)) * 4800, pd[:, 0]); far = np.interp(np.arange(n), np.arange(len(pd)) * 4800, pd[:, 1]); pull = F.S("tension_n", t) / 40.0; fade = far.min() / far
    w = smooth(vw / fast * WORM * high * (1 - 0.18 * pull), 0.03); y = L.loud(conv(motor(w, r, 12, 1, 37.5 * high, tone=1.8, hiss=0.5), L.wiper_case()) * (0.6 + 0.4 * pull), 0) + 0.55 * L.loud(mesh(teeth(wheel, 16, 0.4 + 0.6 * pull, r, ref=40.0) + 0.6 * teeth(main, 30, 0.4 + 0.6 * pull, r, ref=40.0), mix((B["gear"], 1.0), (B["stand"], 1.0), (B["row"], 0.6)), r, 0.0004), 0); D.run(lp(y, 3200, 1) * fade, d, pan)
    if drag and vr.max() > 0 and F.name.endswith("2"): rolling(D, rov / 1000, pan, fade, d + 2)
    elif drag and vr.max() > 0: s = soil(smooth(vr * 420, 0.03), r, 0.7, pan, 0.18, 2.4, 1.3, 0.8); D.run2(np.stack([lp(s[:, h], 1700, 1) for h in (0, 1)], -1) * fade[:, None], d - 2)
    return pan, far


def lean(F, t): q = t[::480]; return np.interp(t, q, [np.degrees(np.arctan2(-M[2, 0], np.hypot(M[0, 0], M[1, 0]))) for M in (F.m.dart(b) for b in F.tm(q))])          # the dart's angle, nose up


def f_pull(kind=None):
    """the slack goes, the line jumps out of the dust, its note climbs with the pull from 0 to 40 N, the dart leans back, the drills bite; then the launcher comes nearer, wound in by its own winch"""
    D = anchor_scene("f_pull"); F, n, t, r = D.F, D.n, D.t, D.r; T0, T1, T2 = (F.at(F.e[k]) for k in ("tow0", "taut", "tension40")); H = hull(); D.log = [(T0, "motor starts"), (T1, "line tight"), (T2, "40 N, launcher moves")]; pan, far = far_machine(D, tempo(D, "rover"), -32); w = 30.0 * smooth(np.interp(t, [T0, T0 + 0.10, T2, T2 + 0.35], [0, 1, 1, 0]), 0.06) * (1 - 0.35 * np.interp(t, [T1, T2], [0, 1])); D.run(lp(conv(motor(w, r, 12, 1, 37.5, tone=2.0, hiss=0.5), L.wiper_case()), 2600, 1), -33, pan)          # the first moments are slow motion: the motor pulls, low and heavy
    ten = F.S("tension_n", t); f1 = smooth(0.5 / np.maximum(far, 1.0) * np.sqrt(np.maximum(ten, 0.4) / 0.00062), 0.02); k = np.zeros(n); add(k, T1, L.hit(0.0025) * 150); k += 0.010 * ((t > T1) & (t < T2 + 0.1)) * np.maximum(speed(ten, 0.02), 0) / 40.0 * np.abs(r.standard_normal(n)) + 0.0016 * (ten > 30) * np.abs(r.standard_normal(n)) * np.exp(0.6 * slow(n, 0.15, r)); D.run(hp(string(f1, k, r, 40, 0.75, 9.0), 260, 2), -24, 0.5 * pan)          # 0.62 g for a metre of line
    D.run(lp(hp(r.standard_normal(n), 700), 2600) * smooth(np.interp(t, [T1 - 0.20, T1 - 0.02, T1 + 0.03], [0, 1, 0]), 0.01), -29, 0.3 * pan); D.put(T1, knock(0.0009, H, r, 0.3), -5); D.put(T1, thump(96, 0.14, r, 0.4), -9); put_soil(D, T1, burst(r, 900, 0.05, wet=0.4, spread=0.3, big=1.8, rub=0.3, low=0.8), -12)
    vp = np.abs(speed(lean(F, t), 0.03)); D.run2(soil(smooth(60 * vp ** 0.9 * (0.4 + 0.6 * ten / 40) + 9 * (ten > 30) * np.clip(1 + slow(n, 0.35, r), 0, 3), 0.02), r, 0.40, 0.0, 0.28, 1.65, 0.5, 0.25), -24)
    for a in np.linspace(T1 + 0.10, T2, 6) + r.uniform(-0.03, 0.03, 6): D.put(a, creak(r.uniform(0.07, 0.15), r, r.uniform(40, 60), r.uniform(75, 120), H), -18 + 3 * r.standard_normal(), r.uniform(-0.2, 0.2))
    a = T2 + 0.5
    while a < F.sec - 0.2: D.put(a, creak(r.uniform(0.05, 0.12), r, r.uniform(35, 70), r.uniform(45, 90), H), r.uniform(-32, -25), r.uniform(-0.2, 0.2)); a += r.uniform(0.5, 1.1)
    return D


def lets_go(D, upto=None):
    """the drills turn back and lift out, the dart sits down, the arms fold to their stops. upto: film second after which the dart's angle is no longer looked at (it is lifted up later)"""
    F, n, t, r = D.F, D.n, D.t, D.r; H = hull(); T0, R0 = F.at(F.e["release0"]), F.at(F.e["reel0"]); drills(D, "b", 0.62, True, -31, -16); pod = F.J("dart_pod_L", t); vp = np.abs(speed(pod, 0.03)); arm_motor(D, 118.0 * smooth(np.clip(vp / 14.0, 0, 1.8) ** 0.5 * (vp > 1.5), 0.04), -32)
    pit = lean(F, t if upto is None else np.minimum(t, upto)); D.run2(soil(smooth(35 * np.abs(speed(pit, 0.03)), 0.02), r, 0.45, 0.0, 0.25, 1.7, 0.6, 0.25), -24); sits = first((pit < 0.15) & (t > T0), t, 1.2); D.put(sits, thump(104, 0.15, r, 0.6), -15); D.put(sits, knock(0.0012, H, r), -16); home = first((pod < 0.25) & (t > T0), t)
    for q, p, d in ((0.0, 0.10, -8), (0.021, -0.10, -10)): y, s = click((0.034, 0.019, 0.012), "PPA-CF", H, r, 0.9); D.put(home + q, y, d, p, s)
    return H, T0, R0, sits, home


def g_home(kind=None):
    """the drills turn back and lift out, the dart sits down, the arms fold to their stops; then the winch, and the dart slides over the soil away from us"""
    D = anchor_scene("g_home"); F, n, t, r = D.F, D.n, D.t, D.r; H, T0, R0, sits, home = lets_go(D)
    ten = F.S("tension_n", t); D.run(hp(string(smooth(0.5 / 1.6 * np.sqrt(np.maximum(ten, 0.4) / 0.00062), 0.03), 0.002 * np.abs(r.standard_normal(n)) * (ten > 3), r, 30, 0.5, 8.0), 260), -52); far_machine(D, tempo(D, "motor_wheel", R0), -28, False)
    q = t[::480]; x = np.array([(F.m.dart(b) @ [75.0, 0, -21, 1])[:3] for b in F.tm(q)]); pd = np.array([F.pan(scene(p, F.o)) for p in x]); v = np.abs(speed(np.interp(t, q, x[:, 0]), 0.03)) / 1000 * np.clip((t - R0) / 0.012, 0, 1); d, p = np.interp(t, q, pd[:, 1]), np.clip(np.interp(t, q, pd[:, 0]), -1, 1); s = soil(smooth(1500 * v * np.exp(0.55 * slow(n, 0.075, r) + 0.35 * slow(n, 0.24, r)), 0.006), r, 0.40, p, 0.10, 1.9, 0.8, 0.45); s = s + 0.35 * np.stack([conv(s[:, h], H) for h in (0, 1)], -1); D.run2(s * (d.min() / d)[:, None] ** 0.8, -20); a = R0 + 0.15
    while a < F.sec + 0.3: i = min(int(a * SR), n - 1); D.put(a, knock(r.uniform(0.0004, 0.0012), H, r, 0.3), r.uniform(-25, -16) + 16 * np.log10(d.min() / d[i]), p[i]); a += r.uniform(0.07, 0.24)          # stones and lumps under the hollow shell
    D.put(R0 + 0.03, knock(0.0014, H, r), -15); D.log = [(T0, "drills turn back"), (sits, "dart sits down"), (home, "arms folded"), (R0, "winch pulls")]; return D


def g_home3(kind=None):
    """the same beginning; the second camera stands beside the rover: the dart slides up to it, its tail goes up and the nose drags behind, it hangs, goes over the roller, falls into the rail and slides back to its place"""
    D = anchor_scene("g_home"); F, n, t, r = D.F, D.n, D.t, D.r; e, HI, c = F.e, F.env["H"], F.env["c"]; H, T0, R0, sits, home = lets_go(D, F.at(e["reel0"])); lift, hang, seat = F.at(HI.lift0), F.at(HI.t1), F.at(e["seated"]); B = big_bodies()
    ten = F.S("tension_n", t); D.run(hp(string(smooth(0.5 / 1.6 * np.sqrt(np.maximum(ten, 0.4) / 0.00062), 0.03), 0.002 * np.abs(r.standard_normal(n)) * (ten > 3), r, 30, 0.5, 8.0), 260), -52); far_machine(D, tempo(D, "motor_wheel", R0), -27, False)
    q = np.arange(n // 240 + 2) / 200.0; M_ = [HI.dart(b) for b in F.tm(q)]; way = np.array([(m @ [75.0, 0, 0, 1])[:3] for m in M_]); pd = np.array([F.pan(scene(p, F.o), a) for p, a in zip(way, q)]); px, d = np.clip(np.interp(t, q, pd[:, 0]), -1, 1), np.interp(t, q, pd[:, 1]); near = (d.min() / d) ** 0.8; k = int(np.searchsorted(q, c))
    def fast(x):                                                                    # how fast something goes in the film (m/s); where the film jumps to the second camera nothing moves
        v = np.abs(np.gradient(x, q, axis=0)); v = v if v.ndim == 1 else np.linalg.norm(v, axis=1); v[k - 2:k], v[k:k + 3] = v[k - 3], v[k + 3]; return smooth(np.interp(t, q, v), 0.03) / 1000
    v = fast(np.array([m[0, 3] for m in M_])) * np.interp(t, [R0, R0 + 0.012, lift, hang - 0.12, hang], [0, 1, 1, 0.5, 0]); s = soil(smooth(1500 * v * np.exp(0.55 * slow(n, 0.075, r) + 0.35 * slow(n, 0.24, r)), 0.006), r, 0.40, px, 0.10, 1.9, 0.8, 0.45); s = s + 0.35 * np.stack([conv(s[:, h], H) for h in (0, 1)], -1); D.run2(s * near[:, None], -20); a = R0 + 0.15
    while a < lift + 0.3: i = int(a * SR); D.put(a, knock(r.uniform(0.0004, 0.0012), H, r, 0.3), r.uniform(-25, -16) + 20 * np.log10(near[i]), px[i]); a += r.uniform(0.07, 0.24)          # stones and lumps under the hollow shell
    D.put(R0 + 0.03, knock(0.0014, H, r), -15); at = lambda x: float(px[int(x * SR)]); put_soil(D, hang, soil(np.interp(np.arange(int(0.7 * SR)) / SR, [0, 0.03, 0.2, 0.7], [140, 80, 14, 2]), r, 0.4, at(hang), 0.2, 1.7, 0.2, 0.2), -23); D.put(hang, creak(0.10, r, 45, 80, H), -25, at(hang))          # the nose leaves the ground, crumbs fall
    tilt = np.interp(F.tm(t), F.m.t, F.m.states["dart_pitch_deg"]); up = t > hang + 0.05; touch = first(up & (np.abs(tilt) < 89), t); lies = first((t > touch) & (np.abs(tilt - 34.0) < 0.5), t); slide = fast(way)          # from here on the same sounds as in m_glass_launcher
    D.put(touch, knock(0.0012, mix((H, 1.0), (B["rail"], 0.4)), r, 0.3), -17, at(touch)); D.put(lies, knock(0.0008, mix((H, 1.0), (B["rail"], 0.9)), r, 0.3), -11, at(lies)); D.put(lies + 0.045, knock(0.0006, mix((H, 0.7), (B["rail"], 1.0)), r, 0.3), -17, at(lies))
    D.run(conv(D.noise(lambda f, q: hump(f, 800.0, 8, 8)), H) * smooth(np.clip(slide / 0.5, 0, 1.3) * np.interp(t, [touch, touch + 0.02, lies, lies + 0.02, seat, seat + 0.01], [0, 0.45, 0.45, 1, 1, 0]), 0.008), -31, px); y, z = click((0.141, 0.052, 0.006), "PPA-CF", mix((B["rail"], 1.0), (H, 0.8)), r, 0.8); D.put(seat, y, -8, at(seat), z)
    D.log = [(T0, "drills turn back"), (sits, "dart sits down"), (home, "arms folded"), (R0, "winch pulls"), (c, "second camera"), (lift, "tail goes up"), (hang, "dart hangs"), (touch, "dart at the roller"), (lies, "dart in the rail"), (seat, "dart seated")]; return D


def o_scoop_cut(kind=None):
    """the line comes up out of the sand and is tight, the scoop tips and its nose bites; then dry sand runs and rubs, deeper and louder the harder the line pulls, the line's note climbs with the calculated force;
    it stops, the last grains trickle, plastic and line creak under the load"""
    D = Desk("o_scoop_cut"); F, n, t, r = D.F, D.n, D.t, D.r; d = np.load(os.path.join(C.SRC, "data", "scoop_cut.npz")); P = d["path"].astype(float); q = np.arange(n // 240 + 2) / 200.0; w = np.array([np.mean([F.tm(a + b) for b in np.linspace(-0.16, 0.16, 17)]) for a in q]) / 1000          # as in the recipe: the times are rounded off
    at = lambda k: np.interp(t, q, np.interp(w, P[:, 0], P[:, k])); x, z, a, ten = at(1), at(2), at(3), at(4); end = float(P[-1, 0]); v = np.abs(speed(np.interp(t, q, w), 0.03)); turn = np.abs(speed(np.degrees(a), 0.03)); T1, T2, T3 = float(F.pts[1, 0]), F.at(12.0), F.at(1000 * end - 2)
    B = unit(mix((unit(body(*plate(0.137, 0.150, 0.0035, "PLA", 20, r, 0.10))), 1.0), (unit(body(*plate(0.215, 0.019, 0.0105, "PLA", 12, r, 0.09))), 0.7))); deep = np.clip(ten / 50.0, 0, 1); px = np.clip(-0.25 + 0.0 * t, -1, 1)
    D.run(hp(string(smooth(0.5 / 1.3 * np.sqrt(np.maximum(ten, 0.6) / 0.00062), 0.03), 0.0025 * np.abs(r.standard_normal(n)) * (t > T1) * (0.15 + deep) * np.interp(t, [T3, T3 + 0.7], [1, 0.12]), r, 30, 0.6, 8.0), 200), -35, -0.4)
    D.run(lp(hp(r.standard_normal(n), 1200), 5200) * smooth(np.interp(t, [T1 - 0.45, T1 - 0.08, T1 + 0.02], [0, 1, 0]), 0.02), -36, -0.4); D.put(T1, knock(0.0010, B, r, 0.3), -12, -0.1); D.put(T2, thump(120, 0.12, r, 0.7), -12, 0.1); D.put(T2, knock(0.0008, B, r, 0.3), -13, 0.1)          # the line lifts out of the sand; tight; the nose goes in
    quiet = 1 - 0.75 * sum(np.exp(-((t - b - 0.02) / 0.10) ** 2) for b in (T1, T2, T3))          # the sand steps back for a moment where something happens
    D.run2(quiet[:, None] * soil(smooth(5 * turn * (t < T2 + 0.6) + 2600 * v * (0.25 + deep) * np.exp(0.40 * slow(n, 0.09, r) + 0.25 * slow(n, 0.3, r)), 0.01), r, 0.08, 0.0, 0.30, 1.2, 0.9, 0.55), -19); D.run(D.noise(lambda f, q: hump(f, 2600.0, 9, 8)) * smooth(v * (0.3 + deep), 0.03) * quiet, -27)          # dry sand: many small light grains, a hiss over them
    b = T2 + 0.5
    while b < T3: D.put(b, knock(r.uniform(0.0004, 0.0010), B, r, 0.4), r.uniform(-34, -27), r.uniform(-0.2, 0.2)); b += r.uniform(0.12, 0.40)          # single stones on the blade
    for b in (T3 - 0.55, T3 - 0.30, T3 + 0.42): D.put(b, creak(r.uniform(0.08, 0.15), r, r.uniform(38, 60), r.uniform(60, 100), B), r.uniform(-28, -23), r.uniform(-0.2, 0.2))
    D.put(T3, thump(88, 0.18, r, 0.5), -12); D.put(T3, knock(0.0012, B, r, 0.3), -11); put_soil(D, T3, soil(np.interp(np.arange(int(1.1 * SR)) / SR, [0, 0.03, 0.4, 1.1], [300, 160, 24, 2]), r, 0.05, 0.1, 0.3, 1.2, 0.3, 0.2), -25)
    D.log = [(T1, "line tight"), (T2, "nose bites"), (T3, "sand holds")]; return D


def s_lay_scoop(kind=None):
    """the scoop comes down on the sand; the finger goes, it leans back, the coins knock once; the finger brings it down again; the cord gets tight and draws, dry sand runs; then the long pull, deeper and louder, until it stands still"""
    D = Desk("s_lay_scoop"); n, t, r = D.n, D.t, D.r; d = np.load(os.path.join(C.SRC, "data", "lay_film.npz")); T = {k: float(v) for k, v in zip(d["names"], d["times"])}; P = d["poses"]; at = lambda k: np.interp(t, np.arange(len(P)) / C.FPS, P[:, k])
    a, x, z = np.degrees(at(0)), at(1), at(2); v, turn, deep = np.abs(speed(x, 0.04)), np.abs(speed(a, 0.04)), np.clip(-z / 0.08, 0, 1); T0, T1, T2, T3, T4 = T["down"] - 0.10, float(np.argmax(np.degrees(P[:130, 0]) > -8.0)) / C.FPS, T["laid"] - 0.05, T["draw"], T["stop"] - 0.05
    B = unit(mix((unit(body(*plate(0.137, 0.150, 0.0035, "PLA", 20, r, 0.10))), 1.0), (unit(body(*plate(0.215, 0.019, 0.0105, "PLA", 12, r, 0.09))), 0.7))); pull = t > T3 - 0.05; quiet = 1 - 0.7 * sum(np.exp(-((t - b - 0.02) / 0.10) ** 2) for b in (T0, T1, T2, T3, T4))
    D.put(T0, thump(130, 0.10, r, 0.7), -15); D.put(T0, knock(0.0009, B, r, 0.3), -14, 0.1); put_soil(D, T0, soil(np.interp(np.arange(int(0.5 * SR)) / SR, [0, 0.03, 0.5], [120, 60, 2]), r, 0.05, 0.1, 0.3, 1.2, 0.3, 0.2), -26)
    D.put(T1, thump(96, 0.16, r, 0.6), -11, 0.1); D.put(T1, knock(0.0012, B, r, 0.3), -11, 0.1); D.put(T1 + 0.05, knock(0.0004, B, r, 0.5), -20, 0.15); put_soil(D, T1, soil(np.interp(np.arange(int(0.8 * SR)) / SR, [0, 0.03, 0.3, 0.8], [220, 110, 16, 2]), r, 0.05, 0.1, 0.3, 1.2, 0.3, 0.2), -24)          # it lies on its back: the coins knock on the blade
    D.put(T2, thump(130, 0.10, r, 0.6), -16); D.put(T2, knock(0.0008, B, r, 0.3), -16); D.run(lp(hp(r.standard_normal(n), 1200), 5200) * smooth(np.interp(t, [T3 - 0.5, T3 - 0.08, T3 + 0.02], [0, 1, 0]), 0.02), -37, -0.4); D.put(T3, knock(0.0009, B, r, 0.3), -14, -0.1)
    D.run2(quiet[:, None] * soil(smooth(3 * turn * (t > T["fall"]) + 3600 * v * pull * (0.25 + deep) * np.exp(0.40 * slow(n, 0.09, r) + 0.25 * slow(n, 0.3, r)), 0.01), r, 0.08, 0.0, 0.30, 1.2, 0.9, 0.55), -20); D.run(D.noise(lambda f, q: hump(f, 2600.0, 9, 8)) * smooth(v * pull * (0.3 + deep), 0.03) * quiet, -28)
    ten = np.interp(t, [T3 - 0.02, T3 + 0.1, T["drawn"], T["pull"], T["pull"] + 0.3, T4], [0.6, 4, 15, 13, 20, 50]); D.run(hp(string(smooth(0.5 / 1.3 * np.sqrt(ten / 0.00062), 0.03), 0.0025 * np.abs(r.standard_normal(n)) * pull * (0.1 + ten / 60) * np.interp(t, [T4, T4 + 0.7], [1, 0.12]), r, 30, 0.6, 8.0), 200), -36, -0.4)
    for b in (T4 - 0.5, T4 - 0.25, T4 + 0.35): D.put(b, creak(r.uniform(0.08, 0.15), r, r.uniform(38, 60), r.uniform(60, 100), B), r.uniform(-28, -24), r.uniform(-0.2, 0.2))
    D.put(T4, thump(88, 0.18, r, 0.5), -13); D.put(T4, knock(0.0011, B, r, 0.3), -12); put_soil(D, T4, soil(np.interp(np.arange(int(0.8 * SR)) / SR, [0, 0.03, 0.3, 0.8], [260, 130, 20, 2]), r, 0.05, 0.1, 0.3, 1.2, 0.3, 0.2), -25)
    D.log = [(T0, "set down"), (T1, "leans back"), (T2, "down again"), (T3, "cord tight"), (T4, "sand holds")]; return D


def u_turned_pull(kind=None):
    """the two pins come out of the plastic; the cord gets tight; four seconds long the sticks go round: wood and twine creak, sand rubs and runs under the wheels, a little water moves in the bottles; then it stands still"""
    D = Desk("u_turned_pull"); n, t, r = D.n, D.t, D.r; d = np.load(os.path.join(C.SRC, "data", "turn_film.npz")); T = {k: float(v) for k, v in zip(d["names"], d["times"])}; u = np.interp(t, np.arange(len(d["turn"])) / C.FPS, d["turn"]); v = np.abs(speed(u, 0.05)); v = v / v.max(); T0, T1, T2, T3 = T["pin1"] + 0.28, T["pin2"] + 0.28, T["tight"], T["stop"] - 0.02
    B = unit(mix((unit(body(*plate(0.176, 0.232, 0.004, "PLA", 20, r, 0.10))), 1.0), (unit(body(*plate(0.03, 0.009, 0.008, "PLA", 10, r, 0.09))), 0.6))); W = unit(body(*plate(0.32, 0.010, 0.010, "PLA", 12, r, 0.12))); near = np.interp(t, [T["near"] - 0.02, T["near"] + 0.02], [0.6, 1.0]); quiet = 1 - 0.7 * sum(np.exp(-((t - b - 0.02) / 0.10) ** 2) for b in (T0, T1, T2, T3))
    for b, a in ((T["pin1"] + 0.05, T0), (T["pin2"] + 0.05, T1)): D.run(lp(hp(r.standard_normal(n), 900), 5200) * smooth(np.interp(t, [b, b + 0.06, a - 0.02, a], [0, 1, 0.8, 0]), 0.01), -37, 0.1); D.put(a, knock(0.0006, B, r, 0.35), -12, 0.1); D.put(a + 0.03, knock(0.0004, B, r, 0.5), -21, 0.1)          # it rubs in its hole and comes free
    D.run(lp(hp(r.standard_normal(n), 1200), 5200) * smooth(np.interp(t, [T2 - 0.45, T2 - 0.06, T2 + 0.02], [0, 1, 0]), 0.02), -38, 0.3); D.put(T2, knock(0.0009, B, r, 0.3), -14, 0.1)
    D.run2((quiet * near)[:, None] * soil(smooth(520 * v * np.exp(0.40 * slow(n, 0.09, r) + 0.30 * slow(n, 0.3, r)), 0.01), r, 0.08, 0.0, 0.30, 1.2, 0.9, 0.55), -21); D.run(D.noise(lambda f, q: hump(f, 2400.0, 9, 8)) * smooth(v * near, 0.03) * quiet, -30)          # dry sand under four wheels
    b = T["go"] + 0.35
    while b < T3 - 0.2: D.put(b, creak(r.uniform(0.07, 0.16), r, r.uniform(45, 80), r.uniform(60, 110), W), r.uniform(-30, -24), r.uniform(-0.25, 0.25)); b += r.uniform(0.35, 0.75)          # wood in its twine
    b = T["go"] + 0.5
    while b < T3 + 0.7: D.put(b, thump(r.uniform(190, 330), r.uniform(0.05, 0.10), r, 0.4), r.uniform(-36, -30), r.uniform(-0.2, 0.2)); b += r.uniform(0.25, 0.6)                                    # water in the bottles
    D.put(T3, thump(100, 0.14, r, 0.5), -15); D.put(T3, knock(0.0010, B, r, 0.3), -14); put_soil(D, T3, soil(np.interp(np.arange(int(0.8 * SR)) / SR, [0, 0.03, 0.3, 0.8], [200, 100, 14, 2]), r, 0.05, 0.1, 0.3, 1.2, 0.3, 0.2), -26)
    D.log = [(T0, "pin out"), (T1, "second pin out"), (T2, "cord tight"), (T3, "sand holds")]; return D


def p_drill_cut(kind=None):
    """as e_drills: motors, thread, soil and the stop; then the line comes up off the ground and gets tight, and the soil takes the load"""
    D = Desk("p_drill_cut"); F, n, t, r = D.F, D.n, D.t, D.r; c = F.m.dart(F.e["anchored"]) @ [75, 0, 0, 1]; F.o = (c[0] - 25.0, c[1], C.GZ); into = drills(D, "b"); pod = F.J("dart_pod_L", t); vp = np.abs(speed(pod, 0.03)); H = hull(); arm_motor(D, 95.0 * smooth(np.clip(vp / 6.0, 0, 1.6) ** 0.5 * (vp > 0.8), 0.04), -33); T0, T1 = F.env["TIGHT"]
    a, stop, fin = first(vp > 0.8, t), first(pod > 49.55, t), F.at(F.e["anchored"]); y, s = click((0.034, 0.019, 0.012), "PPA-CF", H, r, 0.7); D.put(a, y, -20, 0, s); D.put(stop, knock(0.0014, H, r), -15); D.put(stop + 0.03, creak(0.16, r, 38, 24, H), -20)
    D.run(lp(hp(r.standard_normal(n), 900), 4200) * smooth(np.interp(t, [T0, T1 - 0.05, T1 + 0.02], [0, 1, 0]), 0.02), -33, -0.5); ten = np.interp(t, [T1 - 0.05, T1 + 0.25], [0.4, 17.0]); D.run(hp(string(smooth(0.5 / 1.6 * np.sqrt(ten / 0.00062), 0.03), 0.02 * (np.abs(t - T1) < 0.004) + 0.0010 * np.abs(r.standard_normal(n)) * (t > T1), r, 34, 0.7, 9.0), 240, 2), -33, -0.4)
    D.put(T1, knock(0.0009, H, r, 0.3), -10); D.put(T1, thump(100, 0.14, r, 0.5), -14); put_soil(D, T1 + 0.03, soil(np.interp(np.arange(int(0.9 * SR)) / SR, [0, 0.03, 0.3, 0.9], [120, 80, 16, 2]), r, 0.4, 0.0, 0.3, 1.6, 0.3, 0.3), -23)
    for b in (T1 + 0.22, T1 + 0.55): D.put(b, creak(r.uniform(0.08, 0.14), r, r.uniform(40, 60), r.uniform(60, 95), H), r.uniform(-28, -24))
    D.log = [(a, "arms swing"), (F.at(F.e["drills0"]), "drills turn"), (into, "into the soil"), (stop, "arms at the stop"), (T1, "line tight")]; return D


def r_two_grounds(kind=None):
    """two darts at once: motors on both sides; left the thread works in crumbly soil and gets deeper, right the point only scrapes in one place"""
    N20 = L.n20_case(); D = Desk("r_two_grounds"); F, n, t, r = D.F, D.n, D.t, D.r; H = hull(); q = json.load(open(os.path.join(C.REPO, "docs/next_version/drill_bite/timeline/measured.json"))); s = F.tm(t); DP = {k: smooth(np.interp(s, q["t"], q["data"][g + "|second|90 s, rope"]["q"][1]), 0.12) for k, g in (("bed", "dug bed"), ("lawn", "settled loam"))}
    a0, down, hit, end = F.at(0.0) if F.at(0.0) > 0 else 0.4, F.at(3.4), F.at(1.1), 7.5; T0, T1 = F.env["TIGHT"]; quiet = 1 - 0.8 * sum(np.exp(-((t - b - 0.02) / 0.09) ** 2) for b in (a0, down, T1)); arm_motor(D, 95.0 * smooth(np.interp(t, [a0 + 0.03, a0 + 0.12, down - 0.06, down - 0.01], [0, 1, 1, 0]), 0.03), -30); on = smooth(np.interp(t, [a0 + 0.12, a0 + 0.4, end - 0.2, end + 0.2], [0, 1, 1, 0]), 0.03)
    for side, p, g, load in ((-1, -0.55, "bed", np.clip(DP["bed"] / 54, 0, 1)), (1, 0.55, "lawn", 0.25 + 0 * t)):
        ph = 2 * np.pi * 1.7 * t + 0.6 * side; bite = (0.55 + 0.4 * np.sin(ph) + 0.2 * np.sin(2 * ph + 0.7)).clip(0.05, 1.4); D.run(lp(conv(motor(1.7 * RATIO * on * (1 - 0.08 * load * bite) * (1 + 0.013 * side), r, POLES, 1, 150.0, brush=0.7, tone=1.2, hiss=0.3), N20), 3000, 1), -31, p)
        if g == "bed": v = np.abs(speed(DP["bed"], 0.05)); D.run2(soil(quiet * smooth((26 * v + 60 * load * on + 25 * on * (t > hit)) * bite ** 1.4 * np.exp(0.4 * slow(n, 0.2, r)), 0.005), r, 0.45, p, 0.14, 1.75, 0.5, 0.3), -20)
        else: D.run2(soil(quiet * smooth(34 * on * (t > hit) * bite ** 2.2, 0.005), r, 0.25, p, 0.10, 1.2, 0.9, 0.2), -27)
    y, z = click((0.034, 0.019, 0.012), "PPA-CF", H, r, 0.7); D.put(a0, y, -14, 0, z)
    for p in (-0.5, 0.5): D.put(hit + 0.012 * (p > 0), knock(0.0011, H, r, 0.3), -18, p); D.put(down + 0.015 * (p > 0), knock(0.0014, H, r), -8, p)
    D.run(lp(hp(r.standard_normal(n), 900), 4200) * smooth(np.interp(t, [T0 + 0.05, T1 - 0.05, T1 + 0.02], [0, 1, 0]), 0.02), -36, 0.0); D.put(T1, knock(0.0007, H, r, 0.3), -9)
    D.log = [(a0, "arms swing"), (hit, "points on the ground"), (down, "arms at the stop"), (T1, "line tight")]; return D


# ------------------------------------------------------------------------------------------------ h, i the two machines go together
def what(i):
    """what a part is for the ear"""
    q = i.split(":")[-1]
    if "screw" in q or i.startswith("s:"): return "screw"
    if "insert" in q or i.startswith("i:"): return "insert"
    for k, w in (("cell_pad", "soft"), ("bumper", "soft"), ("nose", "soft"), ("cell_", "metal"), ("n20", "metal"), ("_motor", "metal"), ("gearbox", "metal"), ("sprag", "metal"), ("backstop", "metal"), ("spring", "spring"), ("contacts", "metal"), ("wire", "wire"), ("lead", "wire"), ("pcb", "board"), ("perfboard", "board"), ("deck2", "board"), ("bms", "board"), ("jst", "board"), ("camera", "board"), ("fuse", "board"), ("jetson", "board"), ("capacitor", "board"), ("shaft", "metal" if i.startswith("d:") else "part")):
        if k in q: return w
    return "part"


def building(name):
    """every group clicks in at the moment the picture brings it home; how it sounds comes from the size, thickness and material of its largest part and from what it goes into"""
    D = Desk(name); F, n, r = D.F, D.n, D.r; pl, ev = C.arrivals(F.name); dart = name.startswith("h"); Z, P = C.sizes(F.name), C.places(F.name); B = big_bodies(); H = hull(); ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0.0), 1.0)); yaw = lambda q: -72.0 * (1 - ease(q / sum(pl.down))) if dart else 150.0 * (1 - ease(q / (pl.length - 0.3))); seen = []
    def pan(k, q): p = np.array(P.get(k, P["d:frame"] if dart else P["launch_side_r"]), float); p = (p + [-80, 0, 21]) / 1000 if dart else scene(p, (-66.0, 125.0, C.GZ)); a = np.radians(yaw(q)); c, s = np.cos(a), np.sin(a); return float(np.clip(F.pan((c * p[0] - s * p[1], s * p[0] + c * p[1], p[2]))[0], -0.9, 0.9))
    for e in ev:
        t = e["t"]; main = max(e["ids"], key=lambda i: np.prod(Z.get(i, ([8, 5, 4], ""))[0])); size, mat = Z.get(main, ([11.0, 5.0, 5.0], "bought")); size = np.array(size) / 1000; k = what(main); p = pan(main, t); vol = float(np.prod(size) * 1e6); near = sum(abs(q - t) < 0.09 for q in seen); seen.append(t); D.mark(t, main.split(":")[-1])
        d = -19 + 3.4 * np.log2(np.clip(vol, 0.25, 700.0)) ** 1 * 0.42 - 1.2 * near + 1.0 * r.standard_normal(); base = H if dart else B["deck"] if P.get(main, [0, 0, 0])[2] < -120 else mix((B["wall"], 1.0), (B["rail"], 0.5)) if "launch" in main or "rail" in main else B["stand"]          # large parts louder, a crowd of parts softer
        m = int((t - e["t0"] + 0.02) * SR); D.put(e["t0"], tvnoise(m, r, lambda f, q: hump(f, 560.0 / (1 + 6 * size[1]), 7, 8)) * np.sin(np.pi * np.linspace(0, 1, m) ** 0.55) ** 2, -56 + min(5.0, 40 * size[0]), p)          # the way there: hardly any air
        if k == "screw":
            turn = min(0.42, t - e["t0"])
            for j, i in enumerate(e["ids"][:3]): y, s = screw(turn * (1 if j == 0 else r.uniform(0.8, 1.0)), 1.6, base, r, r.uniform(0.93, 1.07)); D.put(t + (r.uniform(-0.020, 0.028) if j else 0), y, -17 - 3 * (j > 0) - 1.0 * near + r.standard_normal(), pan(i, t), s)
        elif k == "insert": D.put(t, knock(0.00020, mix((unit(body([3900, 6200, 8600.0], [0.03, 0.02, 0.012], [1, 0.6, 0.3], 0.04)), 0.5), (unit(base), 1.0)), r), -18 - near, p)
        elif k == "soft": y, s = click(size, "TPU", base, r, 0.35, snap=False); D.put(t, y, d - 2, p, s)
        elif k == "wire": m = int(0.12 * SR); D.put(t - 0.08, tvnoise(m, r, lambda f, q: hump(f, 1700.0, 8, 9)) * np.hanning(m), -38, p)
        elif k == "spring":
            D.put(t, hp(coil(0.4, r, turns=12, top=3900, t60=0.22), 350) if dart else hp(coil(1.1, r, t60=0.75, bright=1.2, pitch=r.uniform(0.97, 1.03)), 110), -21, p)          # a small contact spring, or one of the three long ones
            for q in (0.0, r.uniform(0.028, 0.045)): D.put(t + q, knock(0.00025, mix((unit(body([2300, 3350, 4700, 6900.0], [0.07, 0.05, 0.035, 0.02], [0.7, 1, 0.6, 0.3], 0.09)), 0.5), (B["small"], 0.5), (B["rail"], 0.7)), r), -15, p)          # both hooks over their pins
        else:
            y, s = click(size, "board" if k == "board" else mat if mat in L.MAT else "bought", base, r, 1.05 if k == "part" else 0.85, 0.02, k != "metal"); D.put(t, y, d, p, s)
            if k == "metal" and vol > 0.8: D.put(t, knock(0.0006, unit(body(np.array([760, 1180, 1730, 2600.0]) * (6.0 / max(vol, 6.0)) ** 0.15, [0.03, 0.028, 0.02, 0.015], [1, 0.8, 0.5, 0.3], 0.04)), r), d - 2, p)          # solid metal: short and dull
            if vol > 120: D.put(t, thump(150, 0.07, r, 0.1), d - 11, 0.6 * p)
    for w, a, b in pl.grow: m = int((b + 0.05) * SR); D.put(a, tvnoise(m, r, lambda f, q: hump(f, 1000.0 if w in ("rope", "knot") else 1500.0, 7, 9)) * np.sin(np.linspace(0, np.pi, m)) ** 1.2 * np.exp(0.4 * slow(m, 0.03, r)), -47, 0.1)          # wires and line slide into place
    if dart: a = sum(pl.down) - 0.10; D.put(a, knock(0.0018, mix((H, 1.0), (unit(body([130, 190, 280], [0.08, 0.06, 0.045], [1, -0.8, 0.5], 0.1)), 0.9)), r), -9); D.mark(a, "set down")
    return D


# ------------------------------------------------------------------------------------------------ j the catch from close, k the dart as glass
def j_gears(kind=None):
    """close to the big gear: tooth after tooth pulls the sled back, nearly at real speed (the pauses are cut out); then time slows down, the last tooth slides off, the sled is gone"""
    D = Desk("j_gears"); F, n, t, r = D.F, D.n, D.t, D.r; B = big_bodies(); t0 = F.at(F.e["fire3"]) - 0.12; sled = F.J("launch_carriage", t); side = dict(motor_gearbox=0.45, motor_pinion=0.40, launch_big_gear=0.12, winch_drum=-0.30, winch_sw_index=-0.25, launch_rail_front=0.30, launch_carriage=-0.12); pan = lambda k: side.get(k, 0.0)
    rate = np.gradient(F.tm(t)) * SR; live = smooth(np.where(rate > 5, 0.0, 1.0), 0.004) * (t < t0); drive, gear, slide, lev = (F.J(k, t) for k in ("launch_drive", "launch_big_gear", "winch_collar_slide", "winch_idx_lever")); vd = speed(drive, 0.004) * (live > 0.5); force = (4.0 + 0.114 * (24 + sled)) / 34.2; seat = mix((B["wall"], 1.0), (B["whole"], 0.7), (B["rail"], 0.7), (B["gear"], 0.6)); take = mix((B["gear"], 0.8), (B["wall"], 0.7), (B["sled"], 0.6))
    D.run(D.noise(lambda f, q: hump(f, 1300.0, 7, 8)) * smooth(np.clip(vd / 90.0, 0, 1.2), 0.006) * live, -35, pan("launch_carriage"))          # tooth slides on tooth, the sled on its rail
    for a, b, _ in C.runs(t, vd, 6.0, 0.03):
        if b - a < 0.04: continue
        D.mark(a, "gear takes the sled"); f = float(force[int(b * SR)]); D.put(a, knock(0.00040, take, r, 0.3), -15, pan("launch_big_gear"))
        if live[min(int((b + 0.02) * SR), n - 1)] > 0.5: D.mark(b, "gear rests"); D.put(b - 0.003, knock(0.00070, seat, r, 0.2), -9, pan("launch_big_gear")); D.put(b, coil(0.45, r, t60=0.30), -27, pan("launch_rail_front"))          # the pause that is cut out of the film cuts its sound too
        D.put(a + 0.35 * (b - a), creak(min(0.10, 0.5 * (b - a)), r, 100, 170, B["wall"]), -25 + 6 * f, 0.1)
    for a, _ in C.crossings(t, gear, np.arange(-360, 0, 9.0) + 3.0):          # 40 teeth: every 9 degrees the next one comes into the rack
        if a < t0 and live[int(a * SR)] > 0.5: D.mark(a, "tooth"); D.put(a, knock(0.00028, mix((B["gear"], 1.0), (B["sled"], 0.9)), r, 0.4), -14 + r.standard_normal(), pan("launch_big_gear")); D.put(a + 0.0025, knock(0.0006, mix((B["rail"], 1.0), (B["wall"], 0.6)), r, 0.3), -17, 0.0)
    for a, d in C.crossings(t, slide, [-5.3]):
        if d < 0 and a < t0 and live[int(a * SR)] > 0.5: D.mark(a, "collar in"); D.put(a, knock(0.00026, mix((B["drum"], 1.0), (B["small"], 0.5), (B["stand"], 0.5)), r, 0.3), -17, pan("winch_drum"))
    for a, d in C.crossings(t, lev, [-0.35]):
        if a < t0 and live[int(a * SR)] > 0.5: D.put(a, knock(0.0002, B["lever"], r), -25, pan("winch_sw_index"))
    return let_go(D, "c", pan, np.interp(t, [F.at(F.e["home"]), F.at(F.e["sep"]) + 0.3], [0.0, 0.8]), t0, -5.0)


def skin(D, x, px, high=1.0):
    """the border between plastic and glass runs along the machine (x): a very soft rubbed glass, only as long as it runs. high: a larger thing has a lower glass. Returns how fast it runs"""
    n, r = D.n, D.r; vx = np.abs(speed(x, 0.03)); vx = vx / vx.max(); G = body(high * np.array([1174.7, 1760.0, 2349.3, 2960.0, 3520.0, 4699.0]), [1.1, 0.9, 0.75, 0.6, 0.5, 0.35], [1.0, 0.7, 0.5, 0.22, 0.2, 0.1]); G = G * np.minimum(1, np.arange(len(G)) / (0.03 * SR)); D.run(conv(hp(r.standard_normal(n), 800) * vx ** 1.3 * np.exp(0.35 * slow(n, 0.07, r)), G), -34, 0.6 * px); D.run(D.noise(lambda f, s: hump(f, 3600.0, 6, 9)) * vx ** 1.5, -46, 0.8 * px); return vx


def k_glass(kind=None):
    """the skin of the dart turns clear, the small motors inside get to work one after the other, in the air, without soil; then everything folds back and the skin closes"""
    D = Desk("k_glass"); F, n, t, r = D.F, D.n, D.t, D.r; g = np.arange(0, D.n / SR + 0.005, 0.005); q = F.inner(("x", "leg", "pod", "a"), g); x, leg, pod, aug = (np.interp(t, g, q[k]) for k in ("x", "leg", "pod", "a")); H = hull(); ang = 2 * np.pi * g / F.sec; px = np.interp(t, g, [np.clip(F.pan((np.cos(a) * (v - 0.078), np.sin(a) * (v - 0.078), 0.101))[0], -1, 1) for a, v in zip(ang, q["x"])])
    vx = skin(D, x, px)
    up = lambda v, lim: C.runs(t, v, lim); vl, vp, va = speed(leg, 0.02), speed(pod, 0.02), speed(aug, 0.02); D.log += [(first(vx > 0.05, t), "skin turns clear"), (up(vx, 0.05)[-1][0], "skin comes back")]
    # leg, arms: a small gear motor each; the picture starts and stops them softly, so do the motors
    case = L.n20_case(); w = 118.0 * smooth(np.clip(np.abs(vl) / 150.0, 0, 1.5) ** 0.55 * (np.abs(vl) > 3), 0.03); D.run(lp(conv(motor(w, r, POLES, 1, 118.0, tone=1.1, hiss=0.5) + 0.35 * motor(w, r, 23, 1, 118.0, tone=0, hiss=0), case), 4200, 1), -28, -0.12); w = 95.0 * smooth(np.clip(np.abs(vp) / 62.0, 0, 1.5) ** 0.55 * (np.abs(vp) > 1.5), 0.03); D.run(lp(conv(motor(w, r, POLES, 1, 95.0, tone=1.2, hiss=0.5), case), 3800, 1), -29, 0.0)
    for m, v, end, names, size, lim in ((leg, vl, 178.0, ("leg over", "leg folded"), (0.130, 0.036, 0.006), 0.4), (pod, vp, 49.75, ("arms at the stop", "arms folded"), (0.034, 0.019, 0.012), 0.15)):
        out, back = first(m > end - lim, t), first((m < lim) & (t > F.sec / 2), t); D.log += [(out, names[0]), (back, names[1])]
        for a, d in ((out, -7), (back, -4)):
            for j in range(1 if m is leg else 2): y, z = click(size, "PPA-CF", H, r, 0.85, snap=a is back); D.put(a + 0.019 * j, y, d - 2 * j + (2 if m is leg else 0), 0.12 * (1 - 2 * j) if m is pod else -0.1, z)
    # the drills: one turn, free in the air
    v = np.abs(va) / 360; Y = np.zeros((n, 2)); D.log.append((first(v > 0.02, t), "drills turn"))
    for sg in (1, -1):
        w = v * (1 + 0.017 * sg) * RATIO * 2 * (1 - 0.05 * np.clip(slow(n, 0.25, r), -1, 1)); z = np.zeros(n)
        for k, a in ((0, 0.50), (1, 0.75), (2, 0.6), (3, 0.4)): p = 2 * np.pi * np.cumsum(w * PINION / 2.73 ** k) / SR; z += a * np.sin(p + 0.7 * np.sin(p / PINION) + 0.25 * slow(n, 0.01, r)) * (1 + 0.35 * slow(n, 0.03, r)) * (w / 150.0) ** 1.1
        Y += place(L.eq(conv(motor(w, r, POLES, 1, 150.0, brush=0.8, tone=0.8, hiss=0.5) + 0.020 * z, case), [(100, 0), (1500, 0), (3000, -5), (6000, -12), (12000, -26)]), 0.2 * sg)
    D.run2(Y, -28); return D


# ------------------------------------------------------------------------------------------------ m the launcher as glass, in a circle
def m_glass_launcher(kind=None):
    """the walls turn clear; motor and gears pull the sled back tooth by tooth against the springs; it lets go, about ten times slower than real; then the motor turns the other way and winds
    line and dart in; the walls come back. Everything stands still at both ends, so it can run in a circle"""
    D = Desk("m_glass_launcher"); F, n, t, r = D.F, D.n, D.t, D.r; B = big_bodies(); H = hull(); P = C.places(F.name); g = np.arange(0, F.sec + 0.002, 0.004); T1, T2 = F.pts[0, 0], F.pts[-1, 0]; j = lambda k: f'J["{k}"]'; spot = [f"(Q @ [80.0, 0, 0, 1])[{k}]" for k in range(3)]
    x, main, cam, turn, now, gear, sled, slide, drum, *way = (np.interp(t, g, v) for v in F.inner(["x", "main", "D_", "piv.rotation_euler[2]", "t", j("launch_big_gear"), j("launch_carriage"), j("winch_collar_slide"), j("winch_drum"), *spot], g).values()); way = scene(np.stack(way, -1), (-66.0, 125.0, C.GZ))
    def side(p):                                                                            # a point of the launcher, which turns on its table -> side of the picture, for the whole film; the camera looks along (0.90, 0.95, -0.26)
        c, s = np.cos(turn), np.sin(turn); a, b, h = c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1], p[..., 2] - 0.19; l = np.array([0.90, 0.95, -0.26]); z = (l[0] * a + l[1] * b + l[2] * h) / np.linalg.norm(l) + cam * np.linalg.norm(l); return np.clip((l[1] * a - l[0] * b) / np.hypot(l[0], l[1]) / z * 50 / 18, -1, 1)
    row = lambda k: side(scene(P[k], (-66.0, 125.0, C.GZ))); pan = lambda k, a: float(row(k)[int(a * SR)]); vx = skin(D, x, side(np.stack([x, 0 * x, 0 * x + 0.2], -1)), 0.75); D.mark(first(vx > 0.05, t), "walls turn clear"); D.mark(C.runs(t, vx, 0.05)[-1][0], "walls come back")
    # the motor: 0.75 turns a second at its white wheel in real life; faster in the picture means a little higher, slow motion a little lower
    vm = speed(main, 0.01); vw = np.abs(vm) * 2.75 / 360; on = smooth((vw > 0.01) * 1.0, 0.02); pull = np.where(t < F.at(F.e["release"]), (4.0 + 0.114 * (24 + sled)) / 34.2, 0) * on; back = (t > T2) & (vm < 0); w = smooth(37.5 * (vw / 0.75) ** 0.55 * (1 - 0.22 * pull), 0.01); load = (0.40 + 0.60 * pull) * (1 - 0.62 * back)          # winding in is light work and a long stretch: it stays behind the draw
    D.run(conv(motor(w, r, 12, 1, 45.0, tone=1.0, hiss=0.7), L.wiper_case()) * load, -28.5, 0.8 * row("motor_gearbox")); D.run(mesh(teeth(2.75 * main, 16, load, r, ref=400.0), mix((B["gear"], 1.0), (B["stand"], 0.8)), r, 0.00045), -31.5, row("motor_pinion")); D.run(mesh(teeth(1.5 * main, 26, (0.4 + 0.6 * back) * on, r, ref=700.0), mix((B["row"], 0.6), (B["stand"], 1.0)), r, 0.0009), -37, row("winch_idler_2"))
    for a, b, d in C.runs(t, vm, 30.0, 0.8): D.mark(a, "motor on"); D.put(a, knock(0.0005, mix((B["stand"], 1.0), (B["row"], 0.5)), r), -22 if d > 0 else -19, pan("motor_pinion", a)); D.put(b, knock(0.0009, B["stand"], r), -25, pan("motor_pinion", b))
    for q, d in C.crossings(t, slide, [-5.3, -0.25]):
        if (q < T1) == (slide[int(q * SR)] < -2): w_ = "drum free" if q < T1 else "collar in"; D.mark(q, w_); D.put(q, knock(0.0003, mix((B["drum"], 1.0), (B["small"], 0.5), (B["stand"], 0.5)), r, 0.3), -21 if q < T1 else -17, pan("winch_drum", q))
    # tooth after tooth comes into the rack (40 teeth: every 9 degrees), each one a little harder than the one before; springs and plastic answer
    into = mix((B["gear"], 1.0), (B["sled"], 0.9)); under = mix((B["rail"], 1.0), (B["wall"], 0.6)); a = first(sled > 0.5, t); D.mark(a, "gear takes the sled"); D.put(a, knock(0.0005, mix((B["wall"], 0.8), (B["small"], 0.5), (B["rail"], 0.6)), r, 0.3), -18, pan("launch_big_gear", a))
    for q, _ in C.crossings(t, gear, np.arange(-360, 0, 9.0) + 3.0):
        if a + 0.05 < q < T1: f = float(pull[int(q * SR)]); d = -20 + 8 * f + 0.8 * r.standard_normal(); D.mark(q, "tooth"); D.put(q, knock(0.00030, into, r, 0.4), d, pan("launch_big_gear", q)); D.put(q + 0.0025, knock(0.0007, under, r, 0.3), d - 1, pan("launch_carriage", q)); D.put(q, coil(0.30, r, t60=0.22), d - 11, pan("launch_rail_front", q))
    for q, c in ((0.45, 0.05), (0.70, 0.07), (0.90, 0.10), (0.99, 0.14)): q = first(pull > q * pull.max(), t); D.put(q, creak(c, r, 80, 150, B["wall"]), -30 + 6 * c / 0.14, pan("launch_side_r", q))
    D.run(D.noise(lambda f, q: hump(f, 1200.0, 7, 8)) * smooth(np.clip(speed(sled, 0.01) / 90.0, 0, 1.2) * (t < T1), 0.01), -40, row("launch_carriage"))
    let_go(D, 2.0, lambda k: pan(k, 4.5), side(way), T1, -5.0, False, T2)
    # line on the drum, every turn with its own hump; the dart comes over the roller and slides down into the rail
    ph = np.radians(drum); vd = np.clip(np.abs(speed(drum, 0.02)) / 1200.0, 0, 1.2) * back; A = 1 + 0.42 * np.sin(ph) + 0.16 * np.sin(2 * ph + 1.1); D.run(D.noise(lambda f, q: hump(f, 1500.0, 6.5, 9.0)) * smooth(vd, 0.02) * A * np.exp(0.2 * slow(n, 0.02, r)), -40, row("winch_drum"))
    tilt = np.interp(now, F.m.t, F.m.states["dart_pitch_deg"]); hang = first((t > T2) & (tilt < -89.5), t); touch = first((t > hang) & (tilt > -89), t); lies = first((t > touch) & (tilt > 33.5), t); seat = first(now >= F.e["seated"], t); px = side(way); at = lambda q: float(px[int(q * SR)]); v = np.linalg.norm(np.stack([speed(way[:, k], 0.02) for k in range(3)]), axis=0)
    D.mark(touch, "dart at the roller"); D.put(touch, knock(0.0012, mix((H, 1.0), (B["rail"], 0.4)), r, 0.3), -21, at(touch)); D.mark(lies, "dart in the rail"); D.put(lies, knock(0.0008, mix((H, 1.0), (B["rail"], 0.9)), r, 0.3), -15, at(lies)); D.put(lies + 0.045, knock(0.0006, mix((H, 0.7), (B["rail"], 1.0)), r, 0.3), -21, at(lies))
    D.run(conv(D.noise(lambda f, q: hump(f, 800.0, 8, 8)), H) * smooth(np.clip(v / 0.5, 0, 1.3) * np.interp(t, [touch, touch + 0.02, lies, lies + 0.02, seat, seat + 0.01], [0, 0.45, 0.45, 1, 1, 0]), 0.008), -37, px); y, z = click((0.141, 0.052, 0.006), "PPA-CF", mix((B["rail"], 1.0), (H, 0.8)), r, 0.8); D.mark(seat, "dart seated"); D.put(seat, y, -11, at(seat), z); return D


def h_build_dart(kind=None): return building("h_build_dart")
def i_build_launcher(kind=None): return building("i_build_launcher")
def turn_dart(kind=None): return Desk("turn_dart")
def turn_launcher(kind=None): return Desk("turn_launcher")
FILMS = {f.__name__: f for f in (turn_dart, turn_launcher, a_draw, b_shot, c_flight, d_righting, e_drills, f_pull, g_home, h_build_dart, i_build_launcher, j_gears, k_glass, m_glass_launcher)}
LATER = {f.__name__: f for f in (d_righting2, g_home3, o_scoop_cut, p_drill_cut, r_two_grounds, s_lay_scoop, u_turned_pull)}          # later versions of a film that show something else, so they have sounds of their own; all others are made like the first version


# ------------------------------------------------------------------------------------------------ the finished track of one film
AIR, ROOM, TURN = -47.0, -58.0, -46.0          # wind and room under the sounds, and the room alone in the two films that run in a circle, dB
LUFS = dict(a_draw=-18, b_shot=-19, c_flight=-21, d_righting=-22, e_drills=-19, f_pull=-20, g_home=-20, h_build_dart=-23, i_build_launcher=-22, j_gears=-20, k_glass=-25, m_glass_launcher=-23, o_scoop_cut=-21, p_drill_cut=-19, r_two_grounds=-21, s_lay_scoop=-21, u_turned_pull=-21)
START = dict(a_draw=3.0, b_shot=14.0, c_flight=23.0, d_righting=31.0, e_drills=42.0, f_pull=52.0, g_home=62.0, o_scoop_cut=70.0, p_drill_cut=42.0, r_two_grounds=31.0, s_lay_scoop=14.0, u_turned_pull=23.0)          # which piece of the one bed of air a film takes
CIRCLE = ("m_glass_launcher",)          # films with sounds that run in a circle
_AIR = {}


def air(n, at=0.0):
    """a piece of the one bed of air"""
    if "x" not in _AIR: _AIR["x"] = L.outdoors(80 * SR)
    a = int(at * SR); return _AIR["x"][a:a + n]


def sounds(name, kind=None, parts=None):
    """the sounds of a film in their place (echo), made as loud as they belong"""
    one = C.first_of(name); _NOW[one] = name
    try: D = (LATER.get(name) or FILMS[one])(kind)
    finally: _NOW.pop(one)
    X = D.X
    if parts is not None: parts.extend(D.log)
    if one not in LUFS: return X
    X = L.in_place(X, L.field() if one in OUT else L.studio()); return X * db(LUFS[one] - L.loudness(X[: C.frames(name) * SR // C.FPS]))


def finish(X, top=-1.6, cut=62):
    """last hand: no rumble that small machines do not make, a soft top like that of a real microphone, peaks held"""
    X = np.stack([hp(L.eq(X[:, h], [(20, 0), (7000, 0), (11000, -1.5), (16000, -5), (22000, -14)]), cut) for h in (0, 1)], -1); return L.limit(X, top)


def film(name, kind=None, parts=None):
    n = C.frames(name) * SR // C.FPS; one = C.first_of(name)
    if name.startswith("turn"): return L.room(n) * db(TURN + 20), 0.0                          # only the room: it runs in a circle
    if one in CIRCLE:                                                                          # what still rings at the end goes on at the beginning
        Y = sounds(name, kind, parts); X = Y[:n].copy(); X[:len(Y) - n] += Y[n:]; X = X + L.room(n) * db(ROOM + 20)
        for _ in range(2): X = X * db(LUFS[one] - L.loudness(X)); X, held = finish(np.r_[X, X, X]); X = X[n:2 * n]
        return X, held
    X = sounds(name, kind, parts)[:n] + (air(n, START[one]) * db(AIR + 20) if one in OUT else L.room(n) * db(ROOM + 20))
    for _ in range(2): X = X * db(LUFS[one] - L.loudness(X)); X, held = finish(X)
    return L.ends(X), held
