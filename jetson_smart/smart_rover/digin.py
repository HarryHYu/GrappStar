"""How fast does a wheel dig in? Read from a film from the side.   python3 -m smart_rover digin --film x.mp4 [more films]

Paper dots: BLUE on the middle of the wheel, RED beside it on the same paper, two GREEN ones on the tin (against shake and a crooked phone).
Everything is counted for each TURN of the wheel, not for each second. So slow motion and the speed of the motor make no difference.
Then it puts the curve into the simulation of the early warning and says: in time, yes or no."""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from dataclasses import dataclass, field

import cv2
import numpy as np

FIRST, STUCK = .20, .95                  # part of the way that is lost: "first slip", "stuck" (the same 95 % as in early_trials)
SMOOTH = .12                             # turns over which the way is compared
SPEEDS = (.1, .2, .4)


class Bad(Exception):
    """one plain sentence for the person"""


# -------------------------------------------------------------------------------------------------------------- finding the dots
def _white(img):
    """takes a yellow lamp and a dark room out of the picture: the brightest things (paper, salt) become white"""
    f = img.astype(np.float32)
    top = np.percentile(f[::4, ::4].reshape(-1, 3), 97, axis=0)
    return np.clip(f / np.maximum(top, 12), 0, 1)


def blobs(img):
    """{"b","g","r": [(x, y, area, roundness)]} the strongly coloured spots, biggest first"""
    f = cv2.GaussianBlur(_white(img), (3, 3), 0)
    b, g, r = cv2.split(f)
    out, big = {}, img.shape[0] * img.shape[1] * .03
    for name, a, x, y in (("b", b, g, r), ("g", g, b, r), ("r", r, b, g)):
        c = a - cv2.max(x, y)
        peak = float(np.sort(c[::3, ::3].ravel())[-12:].mean())
        lim = max(.12, .45 * peak)
        n, _, st, mid = cv2.connectedComponentsWithStats((c > lim).astype(np.uint8), connectivity=8)
        q = []
        for i in range(1, n):
            x0, y0, w, h, area = st[i]
            if area < 12 or area > big:
                continue
            fill = area / (math.pi / 4 * max(w, h) ** 2)          # 1 for a full round spot
            if fill > .45:
                q.append((float(mid[i][0]), float(mid[i][1]), float(area), min(1.0, fill)))
        out[name] = sorted(q, key=lambda s: -s[2] * s[3])[:6]
    return out


@dataclass
class Track:
    t: np.ndarray                        # s of the film
    turn: np.ndarray                     # turns of the wheel, grows
    way: np.ndarray                      # mm forward
    sink: np.ndarray                     # mm down
    seen: float = 1.0                    # part of the pictures with the blue dot and the red one
    notes: list = field(default_factory=list)
    holes: list = field(default_factory=list)            # (from, to) in turns: here the blue dot was away, the way is only a straight line


def _fill(t, v):
    ok = ~np.isnan(v)
    return np.interp(t, t[ok], v[ok])


