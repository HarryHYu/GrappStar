#!/usr/bin/env python3
"""Can the dart feel that it slides? Plays good pulls and slides on the computer and asks: which signal of the motion sensor tells them apart?

    python3 feel.py            the table (about 3 minutes), written to feel.txt and feel.json
Nothing here was measured on the dart. M = measured by others or from a data sheet, C = calculated, G = guessed. Every G is a wide range, drawn anew for each pull."""
import json, os, sys
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
HERE = os.path.dirname(os.path.abspath(__file__)); FS, G0 = 200., 9.80665          # the program looks 200 times a second
R = np.pi / 180
LSB = 16 / 4096 * G0                     # M 12 bit over +-8 g (data sheet of the BNO080, page 6 and section 6.6)
NOISE = 150e-6 * G0 * np.sqrt(FS / 2)    # G 150 micro-g per root Hz, usual for such a chip. The data sheet gives none, only "accuracy 0.3 m/s2 while moving" (M)
HEAD_DRIFT = .5 / 60                     # M degrees a second, heading of the game rotation vector
ANG_NOISE = .05                          # G degrees, quick noise of that vector
WANDER = 1.0                             # G degrees: while the rope trembles the vector wanders by up to this (one sigma, 0 to 1), slowly, over 1 to 4 s. The sheet allows 2.5 deg of error in motion (M)
RULE = (4.5, 5.)                         # the proposal: degrees of tilt and of heading, both from the vector (gyroscope inside), against the moment of the anchoring
V = .0153                                # C m/s, the winch at 20 N (systest/results/KNOWN_GAPS.json: 5 cm in 3.3 s)
M, EA, F = .255, 20000., 20.             # C kg; M (1 mm Dyneema, N); the pull at which it slides, N
DEG_PER_MM = 26.2 / 46.3                 # C the nose rises by this when the drills come up 1 mm (drawing)
APART = 46.                              # C mm between the two drills


def ramp(t, t0, T): return np.clip((t - t0) / T, 0, 1)
def smooth(t, t0, T): s = ramp(t, t0, T); return s * s * (3 - 2 * s)


QUIET_START = False                      # True: the rope does not tremble in the first 1.5 s, while the program takes its reference
ROUGH = 1.                               # share of the guessed trembling and jerking of the rope


def world(rng, kind, T):
    """what really happens: forward acceleration, tilt and heading in degrees. In a slide the first 15 s hold"""
    t = np.arange(0, T, 1 / FS); f = np.exp(rng.uniform(np.log(2), np.log(40))); dF = ROUGH * rng.uniform(.1, 3)            # G the winch makes the rope tremble
    ks, z = np.exp(rng.uniform(np.log(5e3), np.log(3e4))), .3; w, w0 = 2 * np.pi * f, np.sqrt(ks / M)                 # G stiffness of the soil round the drills
    amp = dF / ks / np.sqrt((1 - (w / w0) ** 2) ** 2 + (2 * z * w / w0) ** 2)
    a = -amp * w * w * np.sin(w * t + rng.uniform(0, 6.28)); tilt, head = np.zeros_like(t), np.zeros_like(t)
    if QUIET_START: a[t < 1.5] = 0
    y, up, side = min(5., np.exp(rng.normal(0, .6))), rng.uniform(0, 1), rng.uniform(-.5, .5)                        # G a dart that holds gives way by about 1 mm (0.3 to 5), up and to one side
    starts = [2.] if kind != "holds" else [2., 17., 32., 47.]
    for i, s in enumerate(starts):                                                                                   # the rope gets tight: a jerk, then the dart settles
        part = y * (.6 if i == 0 else .4 / 3); rise = np.exp(rng.uniform(np.log(.3), np.log(12)))
        pk, d = ROUGH * rng.uniform(0, 1) * G0, rng.uniform(.01, .03); u = (t - s) / d; a += np.where((u >= 0) & (u < 1), pk * np.sin(2 * np.pi * u), 0)
        g = smooth(t, s, rise); tilt += part * up * DEG_PER_MM * g + rng.uniform(-.3, .3) * g; head += part * side / APART / R * g
        a += np.gradient(np.gradient(part * 1e-3 * g, 1 / FS), 1 / FS)
    if kind == "holds": return t, a, tilt, head, None
    t0 = 15.; on = np.exp(rng.uniform(np.log(.05), np.log(3))); v = V * ramp(t, t0, on); x = np.cumsum(v) / FS        # G how fast the soil gives way
    a += np.gradient(v, 1 / FS); mm = x * 1e3
    if kind == "jerks":                                                                                              # M force drops by 5 to 25 % each time (rods in glass beads, 60 to 100 mm deep), C the rest
        k = EA / rng.uniform(1, 6); m = M + rng.uniform(0, .5); d = F * rng.uniform(.05, .25); jump = d / k; ts = np.pi * np.sqrt(m / k); per = jump / V
        if per > 1.5 * ts:
            n = np.floor(np.maximum(0, t - t0 - on) / per); u = (t - t0 - on) - n * per; hit = (t > t0 + on) & (u < ts)
            a += np.where(hit, jump / 2 * (np.pi / ts) ** 2 * np.cos(np.pi * u / ts), 0)
    if kind == "tips": tilt += np.minimum(26, DEG_PER_MM * rng.uniform(.05, .8) * mm)                                # G the drills climb by 5 to 80 % of the way they slide
    if kind == "turns": head += rng.choice([-1, 1]) * rng.uniform(3, 20) * np.minimum(1, mm / rng.uniform(10, 60))    # G one drill gives way first
    return t, a, tilt, head, t0


