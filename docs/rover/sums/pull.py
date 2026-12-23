"""The winch pulls: when does the rover tip over its wheels, and how hard must it be pulled? Slow pull, stiff rover, 4 wheels.
Launcher frame, mm. The dart lies on the same plane as the wheels; slope: nose uphill (+) and/or left side uphill."""
import json, math, numpy as np
from model import *
th = math.radians(G["pitch"])
G0 = 9.81
mb, cb, Ib = total(rows())
ROPE = NOSE + np.array([0, -1.5, G["nose"][2]])          # where the rope leaves the round nose
KNOT_H = 20.0                                             # the dart's knot over the ground


def setup(mr=5., wb=300., tr=300., H=150., hr=100., front=None, dy=0., mbase=None):
    """front: how far the front wheels touch the ground ahead of the deck's front edge (None: deck in the middle of the wheels);
    dy: the rover's middle line lies dy left of the deck's middle (56.5); 82 puts it under the rope."""
    m_b = mbase or mb
    xf = FP[1] + ((wb - (FP[1] - FP[0])) / 2 if front is None else front)
    yc = (FP[2] + FP[3]) / 2 + dy; zg = DECK_BOT - H
    cr = np.array([xf - wb / 2, yc, zg + hr])
    m = mr + m_b; c = (mr * cr + m_b * cb) / m
    W = np.array([(xf, yc - tr / 2, zg), (xf, yc + tr / 2, zg), (xf - wb, yc + tr / 2, zg), (xf - wb, yc - tr / 2, zg)])       # FR FL RL RR
    return dict(m=m, c=c, W=W, zg=zg, xf=xf, h=ROPE[2] - zg, over=ROPE[0] - xf)


def rope_dir(s, d, az):
    """unit vector from the nose to the dart, d (m) along the ground from below the nose, az left of straight ahead"""
    a = math.radians(az); v = np.array([1000 * d * math.cos(a), 1000 * d * math.sin(a), s["zg"] + KNOT_H - ROPE[2]]); return v / np.linalg.norm(v)


def grav(sl=0., side=0.):
    """pull of gravity in the rover's frame: sl nose uphill, side: left side uphill (deg)"""
    a, b = math.tan(math.radians(sl)), math.tan(math.radians(side)); v = np.array([-a, -b, -1.0]); return v / np.linalg.norm(v)


def tip(s, d, az=0., sl=0., side=0.):
    """pull (N) that lifts the wheels, and over which edge"""
    t, g, best = rope_dir(s, d, az), grav(sl, side) * s["m"] * G0, (1e9, "")
    names = ("over the front wheels", "over the left wheels", "over the rear wheels", "over the right wheels")
    for i in range(4):
        p, q = s["W"][i], s["W"][(i + 1) % 4]; u = (q - p) / np.linalg.norm(q - p)
        Mg = -np.dot(np.cross(s["c"] - p, g), u) / 1000; Mt = -np.dot(np.cross(ROPE - p, t), u) / 1000
        if Mg <= 0: return 0.0, names[i] + " without any pull"
        if Mt < 0 and -Mg / Mt < best[0]: best = (-Mg / Mt, names[i])
    return best


def need(s, d, c_roll, sl=0.):
    """pull that moves it straight ahead when the wheels give nothing: weight down the slope and drag"""
    a = math.asin((ROPE[2] - s["zg"] - KNOT_H) / math.hypot(1000 * d, ROPE[2] - s["zg"])); b = math.radians(sl); w = s["m"] * G0
    return w * (math.sin(b) + c_roll * math.cos(b)) / (math.cos(a) - c_roll * math.sin(a))


