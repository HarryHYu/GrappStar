#!/usr/bin/env python3
"""Every number of NEXT_VERSION.md is worked out here. It prints them, writes numbers.json, and fills them into the text:
   src/NEXT_VERSION.tpl.md has <<expression>> where a number stands; this program writes NEXT_VERSION.md from it.
Run (about 2 minutes, writes only into docs/next_version):
   OMP_NUM_THREADS=1 kedge/.venv/bin/python -W ignore docs/next_version/src/nv_numbers.py
Marks for masses: D = data sheet or shop page, C = worked out from size and density, P = project file, G = my guess."""
import sys; sys.dont_write_bytecode = True
import json, math, os, re
SRC = os.path.dirname(os.path.abspath(__file__)); HERE = os.path.dirname(SRC); ROOT = os.path.dirname(os.path.dirname(HERE))
import numpy as np, scipy.optimize
sys.path[:0] = [os.path.join(ROOT, "kedge", "soil"), SRC]
import dart_hold
from stake import stake, fast_wedge, cap
dart_hold.wedge = lambda d, w, a, ph, de, c, g: (fast_wedge(d, w, a, ph, de, c, g),)          # the same sum, faster (checked below)
from ranges import draw
from dart_hold import DART, S
from soil import wedge
from check_published import free_head
from drill_in import torque as dart_torque
R, g = math.radians, 9.81
OUT = {}
def say(k, v, note=""):
    OUT[k] = v if not isinstance(v, (np.floating,)) else float(v); print(f"{k:34s} {v if isinstance(v, str) else (round(v, 3) if isinstance(v, (int, float)) else v)}   {note}"); return v
def r2(x):                                                       # round like a person: 2 figures, above 100 to the next 5
    if x <= 0: return 0
    if x >= 100: return int(5 * round(x / 5))
    if x >= 10: return int(round(x))
    return int(round(x)) if x >= 3 else round(x, 1)
print("\n== 1. what the robot needs")
def need(m, slope, f): return m * g * (math.sin(R(slope)) + f * math.cos(R(slope)))       # freely rolling wheels: they roll and give no push
NET = dict(sand=(0., .15, -.25), dug=(-.4, -.25, -.5))         # net push of slowly turning wheels as a part of their load: middle, best, worst. docs/rover/ROVER_FIT.md part 5.3b, an estimate, to be measured
def turn(m, slope, k): return [max(0., need(m, slope, -n)) for n in NET[k]]
KIT = 2.0
for m in (17, 20):
    for nm, s, f in (("slope30", 30, .2), ("sand_level", 0, .3), ("half_level", 0, .6), ("hub_level", 0, 1.0), ("sand15", 15, .3), ("sand30", 30, .3)):
        say(f"need_{m}_{nm}", need(m + KIT, s, f), "N, freely rolling wheels, robot + 2 kg set")
for m in (17, 20):
    for nm, s, k in (("sand_level", 0, "sand"), ("sand15", 15, "sand"), ("sand30", 30, "sand"), ("half_level", 0, "dug")): say(f"turn_{m}_{nm}", turn(m + KIT, s, k), "N with slowly turning wheels: middle, best, worst")
