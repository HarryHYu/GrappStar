#!/usr/bin/env python3
"""Every number of the paper, as PLAN.md fixed it.
    python3 ../../../../jetson_smart/tools/fetch_slip.py F1        (FoMo, 160 MB)
    python3 fetch_robival.py F2                                    (ARTEMIS tables, a few MB)
    python3 study.py F1 F2                                         -> numbers.json, tables.txt        (needs numpy, and cv2 for one import)"""
import csv
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..", "..")
sys.path[:0] = [os.path.join(ROOT, "jetson_smart", "tools"), os.path.join(ROOT, "jetson_smart")]
import real_slip as RS  # noqa: E402

HOLD, BUDGET = 3, 4.0                               # samples; false calls per 10 minutes allowed when tuning
NAMES = {"half": "Half lost", "current": "Motor current", "both": "Half lost and current", "up": "Wheels and current up together"}
GRID = {"half": [dict(L=l) for l in (.3, .4, .5, .6, .7)],
        "current": [dict(k=k) for k in (1.2, 1.3, 1.5, 1.8, 2.2)],
        "both": [dict(L=l, k=k) for l in (.3, .4, .5) for k in (1.1, 1.2, 1.3, 1.5)],
        "up": [dict(a=a, b=b) for a in (.02, .05, .1, .2) for b in (.1, .2, .3, .5)]}


# ---------------------------------------------------------------- recordings, all as: wheel m/s, way over ground in the last 1 s (m), current
def last_second(x):
    c = np.r_[0.0, np.cumsum(np.nan_to_num(x))]
    i = np.arange(1, len(x) + 1)
    return c[i] - c[np.maximum(i - 10, 0)]


def signals(name, wheel, way, cur, ok):
    going = wheel > .03
    full = (last_second(going & ok) >= 10)                       # a whole second of forward driving with a known position
    roll = last_second(wheel * .1)
    lost = np.where(full, 1 - way / np.maximum(roll, 1e-6), np.nan)
    return dict(name=name, wheel=wheel, cur=cur, going=going, lost=np.clip(lost, -1, 1.5))


def fomo(folder):
    root, out = os.path.join(folder, "drives"), []
    for n in sorted(os.listdir(root)):
        q = RS.load(os.path.join(root, n))
        if q:
            out.append(signals(n, q["now_wheel"], last_second(q["seen"] * .1), q["now_cur"], q["ok"]))
    return out


def table(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r.get("time.microseconds") or r["log_time"])) if rows else None
    return rows, np.array([int(r.get("time.microseconds") or r["log_time"]) / 1e6 for r in rows])


def artemis_run(d):
    """-> (t, wheel rad/s, effort, way over ground in the last second) at 10 Hz, or why not"""
    try:
        W, tw = table(os.path.join(d, "bogie_dispatcher.motion_status.csv"))
        S, ts = table(os.path.join(d, "gnss.solution.csv"))
    except OSError:
        return "a file is missing"
    if not W or not S:
        return "empty"
    if sum(r["positionType"] == "RTK_FIXED" for r in S) < .9 * len(S):
        return "no RTK position"
    cols = [c[:-6] for c in W[0] if c.endswith(".speed") and "turn" not in c]
    num = lambda v: float(v) if v else np.nan
    om = np.nanmean(np.abs([[num(r[c + ".speed"]) for c in cols] for r in W]), 1)
    ef = np.nanmean(np.abs([[num(r[c + ".effort"]) for c in cols] for r in W]), 1)
    lat, lon = np.array([float(r["latitude"]) for r in S]), np.array([float(r["longitude"]) for r in S])
    xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
    t = np.arange(max(tw[0], ts[0]), min(tw[-1], ts[-1]), .1)
    if len(t) < 30:
        return "too short"
    last = lambda tt: np.clip(np.searchsorted(tt, t, "right") - 1, 0, None)            # the last value that had arrived
    p = xy[last(ts)]
    way = np.r_[np.zeros(10), np.linalg.norm(p[10:] - p[:-10], axis=1)]
    return t, om[last(tw)], ef[last(tw)], way


def artemis(folder):
    """-> (runs for the rules, wheel radius m, what was left out)"""
    runs, left = {}, {}
    for d in sorted(glob.glob(os.path.join(folder, "*", "artemis", "*"))):
        name = d.split(os.sep)[-3] + "/" + os.path.basename(d)
        r = "marked INVALID by its makers" if d.endswith("INVALID") else artemis_run(d)
        if isinstance(r, str):
            left[r] = left.get(r, 0) + 1
        else:
            runs[name] = r
    ratio = np.concatenate([w[(om > .5) & (w > .02)] / np.convolve(om, np.ones(10) * .1)[:len(om)][(om > .5) & (w > .02)]
                            for n, (t, om, ef, w) in runs.items() if n.startswith("straight")])
    radius = float(np.median(ratio))
    out = [signals(n, radius * om, w, ef, np.r_[np.zeros(10, bool), np.ones(len(t) - 10, bool)]) for n, (t, om, ef, w) in runs.items()]
    return out, radius, left


