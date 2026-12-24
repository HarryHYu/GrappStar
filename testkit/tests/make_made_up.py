#!/usr/bin/env python3
"""Writes MADE UP data for every test into testkit/tests/made_up, to try out analyse.py. Nothing here was measured.

The numbers come from the "truth" below plus chance with a fixed seed, so the tests can check that the program finds the truth
again. The truth is NOT what the project expects of the real machine: it is chosen a little away from the models on purpose.

    python3 testkit/tests/make_made_up.py
"""
import csv
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "made_up")
G = 9.81
TRUTH = dict(scale_a=0.05, scale_b=1.03, fps=228.0, k=0.131, f0=6.4, speed=4.0, winch_k=14.7, winch_off=-1.5, sand_n=11.0, sand_sd=1.8, plough_sand=(5.5, 1.2, 26.0, 4.0), plough_loam=(16.0, 4.0, 41.0, 7.0), loam_n=36.0, loam_sd=7.0, bed_n=40.0, stick={1: 80.0, 2: 9.0, 3: 85.0},
             water=18.0, density=1.6, mass_g=262.0)


def main(out=OUT):
    r, T = np.random.default_rng(20261223), TRUTH
    sc = {t["id"]: t for t in json.load(open(os.path.join(HERE, "..", "schema.json"), encoding="utf-8"))["tests"]}
    os.makedirs(out, exist_ok=True)
    rows = {k: [] for k in sc}

    def add(t, **k):
        rows[t].append(dict(dict(date="2000-01-01", place="MADE UP", note="MADE UP", left_out="no"), **k))
    shown = lambda kg: round((T["scale_a"] + T["scale_b"] * kg) / 0.01) * 0.01
    # T0
    for i, kg in enumerate((1.01, 2.02, 3.03, 4.04)):
        add("T0", part="scale", which_scale="kitchen", nr=i + 1, true_kg=kg, shown_kg=round(kg + r.normal(0, 0.002), 3))
    for i, kg in enumerate((0.31, 1.03, 2.01, 3.02, 5.05, 10.01, 10.01, 5.05, 3.02, 2.01, 1.03, 0.31)):
        add("T0", part="scale", which_scale="luggage", nr=i + 1, true_kg=kg, shown_kg=f"{shown(kg + r.normal(0, 0.01)):.2f}")
    fall = math.sqrt(2 / G) - math.sqrt(0.2 / G)
    for i in range(5):
        add("T0", part="phone", fps=240, nr=i + 1, start_cm=100, mark_cm=90, frames=round(fall * T["fps"] + r.normal(0, 0.6)))
    for i in range(3):
        add("T0", part="mass", item="dart", nr=i + 1, mass_g=round(T["mass_g"] + r.normal(0, 0.6)))
    for i in range(3):
        add("T0", part="mass", item="plough", nr=i + 1, mass_g=(264, 265, 264)[i])
    # T8
    kg = [1.02, 1.51, 2.03, 2.49, 3.01, 3.48]
    for s, (k, f0) in enumerate(((T["k"], T["f0"]), (T["k"] + 0.002, T["f0"] - 0.2)), 1):
        for run, way in enumerate(("up", "down", "up"), 1):
            add("T8", nr=run, spring=s, way=way, free_mm=165, **{f"kg{i + 1}": m for i, m in enumerate(kg)},
                **{f"mm{i + 1}": round(165 + (m * G - f0) / k + r.normal(0, 0.8)) for i, m in enumerate(kg)})
    # T7: soil 1 moist loam, soil 2 dry sand
    for no, kind, dry, water, jar, rod in ((1, "loam_settled", 540, T["water"], (28, 66, 80), 95), (2, "sand_dry", 640, 1.5, (76, 79, 80), 60)):
        add("T7", nr=no, soil_no=no, soil_kind=kind, weather="dry for 2 days", jar_sand_mm=jar[0], jar_silt_mm=jar[1], jar_total_mm=jar[2], tin_ml=round(dry * (1 + water / 100) / T["density"]) if no == 1 else 410,
            tin_g=52, dry_g=52 + dry, wet_g=round(52 + dry * (1 + water / 100)), rod_mm=8, rod_g=620, drop_cm=50, thumb="thumb_easy" if no == 1 else "loose", ribbon_mm=30 if no == 1 else 0,
            **{f"rod{i}_mm": round(rod + r.normal(0, rod / 10)) for i in range(1, 6)})
    # T1
    for no, kind, slack, gentle in ((1, "loam_settled", 0.3, 0.95), (2, "sand_dry", 0.6, 0.95), (3, "bed_dug", 0.3, 0.95)):
        for lean, push, p in ((45, 20, 0.2), (45, 150, 0.8), (45, 300, 0.98), (25, 150, 0.9)):
            for i in range(5):
                ok = r.random() < p
                add("T1", part="hand", soil_no=no, soil_kind=kind, lean_deg=lean, push_g=push, nr=i + 1, went_in="yes" if ok else "no", seconds=round(r.uniform(1, 5), 1) if ok else 15, depth_mm=round(r.uniform(60, 90)) if ok else 3, tip="bites" if ok else "wanders")
        for i in range(20):
            pull = 0 if i % 2 else 250
            ok = r.random() < (gentle if pull else slack)
            add("T1", part="dart", soil_no=no, soil_kind=kind, pull_g=pull, nr=i + 1, went_in="yes" if ok else "no", seconds=round(r.uniform(9, 24)) if ok else 60, depth_mm=round(r.uniform(42, 60)) if ok else round(r.uniform(5, 25)),
                creep_mm=round(r.uniform(80, 120)) if ok else 10)
    # T2: PLA dart and a plough of the same mass, both with the limit of 4 kg. Two numbers for each pull: before 5 cm, and up to 120 cm.
    # The dart gives its best in the first centimetres. The plough holds little at first and most after a long drag
    lim, r2 = 4.0, np.random.default_rng(2)                             # its own row of chance numbers, so that a change here leaves the other tests alone
    for no, kind, mean, sd in ((2, "sand_dry", T["sand_n"], T["sand_sd"]), (1, "loam_settled", T["loam_n"], T["loam_sd"]), (3, "bed_dug", T["bed_n"], 1.0)):
        for i in range(10):
            n = r2.normal(mean, sd)
            c = dict(soil_no=no, soil_kind=kind, anchor="dart", leg="on", rope_height_cm=40, rope_dist_cm=400, limit_kg=lim, nr=i + 1, depth_mm=round(r2.uniform(40, 55)), came_free="yes" if i != 4 else "no")
            if kind == "loam_settled" and i in (3, 6):
                add("T2", **dict(c, stopped_by="not_in" if i == 6 else "arms_short", depth_mm=5 if i == 6 else 30, came_free="not_tried"))
            elif shown(n / G) >= lim:
                add("T2", **c, peak5_kg=f"{lim:.2f}", peak_kg=f"{lim:.2f}", stopped_by="limit", slide_mm=round(r2.uniform(5, 30)))
            else:                                                       # it lets go: every fifth one holds a little more after 5 cm
                far = i % 5 == 1
                add("T2", **c, peak5_kg=f"{shown(n / G * (0.93 if far else 1)):.2f}", peak_kg=f"{shown(n / G):.2f}", stopped_by="slid" if i % 3 == 2 else "nose_up", slide_mm=round(r2.uniform(80, 200) if far else r2.uniform(15, 48)))
    for no, kind, (m1, s1, m2, s2) in ((2, "sand_dry", T["plough_sand"]), (1, "loam_settled", T["plough_loam"])):
        for i in range(10):
            n1, n2 = r2.normal(m1, s1), r2.normal(m2, s2)
            c = dict(soil_no=no, soil_kind=kind, anchor="plough", leg="none", rope_height_cm=40, rope_dist_cm=400, limit_kg=lim, nr=i + 1, peak5_kg=f"{shown(n1 / G):.2f}")
            if shown(n2 / G) >= lim:
                add("T2", **c, peak_kg=f"{lim:.2f}", stopped_by="limit", slide_mm=round(r2.uniform(250, 550)))
            else:
                add("T2", **c, peak_kg=f"{shown(max(n1, n2) / G):.2f}", stopped_by="moved_120", slide_mm=1200)
    rows["T2"].append(dict(rows["T2"][3], nr=11, peak5_kg="0.40", peak_kg="0.40", left_out="yes", why_left_out="the rope was caught under a stone"))
    # T9: a stick of 25 mm, so the program has to turn it into 20 mm
    for no, kind in ((1, "loam_settled"), (2, "sand_dry"), (3, "bed_dug")):
        for i in range(10):
            add("T9", soil_no=no, soil_kind=kind, stick_mm=25, deep_mm=100, limit_kg=20, nr=i + 1, peak_kg=f"{shown(T['stick'][no] * 1.25 ** 0.6 * r.normal(1, 0.12) / G):.2f}", stopped_by="moved")
    # T3
    for i in range(30):
        s = ("belly", "lean", "left", "right", "back", "back_slope")[i % 6]
        ok, t = r.random() < (0.75 if s == "back_slope" else 0.97), dict(belly=1, lean=5, left=7, right=7, back=11, back_slope=13)[s]
        add("T3", soil_no=1, soil_kind="loam_settled", how="placed", nr=i + 1, start=s, upright="yes" if ok else "no", moves=0 if s == "belly" else 1 + (s[:4] == "back"), **({"upright_s": round(t * r.uniform(0.8, 1.3), 1), "anchored": "yes"} if ok else {}))
    # T4, T5: the same ten shots
    for i in range(10):
        v, a, side = T["speed"] + r.normal(0, 0.06), math.radians(34 + r.normal(0, 0.4)), r.normal(3, 6)
        x = 0.076 + v * math.cos(a) * (v * math.sin(a) + math.sqrt((v * math.sin(a)) ** 2 + 2 * G * 0.345)) / G * 0.97
        base = dict(springs="1", line="no", body="dummy", rail_deg=34, nr=i + 1)
        add("T4", **base, start_height_cm=34.5, wind="none", distance_cm=round(100 * (x - 0.0534)), side_cm=round(side), nose_first="yes" if i != 7 else "no", damage="no")
        f0 = 300 + 11 * i + r.random()
        add("T5", **base, fps=240, **{f"f{c}": math.ceil(f0 + c / 100 / (v * math.cos(a)) * T["fps"]) for c in (0, 10, 20, 30, 40, 50) if not (c == 30 and i == 2)})
    # T6
    for kg_ in (0.5, 1.0, 1.5, 2.0):
        for i in range(3):
            add("T6", part="lift", load_kg=kg_, nr=i + 1, lifted="yes", rope_on_drum_m=5)
    for kg_ in (0, 0.4, 1.0, 2.0, 3.0):
        for i in range(3):
            add("T6", part="speed", rope_on_drum_m=5, load_kg=kg_, nr=i + 1, distance_cm=100, seconds=round(100 / (6.4 - 0.45 * kg_ + r.normal(0, 0.1)), 1))
    pack = math.sqrt(400 + 4000 * 1.15 / (math.pi * 10))
    for i in range(30):
        n = (10, 15, 20, 25, 30, 35)[i % 6] * r.normal(0.9, 0.03)
        add("T6", part="pull", rope_on_drum_m=4, free_a=1.8, nr=i + 1, amps=round(1.8 + (n - T["winch_off"]) / T["winch_k"] * pack / 27 + r.normal(0, 0.03), 2), scale_kg=f"{shown(n / G):.2f}", shown_n=(10, 15, 20, 25, 30, 35)[i % 6])
    # S1: the scoop digs in, S2: door HALF, road A, S3: the short point fails, the long one passes. New dice, so that the older files stay as they are
    r = np.random.default_rng(24)
    for shape, mid in (("scoop", 140), ("plough", 95), ("plate", 210), ("block", 28), ("small", 55), ("flat", 20)):
        for i in range(5):
            add("S1", material="salt", tin_l=34, tin_w=22, tin_d=4.5, friction_g=80, shape=shape, extra="none", nr=i + 1, guess=100, cup_g=round(mid * r.normal(1, 0.08)), how="" if shape in ("plate", "block") else "slid" if shape == "flat" else "dug")
    for ground, push, lean, depths in (("bed", 150, 45, (31, 28, 9)), ("bed", 300, 45, (35, 41, 30)), ("bed", 1000, 45, (50, 44, 61)), ("bed", 150, 20, (24, 27, 22)),
                                       ("ordinary", 150, 45, (4, 7, 23)), ("ordinary", 300, 45, (15, 26, 25)), ("ordinary", 1000, 45, (33, 38, 29)), ("ordinary", 150, 20, (3, 5, 2))):
        for i, d in enumerate(depths):
            add("S2", part="first", wet="moist", dents="two", ground=ground, push_g=push, lean_deg=lean, nr=i + 1, guess=2, mm10=round(d / 3), mm20=round(d / 1.6), mm40=d, going="yes" if d > 20 else "")
    for i, d in enumerate((3, 6, 5)):
        add("S2", part="first", wet="moist", dents="two", ground="ordinary", push_g=150, lean_deg=45, turned="wrong", nr=i + 1, guess=0, mm10=1, mm20=2, mm40=d)
    add("S1", material="salt", tin_l=34, tin_w=22, tin_d=4.5, friction_g=80, shape="scoop", extra="none", nr=6, guess=100, left_out="yes", why_left_out="It touched the wall", spoiled_when="before")
    add("S1", material="salt", tin_l=34, tin_w=22, tin_d=4.5, friction_g=80, shape="flat", extra="none", nr=6, guess=100, cup_g=95, how="dug", left_out="yes", why_left_out="I forgot to stir", spoiled_when="after")
    for ground, push, lean, k in (("ordinary", 150, 45, 3), ("ordinary", 50, 20, 1)):
        for i in range(10):
            add("S2", part="repeat", wet="moist", dents="two", ground=ground, push_g=push, lean_deg=lean, nr=i + 1, guess=5, mm10=5, mm20=12, mm40=26 if i < k else 13, going="yes" if i < k else "")
    for tip, l in (("short", ((6, "stood", 1.8, "moved"), (10, "in", 3.1, "moved"), (5, "hole", 0.9, "moved"))), ("long", ((10, "in", 3.0, "limit"), (9, "stood", 2.8, "moved"), (10, "in", 2.7, "snapped")))):
        for i, (d, w, kg_, e) in enumerate(l):
            add("S3", soil_no=1, soil_kind="loam_settled", rover_kg="3", tip=tip, nr=i + 1, guess=4, depth_cm=d, stopped=w, peak_kg=kg_, ended=e)
    for i, (k, kg_, cart, slip, w) in enumerate((("tied", 2.5, 0, 0, "nothing"), ("floor", 0.3, 60, 0, "nothing"), ("free", 1.9, 55, 2, "nothing"), ("free", 2.4, 48, 4, "nothing"), ("free", 1.6, 61, 1, "nothing"), ("free", 2.8, 44, 14, "anchor"),
                                                 ("free", 2.1, 50, 3, "nothing"), ("locked", 4.6, 12, 30, "anchor"), ("other", 0.5, 5, 40, "anchor"))):
        add("S4", soil_no=2, soil_kind="sand_dry", kind=k, nr=1 if k != "free" else i - 1, guess=2, peak_kg=kg_, cart_cm=cart, slip_cm=slip, gave=w)
    # S5: 0.9 kg holds 2 of 3, ten more follow. S6: 7 of 10. S7: turning wheels help
    hour = {("0.6", "no"): (2.1, (0.3, 0.6, 1.0)), ("0.9", "no"): (4.4, (2.6, 1.2, 2.9)), ("1.5", "no"): (6.0, (3.0, 2.2, 3.0)), ("0.9", "yes"): (9.5, (3.0, 2.8, 3.0))}
    for i in range(12):
        p, h = [("0.6", "no"), ("0.9", "no"), ("1.5", "no")][i % 3] if i < 9 else ("0.9", "yes")
        n = i // 3 if i < 9 else i - 9
        x = hour[p, h][1][n]
        add("S5", soil_no=1, soil_kind="loam_settled", press_kg=p, hole=h, nr=n + 1, guess=5, depth_cm=round(hour[p, h][0] + 0.3 * n, 1), line="wound" if i == 4 else "loose", turning_g=60 + 15 * n, key="stuck" if i == 7 else "off", peak_kg=x, ended="limit" if x == 3 else "moved")
    for i in range(4):
        add("S5", soil_no=1, soil_kind="loam_settled", press_kg="0.9", hole="no", nr=i + 4, guess=5, depth_cm=4.1, line="loose", turning_g=80, key="off", peak_kg=(2.7, 1.9, 2.5, 3.0)[i], ended="limit" if i == 3 else "moved")
    for i in range(10):
        add("S6", ground="sand", nr=i + 1, guess=6, nose="no" if i in (1, 4, 8) else "yes")
    for i in range(8):
        for k, m in (("blocked", 330), ("turning", 160)):
            add("S7", material="salt", friction_g=80, wheels=k, round=i + 1, nr=i + 1, guess=200, cup_g=round(m * (1 + 0.05 * ((3 * i) % 7 - 3))))
    # S8: ribs farther in 5 of 5. S9: row A 6 of 10, row B 9 of 10
    for i, (a, b) in enumerate(((2, 8), (3.5, 7), (0, 6.5), (1.5, 9), (2.5, 7.5))):
        add("S8", wheels="smooth", round=i + 1, nr=i + 1, guess=3, way_cm=a)
        add("S8", wheels="ribs", round=i + 1, nr=i + 1, guess=6, way_cm=b)
    for k, no in (("air30", (1, 3, 6, 9)), ("hand", (4,))):
        for i in range(10):
            add("S9", material="salt", start=k, nr=i + 1, guess=5, bite="yes" if i not in no else "upside" if i == 3 else "slid")
    for t, rs in rows.items():
        names = (["part"] if sc[t]["parts"] else []) + [c["name"] for c in sc[t]["columns"]]
        with open(os.path.join(out, "MADE_UP_" + sc[t]["file"] + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, names, lineterminator="\n")
            w.writeheader()
            w.writerows(rs)


if __name__ == "__main__":
    main()
    print("MADE UP data written to " + OUT)