if __name__ == "__main__":
    s = setup(); print("rope leaves", round(s["h"]), "mm over the ground,", round(s["over"]), "mm ahead of the front wheels' ground points; base", round(mb, 2), "kg")
    # check of the sign: a level rover without rope must be stable, by hand: W * arm
    s5 = setup(5.); hand = s5["m"] * G0 * (s5["xf"] - s5["c"][0]) / 1000
    d = 4.; al = math.atan((s5["h"] - 20) / 4000); lev = (s5["h"] * math.cos(al) + s5["over"] * math.sin(al)) / 1000
    print("hand check: weight x arm", round(hand, 2), "N m, rope lever", round(lev, 3), "m ->", round(hand / lev, 1), "N; program", [round(tip(s5, 4.)[0], 1), tip(s5, 4.)[1]])
    out = {}
    print("\nT1 level ground, straight ahead: pull that lifts the rear wheels (N)")
    for wb in (200., 300., 400.):
        for mr in (3, 5, 10, 15):
            q = [round(tip(setup(mr, wb=wb), d)[0]) for d in (1, 2, 4.4, 6)]; out[f"T1_{wb:.0f}_{mr}"] = q
            s = setup(mr, wb=wb); print(f"  wheel base {wb:.0f}  rover {mr:2d} kg (total {s['m']:.1f})  1 m {q[0]}  2 m {q[1]}  4.4 m {q[2]}  6 m {q[3]}   centre {s['xf']-s['c'][0]:.0f} behind the front wheels, {s['c'][2]-s['zg']:.0f} high")
    print("\nT2 slope nose uphill, dart 4 m: tips at / needed with drag 0.1, 0.2, 0.4")
    for wb in (200., 300., 400.):
        for mr in (3, 5, 10, 15):
            row = []
            for sl in (0, 10, 20):
                s = setup(mr, wb=wb); row.append((round(tip(s, 4., sl=sl)[0]), *[round(need(s, 4., c, sl)) for c in (.1, .2, .4)]))
            out[f"T2_{wb:.0f}_{mr}"] = row; print(f"  wb {wb:.0f} rover {mr:2d} kg", row)
    print("\nT2b pulled downhill (nose downhill), dart 4 m: tips at")
    for mr in (3, 5, 10, 15): out[f"T2b_{mr}"] = [round(tip(setup(mr), 4., sl=-x)[0]) for x in (0, 10, 20)]; print("  ", mr, out[f"T2b_{mr}"])
    print("\nT3 rope to the side, level, dart 4 m: tips at (N), edge; deck in the middle of the rover / rope on the middle line")
    for dy, nm in ((0., "deck centred"), (82., "rope centred")):
        for mr in (3, 5, 10, 15):
            row = {}
            for az in (-90, -45, -20, 0, 20, 45, 90):
                t_, e = tip(setup(mr, dy=dy), 4., az=az); row[az] = (round(t_), e.split()[2])
            out[f"T3_{nm}_{mr}"] = row; print("  ", nm, mr, row)
    print("\nT3b the same, cross slope 20 deg, falling towards the rope's side (rope centred)")
    for mr in (3, 5, 10, 15):
        row = {az: round(tip(setup(mr, dy=82.), 4., az=az, side=-20 if az > 0 else 20)[0]) for az in (-90, -45, -20, 20, 45, 90)}; out[f"T3b_{mr}"] = row; print("  ", mr, row)
    print("\nT3c standing across a slope, no rope: tips by itself at", {mr: next((x for x in range(5, 80) if tip(setup(mr, dy=82.), 4., side=x)[0] == 0.0 or tip(setup(mr, dy=82.), 4., side=-x)[0] == 0.0), None) for mr in (3, 5, 10, 15)})
    print("\nT4 where the deck stands: pull that lifts the rear wheels, 5 kg rover, wheel base 300, dart 4 m")
    for fr in (-40, 0, 30.5, 60, 90, 120): s = setup(5., front=fr); out[f"T4_{fr}"] = round(tip(s, 4.)[0], 1); print(f"   front wheels touch {fr:5.1f} mm ahead of the deck's front edge: {tip(s,4.)[0]:.1f} N, nose {s['over']:.0f} ahead of them")
    print("\nT5 height of the deck, 5 kg, wb 300"); 
    for Hh in (80, 100, 150, 200, 250): s = setup(5., H=Hh); print("   deck", Hh, "rope", round(s["h"]), "->", round(tip(s, 4.)[0], 1))
    print("\nT6 total weight that 40 N / 50 N moves (kg), level and slopes, drag 0.1 0.2 0.4")
    for T in (40, 49): print("  ", T, "N", {sl: [round(T * (math.cos(.13)) / G0 / (math.sin(math.radians(sl)) + c * math.cos(math.radians(sl))), 1) for c in (.1, .2, .4)] for sl in (0, 10, 20, 30)})
    print("\nT7 drag + slope limit that does not depend on the weight: tips before it moves when need > tip")
    for wb in (200, 300, 400):
        for sl in (0, 10, 20):
            s = setup(5., wb=wb); c = next((x / 100 for x in range(0, 200) if need(s, 4., x / 100, sl) > tip(s, 4., sl=sl)[0]), None); print("  wb", wb, "slope", sl, "tips before it moves from drag", c)
    json.dump(out, open(H + "/pull.json", "w"), indent=1)