# ---------------------------------------------------------------- events and rules, as in PLAN.md
def events(d):
    """[standstill samples]: came along for 2 s, then 85 % of the way lost for 0.5 s"""
    lost, going, out = d["lost"], d["going"], []
    came, good, armed = False, 0, True
    for i in range(len(lost)):
        if not going[i]:
            came, good, armed = False, 0, True
            continue
        good = good + 1 if lost[i] < .2 else 0
        came |= good >= 20
        if armed and came and np.all(lost[i:i + 5] >= .85) and i + 5 <= len(lost):
            out.append(i)
            armed, came = False, False
        if lost[i] < .5:
            armed = True
    return out


def usual_current(d):
    """middle of the last 30 s of forward driving before this sample (at least 2 s of it)"""
    u, past = np.full(len(d["cur"]), np.nan), []
    for i, (c, g) in enumerate(zip(d["cur"], d["going"])):
        if len(past) >= 20:
            u[i] = np.median(past[-300:])
        if g and np.isfinite(c):
            past.append(c)
    return u


def ahead(x, n, going):
    """mean of the last n samples, only where all n were forward driving"""
    full = np.convolve(going, np.ones(n))[:len(x)] >= n
    return np.where(full, np.convolve(np.nan_to_num(x), np.ones(n) / n)[:len(x)], np.nan)


def calls(d, rule, p):
    """samples at which the rule turns on"""
    g, lost, cur = d["going"], d["lost"], d["cur"]
    with np.errstate(invalid="ignore"):
        if rule == "half":
            x = lost > p["L"]
        elif rule in ("current", "both"):
            x = cur > p["k"] * d["usual"]
            if rule == "both":
                x = x & (lost > p["L"])
        else:
            x = (d["w1"] > (1 + p["a"]) * d["w5"]) & (d["c1"] > (1 + p["b"]) * d["c5"])
    x = x & g
    held = x.copy()
    for k in range(1, HOLD):
        held[k:] &= x[:-k]
        held[:k] = False
    return np.flatnonzero(held & ~np.r_[False, held[:-1]])


def judge(runs, rule, p):
    ev, false, slip, minutes = [], 0, 0, 0.0
    for d in runs:
        on = calls(d, rule, p)
        for s in d["events"]:
            early = [i for i in on if s - 100 <= i <= s - 10]
            late = [i for i in on if s - 10 < i <= s + 50]
            x = dict(run=d["name"], stop=s, result="in time" if early else "late" if late else "missed")
            if early:
                x["seconds"] = (s - early[0]) / 10
                x["rim_m"] = float(np.sum(d["wheel"][early[0]:s]) * .1)
            ev.append(x)
        for i in on:
            if not any(s - 100 <= i <= s + 50 for s in d["events"]):
                w = d["lost"][max(0, i - 9):i + 1]
                if np.any(w[np.isfinite(w)] > .4):
                    slip += 1
                else:
                    false += 1
        minutes += float(d["going"].sum()) / 600
    t = [e["seconds"] for e in ev if e["result"] == "in time"]
    return dict(events=len(ev), in_time=len(t), late=sum(e["result"] == "late" for e in ev), missed=sum(e["result"] == "missed" for e in ev),
                false_slip=round(10 * slip / max(minutes, 1e-9), 2), false_nothing=round(10 * false / max(minutes, 1e-9), 2),
                seconds=round(float(np.median(t)), 1) if t else None, rim_m=round(float(np.median([e["rim_m"] for e in ev if "rim_m" in e])), 2) if t else None,
                minutes=round(minutes, 1), each=ev)


def tune(runs, rule):
    scored = [(judge(runs, rule, p), p) for p in GRID[rule]]
    inside = [(j, p) for j, p in scored if j["false_slip"] + j["false_nothing"] <= BUDGET]
    if inside:
        return max(inside, key=lambda x: (x[0]["in_time"], -(x[0]["false_slip"] + x[0]["false_nothing"])))[1], True
    return min(scored, key=lambda x: x[0]["false_slip"] + x[0]["false_nothing"])[1], False


def margins(runs):
    """seconds from the loss passing 0.2 (and 0.5) for good until the standstill"""
    out = []
    for d in runs:
        for s in d["events"]:
            row = dict(run=d["name"])
            for name, th in (("from_02", .2), ("from_05", .5)):
                i = s
                while i > 0 and d["going"][i - 1] and d["lost"][i - 1] > th:
                    i -= 1
                row[name] = (s - i) / 10
            out.append(row)
    return out


