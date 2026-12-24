"""Who fetches the screws, and how many does the rover carry?   python3 -m smart_rover.sim.screws [--json F]

The same 100 courses of 20 m as in evening.py, a 3 kg rover, smooth and ribbed wheels. Times and grams from the machine's designer
(24 December 2026, calculated or guessed, nothing measured), line and corners from docs/next_version/rope_from_the_start. What is guessed here stands in the class G."""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, replace

import numpy as np

from .evening import WHEEL, Guess, course

WAYS = (("never", "Never set a screw"), ("again", "One screw, the rover drives back and takes it out itself"),
        ("moved", "One screw, a person takes it out and brings it, every 4 m"), ("leave", "A new screw every 4 m, a person loads it and collects all at the end"),
        ("hand", "A new screw every 4 m, a person screws it in by hand and collects all at the end"), ("line", "One screw, 20 m of line"), ("press", "Only when the person presses"))


@dataclass
class G:
    good: float = .23                    # share of settled soils in which a screw set by a 3 kg rover holds (holds.txt, corrected 24 December)
    good_hand: float = .89               # the same when a person presses with 4 kg: all the way in 89 of 100, then it holds (holds.txt)
    hand_s: float = 60.0                 # a person kneels down, screws it in, pulls once, hooks the line in
    test_misses: float = .2              # the rover's own test pull lets a bad screw pass
    try_s: float = 60.0                  # stop, in (16 s), test, let go, lift: told by the machine's designer, calculated and guessed
    out_s: float = 30.0                  # stand over it, catch the head, 14 turns out
    finds: float = .7                    # the rover finds and catches the head again. THE MACHINE CAN'T DO THIS AT ALL, only to compare
    sinks_again: float = .2              # on its own track it digs in at a bad patch that it passed once
    caught: float = .2                   # the long line lies wedged or in the wheels just when it is needed (short line: 0)
    needs_n: float = 10.0                # pull for 3 kg, wheel share 0.3 (MACHINE.md)
    reload_s: float = 20.0               # a person puts the next screw with its own line into the machine
    electronics_w: float = 12.0          # Jetson, webcam, radio
    person_out_s: float = 45.0           # a person walks to a screw and turns it out with the key
    spare: int = 2                       # screws more than planned, because a tested one can fail
    screw_g: float = 22.0                # all that stays behind each time (designer)
    machine_g: float = 310.0             # without driver and battery (designer)
    more_line_g: float = 16 * .6 + 15    # 16 m more line and a bigger drum


def drum_pull(line_m, width=13, core=5.6, torque=130.0, eff=.75, layer=.87):
    """pull (N) of the machine's winch with so many metres already on the drum, sums as in set_before/machine/sums.py"""
    r, left = core + .5, line_m * 1000.0
    while left > 2 * math.pi * r * width:
        left -= 2 * math.pi * r * width
        r += layer
    return torque / r * eff, r


