#!/usr/bin/env python3
"""The kit's own alarm (jetson_smart/stuck_alarm_kit/stuck_alarm.py) on the same recordings, scored like PLAN.md.
The kit is imported, not changed. A 'call' = its answer leaves 'fine'. Variants are subclass settings only.
    python3 kit_start.py FOMO ARTEMIS ARGO SPICE"""
import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "..", "..", "..", "jetson_smart", "stuck_alarm_kit")]
import start_calls as C  # noqa: E402
import study as S  # noqa: E402
from stuck_alarm import StuckAlarm  # noqa: E402


def steps(t_pos, xy, t):
    """ground speed of each 0.1 s, from the last position that had arrived"""
    p = xy[np.clip(np.searchsorted(t_pos, t, "right") - 1, 0, None)]
    return np.r_[0.0, np.linalg.norm(np.diff(p, axis=0), axis=1)] / .1


def ground(fomo, artemis, argo, spice):
    """run name -> ground speed m/s at 10 Hz (NaN = not known), on the same clock as study.py's signals"""
    out = {}
    for n in sorted(os.listdir(os.path.join(fomo, "drives"))):
        q = S.RS.load(os.path.join(fomo, "drives", n))
        if q:
            out[n] = np.where(q["ok"], q["seen"], np.nan)
    for d in glob.glob(os.path.join(artemis, "*", "artemis", "*")):
        if not d.endswith("INVALID") and not isinstance(S.artemis_run(d), str):
            W, tw = S.table(os.path.join(d, "bogie_dispatcher.motion_status.csv"))
            P, ts = S.table(os.path.join(d, "gnss.solution.csv"))
            lat, lon = np.array([float(r["latitude"]) for r in P]), np.array([float(r["longitude"]) for r in P])
            xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
            out[d.split(os.sep)[-3] + "/" + os.path.basename(d)] = steps(ts, xy, np.arange(max(tw[0], ts[0]), min(tw[-1], ts[-1]), .1))
    for f in glob.glob(os.path.join(argo, "exp*_sensors.txt")):
        pos = [p for p in (f.replace("_sensors", "_plano"), f.replace("_sensors", "_cuesta")) if os.path.exists(p)]
        if pos:
            W, P = np.loadtxt(f, delimiter=","), np.loadtxt(pos[0], delimiter=",")
            out[os.path.basename(f)[:-len("_sensors.txt")]] = steps(P[:, 0], P[:, 1:3], np.arange(max(W[0, 0], P[0, 0]), min(W[-1, 0], P[-1, 0]), .1))
    for f in glob.glob(os.path.join(spice, "*_wodo_data.csv")):
        W = np.loadtxt(f, delimiter=",", skiprows=1, usecols=(0, 1))
        P = np.loadtxt(f.replace("wodo", "mocap"), delimiter=",", skiprows=1, usecols=(0, 1, 3))      # X and Z, Y is up
        W, P = W[np.argsort(W[:, 0])], P[np.argsort(P[:, 0])]
        t = np.arange(max(W[0, 0], P[0, 0]), min(W[-1, 0], P[-1, 0]), .1)
        out[os.path.basename(f)[:-len("_spad_wodo_data.csv")]] = steps(P[:, 0], P[:, 1:], t)
    return out


def kit_calls(G, **settings):
    def calls(d, rule, p):
        a, was, out = StuckAlarm(**settings), "fine", []
        g = G[d["name"]]
        for i, w in enumerate(d["wheel"]):
            gi = g[i] if i < len(g) else np.nan
            state = a.update(int(round(w * 1000)), None if not np.isfinite(gi) else int(round(gi * 1000)))
            if state != "fine" and was == "fine" and d["going"][i]:          # forward only, as the plan counts
                out.append(i)
            was = state
        return np.array(out, int)
    return calls


def main(fomo, artemis, argo, spice):
    F = S.prepare(S.fomo(fomo))
    A = S.prepare(S.artemis(artemis)[0])
    sets = {"FoMo tune": [d for d in F if S.RS.tuned(d["name"])], "FoMo count": [d for d in F if not S.RS.tuned(d["name"])],
            "ARTEMIS pulls": [d for d in A if d["name"].startswith("tensile")], "ARTEMIS straight": [d for d in A if d["name"].startswith("straight")],
            "Argo": C.load("argo.py", argo), "SPICE": C.load("spice.py", spice)}
    G = ground(fomo, artemis, argo, spice)
    for label, kw in (("kit as it is", {}), ("kit, start=20 (quiet 2 s)", dict(start=20)), ("kit, start=30 (quiet 3 s)", dict(start=30))):
        S.calls = kit_calls(G, **kw)
        total, hours, ev, early = 0, 0.0, [0, 0, 0, 0], 0
        print(f"\n== {label}")
        for k, v in sets.items():
            j = S.judge(v, "half", {"L": .5})
            n = round((j["false_slip"] + j["false_nothing"]) * j["minutes"] / 10)
            total, hours, ev = total + n, hours + sum(d["going"].sum() for d in v) / 36000, [a + b for a, b in zip(ev, (j["events"], j["in_time"], j["late"], j["missed"]))]
            for d in v:
                run = C.streak(d["going"])
                early += sum(1 for i in S.calls(d, "half", None) if run[i] <= 30 and not any(s - 100 <= i <= s + 50 for s in d["events"]))
            print(f"  {k:17s} events {j['events']:2d}: in time {j['in_time']:2d} late {j['late']:2d} missed {j['missed']:2d} | other calls {n:3d} in {j['minutes']:5.1f} min")
        lo, hi = C.poisson(total, hours)
        print(f"  ALL: events {ev[0]}: in time {ev[1]} late {ev[2]} missed {ev[3]} | other calls {total} in {hours * 60:.0f} min = {total / hours:.0f} per hour (95 %: {lo:.0f} to {hi:.0f}); of them within 3 s of a start: {early}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