def traces(parts):
    """two events to look at: the winter drive's event of middle length and the ARTEMIS event"""
    def cut(d, s):
        a, b = s - 100, s + 30
        f = lambda x: [None if not np.isfinite(v) else round(float(v), 3) for v in x[a:b]]
        u = d["usual"][s - 100] if np.isfinite(d["usual"][s - 100]) else np.nanmedian(d["cur"][a:s])
        return dict(run=d["name"], lost=f(d["lost"]), wheel=f(d["wheel"]), current=f(d["cur"] / u))
    ev = sorted(((m["from_05"], m["run"]) for m in margins(parts["tune"])))
    d = next(d for d in parts["tune"] if d["name"] == ev[len(ev) // 2][1])
    out = {"FoMo, a winter drive (middle case)": cut(d, d["events"][0])}
    for d in parts["artemis"]:
        if d["events"] and d["events"][0] >= 100:
            out["ARTEMIS, a pull"] = cut(d, d["events"][0])
        elif d["events"]:
            pad = 100 - d["events"][0]
            e = {k: (np.r_[np.full(pad, np.nan), d[k]] if k in ("lost", "wheel", "cur", "usual") else d[k]) for k in d}
            out["ARTEMIS, a pull"] = cut(e, 100)
    return out


def pulling(runs):
    """NOT part of the score (PLAN.md, changes): every ARTEMIS pulling run, seconds from the 'half lost' call to 85 % lost"""
    out = []
    for d in runs:
        on = calls(d, "half", {"L": .5})
        lost = np.nan_to_num(d["lost"])
        still = next((i for i in range(len(lost) - 4) if np.all(lost[i:i + 5] >= .85)), None)
        first = next((int(i) for i in on if still is None or i <= still), None)
        out.append(dict(run=d["name"].split("/")[1].rsplit("-", 6)[0], scored=bool(d["events"]), call=None if first is None else first / 10,
                        standstill=None if still is None else still / 10, seconds=None if first is None or still is None else round((still - first) / 10, 1)))
    return out


def prepare(runs):
    for d in runs:
        d["events"], d["usual"] = events(d), usual_current(d)
        d["w1"], d["w5"] = ahead(d["wheel"], 10, d["going"]), ahead(d["wheel"], 50, d["going"])
        d["c1"], d["c5"] = ahead(d["cur"], 10, d["going"]), ahead(d["cur"], 50, d["going"])
    return runs


def main(fomo_folder, artemis_folder):
    F = prepare(fomo(fomo_folder))
    A, radius, left = artemis(artemis_folder)
    A = prepare(A)
    parts = {"tune": [d for d in F if RS.tuned(d["name"])], "count": [d for d in F if not RS.tuned(d["name"])],
             "artemis": [d for d in A if d["name"].startswith("tensile")], "artemis_straight": [d for d in A if d["name"].startswith("straight")]}
    R = {"sets": {k: dict(runs=len(v), events=sum(len(d["events"]) for d in v), minutes=round(sum(d["going"].sum() for d in v) / 600, 1)) for k, v in parts.items()},
         "artemis_radius_m": round(radius, 3), "artemis_left_out": left, "rules": {}, "margins": {k: margins(v) for k, v in parts.items()}}
    chosen = {r: tune(parts["tune"], r) for r in GRID}
    listed = [("half", {"L": .5}, None, "Half lost, 50 % as it stands")] + [(r, p, ok, NAMES[r] + ", tuned") for r, (p, ok) in chosen.items()]
    for rule, p, ok, label in listed:
        R["rules"][label] = dict(setting=p, inside_budget=ok, **{k: judge(v, rule, p) for k, v in parts.items()})
    R["pulling"] = pulling(parts["artemis"])
    R["traces"] = traces(parts)
    json.dump(R, open(os.path.join(HERE, "numbers.json"), "w"), indent=1)
    lines = [f"sets {json.dumps(R['sets'])}", f"ARTEMIS wheel radius from free driving {radius:.3f} m, left out {left}", ""]
    for label, r in R["rules"].items():
        lines.append(f"{label}  {r['setting']}" + ("" if r["inside_budget"] is not False else "  (no setting under the budget)"))
        for k in parts:
            j = r[k]
            lines.append(f"    {k:17s} in time {j['in_time']:2d}/{j['events']:2d}  late {j['late']:2d}  missed {j['missed']:2d}  false with slip {j['false_slip']:5.2f}  for nothing {j['false_nothing']:5.2f} /10min  median {j['seconds']} s, {j['rim_m']} m")
    for k, m in R["margins"].items():
        if m:
            a, b = np.array([x["from_02"] for x in m]), np.array([x["from_05"] for x in m])
            lines.append(f"margin {k}: n {len(m)}  from 0.2: median {np.median(a):.1f} s ({a.min():.1f} to {a.max():.1f}), under 2 s {int((a < 2).sum())}   from 0.5: median {np.median(b):.1f} s ({b.min():.1f} to {b.max():.1f}), under 2 s {int((b < 2).sum())}, under 1 s {int((b < 1).sum())}")
    open(os.path.join(HERE, "tables.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    import paper
    paper.build(R)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