def evening(patches, way, wheel, r, e: Guess, g: G, line_m=20.0, width=13):
    """(rescues, seconds lost, screws used, screws left in the ground at the end)"""
    mid, sd, used, v = WHEEL[wheel]
    out = dict(stuck=0, lost=0.0, used=0, left=0, tries=0, extra_m=0.0)
    soft = lambda x: any(p["at"] <= x <= p["at"] + p["long"] for p in patches)             # noqa: E731
    have = {"again": 1, "moved": 1, "line": 1 + g.spare, "never": 0}.get(way, 99)
    anchor, soil, tired = None, bool(r.random() < (g.good_hand if way == "hand" else g.good)), False      # one soil all evening: another spot is no new chance

    def put(x):
        """tries until the test pull is passed, three spots at most"""
        nonlocal anchor, have, tired
        anchor = None
        if tired:
            return
        for _ in range(3):
            if have < 1:
                return
            out["lost"] += g.hand_s if way == "hand" else g.try_s
            out["tries"] += 1
            ok = soil and not soft(x)
            if ok or r.random() < g.test_misses:
                anchor, have = (x, ok), have - 1
                out["used"] += 1
                return
        tired = True                                             # three times nothing: nobody goes on trying

    def cross(p, reach):
        if not p["trap"]:
            return
        if used < mid * math.exp(sd * r.normal()):
            out["lost"] += e.detour_s
        elif anchor and anchor[1] and 0 <= p["at"] - anchor[0] < reach and (way != "line" or drum_pull(line_m - p["at"], width)[0] >= g.needs_n
                                                                                                    and r.random() >= g.caught):
            out["lost"] += e.wind_s + e.detour_s
        else:
            out["stuck"] += 1
            out["lost"] += e.rescue_s

    if way in ("again", "leave", "hand", "moved"):
        for i in range(int(e.course_m / e.line_m)):
            a = i * e.line_m
            put(a)
            for p in patches:
                if a <= p["at"] < a + e.line_m:
                    cross(p, e.line_m)
            if way in ("leave", "moved") and anchor:
                out["lost"] += g.reload_s
            if way == "moved" and anchor:
                out["lost"] += g.person_out_s
                have = 1
            if way == "again" and anchor:
                out["lost"] += 2 * e.line_m / v + g.out_s        # back to the screw and over the same ground again,
                out["extra_m"] += 2 * e.line_m
                anchor = None                                    # this time without a screw
                for p in patches:
                    if a <= p["at"] < a + e.line_m and p["trap"] and r.random() < g.sinks_again:
                        cross(p, e.line_m)
                if r.random() < g.finds:
                    have += 1
                else:
                    out["left"] += 1
        out["left"] = min(1, out["used"]) if way == "moved" else out["left"]
        if way in ("leave", "hand"):
            out["left"] = out["used"]
    elif way == "line":
        put(0.0)
        out["left"] = out["used"]
        for p in patches:
            cross(p, line_m)
    elif way == "press":
        for _ in range(r.poisson(e.person_false_per_m * e.course_m)):
            put(-9.0)
        for p in patches:
            anchor = None
            if r.random() < e.person_sees[p["look"]] * e.person_awake:
                put(p["at"] - .4)
                out["lost"] += g.reload_s if anchor else 0
            cross(p, e.line_m)
        out["left"] = out["used"]
    else:
        for p in patches:
            cross(p, 0)
    return out


def play(e=Guess(), g=G(), again=20, courses=100, **kw):
    T = {}
    for wheel in WHEEL:
        for w, _ in WAYS:
            R = [evening(course(i, e), w, wheel, np.random.default_rng([7, i, k]), e, g, **kw) for k in range(again) for i in range(courses)]
            a = {k: np.array([q[k] for q in R], float) for k in ("stuck", "lost", "used", "left", "tries", "extra_m")}
            T[f"{wheel}, {w}"] = {"evenings of 100 with a rescue": round(100 * float((a["stuck"] > 0).mean())), "minutes lost": round(float(a["lost"].mean()) / 60, 1),
                                  "screws used": round(float(a["used"].mean()), 1), "enough for 95 of 100 evenings": int(np.percentile(a["used"], 95)),
                                  "left in the ground": round(float(a["left"].mean()), 1), "minutes for a person to fetch them": round(float(a["left"].mean()) * g.person_out_s / 60, 1),
                                  # screw motor 3 W for 30 s each time in and up, again to take it out; 10 N over the extra way at 30 % efficiency
                                  "battery, Wh": round(float((a["lost"] * g.electronics_w + a["tries"] * (0 if w == "hand" else 90) + (a["used"] * 45 if w == "again" else 0) + a["extra_m"] * 10 / .3).mean()) / 3600, 1)}
    return T


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json")
    a = p.parse_args()
    print("pull with so much line on the drum, N (3 kg needs 10):", {m: tuple(round(x, 1) for x in drum_pull(m)) for m in (0, 4, 10, 20)}, " drum 4 times as wide:", {m: round(drum_pull(m, 52)[0], 1) for m in (0, 4, 10, 20)})
    T = {"as guessed": play(width=52)}
    for n, kw in {"small drum of the first drawing": dict(width=13), "winch strong enough everywhere": dict(g=replace(G(), needs_n=0)),
                  "line never caught": dict(g=replace(G(), caught=0, needs_n=0)), "rover always finds the screw": dict(g=replace(G(), finds=1.0)),
                  "own track is safe": dict(g=replace(G(), sinks_again=0.0)), "every screw holds": dict(g=replace(G(), good=1.0, good_hand=1.0)), "damp sand": dict(g=replace(G(), good=.94, good_hand=.98)), "dug bed": dict(g=replace(G(), good=.56, good_hand=.95)),
                  "by hand it holds in half of the soils": dict(g=replace(G(), good_hand=.5)), "patches look like the rest": dict(e=replace(Guess(), looks=(0, 0, 1)))}.items():
        T[n] = play(again=10, **{"width": 52, **kw})
    print(*next(iter(T["as guessed"].values())), sep=" | ")
    for n, t in T.items():
        print(n)
        for k, v in t.items():
            print("  ", k, list(v.values()))
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
