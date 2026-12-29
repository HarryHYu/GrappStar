"""The early warning on REAL slipping wheels.   python3 tools/real_slip.py FOLDER [--json F]     (get the folder with tools/fetch_slip.py)

A wheeled robot of about 1.6 m on roads, mud, a quarry and up to 1 m of snow. True speed from satellites, wheel speed from the motors.
Here "the camera" is the true speed plus the scatter that our camera had on other real videos, so this tests the RULE, not the seeing.
Clocks: in some drives satellite and robot clock differ (18.0 s in three). Each drive is shifted to the best fit, and left out when no single shift fits.
Data: "FoMo", Norlab, Universite Laval, CC BY 4.0, https://registry.opendata.aws/fomo-norlab/ , paper https://arxiv.org/abs/2603.08433"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from smart_rover.camera_motion import Motion  # noqa: E402
from smart_rover.early import DigInWatch, EarlyConfig  # noqa: E402

HZ, HALF = 10, .60                                       # half the distance between left and right wheels, m (Warthog)


def rd(f):
    try:
        a = np.genfromtxt(f, delimiter=",", skip_header=1)
        return a if a.ndim == 2 and len(a) > 5 else None
    except OSError:
        return None


def mean(x, n):
    return np.convolve(np.pad(x, n // 2, mode="edge"), np.ones(n) / n, "valid")[:len(x)]


def load(p):
    """one drive at 10 Hz with one clock, or None"""
    try:
        g = np.loadtxt(os.path.join(p, "gt.txt"))[:, :4]
    except OSError:
        return None
    l, r = (rd(os.path.join(p, f"velocity_{s}.csv")) for s in ("left", "right"))
    if l is None or r is None:
        return None
    t0 = g[0, 0]
    gt, lt, rt = g[:, 0] - t0, l[:, 0] / 1e6 - t0, r[:, 0] / 1e6 - t0

    def at(shift, t):
        P = np.stack([np.interp(t + shift, gt, g[:, i]) for i in (1, 2, 3)], 1)
        V = np.zeros(len(t))
        V[3:-3] = np.linalg.norm(P[6:] - P[:-6], axis=1) / (6 / HZ)
        k = np.searchsorted(gt, t + shift).clip(1, len(gt) - 1)
        return P, V, np.convolve(((gt[k] - gt[k - 1]) > .35) | (t + shift < gt[0]) | (t + shift > gt[-1]), np.ones(7), "same") < .5
    t = np.arange(max(lt[0], rt[0]), min(lt[-1], rt[-1]), 1 / HZ)
    L, R = np.interp(t, lt, l[:, 1]), np.interp(t, rt, r[:, 1])
    w = np.abs(mean((L + R) / 2, 5))
    P0, V0, _ = at(0, t)

    def best(a, b, v, lo, hi):
        out = (-9, 0)
        for k in range(lo, hi + 1):
            i0, i1 = max(a, a - k, -k), min(b, b - k, len(v) - k)
            if i1 - i0 > 100 and np.std(w[i0:i1]) > .05 and np.std(v[i0 + k:i1 + k]) > .05:
                out = max(out, (np.corrcoef(w[i0:i1], v[i0 + k:i1 + k])[0, 1], k))
        return out
    c, k = best(0, len(t), V0, -250, 250)
    P, V, ok = at(k / HZ, t)
    loc = [best(a, a + 900, V, -15, 15) for a in range(0, len(t) - 900, 900)]
    loc = [x[1] for x in loc if x[0] > .9]
    if c < .7 or loc and np.percentile(np.abs(loc), 90) > 4:
        return None
    straight = ok & (w > 1.5) & (mean(np.abs(L - R), 5) < .15 * w)
    if straight.sum() < 50:
        return None
    rad = float(np.percentile(V[straight] / w[straight], 60))
    C = [rd(os.path.join(p, f"current_{s}.csv")) for s in ("left", "right")]
    cur = np.sum([np.interp(t, c[:, 0] / 1e6 - t0, np.abs(c[:, 1])) for c in C if c is not None], 0) if any(c is not None for c in C) else np.full(len(t), np.nan)
    course = np.unwrap(np.arctan2(np.gradient(P[:, 1]), np.gradient(P[:, 0])))
    yaw = np.where(V > .3, np.gradient(mean(course, 7)) * HZ, 0.0)
    o = rd(os.path.join(p, "cmd_velocity.csv"))
    order = np.interp(t, o[:, 0] / 1e6 - t0, o[:, 1]) if o is not None else None
    hold = lambda tt, x: x[(np.searchsorted(tt, t, side="right") - 1).clip(0)]              # noqa: E731    the last value that has really arrived
    seen = np.zeros(len(t))
    seen[3:] = np.linalg.norm(P[3:] - P[:-3], axis=1) / (3 / HZ)                      # speed from the last 0.3 s only
    wl, wr = hold(lt, l[:, 1]), hold(rt, r[:, 1])
    hcur = sum(hold(c[:, 0] / 1e6 - t0, np.abs(c[:, 1])) for c in C) if all(c is not None for c in C) else np.full(len(t), np.nan)
    if order is not None:
        order = hold(o[:, 0] / 1e6 - t0, o[:, 1])
    return dict(seen=seen, now_wheel=rad * (wl + wr) / 2, now_turn=np.clip(rad * (wr - wl) / (2 * HALF), -9, 9), now_cur=hcur, t=t - t[0], abs0=t0 + t[0], wheel=rad * (L + R) / 2, turn=np.clip(rad * (R - L) / (2 * HALF), -9, 9), v=V, yaw=np.clip(yaw, -3, 3), ok=ok, cur=cur, order=order, shift=k / HZ, rad=rad)


def digs(q, end=.85):
    """[(begin, stop)]: the wheels turn forward all the time, it came well, then nearly all of the way is lost for 0.5 s or more"""
    w, on = q["wheel"], q["ok"] & (q["wheel"] > .3)
    lost = 1 - q["v"] / np.maximum(w, .3)
    out, i = [], 0
    while i < len(w) - 5:
        if on[i:i + 5].all() and (lost[i:i + 5] >= end).all():
            b = i
            while b > 0 and on[b] and lost[b] >= .20:
                b -= 1
            if on[b] and b > 20 and on[b - 20:b].all():                              # it really drove before, for 2 s at least
                out.append((b, i))
            while i < len(w) and on[i] and lost[i] > .5:
                i += 1
        i += 1
    return out, lost, on


def alarms(q, cfg, seed, alone, scatter=None):
    r = np.random.default_rng(seed)
    sd = r.uniform(.10, .35) if scatter is None else scatter
    w, was, out = DigInWatch(cfg), False, []
    src = q["order"] if alone else q["now_wheel"]                                     # only what was known at that moment
    for i, t in enumerate(q["t"]):
        m = Motion(q["seen"][i] * np.sign(q["now_wheel"][i] or 1) * (1 + sd * r.normal()) + .012 * r.normal(), q["yaw"][i], sigma_v=.02, ok=bool(q["ok"][i]))
        a = (src[i], q["now_turn"][i], m) if alone else (src[i], q["now_turn"][i], m, src[i], q["now_turn"][i])
        on = w.update(t, *a, current=float(q["now_cur"][i]) if np.isfinite(q["now_cur"][i]) else None).warn
        if on and not was:
            out.append(i)
        was = on
    return out


def current_alarms(q, more, need, low=8.0):
    """another rule, only to compare: the motors take `more` times their usual current (middle of the last 20 s of driving) AND `need` of the way is lost"""
    c, w = q["now_cur"], q["now_wheel"]
    drive, usual, u = w > .3, np.full(len(c), np.nan), np.nan
    for i in range(len(c)):
        if i % 10 == 0:
            b = c[max(0, i - 200):i][drive[max(0, i - 200):i]]
            u = np.median(b) if len(b) > 30 else np.nan
        usual[i] = u
    lost = 1 - np.convolve(q["seen"], np.ones(3) / 3)[:len(c)] / np.maximum(w, .3)
    a = drive & q["ok"] & (c > more * np.maximum(usual, low)) & ((lost > need) | (need <= 0))
    return [i for i in range(1, len(a)) if a[i] and not a[max(0, i - 20):i].any()]


def judge(drives, cfg, alone=False, scatter=None, rule=None):
    D, wolf, slip, km, mins = [], 0, 0, 0.0, 0.0
    for n, q in drives.items():
        if alone and q["order"] is None:
            continue
        ev, lost, on = digs(q)
        if rule and not np.isfinite(q["now_cur"]).all():
            continue
        al = current_alarms(q, *rule) if rule else alarms(q, cfg, sum(map(ord, n)), alone, scatter)
        used = set()
        for b, s in ev:
            a = [i for i in al if b - 2 <= i <= s + 50]
            used.update(a)
            D.append({"drive": n, "at": round(float(q["t"][b]), 1), "stop": s, "grow": round((s - b) / HZ, 1), "speed": round(float(np.median(q["wheel"][b:s + 1])), 2),
                      "ahead": round((s - a[0]) / HZ, 1) if a else None})
        for i in al:
            if i in used or q["wheel"][i] <= .05:
                continue
            z = lost[max(0, i - 8):i + 1][on[max(0, i - 8):i + 1]]
            if len(z) and np.max(z) > .42:
                slip += 1
            else:
                wolf += 1
        km += float(np.sum(q["v"][q["ok"]])) / HZ / 1000
        mins += float(np.sum(on)) / HZ / 60
    return D, wolf, slip, km, mins


def say(name, D, wolf, slip, km, mins):
    out = {"dig-ins": len(D)}
    print(f"{name}\n   {len(D)} real dig-ins; {km:.0f} km, {mins:.0f} minutes forward")
    for lab, a, b in (("up to 1 s", 0, 1.05), ("1 to 2 s", 1.05, 2.05), ("2 to 4 s", 2.05, 4.05), ("over 4 s", 4.05, 999), ("all", 0, 999)):
        q = [d for d in D if a <= d["grow"] < b]
        x = [d["ahead"] if d["ahead"] is not None else -9 for d in q]
        out[lab] = {"runs": len(q), "before the stop": sum(v > 0 for v in x), "at least 1 s before": sum(v >= 1 for v in x), "after the stop": sum(-5 <= v <= 0 for v in x), "never": sum(v < -5 for v in x)}
        print(f"   {lab:10s}", *out[lab].items())
    out.update({"cried wolf": wolf, "a real slip but not stuck": slip, "km": round(km, 1), "minutes": round(mins), "wolf in 10 minutes": round(10 * wolf / mins, 2)})
    print(f"   cried wolf {wolf} times ({10 * wolf / mins:.1f} in 10 minutes), warned of a real slip that passed {slip} times")
    return out


def tuned(name):
    return any(d in name for d in ("2024-11", "2025-01"))


TUNED_PICTURES = ("magenta_2025-01-30-15-03", "magenta_2025-03-14-10-27")        # the cure against far trees was chosen on these


def with_pictures(folder, Q, lowest):
    """the whole program on real pictures: camera 0.90 m high, 18.6 degrees down (their calibration), about 5 pictures a second
    right: the speed is wrong by less than 0.1 m/s + 35 %. far too slow: less than 42 % of the true speed, where it is over 0.3 m/s"""
    import cv2
    from grappstar.vision.target import CameraModel
    from smart_rover.camera_motion import MotionEye
    out = []
    for f in sorted(os.listdir(folder)):
        n, stop = f.rsplit("_", 1)
        q, eye = Q[n], MotionEye(CameraModel(738.06, 738.06, 936.5, 594.3, .90, 18.6, calib_size=(1920, 1200)).for_size(960, 600), lowest=lowest)
        w = {"wheel speed known": DigInWatch(EarlyConfig(half_track_m=HALF)), "only the order known": DigInWatch(EarlyConfig(half_track_m=HALF))}
        first, R = {}, []
        for g in sorted(os.listdir(os.path.join(folder, f))):
            t = int(g[:-4]) / 1e6 - q["abs0"]
            i = int(np.clip(round(t * HZ), 0, len(q["t"]) - 1))
            m = eye.update(cv2.imread(os.path.join(folder, f, g)), t)
            true = q["v"][max(0, i - 1)] * np.sign(q["wheel"][i] + 1e-6)
            R.append((m.ok, m.ok and abs(m.v - true) < .1 + .35 * abs(true), abs(true) > .3, m.ok and abs(true) > .3 and m.v / true < .42))
            for name, x in w.items():
                o = (q["now_wheel"][i], q["now_turn"][i])
                e = x.update(t, *(o if name[0] == "w" else (q["order"][i], o[1])), m, *(o if name[0] == "w" else ()))
                if e.warn and name not in first:
                    first[name] = round(float(stop) - q["abs0"] - t, 1)
        R = np.array(R)
        out.append({"drive": n, "part": "chosen on" if n in TUNED_PICTURES else "untouched", "pictures": len(R), "motion seen": int(R[:, 0].sum()), "speed right": int(R[:, 1].sum()),
                    "moving": int(R[:, 2].sum()), "far too slow": int(R[:, 3].sum()), "warned, seconds before the stop": first})
        print("  ", *out[-1].values(), sep=" | ")
    for part in ("chosen on", "untouched"):
        z = [x for x in out if x.get("part") == part]
        k = {a: sum(x[a] for x in z) for a in ("pictures", "motion seen", "speed right", "moving", "far too slow")}
        k["in time"] = {a: sum(x["warned, seconds before the stop"].get(a, -9) > 0 for x in z) for a in ("wheel speed known", "only the order known")}
        k["dig-ins"] = len(z)
        out.append({"sum of": part, **k})
        print("   SUM", part, k)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("--json")
    p.add_argument("--pictures", action="store_true", help="only the part with the pictures")
    a = p.parse_args()
    Q = {}
    pics = os.path.join(a.folder, "pictures")
    a.folder = os.path.join(a.folder, "drives") if os.path.isdir(os.path.join(a.folder, "drives")) else a.folder
    for n in sorted(os.listdir(a.folder)):
        q = load(os.path.join(a.folder, n))
        print(f"{n:28s}", "left out" if q is None else f"clock {q['shift']:+.1f} s, wheel radius {q['rad']:.3f} m, dig-ins {len(digs(q)[0])}")
        if q is not None:
            Q[n] = q
    T = {}
    for part, pick in () if a.pictures else (("all", lambda n: True), ("November to January", tuned), ("March to November, never tuned on", lambda n: not tuned(n))):
        S = {n: q for n, q in Q.items() if pick(n)}
        old, new = EarlyConfig(half_track_m=HALF, memory_s=0), EarlyConfig(half_track_m=HALF)
        for name, x in (("as it was, wheel speed known", (old,)), ("as it was, only the order known", (old, True)), ("with memory, wheel speed known", (new,)),
                        ("with memory, only the order known", (new, True)), ("current 1.5 times the usual, alone", (new, False, None, (1.5, 0))),
                        ("half of the way lost, alone", (new, False, None, (0, .5))), ("half lost AND current 1.3 times the usual", (new, False, None, (1.3, .5)))):
            T[f"{part}: {name}"] = say(f"{part}: {name}", *judge(S, *x))
    if os.path.isdir(pics):
        for name, low in (("as it was", 0.0), ("ground only in the lowest third", .667)):
            print(f"real pictures, {name}: drive | part | pictures | motion seen | speed right | moving | far too slow | warned, seconds before the stop")
            T["real pictures, " + name] = with_pictures(pics, Q, low)
    if a.json:
        if a.pictures and os.path.exists(a.json):
            T = {**json.load(open(a.json)), **T}
        json.dump(T, open(a.json, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
