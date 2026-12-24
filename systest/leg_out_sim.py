#!/usr/bin/env python3
"""The dart simulator for the LEG OUT FIRST switch: the hard-ground simulator, plus a leg that meets the ground, with the
dart program compiled with -DKEDGE_LEG_FRONT=1 (the program in firmware/dart/ is not touched; the switch is off there).

MADE-UP, nobody has measured any of it. With the dart on its belly, the arms down and the tail up, the leg meets the
ground after leg_reach (3000 of 3800) and lifts the nose by leg_turn degrees at its far stop (level ground: 5). It draws
90 mA while it lifts, 185 at the far stop. Knobs, on top of the hard-ground ones:
  leg_turn=<deg>    how far the leg turns the dart: 0 = a hole under it, 10 = a stone 2 cm, 20 = too high
  leg_block=<0..3800>  something stops the swing there (-1 = nothing)
  leg_creep=<deg/s>    the worm creeps back while the drills shake it
/sim/state also gives leg_on (the leg is on the ground now) and leg_min_tail_mm (how low the tail came while it was).
"""
from __future__ import annotations

import os
import subprocess

import hard_ground_sim as G

OUT = os.path.join(G.HERE, "build", "leg_out")
BINARY = os.path.join(OUT, "kedge_sim_leg_out")

PATCHES = [
    ("bool lifting() { return inv",
     "double legTurnDeg = 5, legReach = 3000, legBlock = -1, legCreep = 0, legGave = 0, legMinTail = 1e9;\n"
     "bool legOn() { return ground >= 0 && !inv && flankRest == 0 && tailMm() > 0 && kickPos > legReach; }\n"
     "double legLiftDeg() { return legOn() ? std::max(0.0, legTurnDeg * std::min(1.0, (kickPos - legReach) / (3800 - legReach)) - legGave) : 0; }\n"
     "double seenTail() { return std::max(0.0, tailDeg() - legLiftDeg()); }\n"
     "bool lifting() { return inv"),
    ("  drive(DEPLOY, dir, d);\n  if (dir != deployLastDir)",
     "  if (legBlock >= 0 && kickPos > legBlock) kickPos = legBlock;\n"
     "  if (kickPos <= legReach) legGave = 0; else if (legOn()) { legGave += legCreep * dt / 1000; legMinTail = std::min(legMinTail, tailMm()); }\n"
     "  drive(DEPLOY, dir, d);\n  if (dir != deployLastDir)"),
    ("bool stalled = K.kickJam || (dir > 0 && kickPos >= KICK_TRAVEL) ||",
     "bool stalled = K.kickJam || (dir > 0 && legBlock >= 0 && kickPos >= legBlock) || (dir > 0 && kickPos >= KICK_TRAVEL) ||"),
    ("ma = stalled ? STALL : (dir > 0 && lifting() ? KICK_LIFT : KICK_FREE);",
     "ma = stalled ? STALL : (dir > 0 && legOn() ? 90.0 : dir > 0 && lifting() ? KICK_LIFT : KICK_FREE);"),
    ("p = tailDeg() * M_PI / 180, g = 9.80665;", "p = seenTail() * M_PI / 180, g = 9.80665;"),
    ("side * tilt + rollTipDeg(), tailDeg()};", "side * tilt + rollTipDeg(), seenTail()};"),
    ('  if (key == "depth_l") {',
     '  if (key == "leg_turn") { legTurnDeg = x; return true; }\n'
     '  if (key == "leg_block") { legBlock = x; return true; }\n'
     '  if (key == "leg_creep") { legCreep = x; return true; }\n'
     '  if (key == "depth_l") {'),
    ('",\\"drill_mm\\":" + fmt("%.1f", tipIn) +',
     '",\\"leg_on\\":" + std::to_string(legOn() ? 1 : 0) + ",\\"leg_min_tail_mm\\":" + fmt("%.1f", legMinTail > 1e8 ? -1.0 : legMinTail) + ",\\"drill_mm\\":" + fmt("%.1f", tipIn) +'),
]


def build() -> str:
    subprocess.check_call(["make", "-s", "-C", G.SIM], stdout=subprocess.DEVNULL)
    with open(os.path.join(G.SIM, "sim_world.cpp")) as f:
        src = f.read()
    for old, new in G.PATCHES + PATCHES:
        if src.count(old) != 1:
            raise SystemExit(f"leg_out_sim: sim_world.cpp changed, this text is not there exactly once:\n{old}")
        src = src.replace(old, new)
    os.makedirs(OUT, exist_ok=True)
    t = f".{os.getpid()}"                  # build aside, then rename: missions run side by side
    cpp, obj, sk, exe = (os.path.join(OUT, n) for n in (f"sim_world{t}.cpp", f"sim_world{t}.o", f"sketch{t}.o", "kedge_sim_leg_out" + t))
    with open(cpp, "w") as f:
        f.write(src)
    flags = ["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused-parameter", f"-I{G.SIM}/stubs", f"-I{G.SIM}", f"-I{G.SIM}/../kedge_dart"]
    subprocess.check_call(flags + ["-c", cpp, "-o", obj])
    subprocess.check_call(flags + ["-DKEDGE_LEG_FRONT=1", "-include", "sketch_prelude.h", "-x", "c++", "-c",
                                   os.path.join(G.SIM, "..", "kedge_dart", "kedge_dart.ino"), "-o", sk])
    others = [os.path.join(G.SIM, "build", n + ".o") for n in
              ("sim_main", "Arduino", "Wire", "WebServer", "Adafruit_BNO08x", "esp_stubs")]
    subprocess.check_call(["g++", "-pthread", "-o", exe, obj, sk] + others)
    os.replace(exe, BINARY)
    for p in (cpp, obj, sk):
        os.remove(p)
    return BINARY


if __name__ == "__main__":
    print(build())
