#!/usr/bin/env python3
"""Every sum of KNOW_YOUR_MACHINE.md, worked out again by the computer and compared with the text and with the simulation's result files.

    python3 docs/learn/sums.py        (from the repository folder; no extra packages needed)

Each line: what, the value worked out here, the words in the guide. It stops with an error when the guide says something else.
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
G = 9.81
ROWS, BAD = [], []


def load(p):
    return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))


def say(what, value, words):
    """words: the piece of text that must stand in the guide, with the number in it (the first number counts)"""
    ROWS.append((what, value, words))


def work():
    d = load("base/out/d51/physics/d51_physics.json")
    s34 = d["at_34"]
    sind, cosd, tand = (lambda a: math.sin(math.radians(a))), (lambda a: math.cos(math.radians(a))), (lambda a: math.tan(math.radians(a)))

    # 1 energy ------------------------------------------------------------------------------------------------
    k, f0, x1, dx = 114.0, 4.0, 0.024, 0.241
    x2 = x1 + dx
    F1, F2 = f0 + k * x1, f0 + k * x2
    e1 = (F1 + F2) / 2 * dx
    say("spring force at the start", F1, "6.7 N")
    say("spring force at the end", F2, "34.2 N")
    say("mean force", (F1 + F2) / 2, "20.5 N")
    say("energy, one spring", e1, "4.9 J")
    say("energy, three springs", 3 * e1, "14.8 J")
    say("formula: opening force part", f0 * dx, "0.96 J")
    say("formula: k part", .5 * k * (x2 ** 2 - x1 ** 2), "3.97 J")
    say("formula: both", f0 * dx + .5 * k * (x2 ** 2 - x1 ** 2), "4.93 J")
    say("half k x squared alone", .5 * k * x2 ** 2, "4.00 J")
    say("simulation: energy", s34["energy_j"], "14.78 J")

    # 2 speed -------------------------------------------------------------------------------------------------
    m = round(d["cad"]["dart_kg"], 3) + round(d["cad"]["carriage_kg"], 3) + 0.053 + round(d["spin_up"]["mass_eff_g"] / 1000, 3)      # the same sled and drum as in the simulation
    loss = s34["hand_check"]["lost_j"]
    left = 14.8 - loss
    v = math.sqrt(2 * left / m)
    say("moving mass", m, "0.492 kg")
    say("loss (from the simulation's friction)", loss, "2.15 J")
    say("energy left", left, "12.65 J")
    say("speed", v, "7.17 m/s")
    say("speed without any loss", math.sqrt(2 * 14.8 / m), "7.8 m/s")
    say("simulation: speed", s34["v_muzzle"], "7.24 m/s")
    say("energy in the dart", .5 * .255 * 7.24 ** 2, "6.7 J")
    say("share in the dart, percent", 100 * .5 * .255 * 7.24 ** 2 / 14.8, "45 %")
    say("start push", 3 * F2 / m / G, "21 g")

    # 3 throw -------------------------------------------------------------------------------------------------
    v0, h = 7.24, 0.47
    vx, vy = v0 * cosd(34), v0 * sind(34)
    root = math.sqrt(vy ** 2 + 2 * G * h)
    t = (vy + root) / G
    say("speed forward", vx, "6.00 m/s")
    say("speed upward", vy, "4.05 m/s")
    say("height it falls", h, "0.47 m")
    say("time in the air", t, "0.93 s")
    say("throw without brake", vx * t, "5.57 m")
    a = d["spin_up"]["drag_n"] / 0.255
    say("brake force of the line", d["spin_up"]["drag_n"], "0.46 N")
    say("slowing", a, "1.80 m/s²")
    say("lost by the brake", .5 * a * t ** 2, "0.78 m")
    say("throw with brake", vx * t - .5 * a * t ** 2, "4.8 m")
    say("simulation: throw", s34["range_m"], "4.79 m")
    say("two springs", d["two_springs"]["at_34"]["range_m"], "3.5 m")
    say("one spring", d["one_spring"]["at_34"]["range_m"], "1.7 m")

    # 4 slope -------------------------------------------------------------------------------------------------
    share = sind(30) + .2 * cosd(30)
    say("share of the weight at 30 degrees", share, "0.673")
    say("6 kg: weight", 6 * G, "58.9 N")
    say("6 kg: down the slope", 6 * G * .5, "29.4 N")
    say("6 kg: into the slope", 6 * G * cosd(30), "51.0 N")
    say("6 kg: rolling drag", 6 * G * cosd(30) * .2, "10.2 N")
    say("6 kg: line pull", 6 * G * share, "39.6 N")
    say("mass that 38 N moves", 38 / G / share, "5.8 kg")
    say("50 kg needs", 50 * G * share, "330 N")

    # 5 torque at the draw ------------------------------------------------------------------------------------
    T = 3 * F2 * .05
    say("three springs", 3 * F2, "103 N")
    say("torque at the big gear", T, "5.1 N m")
    say("after 26 to 40", T * 26 / 40, "3.3 N m")
    say("with friction", T * 26 / 40 / .85, "3.9 N m")
    say("at the white wheel, no friction", T * 26 / 40 / .85 * 16 / 44, "1.4 N m")
    c = d["cock"]
    say("simulation: main shaft", c["torque_nm_full"], "3.9 N m")
    say("simulation: white wheel", c["wheel_nm_full"], "1.98 N m")
    say("simulation: share of the guess, percent", 100 * c["wheel_nm_full"] / 6, "33 %")
    say("fuse against the draw", c["shear_pin_nm"] / c["torque_nm_full"], "2.6 times")
    say("teeth: mm a tooth", math.pi * 2.5, "7.85 mm")
    say("teeth: 27 of them", 27 * math.pi * 2.5, "212 mm")
    say("steps of the draw, mm", 233 / 24, "9.7 mm")

    # 6 pull at the drum --------------------------------------------------------------------------------------
    r = .027
    Td = 50 * 1.09
    tau = Td * r
    main = tau * 1.5 / .65
    wheel = main / 1.98
    amp = 1.5 + main / 1.13
    say("pull at the drum", Td, "54.5 N")
    say("torque at the drum", tau, "1.47 N m")
    say("without friction, main shaft", tau * 1.5, "2.21 N m")
    say("main shaft", main, "3.4 N m")
    say("white wheel", wheel, "1.72 N m")
    say("share of the guess, percent", 100 * wheel / 6, "29 %")
    say("current for 50 N", amp, "4.5 A")
    reel = d["reel"]
    say("program's rule for 50 N", (50 - reel["offset_n"]) / reel["k_n_per_a_full"] + 1.5, "4.6 A")
    say("N for each ampere", reel["k_n_per_a_full"], "16.6 N")
    say("the wrong way round, white wheel (r 29)", Td * .029 / 1.5 / .65 / 1.98, "0.82 N m")
    say("line at the fuse", reel["line_at_shear_pin_n"]["full"], "149 N")

    # 7 holding -----------------------------------------------------------------------------------------------
    D, depth, ang = .016, .0465, 49.75
    L = depth / sind(ang)
    A = D * L
    say("length in the soil", 1000 * L, "61 mm")
    say("area against the soil", A * 1e4, "9.8 cm²")
    zc = depth / 2
    N = 3 + .5 * zc / D
    say("factor in the middle", 3 + .5 * 23 / 16, "3.72")

    def hold(c, gam, phi):
        Kp = tand(45 + phi / 2) ** 2
        sticky, heavy = N * c, 3 * Kp * gam * zc                       # kPa
        one = (sticky + heavy) * 1000 * A
        both = 2 * one * .85                                          # the points are thin
        fwd, down = both * sind(ang), both * cosd(ang)
        rub = .5 * (down + .255 * G)
        return dict(Kp=Kp, sticky=sticky, heavy=heavy, one=one, two=2 * one, both=both, fwd=fwd, down=down, rub=rub, all=fwd + rub)
    lo, bed, sand = hold(5, 18, 28), hold(2, 12.5, 28), hold(0, 16, 32)
    say("loam: from stickiness", lo["sticky"], "18.6 kPa")
    say("loam: from weight", lo["heavy"], "3.5 kPa")
    say("Kp loam", lo["Kp"], "2.8")
    say("loam: one drill", lo["one"], "22 N")
    say("loam: two drills", lo["two"], "43 N")
    say("loam: without the thin points", lo["both"], "37 N")
    say("loam: forward part", lo["fwd"], "28 N")
    say("loam: down part", lo["down"], "24 N")
    say("loam: belly", lo["rub"], "13 N")
    say("loam: together", lo["all"], "41 N")
    say("dug bed: together", bed["all"], "19 N")
    say("dry sand: together", sand["all"], "8 N")
    say("turning moment on the nose", 38 * .043, "1.6 N m")
    rt = [v_ for k_, v_ in load("kedge/sim_righting/ground_check/ground_check.json")["cases"].items() if (m_ := re.match(r"v48_(slope|thrown)_(loam|drysand)_(\d+)_", k_)) and int(m_[3]) <= 15]
    say("landings up to 15 degrees, got up", sum(v_["ok"] for v_ in rt), "1409 or 1410 of 1410")
    say("landings up to 15 degrees, all", sum(v_["n"] for v_ in rt), "1410 landings on smooth ground")
    src = open(os.path.join(ROOT, "kedge/sim_righting/index.html"), encoding="utf-8").read()
    cap = {k_: float(v_) for k_, v_ in re.findall(r"(sand|loam): \{ cap: (\d+)", src)}
    if cap:
        say("put into the old simulation: loam", cap["loam"], "25 N in loam")
        say("put into the old simulation: sand", cap["sand"], "7 N in sand")

    # 8 battery -----------------------------------------------------------------------------------------------
    i5 = .11 + .20 + .10 + .015 + .004
    say("dart: 5 V current", i5, "0.43 A")
    say("dart: 5 V power", 5 * i5, "2.1 W")
    say("dart: power from the cells", 5 * i5 / .85, "2.5 W")
    say("dart: current from the cells", 5 * i5 / .85 / 7.4, "0.34 A")
    say("dart: usable charge", .7 * .9, "0.63 Ah")
    say("dart: hours", .63 / (5 * i5 / .85 / 7.4), "1.85, **a bit under 2 hours**")
    say("rover battery", 11.1 * 5.2, "58 Wh")
    say("rover battery, usable", 11.1 * 5.2 * .8, "46 Wh")
    say("rover: hours", 46 / 25, "1.84, also a bit under 2 hours")
    say("one draw, upper limit", 4.97 * 11.1 * 60 / 3600, "0.9 Wh")

    # 9 current -----------------------------------------------------------------------------------------------
    say("Nm for each ampere", 1.978 * 6 / (12 - 1.5), "1.13 N m")
    say("torque part of the current", 3.92 / 1.13, "3.5 A")
    say("current at the draw", 1.5 + 3.92 / 1.13, "5.0 A")
    say("simulation: current", c["current_a_full"], "4.97 A")
    say("current at the fuse", c["current_a_at_pin_slip"], "10.5 A")
    say("two springs", d["two_springs"]["cock"]["current_a_full"], "3.8 A")
    say("one spring", d["one_spring"]["cock"]["current_a_full"], "2.7 A")

    # 10 mass -------------------------------------------------------------------------------------------------
    say("dart printed", 81.7 + 15.5 + 6.9 + 17.0, "121 g")
    say("dart all", 81.7 + 15.5 + 6.9 + 17.0 + 134.0, "255 g")
    say("launcher printed", 3.0 + .86 + .05, "3.9 kg")
    say("launcher all", 3.0 + .86 + .05 + 1.28 + .24 + .6, "**about 6 kg**")
    say("with battery and dart", 3.0 + .86 + .05 + 1.28 + .24 + .6 + .34 + .255, "**about 6.6 kg**")
    say("rover: hours on average", 46 / 19, "2.4 hours")
    say("times heavier than the 2025 launcher", 6.0 / .543, "11 times")

    # in the parts about the machine --------------------------------------------------------------------------
    say("torque at one stop of the arms", 198 * .0146, "2.9 N m")
    say("drum radius with 9 m of line", math.sqrt(20 ** 2 + (29 ** 2 - 20 ** 2) * 9 / 12), "27 mm")
    win = d["best"]["0.5"]["range_m"] - s34["range_m"]
    assert 0 <= win < .10, "the guide says: the best angle would throw less than 10 cm further"
    say("simulation: half the brake", s34["range_by_pad"]["0.25"], "5.2 m")
    say("simulation: three times the brake", s34["range_by_pad"]["1.5"], "3.6 m")
    say("strength at the main shaft when held still", 1.978 * 6, "11.9 N m")
    say("speed in km/h", 7.17 * 3.6, "26 km/h")
    say("missing way of the teeth", 241 - 212, "29 mm")
    say("draw: way at the stop", c["travel_mm_at_cock_stop"], "233 mm")


def number(words):
    m = re.search(r"-?\d+(?:\.\d+)?", words)
    t = m.group(0)
    return float(t), (len(t.split(".")[1]) if "." in t else 0)


def main():
    work()
    p = os.path.join(HERE, "KNOW_YOUR_MACHINE.md")
    md = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    for what, val, words in ROWS:
        q, dec = number(words)
        ok = abs(q - val) <= .55 * 10 ** -dec
        here = words in md
        print(f"{'ok ' if ok and here else 'BAD' if not ok else 'NOT IN TEXT'}  {what:45s} {val:10.4f}   {words}")
        if not (ok and here):
            BAD.append(what)
    print(f"\n{len(ROWS)} sums, {len(BAD)} do not fit")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
