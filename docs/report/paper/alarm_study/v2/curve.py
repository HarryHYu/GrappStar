#!/usr/bin/env python3
"""Events in time against other calls, for look-backs of 0.1 to 2 s; tracks and tyres apart. ALL chosen after seeing the data.
    python3 curve.py FOMO ARTEMIS    -> curve.json, curve.svg
'Half lost' (over 0.5, three samples in a row), way over ground = straight distance between the positions n samples apart.
Events and their standstills stay those of PLAN.md. Interval: 2,000 resamplings of the events of the group."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
import study as S  # noqa: E402
import study2 as T  # noqa: E402

LOOKS = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20]


def positions(fomo, artemis, run):
    """positions at the 10 Hz samples of study.py, m"""
    if run.startswith("tensile"):
        exp, name = run.split("/")
        f = os.path.join(artemis, exp, "artemis", name)
        _, tw = S.table(os.path.join(f, "bogie_dispatcher.motion_status.csv"))
        P, ts = S.table(os.path.join(f, "gnss.solution.csv"))
        lat, lon = np.array([float(r["latitude"]) for r in P]), np.array([float(r["longitude"]) for r in P])
        xy = np.c_[(lat - lat[0]) * 111320, (lon - lon[0]) * 111320 * np.cos(np.radians(lat[0]))]
        t = np.arange(max(tw[0], ts[0]), min(tw[-1], ts[-1]), .1)
        return xy[np.clip(np.searchsorted(ts, t, "right") - 1, 0, None)]
    d = os.path.join(fomo, "drives", run)
    q = S.RS.load(d)
    g = np.loadtxt(os.path.join(d, "gt.txt"))[:, :4]
    at = q["abs0"] + q["t"] + q["shift"]
    return np.stack([np.interp(at, g[:, 0], g[:, i]) for i in (1, 2, 3)], 1)


def look(d, P, n):
    """the run with 'lost' over the last n samples"""
    way = np.r_[np.full(n, np.nan), np.linalg.norm(P[n:] - P[:-n], axis=1)]
    c = np.cumsum(np.r_[0.0, d["wheel"] * .1])
    i = np.arange(1, len(d["wheel"]) + 1)
    roll = c[i] - c[np.maximum(i - n, 0)]
    run = np.zeros(len(i), int)
    for k in range(len(i)):
        run[k] = (run[k - 1] + 1 if k else 1) if d["going"][k] else 0
    ok = np.isfinite(d["lost"]) & (run >= n)
    return dict(d, lost=np.where(ok, np.clip(1 - way / np.maximum(roll, 1e-6), -1, 1.5), np.nan))


def score(d, quiet=0):
    """(in time per event, other calls, minutes of forward driving) for one run"""
    on = S.calls(d, "half", {"L": .5})
    if quiet:
        run, keep = 0, []
        since = np.zeros(len(d["going"]), int)
        for k, g in enumerate(d["going"]):
            run = run + 1 if g else 0
            since[k] = run
        on = [i for i in on if since[i] > quiet]
    hit = [int(any(s - 100 <= i <= s - 10 for i in on)) for s in d["events"]]
    other = sum(1 for i in on if not any(s - 100 <= i <= s + 50 for s in d["events"]))
    return hit, other, d["going"].sum() / 600


def total(runs, quiet=0):
    hit, other, minutes = [], 0, 0.0
    for d in runs:
        h, o, m = score(d, quiet)
        hit, other, minutes = hit + h, other + o, minutes + m
    return hit, other, minutes


def main(fomo, artemis):
    runs = T.load(fomo, artemis)
    P = {d["name"]: positions(fomo, artemis, d["name"]) for d in runs}
    rng = np.random.default_rng(1)
    R = {g: [] for g in ("tracks", "tyres", "rope")}
    for n in LOOKS:
        v = [look(d, P[d["name"]], n) for d in runs]
        for g in R:
            hit, other, minutes = total([d for d in v if T.group(d["name"]) == g])
            share = [np.mean(rng.choice(hit, len(hit))) * len(hit) for _ in range(2000)]
            R[g].append(dict(look=n / 10, events=len(hit), in_time=sum(hit), lo=float(np.percentile(share, 2.5)), hi=float(np.percentile(share, 97.5)),
                             other_per10=round(10 * other / minutes, 1), minutes=round(minutes, 1)))
    for q in (0, 30):
        hit, other, minutes = total([look(d, P[d["name"]], 3) for d in runs], quiet=q)
        R[f"fixed rule, quiet {q // 10} s"] = dict(in_time=sum(hit), events=len(hit), other_per10=round(10 * other / minutes, 1))
    json.dump(R, open(os.path.join(HERE, "curve.json"), "w"), indent=1)
    draw(R)
    for k, v in R.items():
        print(k, v if isinstance(v, dict) else [(x["look"], f"{x['in_time']}/{x['events']}", f"{x['lo']:.0f}-{x['hi']:.0f}", x["other_per10"]) for x in v])


def draw(R):
    W, H = 640, 240
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial" font-size="10">']
    for k, (g, title) in enumerate((("tracks", "On tracks, 8 events"), ("tyres", "On tyres, 3 events"))):
        rows, left, n = R[g], 40 + k * 320, R[g][0]["events"]
        top = max(x["other_per10"] for x in rows) * 1.1
        X = lambda v: left + 260 * v / top
        Y = lambda v: 190 - 160 * v / n
        s.append(f'<text x="{left}" y="16" font-weight="bold">{title}</text>')
        for v in range(n + 1):
            s.append(f'<line x1="{left}" y1="{Y(v)}" x2="{left + 260}" y2="{Y(v)}" stroke="#ddd"/><text x="{left - 5}" y="{Y(v) + 3}" text-anchor="end">{v}</text>')
        step = 5 if top > 12 else 1 if top < 6 else 2
        for v in range(0, int(top) + 1, step):
            s.append(f'<text x="{X(v)}" y="204" text-anchor="middle">{v}</text>')
        s.append('<polyline fill="none" stroke="#1f4e79" stroke-width="1.5" points="' + " ".join(f"{X(x['other_per10']):.1f},{Y(x['in_time']):.1f}" for x in rows) + '"/>')
        shown = []
        for x in rows:
            px, py = X(x["other_per10"]), Y(x["in_time"])
            s.append(f'<line x1="{px}" y1="{Y(x["lo"])}" x2="{px}" y2="{Y(x["hi"])}" stroke="#9bb7d4" stroke-width="2"/><circle cx="{px}" cy="{py}" r="{4 if x["look"] in (.3, 1.0) else 2.5}" fill="{"#c00" if x["look"] == .3 else "#1f4e79"}"/>')
            if x["look"] in (.1, .3, .5, 1.0, 2.0):
                dy = -7 - 10 * sum(abs(px - a) < 16 and abs(py - b) < 9 for a, b in shown)
                shown.append((px, py))
                s.append(f'<text x="{px + 3}" y="{py + dy}">{x["look"]} s</text>')
    s.append('<text x="40" y="222">Across: other calls in 10 minutes of forward driving. Up: events called at least 1 s before the standstill. Numbers: look-back.</text>')
    s.append('<text x="40" y="235">Upright bars: 95 % of 2,000 resamplings of the events. Red: the rule fixed for the next recordings.</text></svg>')
    open(os.path.join(HERE, "curve.svg"), "w").write("".join(s))


if __name__ == "__main__":
    main(*sys.argv[1:3])