def follow(pictures, dot_mm=11.0, stop_after=9000):
    """pictures: (seconds, image) one after another. dot_mm: middle of the blue dot to middle of the red one."""
    T, B, R, G, last = [], [], [], [], None
    for t, img in pictures:
        if img.shape[1] > 1100:
            k = 960 / img.shape[1]
            img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        s = blobs(img)
        pair = None
        for b in s["b"]:
            for r in s["r"]:
                d, dia = math.hypot(r[0] - b[0], r[1] - b[1]), 2 * math.sqrt(b[2] / math.pi)
                if .8 * dia < d < 6 * dia and (last is None or math.hypot(b[0] - last[0], b[1] - last[1]) < 4 * dia):
                    q = b[2] * b[3] * r[2] * r[3]
                    if pair is None or q > pair[0]:
                        pair = (q, b, r)
        if pair:
            b, r = pair[1], pair[2]
        else:                                                    # the red one is under the salt: the blue one alone still tells the way
            near = [x for x in s["b"] if last is not None and math.hypot(x[0] - last[0], x[1] - last[1]) < 3 * math.sqrt(last[2])]
            b, r = (near[0] if near else None), None
        if b:
            last = b
        T.append(t)
        B.append(b[:3] if b else (np.nan,) * 3)
        R.append(r[:3] if r else (np.nan,) * 3)
        G.append([x[:2] for x in s["g"][:2]])
        if len(T) >= stop_after:
            break
    if len(T) < 15:
        raise Bad("The film is too short. Film at least 2 seconds.")
    T, B, R = np.array(T, float), np.array(B, float), np.array(R, float)
    sb, sr = ~np.isnan(B[:, 0]), ~np.isnan(R[:, 0])
    if sb.mean() < .3 or sr.sum() < 12:
        raise Bad("I can't find the dots: a blue one on the middle of the wheel, a red one beside it. More light, dots bigger in the picture, no other blue or red things there.")
    whole = B[:, 2] > .7 * np.nanmedian(B[:, 2])                 # half covered: its middle would be wrong
    B[~whole] = np.nan
    d = np.hypot(R[:, 0] - B[:, 0], R[:, 1] - B[:, 1])
    dist = np.nanmedian(d)
    good = (np.abs(d - dist) < .12 * dist) & (R[:, 2] > .6 * np.nanmedian(R[:, 2]))
    if good.sum() < 12:
        raise Bad("The red dot is covered nearly all the time. Hold the phone a little higher, and look that nothing hides the wheel.")
    notes, px = [], dist / dot_mm                                # pixels for each mm

    # the green dots stand still in the real world: take out shake, and make their line level
    n2 = [g for g in G if len(g) == 2]
    if len(n2) > .5 * len(G):
        g0 = np.median([sorted(g) for g in n2[:max(5, len(n2) // 10)]], axis=0)
        off, ang = np.full((len(T), 2), np.nan), np.full(len(T), np.nan)
        for i, g in enumerate(G):
            g = np.array(sorted(g))
            if len(g) == 2 and abs(np.hypot(*(g[1] - g[0])) - np.hypot(*(g0[1] - g0[0]))) < .08 * np.hypot(*(g0[1] - g0[0])):
                off[i], ang[i] = g.mean(0), math.atan2(*(g[1] - g[0])[::-1])
        if (~np.isnan(ang)).sum() < 10:
            raise Bad("The two green dots jump about. Are there other green things in the picture? Take them away.")
        ox, oy, an = _fill(T, off[:, 0]), _fill(T, off[:, 1]), _fill(T, ang)
        c, s = np.cos(-an), np.sin(-an)

        def fixed(P):
            x, y = P[:, 0] - ox, P[:, 1] - oy
            return np.stack([c * x - s * y, s * x + c * y], 1)
        B2, R2 = fixed(B), fixed(R)
    else:
        notes.append("I don't see two green dots. The numbers are right only if the phone stood still and level.")
        B2, R2 = B[:, :2], R[:, :2]
    ang = np.where(good, np.arctan2(R2[:, 1] - B2[:, 1], R2[:, 0] - B2[:, 0]), np.nan)

    # angles come only up to full turns, and the red dot is often under the salt: go on with the speed that it had just before
    idx = np.flatnonzero(~np.isnan(ang))
    gaps = np.diff(idx)
    step = [math.remainder(ang[idx[i + 1]] - ang[idx[i]], 2 * math.pi) / (T[idx[i + 1]] - T[idx[i]]) for i in range(len(idx) - 1) if gaps[i] == 1]
    if len(step) < 8:
        raise Bad("The red dot is not seen in two pictures one after another. Use slow motion and more light.")
    usual, w, th, warned = float(np.median(step)), None, [ang[idx[0]]], False
    recent = [usual]
    for i in range(len(idx) - 1):
        dt = T[idx[i + 1]] - T[idx[i]]
        w = float(np.median(recent[-9:]))
        guess = w * dt
        turn = ang[idx[i + 1]] - ang[idx[i]]
        turn += 2 * math.pi * round((guess - turn) / (2 * math.pi))
        if abs(guess) > 2.5 * math.pi and not warned:
            warned = True
            notes.append("The red dot was away for more than one turn. The turns there are only estimated.")
        th.append(th[-1] + turn)
        recent.append(turn / dt)
    if abs(usual) * float(np.median(np.diff(T))) > .8 * math.pi:
        raise Bad("The wheel turns too fast for this film. Use slow motion.")
    turns = np.interp(T, T[idx], np.array(th)) / (2 * math.pi)
    x, y = _fill(T, B2[:, 0]) / px, _fill(T, B2[:, 1]) / px
    a, b = idx[0], idx[-1] + 1
    sees = np.flatnonzero(~np.isnan(B[:, 0]))
    T, turns, x, y, whole_turns = T[a:b], turns[a:b], x[a:b], y[a:b], turns
    sg = 1 if turns[-1] >= turns[0] else -1                      # y points down: a wheel that rolls to the right turns with growing angle
    at = sg * (whole_turns - turns[0])
    holes = [(float(at[i]), float(at[j])) for i, j in zip(sees[:-1], sees[1:]) if at[j] - at[i] > .10]
    return Track(T, sg * (turns - turns[0]), sg * (x - x[0]), y - np.median(y[:5]), float((good & whole).mean()), notes, holes)


# ------------------------------------------------------------------------------------------------------------------- the curve
@dataclass
class Curve:
    turn: np.ndarray                     # turns since the first slip, 0 ... end, steps of 0.02
    lost: np.ndarray                     # part of the way that is lost, 0 to 1
    sink: np.ndarray                     # sunk deeper since the first slip, in wheel diameters
    stuck: float = None                  # turns from the first slip to "stuck", None = it never stood still
    from_start: bool = False
    name: str = ""
    unsure: float = 0.0                  # so many turns of the digging in were hidden: the answer may be wrong by that much


def curve(k: Track, wheel_mm=40.0) -> Curve:
    end = float(k.turn.max())
    if end < .3:
        raise Bad("The wheel turns less than a third of a turn in this film.")
    up = np.maximum.accumulate(k.turn)
    keep = np.r_[True, np.diff(up) > 1e-6]
    q = np.arange(0, end, .02)
    x, y = np.interp(q, up[keep], k.way[keep]), np.interp(q, up[keep], k.sink[keep])
    n = max(1, int(round(SMOOTH / 2 / .02)))
    a, b = np.clip(np.arange(len(q)) - n, 0, None), np.clip(np.arange(len(q)) + n, None, len(q) - 1)
    lost = np.clip(1 - (x[b] - x[a]) / (math.pi * wheel_mm * (q[b] - q[a])), 0, 1)
    s = np.convolve(np.pad(y, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid") / wheel_mm

    def stays(limit, start=0):                                   # first place from which on it stays there for 1/8 turn
        hold = 6
        for i in range(start, len(q) - hold):
            if (lost[i:i + hold] >= limit).all():
                return i
        return None
    rolls = [i for i in range(len(q) - 6) if (lost[i:i + 6] < .5).all()]           # it may spin a little before it gets going:
    j = stays(STUCK, rolls[-1] if rolls else 0)                                    # stuck is only what comes after it rolled for the last time
    if j is None:
        i = stays(FIRST)
        if i is None:
            return Curve(q, lost, s - s[0])
    else:
        low = np.flatnonzero(lost[:j] < FIRST)                   # the last moment when it still rolled well
        i = int(low[-1]) + 1 if len(low) else 0
    e = q[j] if j is not None else q[-1]
    hidden = sum(b - a for a, b in k.holes if a < e + SMOOTH and b > q[i] - SMOOTH)
    return Curve(q[i:] - q[i], lost[i:], s[i:] - s[i], None if j is None else float(q[j] - q[i]), i == 0, unsure=float(hidden))


def middle(curves):
    """one curve from several films: at each turn the middle loss and depth. A film that is over keeps its last value"""
    q = np.arange(0, max(c.turn[-1] for c in curves) + .01, .02)
    st = [c.stuck for c in curves if c.stuck is not None]
    return Curve(q, np.median([np.interp(q, c.turn, c.lost) for c in curves], 0), np.median([np.interp(q, c.turn, c.sink) for c in curves], 0),
                 float(np.median(st)) if len(st) * 2 > len(curves) else None, any(c.from_start for c in curves), "middle")


# --------------------------------------------------------------------------------------------------- into the early warning's simulation
OFF_S, PERSON_S = .25, 1.0               # until the wheels stand: camera, sums and motor / a person hears, thinks and switches off (guesses)


def warn(c: Curve, v, rover_mm, delay, seed, hz=10):
    """one drive with the measured digging in. (wheels off before it stands still?, m of rim slipped by then, turns since the first slip)"""
    from .camera_motion import Motion
    from .early import DigInWatch
    r = np.random.default_rng(seed)
    w, T0, waste, turns, off = DigInWatch(), float(r.uniform(6, 9)), 0.0, 0.0, None
    base, k, sd = float(r.uniform(0, .3)), float(r.uniform(.85, 1.15)), float(r.uniform(.10, .35))        # as in time_left.py
    for i in range(int((T0 + 30) * hz)):
        t = i / hz
        d = 0.0
        if t >= T0:
            turns = (t - T0) * v / (math.pi * rover_mm / 1000)
            d = 1.0 if c.stuck is not None and turns >= c.stuck else float(np.interp(turns, c.turn, c.lost))
            waste += v * d / hz
        if off is not None and t >= off:
            return (c.stuck is None or turns < c.stuck), waste, turns
        m = Motion(v * k * (1 - base) * (1 - d) * (1 + sd * r.normal()) + .012 * r.normal(), 0.0, sigma_v=.02, ok=bool(r.random() > .03))
        if off is None and t >= T0 and w.update(t, v, 0.0, m).warn:
            off = t + delay
        elif t < T0:
            w.update(t, v, 0.0, m)
    return (c.stuck is None), waste, turns


RIM = {"smooth": (.36, 1.0), "ribbed": (.05, 1.03)}              # m of slipping rim after which backing out fails: middle, spread (evening.py; sums, never tested)


def judge(c: Curve, rover_mm=100.0, n=100, speeds=SPEEDS):
    out = []
    phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2)))                                   # noqa: E731
    for v in speeds:
        q = {"speed": v, "seconds": None if c.stuck is None else c.stuck * math.pi * rover_mm / 1000 / v}
        for who, delay in (("program", OFF_S), ("person", PERSON_S)):
            R = [warn(c, v, rover_mm, delay, s) for s in range(n)]
            rim, turns = np.array([x[1] for x in R]), np.array([x[2] for x in R])
            q[who] = {"in time": int(round(100 * np.mean([x[0] for x in R]))), "rim_cm": 100 * float(np.median(rim)),
                      "deeper_mm": rover_mm * float(np.interp(np.median(turns), c.turn, c.sink)),
                      "back": {k: int(round(100 * np.mean([phi(math.log(m / max(x, 1e-4)) / s) for x in rim]))) for k, (m, s) in RIM.items()}}
        out.append(q)
    return out


def back_s(way_m=.20):
    """seconds that our way out needs for so much way back, if every push brings what it should"""
    from .backout import Rule
    r = Rule()
    return r.wait_s + math.ceil(way_m / r.push_m - 1e-9) * (r.push_m / r.back_speed + r.rest_s)


# --------------------------------------------------------------------------------------------------------------------- the answer
def picture(curves, mid, path):
    W, H, L, R_, T_, B_ = 1400, 900, 130, 130, 110, 120
    im = np.full((H, W, 3), 255, np.uint8)
    end = max(.5, min(mid.turn[-1], (mid.stuck or mid.turn[-1]) + .6))
    deep = max(.05, 1.15 * max(float(c.sink[c.turn <= end].max()) for c in curves))
    X = lambda q: int(L + (W - L - R_) * q / end)                                           # noqa: E731
    Y = lambda p: int(H - B_ - (H - B_ - T_) * p)                                           # noqa: E731
    put = lambda s, x, y, h=.8, col=(40, 40, 40): cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_SIMPLEX, h, col, 2, cv2.LINE_AA)      # noqa: E731
    RED, BLUE = (50, 50, 200), (170, 100, 20)
    for p in (0, .25, .5, .75, 1):
        cv2.line(im, (L, Y(p)), (W - R_, Y(p)), (225, 225, 225), 1)
        put(f"{100 * p:.0f}%", 45, Y(p) + 8, .7, RED)
        put(f"{100 * p * deep:.0f}%", W - R_ + 15, Y(p) + 8, .7, BLUE)
    for i in range(int(end / .25) + 1):
        cv2.line(im, (X(i * .25), Y(0)), (X(i * .25), Y(0) + 8), (120, 120, 120), 2)
        if end <= 3 or i % 4 == 0:
            put(f"{i * .25:g}", X(i * .25) - 18, Y(0) + 38, .7)
    put("turns of the wheel since the first slip", W // 2 - 250, H - 30)
    put("way lost", 45, 50, .9, RED)
    put("sunk deeper, part of the wheel's height", W - 610, 50, .9, BLUE)
    for c, thick in [(c, 1) for c in curves if len(curves) > 1] + [(mid, 4)]:
        m = c.turn <= end
        for v, col in ((c.lost, RED), (c.sink / deep, BLUE)):
            cv2.polylines(im, [np.array([[X(a), Y(b)] for a, b in zip(c.turn[m], v[m])], np.int32)], False, col, thick, cv2.LINE_AA)
    if mid.stuck is not None:
        cv2.line(im, (X(mid.stuck), Y(0)), (X(mid.stuck), Y(1) - 14), (90, 90, 90), 2)
        put("stuck", X(mid.stuck) - 35, Y(1) - 22, .8, (90, 90, 90))
    return cv2.imwrite(path, im)


def report(curves, mid, rover_mm, tell=print):
    for c in curves:
        tell(f"{c.name}: " + (("the wheel slipped for %.2f turns and did not get stuck" % c.turn[-1] if c.lost.max() >= FIRST else "it never slipped") if c.stuck is None else f"stuck {c.stuck:.2f} turns after the first slip" + (" (it slipped from the start of the film)" if c.from_start else "")))
    if mid.stuck is None:
        tell("So it did not get stuck in most of the films. For the curve: put more into the cup, stir the salt again and film again.")
        return None
    st = [c.stuck for c in curves if c.stuck is not None]
    tell(f"\nMIDDLE: {mid.stuck:.2f} turns" + (f" ({min(st):.2f} to {max(st):.2f})" if len(st) > 1 else "") +
         f", then sunk {100 * float(np.interp(mid.stuck, mid.turn, mid.sink)):.0f} % of the wheel's height deeper.")
    J = judge(mid, rover_mm)
    q = next((x for x in J if x["speed"] == .2), J[0])
    tell(f"SECONDS FROM THE FIRST SLIP TO STUCK: {q['seconds']:.1f} at {q['speed']:g} m/s, rover wheel {rover_mm / 10:g} cm high.\n")
    tell("Does the early warning come in time? 100 simulated drives with this curve:")
    tell("speed    seconds   wheels off before it stands still       sunk deeper   way back works (sums)")
    tell("                   by the program     by a person           by then       smooth / ribbed")
    for q in J:
        a, b = q["program"], q["person"]
        w = lambda n: ("YES" if n >= 90 else "NO " if n < 50 else "MAYBE") + f" ({n} of 100)"      # noqa: E731
        tell(f"{q['speed']:.1f} m/s  {q['seconds']:5.1f}     {w(a['in time']):18s} {w(b['in time']):18s}   {a['deeper_mm']:4.0f} mm       {a['back']['smooth']:3d} / {a['back']['ribbed']} of 100")
    tell(f"\nWhat then? Stop, and back at once: 20 cm take about {back_s():.0f} s. Stop alone only keeps it from getting worse. Never go on forward.")
    tell("\"Way back works\" comes from sums that nobody has tested. Your own try with the motor turned round (DIG_IN.md, step 7) is worth more.")
    return J


def film_pictures(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise Bad("is no film that I can play. Take an .mp4 or .mov from the phone.")
    fps = cap.get(cv2.CAP_PROP_FPS)
    fps = fps if 1 <= fps <= 1000 else 30.0
    i = 0
    try:
        while True:
            ok, img = cap.read()
            if not ok:
                break
            yield i / fps, img
            i += 1
    finally:
        cap.release()


def main(argv=None):
    p = argparse.ArgumentParser(prog="python3 -m smart_rover digin", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--film", nargs="+", required=True, help="one film or several of the same test")
    p.add_argument("--wheel", type=float, default=40, help="height of the filmed wheel, mm")
    p.add_argument("--dot", type=float, default=11, help="middle of the blue dot to middle of the red dot, mm")
    p.add_argument("--rover-wheel", type=float, default=100, help="height of the real rover's wheel, mm")
    p.add_argument("--count", action="store_true", help="only count the turns of the wheel in each film (blue dot in the middle, red dot beside it)")
    p.add_argument("--out", help="write the results here (default: beside the first film)")
    a = p.parse_args(argv)
    if not (5 <= a.wheel <= 1000 and 5 <= a.rover_wheel <= 1000 and 1 <= a.dot <= a.wheel / 2):
        print("--wheel and --rover-wheel are heights in mm (5 to 1000), --dot must be smaller than half the wheel. Measure again.")
        return 2
    C = []
    for f in a.film:
        if not os.path.isfile(f):
            print(f"I find no film {f}. Look at its name.")
            return 2
        try:
            k = follow(film_pictures(f), a.dot)
            if a.count:
                T = float(k.t[-1] - k.t[0])
                print(f"{os.path.basename(f)}: {k.turn[-1]:.1f} turns in {T:.1f} s, {60 * k.turn[-1] / max(T, .1):.0f} a minute. Both dots seen in {100 * k.seen:.0f} % of the pictures.")
                continue
            c = curve(k, a.wheel)
        except Bad as e:
            print(f"{f}: {e}")
            return 2
        c.name = os.path.basename(f)
        for n in k.notes:
            print(f"{c.name}: {n}")
        if c.unsure:
            print(f"{c.name}: the blue dot was hidden for {c.unsure:.1f} turns just while the wheel dug in. The answer can be wrong by that much. Better film again.")
        elif k.seen < .4:
            print(f"{c.name}: both dots were seen in only {100 * k.seen:.0f} % of the pictures. Trust this film less.")
        C.append(c)
    if a.count:
        return 0
    mid = middle(C) if len(C) > 1 else C[0]
    J = report(C, mid, a.rover_wheel)
    out = a.out or os.path.splitext(a.film[0])[0]
    try:
        with open(out + "_digin.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["film", "turns since the first slip", "way lost", "sunk deeper / wheel height"])
            for c in C:
                w.writerows([c.name, round(float(x), 2), round(float(y), 3), round(float(z), 4)] for x, y, z in zip(c.turn, c.lost, c.sink))
        with open(out + "_digin.json", "w") as f:
            json.dump({"wheel_mm": a.wheel, "rover_wheel_mm": a.rover_wheel, "stuck_after_turns": [c.stuck for c in C], "warning": J}, f, indent=1)
        if picture(C, mid, out + "_digin.png"):
            print(f"\nThe curve: {out}_digin.png   All numbers: {out}_digin.csv")
    except OSError:
        print("I can't write beside the film. Add for example: --out ~/digin")
    return 0


if __name__ == "__main__":
    sys.exit(main())
