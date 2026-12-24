#!/usr/bin/env python3
"""The leg stands out in front and presses the drills down for 90 seconds, twenty times. Does it last?   python3 kedge/round11/leg_hold.py -> checks/leg_hold.txt
Loads: leg_long/sums.txt (0.66 N at the foot, 0.11 N m while it swings out), drill_bite/MORE_PUSH.md. Parts: phys39/calc37.json. All calculated, the guesses are named."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(H + "/../phys39/calc37.json"))["stresses_75N_and_landing"]; C = next(v for k, v in L.items() if k.startswith("leg drive chain"))["links"]
o = []; say = lambda *a: (o.append(" ".join(map(str, a))), print(*a))
ring = next(v for k, v in C.items() if k.startswith("4"))["across_layers_tension_MPa"] / .305                     # MPa for each N m on one side (0.305 a side in calc37)
sock = next(v for k, v in C.items() if k.startswith("1"))["mean_bearing_MPa_equal"] / .305; tors = next(v for k, v in C.items() if k.startswith("2"))["tau_MPa_equal"] / .305
hold, swing = .66 * .125, .11                                                                              # foot 0.66 N, 92 mm before the nose, hinge 33 mm behind it
for t, T in (("holding, rope loose", hold), ("the swing out, or 1 N of rope", swing), ("holding and shaken: load swings to twice (GUESSED)", 2 * hold)):
    s = .7 * T; say(f"{t}: {T:.3f} N m, 70 % on one side {s:.3f}: ring {ring * s:.1f} MPa of 12 (bad layers) = {12 / ring / s:.1f} times, of 30 = {30 / ring / s:.0f}; piece on the motor's shaft {sock * s:.0f} MPa of 80 = {80 / sock / s:.1f} times; piece twisted {tors * s:.1f} of 18 = {18 / tors / s:.0f}; plain plastic, ring {15 / ring / s:.1f} times")
say(f"worm motor: holds {hold / .21 * 100:.0f} to {swing / .21 * 100:.0f} % of what it can turn (0.21 N m, GUESSED from its current)")
J = 8 * .027 * 8 + 8 * .18 * 3; cap = 11 * .45                                                             # 8 s of turning at 27 mA, 3 s standing still at 180 mA, 8 V; 11 g of metal (GUESSED)
say(f"leg motor heat: {J:.0f} J for out and back, {J / cap:.1f} degrees, twenty times without a pause {20 * J / cap:.0f}. While it holds: no current")
d = 45 * 90 / 150; tau = 10; say(f"drill motors: 45 degrees in 150 s at most (attack_dart), so {d:.0f} in 90 s")
for p in (0, 1, 5, 10): q = math.exp(-(p + 1.5) / tau); say(f"  twenty times with {p:2d} minutes of pause: up to {d * (1 - q ** 20) / (1 - q):.0f} degrees warmer (cools in about {tau} minutes, GUESSED)")
n = 20 * 90 * 100 / 60; say(f"shakes: one a turn of the drills, 100 turns a minute: {n:.0f} in twenty times; {20 * 90 / 60:.0f} minutes of load in all")
F = lambda lim, per: lim / per / .7 / .125; say(f"tail comes down on the leg: ring of 12 MPa breaks at {F(12, ring):.1f} N on the foot, the drills can press it with 16 % of 2 x 34 = {.16 * 68:.0f} N")
open(H + "/checks/leg_hold.txt", "w").write("\n".join(o) + "\n")
