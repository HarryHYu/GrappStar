"""Which wheel for a small rover?   python3 -m smart_rover.sim.which_wheel [--json F]

RULE, fitted to what others MEASURED (list MEASURED, read off their figures by eye):   push / weight = S(ribs) - B * ln(load)
   load = weight on the wheel / (weight of a litre of sand * width * diameter squared). It says how deep a wheel wants to sink, at any size.
   First version (morning of 24 December): ten wheels, a root in place of ln, one weight wrong (4 kg, it was 6). Corrected after an attack by another
   team, docs/next_version/wheels_first: far too dark for narrow wheels with ribs.
Damp sand: a sticky moon soil of the same laboratory stands for it. Loose garden bed: no measurement found, GUESSED.
How fast a wheel digs: four laboratories, which differ a lot, so a wide range. How steep a crossing is: GUESSED."""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

SAND = 14700.0                                                                       # N in a cubic metre
# source, diameter mm, width mm, rib height mm, N on the wheel, push / weight at about 60 % slip (tan of the slope, or pull / load)
MEASURED = (("Harbin 2013", 315, 165, 0, 80, .19), ("Harbin 2013", 315, 165, 10, 80, .31), ("Harbin 2013", 315, 165, 15, 80, .35),
            ("Tohoku 2012", 150, 100, 0, 19.6, .18), ("Tohoku 2012", 150, 100, 5, 19.6, .27), ("Tohoku 2012", 150, 100, 15, 19.6, .36),
            ("Tohoku 2010", 116, 50, 5, 29.4, .144), ("Tohoku 2010", 116, 100, 5, 29.4, .175), ("Tohoku 2010", 116, 150, 5, 29.4, .222),
            ("Tohoku 2010", 202, 50, 9, 29.4, .272), ("Tohoku 2010", 202, 100, 9, 29.4, .325), ("Tohoku 2010", 202, 150, 9, 29.4, .37),
            # four wheels behind each other, 40 mm wide. Diameter and ribs are not written there: taken from the photo
            ("Tohoku in line", 100, 40, 3, 14.7, .233), ("Tohoku in line", 100, 40, 3, 22.1, .163), ("Tohoku in line", 100, 40, 3, 29.4, .128),
            ("Dalhousie 2012", 200, 75, 0, 14.9, .157), ("Dalhousie 2012", 200, 75, 0, 47.9, .067), ("Dalhousie 2012", 200, 75, 0, 63.9, .026))      # at 50 % slip
GRIP = (.385, .479, .587)                                                             # the push without any braking by the sand (from the first fit); smooth, 3 %, 10 % ribs
WHEELS = {"narrow, smooth": (95, 14, 0.0), "narrow, low ribs": (95, 14, .03), "wide, smooth": (95, 50, 0.0), "wide, low ribs": (95, 50, .03),
          "wide, high ribs": (95, 50, .10), "big and wide, low ribs": (150, 50, .03), "big and wide, high ribs": (150, 50, .10)}
GROUND = {"dry sand": (1.0, .25), "damp sand": (.65, .30), "loose bed": (1.3, .45)}                 # B times this, and its spread from place to place


def load(D, b, N):
    return N / (SAND * b / 1e3 * (D / 1e3) ** 2)


def fit(rows=MEASURED):
    """S for no ribs, for ribs of 3 % and of 10 % of the diameter (between them a straight line), and B: least squares"""
    M, y = [], []
    for _, D, b, h, N, p in rows:
        M.append([*shape(h / D), -math.log(load(D, b, N))])
        y.append(p)
    M, y = np.array(M), np.array(y)
    c = np.linalg.lstsq(M, y, rcond=None)[0]
    return c, M @ c - y


def push_of(D, b, ribs, N, c=None):
    c = fit()[0] if c is None else c
    return float(np.dot(shape(ribs), c[:3]) - c[3] * math.log(load(D, b, N)))


def shape(r):
    if r <= .03:
        return (1 - r / .03, r / .03, 0.0)
    q = min(1.0, (r - .03) / .07)
    return (0.0, 1 - q, q)


# slip that belongs to need / push, read off the same slope tests (1 = the push at 60 % slip). Over 1.45 it stands still
SX, SY = (0, .6, .8, 1.0, 1.2, 1.35, 1.45), (.03, .10, .30, .60, .85, .91, .97)
#  sand thrown out: extra depth / diameter for each contact length of rim that slips: middle, spread (log). Smooth .001 to .023, ribs .03 to .07 (four laboratories)
DIG = {0.0: (.006, 1.1), .03: (.030, .5), .10: (.050, .5)}