def tw(m, nm): a, b, c = OUT[f"turn_{m}_{nm}"]; return f"{a:.0f} ({b:.0f} to {c:.0f})"
print("\n== 2. how high may the line leave the robot? (tips about the front wheels, wheel base 30 cm, balance point in the middle)")
HB = .15; HCG = .12
def tip(m, h, kit=KIT, slope=0): return (m + kit) * g * (HB * math.cos(R(slope)) + HCG * math.sin(R(slope))) / h
def lever_near(h, d, x=.10): return h * d / math.hypot(d - x, h)     # anchor d in front of the front wheels, line leaves x in front of them
for h in (.55, .27, .12, .10): say(f"tip_{int(h*100)}", [tip(m, h) for m in (5, 10, 17)], "N for 5, 10, 17 kg robots, set 2 kg")
say("tip_now", [(m * HB + 6.0 * .1353) * g / .568 for m in (5, 10, 15, 17)], "present launcher, 6.0 kg with its balance point 13.5 cm behind the front wheels, line lever 56.8 cm; ROVER_FIT.md says 27, 40, 53 for 5, 10, 15 kg")
say("push_rear", (17 + KIT) * g * HB / (.30 + .10), "N: hardest push down 10 cm behind the rear wheels before the front lifts, 17 kg robot")
say("test_pull", .6 * (17 + KIT) * g, "N: hardest test pull before the robot itself slides (grip 0.6), 17 kg robot")
say("lever_near", lever_near(.10, .30), "m, line lever when the anchor is only 30 cm in front of the wheels")
say("tip_near", [tip(m, lever_near(.10, .30)) for m in (5, 10, 17)], "N, concept 7")
say("h_max", 2 / 3 * HB / .6, "m: highest line for half dug in wheels (0.6 of the weight) with one third in reserve")
say("h_max_slope30", 2 / 3 * (HB * math.cos(R(30)) + HCG * math.sin(R(30))) / (need(1, 30, .2) / g), "m: the same for 30 degrees uphill")
say("h_150", 2 / 3 * (17 + KIT) * g * HB / 150, "m: highest line for a full 150 N on a 17 kg robot, one third in reserve")
say("base_factor", OUT["h_max"] / .30, "h_max as a share of the wheel base")

print("\n== 3. hold")
CLS = ("dry loose sand", "dry firm sand", "damp sand", "dug loose bed", "settled moist loam"); N = int(os.environ.get("N", 80))
RATIO = []; UP = dict(dry=1.7, damp=1.3, bed=1.2, loam=1.13); LOW = .8; MIDDRY = 1.2      # widening that turns the bare 10/50/90 % of the present dart into the published table
def four(f, seed=1):
    """f(soil, kw, model). Two textbook ways to get the side force: 'low' (soil wedge, capped by Brinch Hansen: the way of SOIL_CHECK.md) and 'broms'.
    best = geometric mean of the two medians, low end from the lower one, high end from the higher one. For the short present drills both agree."""
    q = {}
    for md in ("low", "broms"):
        for cl in CLS:
            rng = np.random.default_rng(seed); o = []
            for _ in range(N): so, kw = draw(rng, cl); o.append(f(so, kw, md))
            q[md, cl] = np.percentile(o, (10, 50, 90))
    m = {cl: [min(q["low", cl][0], q["broms", cl][0]), math.sqrt(q["low", cl][1] * q["broms", cl][1]), max(q["low", cl][2], q["broms", cl][2])] for cl in CLS}
    RATIO.append([math.sqrt(q["low", cl][1] / q["broms", cl][1]) for cl in CLS])
    return dict(dry=[LOW * m[CLS[0]][0], MIDDRY * (m[CLS[0]][1] + m[CLS[1]][1]) / 2, UP["dry"] * m[CLS[1]][2]], damp=[LOW * m[CLS[2]][0], m[CLS[2]][1], UP["damp"] * m[CLS[2]][2]],
                bed=[LOW * m[CLS[3]][0], m[CLS[3]][1], UP["bed"] * m[CLS[3]][2]], loam=[LOW * m[CLS[4]][0], m[CLS[4]][1], UP["loam"] * m[CLS[4]][2]])
def dforce(so, kw, D, md, loss=0.0):                             # as ranges.force(), with a choice of formula
    d = dict(D, tip=D["tip"] - loss); return max(0, min(dart_hold.hold(so, d, kw["pitch"], kw["rope_up"], md)["T"], dart_hold.block(so, d, kw["pitch"], kw["rope_up"])))
def dart(depth, th, m, w, gap, length): return dict(DART, tip=(depth + 32) / math.sin(R(th)), theta=th, m=m, w=w, gap=gap, rope=(length, 18), tail=length - 4, cg=(length / 2, 18))
H = {}
rng_ = np.random.default_rng(9)
H["now_model"] = four(lambda so, kw, md: dforce(so, kw, DART, md, 4.0))                          # must come out near the published 6 / 14 / 17 / 38
H["now"] = dict(dry=[3, 6, 14], damp=[8, 14, 25], bed=[10, 17, 28], loam=[20, 38, 60])   # published, COMMON_NUMBERS.md
D1 = dart(130, 60, .50, .016, .050, 250); H["c1"] = four(lambda so, kw, md: dforce(so, kw, D1, md)); GAP1 = RATIO[-1]
# plough: size from the measured 75 N in dry sand (250 g). Width 80 mm, face 45 degrees: which depth gives 75 N?
def plough(so, w, d, a=45.): return fast_wedge(d, w, a, so["phi"], so.get("d", 0), so["c"], so["g"])
def med_dry(w, d):
    o = []
    for cl in CLS[:2]:
        rng = np.random.default_rng(1)
        for _ in range(40): so, kw = draw(rng, cl); o.append(plough(so, w, d))
    return float(np.median(o))
