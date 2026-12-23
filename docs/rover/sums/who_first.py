"""What gives way first: the dart in the ground, the rover (it tips over its front wheels), or the winch's own limit; with dead wheels,
with wheels that turn slowly while the winch pulls, and with wheels that the drive holds still. Launcher frame, mm, N."""
import json, math, numpy as np
from model import *
import pull as PU
from mission import cap
G0 = 9.81
HOLD = {"settled moist soil": (38, 20, 60), "dug bed": (17, 10, 28), "dry sand": (6, 3, 14)}          # kedge/soil/SOIL_CHECK.md, calculated
F = {"firm": .1, "loose sand": .3, "half dug in": .6}                                                 # as in soil/SOIL_CHECK.md
DRIVEN = 0.6                                                                                           # rule from a truck recovery manual: 40 % less
def need(s, d, f, sl): return PU.need(s, d, f, sl)
def tip(s, d, sl=0., az=0.): return float(PU.tip(s, d, az=az, sl=sl)[0])
def wheels(s, d, T, sl=0.):
    """load on the front and the rear axle (N) under the pull T straight ahead"""
    t, g = PU.rope_dir(s, d, 0.) * T, PU.grav(sl) * s["m"] * G0
    pf = np.array([s["xf"], 0, s["zg"]]); wb = s["xf"] - s["W"][2][0]; c = s["c"].copy(); c[1] = 0; R = PU.ROPE.copy(); R[1] = 0; g[1] = t[1] = 0
    My = np.cross(c - pf, g)[1] + np.cross(R - pf, t)[1]            # about the front wheels' ground line; + presses the nose down
    rear = -My / wb; return -(g[2] + t[2]) - rear, rear
if __name__ == "__main__":
    out = {}
    s = PU.setup(5.); print("check axle loads at the tipping pull (rear must be 0):", [round(x, 1) for x in wheels(s, 4., tip(s, 4.))], "without pull", [round(x, 1) for x in wheels(s, 4., 0)])
    print("\nW1  tipping pull (N), dart 4 m, level | -> which ground's dart lets go first (best estimate)")
    for wb in (200., 300., 400.):
        for mr in (3, 5, 10, 15):
            t = tip(PU.setup(mr, wb=wb), 4.); out[f"W1_{wb:.0f}_{mr}"] = round(t); print(f"   wheel base {wb:.0f} rover {mr:2d} kg: tips at {t:4.0f} N ;", {k: ("dart lets go" if v[0] < t else "TIPS") + (" (unsure)" if (v[1] < t < v[2]) else "") for k, v in HOLD.items()})
    print("\nW2  needed pull (N), dart 4 m: dead wheels / wheels turning slowly;  * = it tips before it moves")
    for wb in (300.,):
        for mr in (3, 5, 10, 15):
            for sl in (0, 10, 20):
                s = PU.setup(mr, wb=wb); t = tip(s, 4., sl); r = {}
                for k, f in F.items(): n = need(s, 4., f, sl); r[k] = f"{n:.0f}{'*' if n > t else ''} / {DRIVEN*n:.0f}{'*' if DRIVEN*n > t else ''}"
                out[f"W2_{mr}_{sl}"] = dict(tip=round(t), **r); print(f"   rover {mr:2d} kg slope {sl:2d}: tips at {t:3.0f} |", r)
    print("\nW3  heaviest ROVER (kg, without the 6 kg launcher) that comes free: pull = the smallest of dart hold, tipping, 40 N; '-' = not even an empty one")
    def heaviest(H_, f, sl, drv, wb=300., front=None, d=4.):
        best = None
        for mr10 in range(10, 600, 2):
            mr = mr10 / 10; s = PU.setup(mr, wb=wb, front=front); n = need(s, d, f, sl) * (DRIVEN if drv else 1)
            if n <= min(H_, 40, tip(s, d, sl)): best = mr
        return best
    for g, h in HOLD.items():
        for sl in (0, 10, 20):
            row = {k: "/".join("-" if (q := heaviest(h[0], f, sl, dr)) is None else f"{q:.0f}" for dr in (0, 1)) for k, f in F.items()}; out[f"W3_{g}_{sl}"] = row; print(f"   {g:20s} slope {sl:2d}  dead/turning:", row)
    print("\nW4  5 kg rover, settled soil: what limits, level, by place of the deck and a stick or skid ahead of the front wheels")
    for nm, kw in (("deck in the middle of the wheels", {}), ("deck 90 mm further back than the front wheels' line", dict(front=90.)), ("120 mm", dict(front=120.)), ("120 mm, deck 10 cm high", dict(front=120., H=100.))):
        s = PU.setup(5., **kw); out[f"W4_{nm}"] = round(tip(s, 4.)); print(f"   {nm:52s} tips at {tip(s,4.):.0f} N")
    for ex in (100, 200, 300):
        s = PU.setup(5.); m = s["m"] * G0; t = PU.rope_dir(s, 4., 0); p = np.array([s["xf"] + ex, 0, s["zg"] + 20]); R = PU.ROPE.copy(); R[1] = 0; c = s["c"].copy(); c[1] = 0
        q = -np.cross(c - p, [0, 0, -m])[1] / np.cross(R - p, t)[1]; out[f"W4_stick_{ex}"] = round(q); print(f"   stick reaching {ex} mm ahead of the front wheels, 2 cm over the ground: {q:.0f} N")
    print("   1 kg (water bottle) over the rear wheels adds", round(1 * G0 * .3 / .568, 1), "N; 2 kg", round(2 * G0 * .3 / .568, 1), "N")
    print("\nW5  load on front / rear axle (N), 5 and 10 kg rover, level, dart 4 m")
    for mr in (5, 10): print("  ", mr, {T: tuple(round(x) for x in wheels(PU.setup(mr), 4., T)) for T in (0, 6, 15, 17, 25, 38)})
    print("\nW6  wheels held still by their own gears (slide, f 0.6), level:", {mr: round(need(PU.setup(mr), 4., .6, 0)) for mr in (3, 5, 10, 15)}, "N; tips at", {mr: round(tip(PU.setup(mr), 4.)) for mr in (3, 5, 10, 15)})
    print("\nW7  wheel speed that goes with the rope: rope 5 cm/s, wheel surface 6 to 8 cm/s:", {D: (round(60 * .06 / (math.pi * D)), round(60 * .08 / (math.pi * D))) for D in (.07, .10, .13)}, "turns a minute for wheels of 7, 10, 13 cm")
    print("\nW8  does the 40 % rule fit simple friction? net push of the wheels that gives it (share of the load):", {sl: {k: round(.4 * (math.sin(math.radians(sl)) / math.cos(math.radians(sl)) + f), 2) for k, f in F.items()} for sl in (0, 10, 20)})
    print("\nW9  rope through a low hook on the rover's front: angle round the nose 34 + 75 deg, program's law gives", round(.9 * 19.9 / (1.091 - math.cos(math.radians(109))), 1), "N with 2 springs,", round(.9 * 29.9 / (1.091 - math.cos(math.radians(109))), 1), "N with 3 before the sled leaves its rings")
    print("\nW10 program cap at the dart against distance: 1 spring", {d: round(cap(d, 1)) for d in (1, 1.5, 1.8, 2, 3)}, " 2 or 3", {d: round(cap(d, 2)) for d in (1, 1.5, 2, 3, 4)})
    json.dump(out, open(H + "/who_first.json", "w"), indent=1)