def crossings(D, b, ribs, kg, ground, n=6000, seed=0, slope=6.0, v=.1, wheels=4, soft=1.0):
    r = np.random.default_rng(seed)
    f, sd = GROUND[ground]
    A = float(np.dot(shape(ribs), GRIP)) * np.exp(r.normal(0, .10, n))
    roll = max(.02, float(np.dot(shape(ribs), GRIP)) - push_of(D, b, ribs, kg * 9.81 / wheels)) * f * soft * np.exp(r.normal(0, sd, n))
    dig = DIG[ribs][0] * np.exp(r.normal(0, DIG[ribs][1], n))
    wall = r.uniform(1, 2, n)                                                        # climbing out of its own hole: between sum 2 and sum 1 of point_of_no_return
    need = np.abs(np.tan(np.radians(r.normal(0, slope, n))))                         # a slope, or a soft hole that brakes as much
    hole = r.random(n) < .5                                                          # half of them: a hole, going back is not downhill
    push = A - roll
    brake = np.maximum(0, .02 - push)                                                # it can't even drive on the level: then it digs there
    free = np.maximum(push, .02) + wall * np.sqrt(1.5 * dig)                                          # push of a wheel that has not dug yet
    length = np.sqrt(.12)                                                            # contact / diameter
    dz, turns, first, stuck, off, off_dz, way = np.zeros(n), 0.0, np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan), np.zeros(n), np.zeros(n)
    st, ramp = .04, r.uniform(.05, .30, n) / (math.pi * D / 1e3)                     # the bad place begins within 5 to 30 cm, here in turns of way
    seen, delay = np.full(n, np.nan), (.4 + .25) * v / (math.pi * D / 1e3)           # early warning: half of the way gone, then 0.65 s until the wheels stand
    for _ in range(int(10 / st)):
        turns += st
        p = free - wall * np.sqrt(np.maximum(dz, 0))
        x = np.where(p > .01, (need * np.minimum(1, way / ramp) + 2 * brake) / np.maximum(p, .01), 9.0)
        s = np.interp(x, SX, SY)
        s = np.where(x > 1.6, 1.0, s)
        dz = np.minimum(.55, dz + st * math.pi / length * (dig * s - (1 - s) * dz))
        dz = np.maximum(dz, 0)
        way += st * (1 - s)
        first = np.where(np.isnan(first) & (s > .2), turns, first)
        first = np.where((s < .2) & np.isnan(stuck), np.nan, first)
        seen = np.where(np.isnan(seen) & (s > .5), turns, seen)
        new = np.isnan(off) & ~np.isnan(seen) & (turns >= seen + delay)
        off, off_dz = np.where(new, turns, off), np.where(new, dz, off_dz)
        stuck = np.where(np.isnan(stuck) & (s >= .95), turns, stuck)
    halt = ~np.isnan(off)                                                            # the warning stops the rover: it does not get over here
    back = (roll * .75 + wall * np.sqrt(off_dz) - np.where(hole, 0, need)) <= A
    cannot = push < .02                                                              # can't even drive on the level
    q = ~np.isnan(stuck)
    d = (stuck - first)[q]
    return {"push": [round(float(z), 2) for z in np.percentile(push, (50, 10, 90))], "can't drive on the level": round(100 * float(cannot.mean())),
            "turns until stuck": [round(float(z), 1) for z in np.percentile(d, (50, 10, 90))] if q.sum() > 50 else None,
            "stopped by the warning": round(100 * float(halt.mean()), 1),
            "back works": round(100 * float((back & halt).sum() / max(1, halt.sum()))) if halt.sum() > 50 else None, "help": round(100 * float((halt & ~back).mean()), 1)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json")
    a = p.parse_args()
    c, e = fit()
    print("S smooth, 3 % ribs, 10 % ribs, B:", c.round(3), " largest error", np.abs(e).max().round(3))
    for m, x in zip(MEASURED, e):
        print("  ", *m, "| load", round(load(m[1], m[2], m[4]), 2), "| rule", round(m[5] + x, 2))
    T = {"rule": [round(float(x), 3) for x in c], "error": round(float(np.abs(e).max()), 3), "cases": {}}
    for name, kw in (("as guessed", {}), ("steeper, 10 degrees", {"slope": 10.0}), ("0.2 m/s", {"v": .2}), ("sand a third worse", {"soft": 1.33})):
        for w, (D, b, rib) in WHEELS.items():
            for g in GROUND:
                for kg in (2, 3, 5):
                    q = crossings(D, b, rib, kg, g, **kw)
                    T["cases"][f"{name} | {w} | {g} | {kg} kg"] = q
                    if name == "as guessed" or kg == 3:
                        print(f"{name:20s} {w:24s} {g:9s} {kg} kg  load {load(D, b, kg * 9.81 / 4):4.1f}", *q.values(), sep=" | ")
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