lo, hi = .05, .25
for _ in range(30):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if med_dry(.08, mid) < 75 else (lo, mid)
DP = say("plough_depth_250g", lo, "m deep, if the 75 N come from an 80 mm wide face: plausible after 60 cm of dragging")
def ploughs(m, bite_loam=(0, .5, 1.0), bite_bed=(.4, .7, 1.0)):
    """sand: as measured, grows with the weight, +-30 %. Bed, loam: the same face, but how deep it goes is unknown: shares of the depth in sand"""
    s = (m / .25) ** (1 / 3); w, d = .08 * s, DP * s; o = dict(dry=[75 * m / .25 * k for k in (.7, 1, 1.3)])
    for k, cl, sh in (("damp", CLS[2], (.6, .8, 1.0)), ("bed", CLS[3], bite_bed), ("loam", CLS[4], bite_loam)):
        v = []
        for b in sh:
            rng = np.random.default_rng(1); v.append(float(np.median([plough(draw(rng, cl)[0], w, d * b) for _ in range(40)])) if b > 0 else 0.)
        o[k] = v
    return o
H["c2"] = ploughs(.50)
two = ploughs(.25); H["c3"] = {k: [2 * v[0], 2 * .85 * v[1], 2 * v[2]] for k, v in two.items()}      # 0.85: the weaker one lets go first (a guess)
H["c4"] = ploughs(.30, bite_loam=(.3, .6, 1.0), bite_bed=(.5, .8, 1.0))
scr = lambda L, D, th, psi: (lambda so, kw, md: stake(so, L, D, th, 0, psi, model=md, n=14))
WIDE = .045                                                     # two screws to choose from: 30 mm thread for firm soil, 45 mm for loose soil and sand
def pick(psi): n = four(scr(.30, .030, 75, psi)); gap.append(RATIO[-1]); w = four(scr(.30, WIDE, 75, psi)); return n, w, dict(w, loam=n["loam"])
gap = []; H["c6_narrow"], H["c6_wide"], H["c6"] = pick(6); GAP6 = gap[0]; _, _, H["c7"] = pick(25); H["c6_upright"] = four(scr(.30, .030, 90, 6))
D8 = dart(120, 60, 1.0, .020, .080, 250); H["c8"] = four(lambda so, kw, md: dforce(so, kw, D8, md))
say("formula_gap_narrow", GAP6[4], "in loam: the higher formula gives this many times the best estimate for idea 6, the lower one divides by it"); say("formula_gap_c1", GAP1[4], "the same for idea 1")
for k, v in H.items(): say("hold_" + k, {a: [r2(x) for x in b] for a, b in v.items()}, "N low / best / high")
SOILS = ("dry", "damp", "bed", "loam")
def hs(k, s): v = [r2(x) for x in H[k][s]]; return f"**{v[1]}** ({v[0]} to {v[2]})"
def peg(L, D, md, cl):                                              # predictions for the stick test: upright stick, pulled level at the ground
    v = []
    for i in range(N): so, _ = draw(np.random.default_rng(100 + i), cl); v.append(stake(so, L, D, 90, 0, 0, model=md, n=14))
    return np.percentile(v, (10, 50, 90))
