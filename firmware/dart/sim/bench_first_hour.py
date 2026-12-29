#!/usr/bin/env python3
"""Every answer printed on docs/build/BENCH_FIRST_HOUR.md, asked of the program itself (kedge_sim). make && python3 bench_first_hour.py
A part that is missing = a simulator flag or knob; drill_ma = what the drill motors draw (0 none, 35 one, 70 two, under 0 = VIN+/VIN- swapped)."""
import os, subprocess, sys, tempfile, time, urllib.parse, urllib.request
BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kedge_sim")
PORT, bad = 8797, []


def run(name, flags, steps):
    log = tempfile.TemporaryFile("w+")
    p = subprocess.Popen(["stdbuf", "-oL", BIN, "--port", str(PORT), *flags], stdout=log, stderr=subprocess.STDOUT)
    get = lambda u: urllib.request.urlopen(f"http://127.0.0.1:{PORT}{u}", timeout=5).read()
    pos = 0

    def new():
        nonlocal pos
        log.seek(pos); t = log.read(); pos = log.tell(); return t
    try:
        time.sleep(1.2)
        for what, arg, wait, want in steps:
            if what == "set": get("/sim/set?" + urllib.parse.urlencode(arg))
            elif what == "key": new(); get("/sim/serial?c=" + urllib.parse.quote(arg))
            time.sleep(wait)
            got = new()
            missing = [w for w in want if w not in got]
            silent = want == [] and what == "key" and got.strip()
            if missing or silent: bad.append(f"{name}: {what} {arg}: wanted {want}, got {got!r}")
    finally:
        p.kill(); p.wait()
    print("done:", name)


def key(c, *want, wait=0.7): return ("key", c, wait, list(want))
def knob(want=(), wait=0.8, **k): return ("set", k, wait, list(want))


NOBUS = "I2C bus stuck: recovered (9 clocks, Wire restart)"
READY = "KEDGE v5.3 (v37) ready."
NODRAW = "drills draws no current: wire open or shorted"
EXPECT = "device(s). Expect 0x40 (INA219) and 0x4a or 0x4b (BNO085)."

run("1 bare board", ["--no-ina", "--no-bno"], [key("h", READY), key("z", "0 " + EXPECT, "stop"), ("wait", "", 4, [NOBUS])])
run("2 compass chip", ["--no-ina"], [key("z", "I2C device at 0x4a", "1 " + EXPECT), key("b", "roll 0.0  pitch 0.0  |a| 1.00 g"),
    knob(pose=90), key("b", "roll 90.0"), knob(["BNO085 silent for 1 s"], 2, imu_gone=1), key("b", "BNO085 not found or silent"),
    knob(["BNO085 data back"], 3, imu_gone=0)])
run("2 chip wrong at power on", ["--no-ina", "--no-bno"], [key("z", "0 " + EXPECT), key("b", "BNO085 not found or silent")])
run("3 current sensor", [], [knob(rail_v=0), knob(["battery ok (8.00 V at rest)"], rail_v=8.0),
    key("z", "I2C device at 0x40", "2 " + EXPECT), key("i", "rail 8.00 V  0 mA  peak 0 mA since the last i"),
    knob(["no battery (under 3 V: motor power off or plug out?)"], rail_v=0), key("i", "rail 0.00 V"),
    knob(["battery critical"], 1.5, rail_v=5.0)])
run("3 sensor not found", ["--no-ina"], [key("z", "1 " + EXPECT), key("i", "rail -1.00 V  0 mA  peak 0 mA since the last i (no current sensor)")])
run("4 driver, no motor", [], [knob(rail_v=8.0, drill_ma=0), key("3", NODRAW, wait=2), key("i", "peak 0 mA")])
run("4 supply off", [], [knob(rail_v=0, drill_ma=0), key("3", "LOW RAIL: motor power under 5.6 V (flat or off), all stopped", wait=2), key("s", "stop")])
run("4 and 5 sensor backwards", [], [knob(rail_v=8.0, drill_ma=-35), key("3", NODRAW, wait=2)])
run("4 something draws", [], [knob(rail_v=8.0, drill_ma=35), key("3", wait=2.2)])
run("5 one motor", [], [knob(rail_v=8.0, drill_ma=35), key("3", wait=1), key("3", wait=2), key("i", "peak 35 mA"), key("#", wait=2)])
run("5 weak motor", [], [knob(rail_v=8.0, drill_ma=25), key("3", NODRAW, wait=2)])
run("5 one motor held: NOT stopped", [], [knob(rail_v=8.0, drill_ma=350), key("3", wait=2.2), key("i", "peak 350 mA")])
run("5 short", [], [knob(rail_v=8.0, drill_ma=2500), key("3", "TRIP: over current, all stopped", wait=2)])
run("6 both", [], [knob(rail_v=8.0, drill_ma=70), key("3", wait=2.2), key("i", "peak 70 mA")])
run("6 drill check", [], [knob(rail_v=8.0, drill_ma=70), key("c", "no good value yet: C with two good motors"),
    key("C", "drill check: good value stored, 70 mA", wait=2.2), key("c", "drill check: 70 mA, good 70: looks right", wait=2.2),
    knob(drill_ma=35), key("c", "WARNING drills 35 mA, good 70: one motor dead?", wait=2.2),
    knob(drill_ma=385), key("c", "WARNING drills 385 mA, good 70: one blocked?", wait=2.2)])
run("6 both held", [], [knob(rail_v=8.0, drill_ma=700), key("3", "stalled: drills at 700 mA, stopped", wait=2.5), key("3", "stalled", wait=0.6),
    key("3", "refused: stalled: release the key first")])
print("\n".join(bad) if bad else "all answers as printed")
sys.exit(1 if bad else 0)
