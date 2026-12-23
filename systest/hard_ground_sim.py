#!/usr/bin/env python3
"""Builds a dart simulator with HARD GROUND, without touching firmware/dart/.

It takes a copy of firmware/dart/sim/sim_world.cpp, changes the ground model in the copy (systest/build/hard_ground/) and
links it with the simulator's other parts, so the dart program that runs is the one in firmware/dart/ as it is. Every change
is a replacement of an exact piece of text: if sim_world.cpp changes there, the build stops and says which piece is gone.

New /sim/set knobs (they act only with ground=<s>, the knob that puts the dart on soil):
  depth_l=<mm>, depth_r=<mm>  how deep each drill can get (default: no limit). 0 = the tip never goes in
  at_depth_stall=0|1          at that depth the drill keeps turning (0) or stops turning (1)
  skid=1                      the tips slide away sideways, so the tail is never lifted

MADE-UP NUMBERS (nobody has measured them): a drill draws 210 mA while it cuts (as before), 100 mA when it turns and is not
in, 150 mA when it turns at a fixed depth, 350 mA when it is stopped (half of the program's real pair stall, 700). The
drills are 46 mm apart (DRILL_PIV_Y 23): a difference in depth rolls the dart by atan(difference / 46), at most 25 degrees.
"""
from __future__ import annotations

import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(os.path.dirname(HERE), "firmware", "dart", "sim")
OUT = os.path.join(HERE, "build", "hard_ground")
BINARY = os.path.join(OUT, "kedge_sim_hard_ground")

PATCHES = [
    ("double ground = -1, tipIn = 0, scratchMs = 0;",
     "double ground = -1, tipIn = 0, scratchMs = 0;\n"
     "double tipL = 0, tipR = 0, capL = 1e9, capR = 1e9; bool atDepthStall = false, skid = false;\n"
     "double rollTipDeg() { double r = atan((tipL - tipR) / 46.0) * 180 / M_PI; return r > 25 ? 25 : r < -25 ? -25 : r; }"),
    ("if (ground < 0 || inv || flankRest > 0) return 0;", "if (ground < 0 || inv || flankRest > 0 || skid) return 0;"),
    ("if (dir > 0 && tailMm() > 0) { scratchMs += dt; if (scratchMs >= ground * 1000) tipIn += SINK_MM_S * d / 255.0 * dt / 1000; }",
     "if (dir > 0 && (tailMm() > 0 || (skid && deployPos >= DEPLOY_DIG))) { scratchMs += dt; if (scratchMs >= ground * 1000) {\n"
     "    double s = SINK_MM_S * d / 255.0 * dt / 1000; tipL = std::min(capL, tipL + s); tipR = std::min(capR, tipR + s); tipIn = (tipL + tipR) / 2; } }"),
    ("if (dir < 0) tipIn = std::max(0.0, tipIn - SINK_MM_S * d / 255.0 * dt / 1000);",
     "if (dir < 0) { double s = SINK_MM_S * d / 255.0 * dt / 1000; tipL = std::max(0.0, tipL - s); tipR = std::max(0.0, tipR - s); tipIn = (tipL + tipR) / 2; }"),
    ("if (deployPos <= 0) tipIn = scratchMs = 0;", "if (deployPos <= 0) tipIn = tipL = tipR = scratchMs = 0;"),
    ("case DRILLS: ma = K.drillJam ? DRILL_JAM : dir < 0 ? DRILL_REV : (deployPos >= DEPLOY_DIG ? DRILL_DIG : DRILL_AIR); break;",
     "case DRILLS: {\n"
     "      ma = K.drillJam ? DRILL_JAM : dir < 0 ? DRILL_REV : (deployPos >= DEPLOY_DIG ? DRILL_DIG : DRILL_AIR);\n"
     "      if (K.drillJam || dir < 0 || ground < 0 || !(tailMm() > 0 || tipL > 0 || tipR > 0 || (skid && deployPos >= DEPLOY_DIG))) break;\n"
     "      auto one = [](double tip, double cap) { return cap <= 0 ? 100.0 : cap < 49 && tip >= cap - 1e-6 ? (atDepthStall ? 350.0 : 150.0) : scratchMs >= ground * 1000 ? 210.0 : 100.0; };\n"
     "      ma = skid ? 200.0 : one(tipL, capL) + one(tipR, capR); break;\n"
     "    }"),
    ("if (tailDeg() > 0.1) {                       // nose down by the tail's height\n    double r = side * tilt * M_PI / 180,",
     "if (tailDeg() > 0.1 || fabs(rollTipDeg()) > 0.1) {   // nose down by the tail's height, rolled by one drill being deeper\n"
     "    double r = (side * tilt + rollTipDeg()) * M_PI / 180,"),
    ("return {0, -g * sin(p), g * sin(r) * cos(p), g * cos(r) * cos(p), side * tilt, tailDeg()};",
     "return {0, -g * sin(p), g * sin(r) * cos(p), g * cos(r) * cos(p), side * tilt + rollTipDeg(), tailDeg()};"),
    ('if (key == "ground") { ground = x; tipIn = scratchMs = 0;',
     'if (key == "depth_l") { capL = x; return true; }\n'
     '  if (key == "depth_r") { capR = x; return true; }\n'
     '  if (key == "at_depth_stall") { atDepthStall = x != 0; return true; }\n'
     '  if (key == "skid") { skid = x != 0; return true; }\n'
     '  if (key == "ground") { ground = x; tipIn = tipL = tipR = scratchMs = 0;'),
    ('",\\"drill_mm\\":" + fmt("%.1f", tipIn) +',
     '",\\"drill_mm\\":" + fmt("%.1f", tipIn) + ",\\"drill_l_mm\\":" + fmt("%.1f", tipL) + ",\\"drill_r_mm\\":" + fmt("%.1f", tipR) +'),
]


def build() -> str:
    subprocess.check_call(["make", "-s", "-C", SIM], stdout=subprocess.DEVNULL)
    with open(os.path.join(SIM, "sim_world.cpp")) as f:
        src = f.read()
    for old, new in PATCHES:
        if src.count(old) != 1:
            raise SystemExit(f"hard_ground_sim: sim_world.cpp changed, this text is not there exactly once:\n{old}")
        src = src.replace(old, new)
    os.makedirs(OUT, exist_ok=True)
    t = f".{os.getpid()}"                  # build aside, then rename: missions run side by side
    cpp, obj, exe = os.path.join(OUT, f"sim_world{t}.cpp"), os.path.join(OUT, f"sim_world{t}.o"), BINARY + t
    with open(cpp, "w") as f:
        f.write(src)
    subprocess.check_call(["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused-parameter", f"-I{SIM}/stubs", f"-I{SIM}",
                           "-c", cpp, "-o", obj])
    others = [os.path.join(SIM, "build", n + ".o") for n in
              ("sketch", "sim_main", "Arduino", "Wire", "WebServer", "Adafruit_BNO08x", "esp_stubs")]
    subprocess.check_call(["g++", "-pthread", "-o", exe, obj] + others)
    os.replace(exe, BINARY)
    os.remove(cpp)
    os.remove(obj)
    return BINARY


if __name__ == "__main__":
    print(build())