PEG = {}; STICK = json.load(open(os.path.join(ROOT, "kedge/soil/stick.json")))      # one source for the stick in the whole project: kedge/soil/stick.py (SOIL_CHECK.md, section 7)
for L in (.05, .1, .15):
    for k, cl in (("bed", CLS[3]), ("loam", CLS[4])):
        q = STICK[f"{'bed_dug' if k == 'bed' else 'loam_settled'}_20x{round(L * 1e3)}"]; PEG[int(L * 1e3), k] = [q["low"], q["best"], q["high"], q["hansen"][1], q["broms"][1]]; say(f"stick20_{int(L*1e3)}_{k}", [r2(x) for x in PEG[int(L * 1e3), k]], "N, round stick 20 mm: low, best, high; high formula alone, low formula alone")
print("\n== 4. turning the screw in")
def scr_torque(D, L, c, phi=30, gam=17e3, rem=1.0): return (rem * .8 * c + gam * L / 2 * math.tan(R(phi))) * math.pi * D * D * L / 2
for c in (0, 2, 5, 8, 12): say(f"torque_30x300_c{c}", [scr_torque(.03, .3, c * 1e3, rem=q) for q in (.5, 1)], "N m, soil loosened / not loosened by the screw")
for nm, c, ph, ga in (("dry", 0, 32, 16e3), ("damp", 1200, 34, 17e3), ("bed", 2000, 28, 13e3), ("loam5", 5000, 30, 17e3)): say(f"torque_wide_{nm}", [scr_torque(WIDE, .3, c, ph, ga, q) for q in (.5, 1)], "N m, the wide screw")
say("torque_test_screw", [scr_torque(.03, .25, 5e3, rem=.5), scr_torque(.03, .25, 8e3, rem=1)], "N m, printed 25 cm test screw, loam c 5 loosened to c 8 not loosened"); say("torque_c4", [scr_torque(.016, .04, 5e3, rem=q) for q in (.5, 1)], "N m, small screw of concept 4"); say("c8_hole_J", 2 * 2 * math.pi * 139 / 12 * .39, "J for two holes of concept 8 at about 0.39 N m, pitch 12")
kt = 1433 / 30 ** .92; say("torque_second_way", (4000 + 17e3 * .15 * math.tan(R(30))) * math.pi * .03 * .3 / kt, "N m in c 5: pull out force / torque factor of the screw pile trade (from memory), against the 'not loosened' value above")
SOFT = .75
def depth_at(T, c):                                              # how deep the 30 mm screw goes before the motor's short time limit
    for L in np.arange(.30, .02, -.005):
        if scr_torque(.03, L, c * 1e3, rem=SOFT) <= T: return float(L)
    return 0.
MOT = dict(stall=45 * g / 100, rpm=76, amp=5.5, g=195, short=25 * g / 100, cont=10 * g / 100); say("motor", MOT, "37 mm gear motor 131:1, shop page and data sheet (short: limit for a short time)")
for c in (8, 12, 18):
    L = depth_at(MOT["short"], c); so = S(c, 31, 17, .5, d=10); a, b = stake(so, L, .03, 75, 0, 6, n=14), stake(so, L, .03, 75, 0, 6, model="broms", n=14); say(f"stops_c{c}", [L * 1e3, a, b], "mm deep when the motor's limit stops it, hold there by both formulas (N)")
