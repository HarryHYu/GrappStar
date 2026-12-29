#!/usr/bin/env python3
"""What the readers asked for, computed beside study.py (which is not changed). All of it was added AFTER the results were seen.
    python3 study2.py FOMO ARTEMIS        -> numbers2.json, tables2.txt"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import study as S  # noqa: E402

HALF, CURRENT = "Half lost, 50 % as it stands", "Motor current, tuned"


def group(run):
    """what the robot moved on. FoMo's paper: wheels, but tracks in the winter months January to April (its drivetrain table)"""
    if run.startswith(("tensile", "straight")):
        return "rope"
    day = run.split("_")[1][:10]
    return "tracks" if "2025-01-01" <= day < "2025-04-15" else "tyres"


def load(fomo, artemis):
    F = S.prepare(S.fomo(fomo))
    A = S.prepare(S.artemis(artemis)[0])
    return F + [d for d in A if d["name"].startswith("tensile")]


def short_way(fomo, artemis, runs, n):
    """run -> way over ground in the last n samples (m), from the same positions"""
    out = {}
    for d in runs:
        if d["name"].startswith("tensile"):
            exp, name = d["name"].split("/")
            f = os.path.join(artemis, exp, "artemis", name)
            W, tw = S.table(os.path.join(f, "bogie_dispatcher.motion_status.csv"))
            P, ts = S.table(os.path.join(f, "gnss.solution.csv"))
            lat, lon = np.array([float(r["latitude"]) for r in P]), np.array([float(r["longitude"]) for r in P])
            xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
            t = np.arange(max(tw[0], ts[0]), min(tw[-1], ts[-1]), .1)
            p = xy[np.clip(np.searchsorted(ts, t, "right") - 1, 0, None)]
            out[d["name"]] = np.r_[np.zeros(n), np.linalg.norm(p[n:] - p[:-n], axis=1)]
        else:
            q = S.RS.load(os.path.join(fomo, "drives", d["name"]))
            out[d["name"]] = q["seen"] * (n / 10)          # 'seen' is already the speed over the last 0.3 s
    return out


def window(runs, way, n):
    """the same runs with 'lost' taken over the last n samples"""
    out = []
    for d in runs:
        c = np.cumsum(np.r_[0.0, d["wheel"] * .1])
        i = np.arange(1, len(d["wheel"]) + 1)
        roll = c[i] - c[np.maximum(i - n, 0)]
        lost = np.where(np.isfinite(d["lost"]), 1 - way[d["name"]] / np.maximum(roll, 1e-6), np.nan)
        out.append(dict(d, lost=np.clip(lost, -1, 1.5)))
    return out


def leads(runs, stops, p=.5):
    """for every event (run, standstill sample): seconds from the first 'half lost' call to the standstill, or None"""
    by = {d["name"]: d for d in runs}
    out = []
    for run, s in stops:
        on = [i for i in S.calls(by[run], "half", {"L": p}) if s - 100 <= i <= s + 50]
        out.append(None if not on else (s - on[0]) / 10)
    return out


def rate(runs, rule, p, need=1.0, shift=0):
    """like S.judge, per group; need = seconds of warning that count; shift = current this many samples fresher"""
    if shift:
        runs = [dict(d, cur=np.r_[d["cur"][shift:], d["cur"][-1:].repeat(shift)]) for d in runs]
        runs = [dict(d, usual=S.usual_current(d), c1=S.ahead(d["cur"], 10, d["going"]), c5=S.ahead(d["cur"], 50, d["going"])) for d in runs]
    res = {}
    for g in ("tracks", "tyres", "rope", "all"):
        v = [d for d in runs if g in ("all", group(d["name"]))]
        t = dict(events=0, in_time=0, late=0, missed=0, other=0, minutes=sum(d["going"].sum() for d in v) / 600)
        for d in v:
            on = S.calls(d, rule, p)
            for s in d["events"]:
                t["events"] += 1
                if any(s - 100 <= i <= s - need * 10 for i in on):
                    t["in_time"] += 1
                elif any(s - need * 10 < i <= s + 50 for i in on):
                    t["late"] += 1
                else:
                    t["missed"] += 1
            t["other"] += sum(1 for i in on if not any(s - 100 <= i <= s + 50 for s in d["events"]))
        t["per10"] = round(10 * t["other"] / max(t["minutes"], 1e-9), 1)
        res[g] = t
    return res