def sensor(rng, t, a, tilt, head):
    n = lambda s: rng.normal(0, s, len(t)); th = tilt * R
    ax = np.round((a + G0 * np.sin(th) + n(NOISE)) / LSB) * LSB; ay = np.round(n(NOISE) / LSB) * LSB; az = np.round((G0 * np.cos(th) + n(NOISE)) / LSB) * LSB
    def wander():
        k = 1 / (rng.uniform(1, 4) * FS); s = rng.uniform(0, WANDER); return s * np.sqrt(2 / k) * low0(n(1.), k)
    tilt, head = tilt + wander(), head + wander(); hold = 4                                                                                                         # the attitude comes 50 times a second
    q = lambda v: np.repeat((v + n(ANG_NOISE))[::hold], hold)[:len(t)]
    return ax, ay, az, q(tilt), q(head + rng.uniform(-1, 1) * HEAD_DRIFT * t)


def low0(x, k):
    from scipy.signal import lfilter
    return lfilter([k], [1, k - 1], x)
def low(x, k=.05):
    from scipy.signal import lfilter
    return lfilter([k], [1, k - 1], x, zi=[(1 - k) * x[0]])[0]
def box(x, n): c = np.cumsum(np.concatenate([[0], x])); r = np.empty_like(x); r[n:] = (c[n + 1:] - c[1:-n]) / n; r[:n] = r[n]; return r


def signals(s, t):
    """each is a number that is small while the dart holds"""
    ax, ay, az, qt, qh = s; size = np.sqrt(ax ** 2 + ay ** 2 + az ** 2) / G0; i0 = int(1.5 * FS)
    still = np.abs(size - 1) < .15; u = np.arctan2(ax, az); u = u[np.maximum.accumulate(np.where(still, np.arange(len(u)), 0))]    # as the program: only samples near 1 g move the average
    ang = np.abs(low(u) - np.mean(u[:i0])) / R; off = np.abs(size - 1); h = int(.2 * FS)
    def hold(x): r = np.zeros_like(x); r[h - 1:] = sliding_window_view(x, h).min(1); return r                       # above the line for 200 ms without a break
    T, H = low(qt, .1), low(qh, .1); lag = int(3 * FS); d = lambda v: np.concatenate([np.zeros(lag), v[lag:] - v[:-lag]])
    flat = ax - G0 * np.sin(qt * R)                                                                                  # forward push with the tilt taken out
    shake = np.sqrt(box((flat - box(flat, 40)) ** 2, 100)) / G0
    w = int(.6 * FS); b = int(2 * FS); step = np.abs(box(flat, w) - np.concatenate([np.full(w, flat[:b].mean()), box(flat, b)[:-w]])) * .6 * 1000
    return {"today": hold(np.maximum(ang / 2, off / .15)), "rule": hold(np.maximum(np.abs(T - T[i0]) / RULE[0], np.abs(H - H[i0]) / RULE[1])), "tilt": hold(ang), "vtilt": np.abs(T - T[i0]), "size": hold(off), "head": np.abs(H - H[i0]), "tilt3": np.abs(d(T)), "head3": np.abs(d(H)), "shake": shake, "speed": step}


