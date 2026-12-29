#!/usr/bin/env python3
"""Why 'half lost' calls when a drive starts, and what cures would cost. Events and scoring from ../study.py, unchanged.
These cures were chosen AFTER seeing the calls: nothing here is a fresh test.
    python3 start_calls.py FOMO ARTEMIS ARGO SPICE     (the four data folders)"""
import contextlib
import io
import math
import os
import runpy
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import study as S  # noqa: E402


def load(script, folder):
    old, sys.argv = sys.argv, [script, folder]
    with contextlib.redirect_stdout(io.StringIO()):
        runs = runpy.run_path(os.path.join(HERE, script))["runs"]
    sys.argv = old
    return runs


def streak(going):
    out, n = np.zeros(len(going), int), 0
    for i, g in enumerate(going):
        n = n + 1 if g else 0
        out[i] = n
    return out                                                       # samples (0.1 s) since the wheels began to turn


def make(quiet=0.0, hold=3, steady=False, delay=0):
    def calls(d, rule, p):
        lost, g = d["lost"], d["going"]
        if delay:                                                    # wheels of `delay` samples ago against the body of now
            roll = S.last_second(d["wheel"] * .1)
            old = np.r_[np.full(delay, np.nan), roll[:-delay]]
            lost = np.where(np.isfinite(lost), 1 - (1 - lost) * roll / np.maximum(old, 1e-6), np.nan)
        with np.errstate(invalid="ignore"):
            x = (lost > p["L"]) & g & (streak(g) > quiet * 10)
            if steady:
                w = d["w1"]
                x &= w <= 1.2 * np.r_[np.full(10, np.nan), w[:-10]]      # wheels not more than 20 % faster than 1 s ago
        held = x.copy()
        for k in range(1, hold):
            held[k:] &= x[:-k]
            held[:k] = False
        return np.flatnonzero(held & ~np.r_[False, held[:-1]])
    return calls


def poisson(k, hours):
    """95 % range for a rate, k calls in this many hours (exact Poisson)"""
    cdf = lambda n, m: sum(math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(n + 1))
    def solve(n, p):
        lo, hi = 1e-9, 10.0 * (n + 10)
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cdf(n, mid) > p else (lo, mid)
        return lo
    return (solve(k - 1, .975) if k else 0.0) / hours, solve(k, .025) / hours


def lag(runs):
    """shift (0.1 s steps) of the wheel way that fits the body way best"""
    err = {}
    for k in range(-3, 13):
        e = []
        for d in runs:
            roll = S.last_second(d["wheel"] * .1)
            way = (1 - d["lost"]) * roll
            i = np.flatnonzero(np.isfinite(way))
            i = i[(i - k >= 0) & (i - k < len(roll))]
            e.extend(np.abs(way[i] - roll[i - k]))
        err[k] = float(np.mean(e))
    return min(err, key=err.get)


def main(fomo, artemis, argo, spice):
    F = S.prepare(S.fomo(fomo))
    A = S.prepare(S.artemis(artemis)[0])
    sets = {"FoMo tune": [d for d in F if S.RS.tuned(d["name"])], "FoMo count": [d for d in F if not S.RS.tuned(d["name"])],
            "ARTEMIS pulls": [d for d in A if d["name"].startswith("tensile")], "ARTEMIS straight": [d for d in A if d["name"].startswith("straight")],
            "Argo": load("argo.py", argo), "SPICE": load("spice.py", spice)}
    print("lag of body behind wheels (s): " + ", ".join(f"{k} {lag(v) / 10:.1f}" for k, v in sets.items()))
    original = S.calls
    cures = [("as it is", {}), ("quiet 1 s after start", dict(quiet=1)), ("quiet 2 s after start", dict(quiet=2)), ("quiet 3 s after start", dict(quiet=3)),
             ("must hold 1 s", dict(hold=10)), ("wheels not speeding up", dict(steady=True)), ("wheels 0.5 s late", dict(delay=5))]
    for label, kw in cures:
        S.calls = make(**kw) if kw else original
        print(f"\n== {label}")
        total, hours, nothing, ev = 0, 0.0, 0, [0, 0, 0, 0]
        for k, v in sets.items():
            j = S.judge(v, "half", {"L": .5})
            h = j["minutes"] / 60
            n_slip, n_none = round(j["false_slip"] * j["minutes"] / 10), round(j["false_nothing"] * j["minutes"] / 10)
            total, hours, nothing = total + n_slip + n_none, hours + sum(d["going"].sum() for d in v) / 36000, nothing + n_none
            ev = [a + b for a, b in zip(ev, (j["events"], j["in_time"], j["late"], j["missed"]))]
            print(f"  {k:17s} events {j['events']:2d}: in time {j['in_time']:2d} late {j['late']:2d} missed {j['missed']:2d} | other calls {n_slip + n_none:3d} ({n_none} for nothing) in {h * 60:5.1f} min")
        lo, hi = poisson(total, hours)
        print(f"  ALL: events {ev[0]}: in time {ev[1]} late {ev[2]} missed {ev[3]} | other calls {total} ({nothing} for nothing) in {hours * 60:.0f} min = {total / hours:.0f} per hour (95 %: {lo:.0f} to {hi:.0f})")
    S.calls = original


if __name__ == "__main__":
    main(*sys.argv[1:5])