def rpm(T): return MOT["rpm"] * (1 - T / MOT["stall"])
Tm = 2.0; say("screw_turns", .3 / .02, "turns at 20 mm pitch"); say("screw_time", .3 / .02 / rpm(Tm) * 60, "s at 2 N m"); say("screw_energy", Tm * 2 * math.pi * 15, "J")
say("c1_torque", [dart_torque((D1["tip"] - 32 / math.sin(R(60))) / 1e3, 60, c * 1e3, 30, 17e3, q) for c in (5, 8) for q in (.5, 1)], "N m each drill, concept 1, c 5 and 8 kPa")
say("c1_len", D1["tip"] - 32 / math.sin(R(60)), "mm of drill in the soil"); say("c1_tip", D1["tip"], "mm drill arm")
say("c8_torque", [dart_torque((D8["tip"] - 32 / math.sin(R(60))) / 1e3, 60, c * 1e3, 30, 17e3, q) * (20 / 16) ** 2 for c in (5, 8) for q in (.5, 1)], "N m each drill, concept 8")
say("push_core", [q * 1e6 * math.pi * .005 ** 2 for q in (.1, .5, 1.5)], "N to press a 10 mm rod into dug bed / soft lawn / firm moist lawn (hardness 0.1 / 0.5 / 1.5 MPa)")
say("thread_pull", 4000 * math.pi * .03 * .10, "N the thread itself pulls with when 100 mm are in, c 5 kPa")
say("push_have", [.255 * g, .5 * g, 17 * g], "N of weight: present dart, 0.5 kg anchor, 17 kg robot")
bend = [stake(S(c, 28, 17, .55), .3, .03, 90, 0, 6, n=30, detail=True) for c in (5, 8)]; say("bend_lever", [m / t for t, m in bend], "m: biggest bending moment / pull")
Mb = 200 * max(m / t for t, m in bend); say("bend_200N", Mb, "N m at 200 N"); say("stress_rod10", Mb / (math.pi * .010 ** 3 / 32) / 1e6, "MPa in a 10 mm steel rod"); say("stress_pla14", Mb / (math.pi * .014 ** 3 / 32) / 1e6, "MPa in a printed 14 mm core: breaks")
b1 = stake(S(5, 28, 17, .55), .15, .016, 90, 0, 6, n=30, detail=True)
say("c1_bend", [H["c1"]["loam"][1] / 2 * b1[1] / b1[0] / (math.pi * d ** 3 / 32) / 1e6 for d in (.0096, .006)], "MPa in one drill of concept 1 (bending lever of an upright peg): printed 9.6 mm core, 6 mm steel rod")
print("\n== 5. the throw")
def kin(m, rng, deg=38): return m * g * rng / (2 * math.sin(R(2 * deg)))
CAR, SPR = .060, 3 * .0474                                       # sled; three of the springs of the present set
wire = math.pi * .01463 * 89 * math.pi * .00137 ** 2 / 4 * 7850; say("spring_g", wire * 1e3, "g each, from wire 1.37, coil 16 mm, 89 turns (89 from the rate 0.125 N/mm)")
def stored(m, rng): return kin(m, rng) / (m / (m + CAR + SPR / 3)) / .85 / .88
for m in (.25, .30, .45, .50): say(f"throw_{int(m*1000)}g", [kin(m, 4), stored(m, 4), math.sqrt(2 * kin(m, 4) / m)], "J in the anchor, J in the springs, m/s, for 4 m")
say("throw_500g_6m", [kin(.5, 6), stored(.5, 6)], "J for 6 m")
def fly(v, deg, m, cd=1.0, A=.004, y=.25, dt=1e-4):
    x, vx, vy = 0., v * math.cos(R(deg)), v * math.sin(R(deg))
    while y > 0: s = math.hypot(vx, vy); k = .5 * 1.2 * cd * A * s / m; vx -= k * vx * dt; vy -= (g + k * vy) * dt; x += vx * dt; y += vy * dt
    return x