def main(fomo, artemis):
    runs = load(fomo, artemis)
    R1 = json.load(open(os.path.join(HERE, "..", "numbers.json")))
    stops = [(d["name"], s) for d in runs for s in d["events"]]
    R = {"events": [dict(run=r, stop=s, on=group(r)) for r, s in stops]}
    R["rules"] = {label: dict(setting=r["setting"], **rate(runs, {HALF: "half", CURRENT: "current", "Half lost, tuned": "half",
                  "Half lost and current, tuned": "both", "Wheels and current up together, tuned": "up"}[label], r["setting"])) for label, r in R1["rules"].items()}
    R["need"] = {str(n): rate(runs, "half", {"L": .5}, need=n)["all"] for n in (.5, 1.0, 2.0)}
    # 0.3 s instead of 1 s
    way3 = short_way(fomo, artemis, runs, 3)
    w3 = window(runs, way3, 3)
    for d in w3:
        d["events"] = S.events(d)
    stops3 = [(d["name"], s) for d in w3 for s in d["events"]]
    matched = []
    for r, s in stops:                                        # the standstill the 0.3 s signal sees near each of ours
        near = [t for rr, t in stops3 if rr == r and abs(t - s) <= 30]
        matched.append((r, min(near, key=lambda t: abs(t - s))) if near else None)
    a, b = leads(runs, stops), leads(w3, stops)
    c = [None if m is None else leads(w3, [m])[0] for m in matched]
    R["window"] = dict(one_second=a, short_calls_same_stop=b, short_calls_short_stop=c, stop_shift=[None if m is None else (m[1] - s) / 10 for (r, s), m in zip(stops, matched)])
    R["window_rates"] = {"1.0 s": rate(runs, "half", {"L": .5}), "0.3 s": rate([dict(d, events=e["events"]) for d, e in zip(w3, runs)], "half", {"L": .5})}
    R["window_events_own"] = len(stops3)
    # "real stop": where the 0.3 s signal began to say standing (85 % lost) and did not stop saying it until our standstill
    real = []
    for r, s in stops:
        lost = next(d for d in w3 if d["name"] == r)["lost"]
        i = s
        while i > 0 and lost[i - 1] >= .85:
            i -= 1
        real.append((r, i))
    R["real_stop"] = dict(earlier_by=[(s - t) / 10 for (_, s), (_, t) in zip(stops, real)],
                          one_second=[None if x is None else round(x - (s - t) / 10, 1) for x, (_, s), (_, t) in zip(a, stops, real)],
                          short=[None if x is None else round(x - (s - t) / 10, 1) for x, (_, s), (_, t) in zip(b, stops, real)])
    # calls long before a 'missed' event
    by = {d["name"]: d for d in runs}
    R["early"] = []
    for label, rule in ((HALF, "half"), (CURRENT, "current")):
        for r, s in stops:
            on = S.calls(by[r], rule, R1["rules"][label]["setting"])
            if not any(s - 100 <= i <= s + 50 for i in on):
                before = [i for i in on if s - 300 <= i < s - 100]
                if before:
                    R["early"].append(dict(rule=label, run=r, seconds_before=(s - before[-1]) / 10))
    # current was logged once a second: the same rules if it had been 0.5 or 1.0 s fresher (uses the future: a test, not a rule)
    R["current_fresher"] = {f"{k / 10:.1f}": {lab: rate(runs, ru, R1["rules"][lab]["setting"], shift=k)["all"] for lab, ru in ((CURRENT, "current"), ("Half lost and current, tuned", "both"))} for k in (0, 5, 10)}
    json.dump(R, open(os.path.join(HERE, "numbers2.json"), "w"), indent=1)
    out = [f"events {[(e['on']) for e in R['events']]}"]
    for label, r in R["rules"].items():
        out.append(f"{label} {r['setting']}: " + "; ".join(f"{g} {r[g]['in_time']}/{r[g]['late']}/{r[g]['missed']} of {r[g]['events']}, {r[g]['per10']}/10min" for g in ("tracks", "tyres", "rope")))
    out.append("need " + json.dumps({k: (v["in_time"], v["late"], v["missed"]) for k, v in R["need"].items()}))
    for k, v in R["window"].items():
        out.append(f"{k}: {v}   >=1 s: {sum(x is not None and x >= 1 for x in v) if k != 'stop_shift' else ''} of {sum(x is not None for x in v)}")
    for k, v in R["real_stop"].items():
        out.append(f"real stop, {k}: {v}" + ("" if k == "earlier_by" else f"   >=1 s: {sum(x is not None and x >= 1 for x in v)} of {sum(x is not None for x in v)}"))
    out.append("window rates " + json.dumps(R["window_rates"]) + f"  events found with 0.3 s: {R['window_events_own']}")
    out.append("early " + json.dumps(R["early"]))
    out.append("current fresher " + json.dumps(R["current_fresher"]))
    open(os.path.join(HERE, "tables2.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:3])
