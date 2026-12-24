#!/usr/bin/env python3
"""LOW_ROPE.md: four ways to stop the tow from tipping the rover, one sum for all. Hand sums, everything CALCULATED.   python3 low_rope.py   writes low_rope.json
Side view, mm, launcher frame (x forward, z up, zero on the main shaft), as in pull.py. Rover: wheel base 300, plate 150 high, its own middle 100 high, deck in the middle of the wheels."""
import json
import math
import os

H = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(H + "/mass.json"))["empty (no dart, sled at the front)"]
PRE = json.load(open(H + "/../../../base/out/d51/physics/d51_physics.json"))["one_spring"]["preload_n"]
G0, PITCH = 9.81, 34.0
DECK_BOT, DECK_MID, DECK_FRONT = -173.0, -66.0, 53.0
GROUND = DECK_BOT - 150.0
AXLE = DECK_MID + 150.0
NOSE = (237.0, 226.0)                          # the top of the sled's round nose
HOOK = (100.0, DECK_BOT + 25.0)                # an eye on the front of the rover's plate, about over the front wheels
DART = (237.0 + 4000.0, GROUND + 20.0)
STICK = 200.0                                  # ahead of the front wheels
MU = (0.15, 0.25)                              # braided rope on plastic, base/physics/common.py


def unit(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    n = math.hypot(*d)
    return d[0] / n, d[1] / n


def ang(a, b):
    return math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))


def weight(mr):
    m = mr + M["kg"]
    return m * G0, (mr * DECK_MID + M["kg"] * M["x"]) / m


def tips_at(mr, leaves, pivot, z=GROUND):
    """pull of the dart (N) that turns the machine over the point (pivot, z)"""
    w, x = weight(mr)
    t = unit(leaves, DART)
    lever = (leaves[1] - z) * t[0] - (leaves[0] - pivot) * t[1]
    return w * (pivot - x) / lever


def on_sticks(mr, pull):
    """load on both stick ends together (N) when the rear wheels are just off the ground, front wheels and sticks carry"""
    w, x = weight(mr)
    t = unit(NOSE, DART)
    lever = (NOSE[1] - GROUND) * t[0] - (NOSE[0] - AXLE) * t[1]
    return max(0.0, (pull * lever - w * (AXLE - x)) / STICK)


def sand(b, l, gamma=15e-6, phi=30.0):
    """what a flat end b x l (mm) carries on loose dry sand before it sinks in (N): Terzaghi, no depth, strip factor 0.4 for a short plate"""
    f = math.radians(phi)
    nq = math.exp(math.pi * math.tan(f)) * math.tan(math.pi / 4 + f / 2) ** 2
    b, l = min(b, l), max(b, l)
    return 0.5 * gamma * b * 2 * (nq + 1) * math.tan(f) * (1 - 0.4 * b / l) * b * l


def main():
    back = (-math.cos(math.radians(PITCH)), -math.sin(math.radians(PITCH)))
    up = (-back[0], -back[1])
    far, down, out = unit(NOSE, DART), unit(NOSE, HOOK), unit(HOOK, DART)
    r = dict(spring_preload_n=PRE, bend_nose_now_deg=math.degrees(ang(up, far)), bend_nose_hook_deg=math.degrees(ang(up, down)), bend_hook_deg=math.degrees(ang(down, out)))
    r["tips_at_n"] = {str(m): dict(now=tips_at(m, NOSE, AXLE), hook=tips_at(m, HOOK, AXLE), sticks=tips_at(m, NOSE, AXLE + STICK)) for m in (3, 5, 10)}
    r["friction"] = {}
    for mu in MU:
        now, hook = math.exp(mu * ang(up, far)), math.exp(mu * (ang(up, down) + ang(down, out)))
        # rope force on the sled along the rail, for 1 N at the dart
        push_now = now - math.cos(ang(up, far))
        t1 = math.exp(mu * ang(down, out))
        push_hook = hook - t1 * math.cos(ang(up, down))
        r["friction"][str(mu)] = dict(at_the_dart_of_40_now=40 / now, at_the_dart_of_40_hook=40 / hook, winch_for_40_at_the_dart_hook=40 * hook,
                                      sled_pushed_back_at={str(n): dict(now=n * PRE / push_now, hook=n * PRE / push_hook) for n in (1, 2, 3)})
    r["on_sticks_n"] = {str(m): {str(p): on_sticks(m, p) for p in (27, 40, 50)} for m in (3, 5, 10)}
    r["sand_carries_n"] = {"bare stick end 20 x 40": sand(20, 40), "bare stick end 20 x 100": sand(20, 100), "board 70 x 90": sand(70, 90), "printed shoe 60 x 78": sand(60, 78)}
    r["allowed_two_thirds_n"] = {m: {k: min(40.0, 2 / 3 * v) for k, v in q.items()} for m, q in r["tips_at_n"].items()}
    # 40 N and 50 N, 5 kg, all of it on ONE stick 22 x 22 mm, 300 mm from its last knot: bending in the wood (pine breaks at about 40 N/mm2 along the grain)
    r["stick_bending_n_mm2"] = {str(p): on_sticks(5, p) * 300 / (22 ** 3 / 6) for p in (40, 50)}
    r["rear_wheels_up_when_the_shoes_touch_mm"] = 20.0 / STICK * 300
    # does a tight rope ever come near a low hook by itself?
    x = 150.0
    r["tight_rope_over_a_hook_mm"] = NOSE[1] + (x - NOSE[0]) * far[1] / far[0] - HOOK[1]
    return r


if __name__ == "__main__":
    r = main()
    rnd = lambda v: {k: rnd(q) for k, q in v.items()} if isinstance(v, dict) else round(v, 1)
    r = rnd(r)
    json.dump(r, open(H + "/low_rope.json", "w"), indent=1)
    print(json.dumps(r, indent=1))