say("throw_second_way", fly(math.sqrt(2 * kin(.5, 4) / .5), 38, .5), "m, step by step flight with air drag from 25 cm height, against 4 m by formula")
U25 = .5 * 1350 * .051 ** 2 + 9.66 * .051; v25 = math.sqrt(2 * U25 / (.25 + .0353)); say("launcher2025", [U25, v25, v25 ** 2 / g * math.sin(R(73))], "J, m/s, m: the 543 g launcher of 2025 at its longest tested draw, no losses (own sum from its table)")
say("spring_J_per_kg", 18.1 / SPR, "J per kg, present springs"); say("spring_share", SPR / 1.7 * 100, "% of a 1.7 kg set")
I = .2 * .035 ** 2; say("flywheel_rpm", math.sqrt(2 * 20 / I) * 30 / math.pi, "turns a minute for 20 J in a 200 g ring, 70 mm across")
say("cord_g", 17 / ((600e6) ** 2 / (2 * 100e9 * 970)) * 1e3, "g of high strength cord for 17 J at 600 MPa (on paper)")
say("motor_direct_W", kin(.5, 4) / .06, "W needed to throw straight from a motor in 0.06 s"); say("motor_W", MOT["stall"] * MOT["rpm"] * math.pi / 30 / 4, "W the 37 mm motor can give at best")
print("\n== 6. the winch")
rd = .013; T150 = 150 * rd; say("winch_torque", T150, "N m for 150 N on a 26 mm drum"); say("winch_share", T150 / MOT["stall"] * 100, "% of the stall"); say("winch_mm_s", rpm(T150) * math.pi / 30 * rd * 1e3, "mm/s")
say("winch_amp", .2 + (MOT["amp"] - .2) * T150 / MOT["stall"], "A"); say("winch_wh_per_m", 12 * (.2 + (MOT["amp"] - .2) * T150 / MOT["stall"]) / (rpm(T150) * math.pi / 30 * rd) / 3600, "Wh for each metre at 150 N")
say("line_safety", 667 / 150, "breaking load of the present 1 mm line / 150 N")
print("\n== 7. concept 5: the line turns the screw")
W5 = Tm * 2 * math.pi * 15; hold5 = .5 * .5 * g; say("c5_line_m", W5 / hold5, "m of line to pull through if the anchor may only be tugged with half its weight"); say("c5_force", 2.0 / .04, "N of line difference on an 80 mm wheel for 2 N m"); say("c5_have", hold5, "N the loose 0.5 kg anchor can resist")
print("\n== 8. concept 8: can the small carrier climb?")
say("c8_climb", math.degrees(math.atan(.55 - .15)), "degrees in loose sand (grip 0.55, drag 0.15)"); say("c8_pull", 1.0 * g * (.55 - .15), "N of line it can drag on the level")
print("\n== 9. concept 7: steps"); say("step_s", 2 * OUT["screw_time"] + .45 / OUT["winch_mm_s"] * 1e3 + 10, "s for one step of 45 cm"); say("steps_per_m", 1 / .45, "steps for 1 m")

print("\n== 10. weight, part by part (g)")
AL = 2.7e-3
WINCH = [("Winch: 37 mm gear motor", 195, "D"), ("Winch: drum, plates, ratchet", 110, "G"), ("Line, 15 m; low roller; screws", 70, "G")]
ELEC = [("Computer board, driver, wires, box", 120, "G")]
THROW = [("Two aluminium rails 15 x 15 x 1.5, 45 cm", round(2 * (15 * 15 - 13.5 ** 2) * AL * 450), "C"), ("Sled", 60, "G"), ("Three steel springs", round(3 * wire * 1e3), "C"),
         ("Ends, stops, muzzle, trigger", 175, "G"), ("Tilt hinge with servo, foot", 190, "G")]
MAST = [("Screw motor, the same type", 195, "D"), ("Screw: 10 mm steel rod, printed thread", round(math.pi * 25 * 330 * 7.85e-3) + 45, "C"), ("Mast, slide, socket, latch, foot, encoders: what is left of the 1597 g of CONCEPT.md part 3 (guessed 300 before it was drawn)", 659, "C")]
RAIL = [("Rail 20 x 20 x 1.5, 70 cm", round((400 - 289) * AL * 700), "C"), ("Rollers, mounts, hinge, return line", 325, "G")]
SETS = {"c1": WINCH + ELEC + THROW + [("Anchor: 2 steel cored drills, 3 motors, battery, radio, frame", 500, "G")], "c2": WINCH + ELEC + THROW + [("Anchor: plough", 500, "G")],
        "c3": WINCH + ELEC + THROW + [("Second barrel, line equaliser", 150, "G"), ("Anchors: two ploughs", 500, "G")], "c4": WINCH + ELEC + THROW + [("Anchor: plough 300, tip screw, motor, battery 150", 450, "G")],
        "c5": WINCH + ELEC + THROW + [("Second winch side for the loop", 80, "G"), ("Anchor: screw, rope wheel, legs", 500, "G")],
        "c6": WINCH + ELEC + MAST, "c7": WINCH + ELEC + MAST + RAIL, "c8": WINCH + ELEC + [("Carrier: frame, 4 wheels, 6 motors, drills, battery", 1000, "G"), ("Garage", 120, "G")]}