NAMES = {"tilt": ("tilt since the anchoring, from the push", "deg"), "vtilt": ("tilt since the anchoring, from the gyroscope", "deg"), "size": ("push away from 1 g, 0.2 s long", "g"), "head": ("heading since the anchoring", "deg"), "tilt3": ("tilt in the last 3 s", "deg"),
         "head3": ("heading in the last 3 s", "deg"), "shake": ("shaking forward and back", "g"), "speed": ("speed gained in 0.6 s, summed up", "mm/s")}
SLIDES = {"creeps": "flat and even", "jerks": "in jerks", "tips": "nose comes up", "turns": "turns to one side"}


def play(n, seed=1):
    out = {}
    for kind in ["holds", *SLIDES]:
        rng = np.random.default_rng([seed, len(kind), n]); rows = []
        for _ in range(n):
            t, a, tl, hd, t0 = world(rng, kind, 60 if kind == "holds" else 30); g = signals(sensor(rng, t, a, tl, hd), t)
            rows.append({k: v[int(1.5 * FS):] for k, v in g.items()})
        out[kind] = rows
    return out


def late(rows, line):
    """seconds after the start of the slide until the signal is over the line. An alarm before the slide counts as none"""
    r = []
    for g in rows:
        i0 = int(13.5 * FS); j = np.flatnonzero(g[i0:] > line); r.append(j[0] / FS if len(j) else np.inf)
    return np.array(r)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000; P = play(n); Q = play(n, 2)["holds"]; L = []; J = {}
    p = lambda s="": (L.append(s), print(s))
    p(f"{n} pulls of each kind. The dart is told to say something before it has slid 5 cm, {.05 / V:.1f} s after the start."); p("The line of each signal is set so that 0.5 of 100 good pulls cross it; the false alarms are counted on other good pulls.")
    p(f"{'':46}{'line':>12}{'false':>7} |" + "".join(f"{v:>20}" for v in SLIDES.values())); p(f"{'signal':46}{'':12}{'of 100':>7} |" + f"{'in time / late by':>20}" * 4)
    for k in ["today", "rule", *NAMES]:
        line = 1. if k in ("today", "rule") else float(np.quantile([g[k].max() for g in P["holds"]], .995)); f = 100 * np.mean([g[k].max() > line for g in Q]); row = {"line": line, "false": f}
        s = f"{'TODAY: tilt over 2 deg or 0.15 g for 0.2 s' if k == 'today' else f'NEW: tilt {RULE[0]:g} or heading {RULE[1]:g} deg, 0.2 s' if k == 'rule' else NAMES[k][0]:46}{'' if k in ('today', 'rule') else f'{line:.2f} ' + NAMES[k][1]:>12}{f:7.1f} |"
        for q in SLIDES:
            l = late([g[k] for g in P[q]], line); ok = 100 * np.mean(l <= .05 / V); md = np.median(l); row[q] = {"in_time": ok, "median_s": None if np.isinf(md) else float(md)}; s += f"{ok:10.0f} / {'never' if np.isinf(md) else f'{md:.1f} s':>7}"
        p(s); J[k] = row
    open(os.path.join(HERE, "feel.txt"), "w").write("\n".join(L) + "\n"); json.dump(J, open(os.path.join(HERE, "feel.json"), "w"), indent=1)


def other(n):
    """the same two rules when the guesses are kinder or harsher"""
    global ROUGH, WANDER
    L = ["", "The two rules when the guesses are kinder or harsher: false alarms in 100 good pulls | in time: flat, jerks, nose up, to one side"]; keep = ROUGH, WANDER
    for name, ROUGH, WANDER in (("rope quiet, vector good", .3, .3), ("as above", 1., 1.), ("rope three times as rough", 3., 1.), ("vector twice as bad", 1., 2.)):
        P = play(n, 3)
        for k in ("today", "rule"): L.append(f"{name:28}{'TODAY' if k == 'today' else 'NEW':6} {100 * np.mean([g[k].max() > 1 for g in P['holds']]):5.1f} |" + "".join(f"{100 * np.mean(late([g[k] for g in P[q]], 1) <= .05 / V):6.0f}" for q in SLIDES))
    ROUGH, WANDER = keep; print("\n".join(L)); open(os.path.join(HERE, "feel.txt"), "a").write("\n".join(L) + "\n")


if __name__ == "__main__": main(); other(400)