grp = lambda L: sum(x[1] for x in L)
for nm, L in (("winch", WINCH), ("elec", ELEC), ("throw", THROW), ("mast", MAST), ("rail", RAIL)): say("g_" + nm, grp(L), "g: " + "; ".join(f"{a} {b} {c}" for a, b, c in L))
KG = {k: grp(v) / 1e3 for k, v in SETS.items()}; KG["now"] = 6.25
for k in SETS: say("kg_" + k, KG[k], f"kg; with 20 % reserve {1.2*KG[k]:.2f}")
say("wide_screw_g", round(math.pi * 25 * 330 * 7.85e-3) + 90, "g, the wide screw, carried instead of the narrow one")
say("now_plastic_share", 3.87 / 6.25 * 100, "% of the present set is printed plastic"); say("present_J_per_kg", 18.1 / 6.0, "J of throw per kg of launcher"); say("new_J_per_kg", 18.1 / ((grp(WINCH) + grp(ELEC) + grp(THROW)) / 1e3), "the same, light thrower with winch"); say("paper_J_per_kg", U25 / .543, "the same, 2025 launcher")
print("\n== 11. the matrix")
W = dict(hold=25, proof=20, stuck=15, simple=15, weight=10, law=10, back=5)
GOAL = 150
def s_hold(k): return 5 * np.mean([min(1, H[k][s][1] / GOAL) for s in SOILS])
def s_kg(k): return float(np.clip(5 * (3.0 - 1.2 * KG[k]) / 1.8, 0, 5))
SC = {  # proof, stuck, simple, law, back : 0 to 5, my judgement
 "now": (1, 5, 1, 1, 4), "c1": (1, 5, 1, 1, 4), "c2": (3, 5, 4, 1, 3), "c3": (2, 5, 3, 1, 1), "c4": (1, 5, 2, 1, 2), "c5": (0, 1, 2, 1, 1), "c6": (4, 2, 4, 5, 4), "c7": (3, 4, 2, 5, 5), "c8": (2, 3, 1, 4, 4)}
def total(k, w=W):
    s = dict(zip(("proof", "stuck", "simple", "law", "back"), SC[k])); s["hold"] = 0 if k == "c5" else s_hold(k); s["weight"] = s_kg(k); return sum(w[a] * s[a] for a in w) / sum(w.values()) * 20, s
M = {k: total(k) for k in SC}
# idea 6 with only the 30 mm screw that is drawn, its line 2 cm up (concept/sums.txt), and idea 2 if the plough only skates in settled soil
DRAWN = (73, 109, 95, 221)
swap = lambda k, h: total(k)[0] + W["hold"] * (5 * np.mean([min(1, x / GOAL) for x in h]) - s_hold(k)) / 5
one_screw = swap("c6", DRAWN); skates = swap("c2", [H["c2"][s][1] if s != "loam" else 0 for s in SOILS]); say("score_c6_one_screw", one_screw); say("score_c2_skates", skates)
for k, (t, s) in M.items(): say("score_" + k, t, " ".join(f"{a} {s[a]:.1f}" for a in W))
def rank(w): return " ".join(f"{k}:{total(k, w)[0]:.0f}" for k in sorted(SC, key=lambda q: -total(q, w)[0])[:4])
print("   what if:", {n: rank(dict(W, **c)) for n, c in (("as is", {}), ("already stuck counts 30", dict(stuck=30)), ("already stuck counts 45", dict(stuck=45)), ("proof 10", dict(proof=10)), ("law 0", dict(law=0)), ("simple 5", dict(simple=5)), ("law 0 and stuck 30", dict(law=0, stuck=30)))})
WHATIF = {n: rank(dict(W, **c)) for n, c in (("stuck30", dict(stuck=30)), ("law0", dict(law=0)), ("law0stuck30", dict(law=0, stuck=30)), ("proof10", dict(proof=10)))}
RANKG = {}
for GOAL in (75, 100, 150, 200): RANKG[GOAL] = rank(W); say(f"rank_goal_{GOAL}", RANKG[GOAL], "order of the ideas if the pull to aim for is another one (wheels that help more or less)")
GOAL = 150
PARTS = dict(now=("52 + dart", 5), c1=(45, 6), c2=(18, 3), c3=(22, 3), c4=(28, 4), c5=(24, 4), c6=(16, 3), c7=(26, 4), c8=(40, 7))      # printed parts (guess, but 52 counted by the business case) and motors, small servos included
say("total_on_slope_38N", 38 / need(1, 30, .2), "kg, everything together, that 38 N moves up 30 degrees with freely rolling wheels"); say("two_motors_kg", 2 * MOT["g"] / 1e3, "kg")
say("pla16_pull", 25 * math.pi * 16 ** 3 / 32 / 1e3 / .08, "N that bend a printed 16 mm core to 25 MPa across the layers")
print("\n== 12. checks a second way")
for a in ((.1, .05, 90, 30, 0, 1e4, 15e3), (.3, .03, 75, 34, 10, 0, 16e3)): say("wedge_fast_vs_soil.py", [fast_wedge(*a), wedge(*a)[0]], "N")
for nm, so in (("loam c5", S(5, 28, 18, .55)), ("sand", S(0, 32, 16, .55))):
    for md in ("hansen", "broms"): say(f"peg 30x300 {nm} {md}", [stake(so, .3, .03, psi=0, model=md, n=40), free_head(.3, .03, so["phi"], so["c"], so["g"], md)], "N: my balance / closed form of kedge/soil/check_published.py")
    say(f"peg 30x300 {nm} used", stake(so, .3, .03, psi=0, n=40), "N: with the wedge limit near the surface")
for L, m in ((.152, (83, 32)), (.229, (243, 108))):
    v = [np.median([stake(draw(np.random.default_rng(i), cl)[0], L, .013, 90, 0, 0, n=14) for i in range(40)]) for cl in (CLS[4], CLS[2], CLS[1])]
    say(f"tent peg {int(L*1e3)} mm", [round(x) for x in v], f"N: loam / damp / dry firm sand by my sum; measured by others {m[0]} loamy, {m[1]} sandy")
say("wide face check", [plough(S(0, 33, 15.5, .5, d=10), .08, DP), .5 * 15.5e3 * DP ** 2 * math.tan(R(45 + 33 / 2)) ** 2 * (.08 + .3 * DP * 3)], "N plough in dry sand: wedge / Rankine wall with side cracks")
# the sentences of the text that are not numbers: stop here if they are no longer true
o = lambda w: sorted(SC, key=lambda q: -total(q, w)[0])[:2]
assert all(v.startswith("c6") for v in RANKG.values()) and o(W) == ["c6", "c2"] and o(dict(W, proof=10))[0] == "c6" and o(dict(W, stuck=30))[0] == "c2" and o(dict(W, law=0))[0] == "c2"
assert not any(all(r2(H[k][s][1]) >= 150 for s in SOILS) for k in ("c1", "c2", "c3", "c4", "c6", "c7", "c8")) and sum(r2(H["c6"][s][1]) >= 140 for s in SOILS) == 3
assert OUT["need_17_sand15"] < r2(H["c6"]["dry"][1]) < OUT["need_17_half_level"]
assert max(tip(10, .27), tip(17, .27)) * 2 / 3 < 150 and tip(17, .12) * 2 / 3 >= 150 and tip(17, .10) * 2 / 3 >= 150 and 130 < OUT["tip_near"][2] * 2 / 3 < 150
i = lambda x: str(int(round(x))); f1 = lambda x: f"{x:.1f}"; f2 = lambda x: f"{x:.2f}"; sl = lambda v, fn=i: " / ".join(fn(x) for x in v); to = lambda v, fn=f1: f"{fn(v[0])} to {fn(v[-1])}"; b_ = lambda k, s: str(r2(H[k][s][1])); O = OUT
json.dump(OUT, open(os.path.join(HERE, "numbers.json"), "w"), indent=1, default=float)
tpl = os.path.join(HERE, "src", "NEXT_VERSION.tpl.md")
if os.path.exists(tpl):
    t = open(tpl, encoding="utf8").read(); n = [0]
    def sub(m): n[0] += 1; v = eval(m.group(1), globals()); return str(v)
    t = re.sub(r"<<(.+?)>>", sub, t); open(os.path.join(HERE, "NEXT_VERSION.md"), "w", encoding="utf8").write(t); print(f"\nNEXT_VERSION.md written, {n[0]} numbers filled in")
