#!/usr/bin/env python3
"""The sums behind SLED.md: weights, what the sled needs to move, when it tips, what the clamp carries. Writes sums.json.

    python3 testkit/sled/cad/sums.py          needs only numpy

Weights and balance come from docs/rover/sums/mass.json (calculated from the drawings). Nothing here was measured.
Launcher frame, mm: x forward, y left, z up, zero on the main shaft."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
G = 9.81
MASS = json.load(open(os.path.join(ROOT, "docs/rover/sums/mass.json")))["empty (no dart, sled at the front)"]
CG = np.array([MASS["x"], MASS["y"], MASS["z"]], float)
DECK_BOT, DECK_X = -173.0, (-185.5, 53.5)
NOSE = np.array([232.4, 138.5, 226.6 + 3.5])                 # where the rope leaves the round nose (docs/rover/sums/pull.py; 403 above the deck's underside)
DECK_Y0, DECK_Y1 = -83.0, 196.0

BAR_H, BAR_W = 18.0, 10.0
BAR = dict(front=43.5, middle=-27.0, rear=-175.5)
USE = dict(front=(-73.0, 74.0, 159.0), middle=(121.0, 159.0), rear=(-73.0, 45.0))
BAR_ENDS = (-78.5, 191.5)

BOARD = dict(long=800.0, wide=300.0, thick=18.0, kg_m3=500.0)  # GUESSED wood; the student weighs the real one
FRONT_FREE = 450.0                                            # board ahead of the deck
BATTERY, CLAMP = 0.34, 0.15                                   # battery 0.34 (shop page), clamp 0.11 printed + screws + cord
board_kg = BOARD["long"] * BOARD["wide"] * BOARD["thick"] * BOARD["kg_m3"] * 1e-9
LAUNCHER = MASS["kg"] + BATTERY
EMPTY = LAUNCHER + CLAMP + board_kg
BT = DECK_BOT - BAR_H                                         # top of the board
BX1 = DECK_X[1] + FRONT_FREE
BX0 = BX1 - BOARD["long"]
GROUND = BT - BOARD["thick"]
ROPE_H = NOSE[2] - GROUND                                     # height of the rope over the ground, board flat


def body(extra=0.0, extra_x=None):
    """mass and centre (x, z) of the sled; extra kg lie on the board in front of the deck, 50 mm high"""
    ex = DECK_X[1] + 130 if extra_x is None else extra_x
    q = [(MASS["kg"], CG[0], CG[2]), (BATTERY, -150.0, DECK_BOT + 25), (CLAMP, -50.0, BT + 9), (board_kg, (BX0 + BX1) / 2, BT - 9), (extra, ex, BT + 50)]
    m = sum(a for a, *_ in q)
    return m, sum(a * x for a, x, _ in q) / m, sum(a * z for a, _, z in q) / m


def need(kg, mu, slope=0.0, dist=4.0, h=ROPE_H, knot=20.0):
    """pull along the rope (N) that moves kg uphill; the rope comes down from height h to the dart dist metres away"""
    a = math.atan((h - knot) / (1000 * dist)); b = math.radians(slope); w = kg * G
    return w * (math.sin(b) + mu * math.cos(b)) / (math.cos(a) - mu * math.sin(a))


def tip(edge_x, ground_z, extra=0.0, dist=4.0, knot=20.0, slope=0.0):
    """pull (N) that lifts the rear, turning about the line x = edge_x on the ground"""
    m, x, z = body(extra)
    b = math.radians(slope); hold = m * G * ((edge_x - x) * math.cos(b) + (z - ground_z) * math.sin(b))      # nose uphill
    a = math.atan((NOSE[2] - ground_z - knot) / (1000 * dist))
    lev = (NOSE[2] - ground_z) * math.cos(a) + (NOSE[0] - edge_x) * math.sin(a)
    return hold / lev


def solve(F, P, pulls, press, weight, w_at, kb=600.0, kc=400.0):
    """stiff plate on points that only pull (pulls) and points that only press: like docs/rover/sums/fix.py"""
    F, P, r0 = np.array(F, float), np.array(P, float), np.array([w_at[0], w_at[1], P[2] * 0 + pulls[0][2]])
    f = F[2] - weight; M = np.cross(P - r0, F)
    b, g = np.array(pulls)[:, :2] - r0[:2], np.array(press)[:, :2] - r0[:2]
    row = lambda q: np.c_[np.ones(len(q)), q[:, 1], -q[:, 0]]
    ob, og = np.ones(len(b), bool), np.ones(len(g), bool)
    for _ in range(400):
        A = kb * row(b[ob]).T @ row(b[ob]) + kc * row(g[og]).T @ row(g[og]) + 1e-6 * np.eye(3)
        q = np.linalg.solve(A, [f, M[0], M[1]]); ub, ug = row(b) @ q, row(g) @ q
        nb, ng = ub > 0, ug < 0
        if (nb == ob).all() and (ng == og).all():
            break
        ob, og = nb, ng
        if not og.any(): og[np.argmin(ug)] = True
        if not ob.any(): ob[np.argmax(ub)] = True
    t = np.maximum(0, kb * ub); p = np.maximum(0, -kc * ug)
    resid = abs(t.sum() - p.sum() - f) + np.abs(np.array([(t * b[:, 1]).sum() - (p * g[:, 1]).sum() - M[0], -(t * b[:, 0]).sum() + (p * g[:, 0]).sum() - M[1]])).max() / 1000
    return t, p, float(resid)


def clamp_loads():
    screws = [(BAR[k], y, DECK_BOT) for k in BAR for y in USE[k]]
    tops = [(x + s, y, DECK_BOT) for x in BAR.values() for s in (-5, 5) for y in np.linspace(*BAR_ENDS, 12)]
    cords = [(x, y, BT) for x in BAR.values() for y in BAR_ENDS]
    under = [(x + s, y, BT) for x in BAR.values() for s in (-5, 5) for y in np.linspace(*BAR_ENDS, 12)]
    th = math.radians(34.0); E = np.array([math.cos(th), 0, math.sin(th)]); HIT = np.array([74.0, 139.0, 126.0])
    def rope(T, az):
        d = np.array([3000 * math.cos(math.radians(az)), 3000 * math.sin(math.radians(az)), GROUND + 20 - NOSE[2]]); return T * d / np.linalg.norm(d)
    cases = {"rope 80 N straight": (rope(80, 0), NOSE), "rope 80 N, 30 deg left": (rope(80, 30), NOSE), "rope 80 N, 30 deg right": (rope(80, -30), NOSE),
             "winch stalls, soft pins break, 149 N": (rope(149, 0), NOSE), "1 spring, sled hits the rings, 295 N": (295 * E, HIT),
             "2 springs, 467 N": (467 * E, HIT), "3 springs, 560 N": (560 * E, HIT)}
    W = LAUNCHER * G; out = {}
    for n, (F, P) in cases.items():
        s, _, e1 = solve(F, P, screws, tops, W, CG[:2]); c, _, e2 = solve(F, P, cords, under, W, CG[:2])
        assert e1 < 0.5 and e2 < 0.5, (n, e1, e2)
        # the bar as a beam between the two cords: middle moment from the screws of that bar, nothing helps from below
        worst = 0.0; i = 0
        for k in BAR:
            q = s[i:i + len(USE[k])]; ys = USE[k]; i += len(q); L = BAR_ENDS[1] - BAR_ENDS[0]
            r0 = sum(a * (BAR_ENDS[1] - y) for a, y in zip(q, ys)) / L
            for y in ys:
                worst = max(worst, r0 * (y - BAR_ENDS[0]) - sum(a * (y - v) for a, v in zip(q, ys) if v < y))
        # the printed bar: 4 walls (1.8 mm a side), 4 layers of 0.28 above and below, 10 % filling, and a 2.6 mm screw hole at the worst place
        Z = ((BAR_W - 2.6) * BAR_H ** 3 - 0.90 * (BAR_W - 3.6) * (BAR_H - 2.24) ** 3) / 12 / (BAR_H / 2)
        out[n] = dict(screw_max=round(float(s.max())), screws_all=round(float(s.sum())), cord_end_max=round(float(c.max())), cords_all=round(float(c.sum())),
                      bar_MPa=round(worst / Z, 1), sideways=round(float(math.hypot(F[0], F[1]))))
    return out


def main():
    R = dict(note="all CALCULATED from drawings and GUESSED frictions, nothing measured")
    R["kg"] = dict(launcher_with_battery=round(LAUNCHER, 2), board=round(board_kg, 2), clamp=CLAMP, empty_sled=round(EMPTY, 2))
    R["rope_height_mm"] = round(ROPE_H); R["board_behind_deck_mm"] = round(DECK_X[0] - BX0)
    # known case first: the 5 kg rover of docs/rover, 27.1 N
    mr, m = 5.0, 5.0 + 6.04; x = (mr * -66 + 6.04 * CG[0]) / m; xf = 53.5 + 30.5
    lev = 553 * math.cos(math.atan(533 / 4000)) + (NOSE[0] - xf) * math.sin(math.atan(533 / 4000)); R["check_rover_5kg_N"] = round(m * G * (xf - x) / lev, 1)
    MU = {"board on short grass": (0.35, 0.5, 0.7), "board on dry sand": (0.4, 0.55, 0.7), "cart or skateboard on short grass": (0.08, 0.15, 0.25)}
    R["friction_guessed"] = MU; T = R["needs_N"] = {}
    for g, mus in MU.items():
        for kg in (5.0, 10.0, 15.0):
            for sl in (0, 5, 10, 20):
                T[f"{g}|{kg:g} kg|{sl} deg"] = [round(need(kg, u, sl, h=ROPE_H if "board" in g[:5] else ROPE_H + 100)) for u in mus]
    R["friction_that_38N_can_beat_10kg"] = round(next(u for u in np.arange(0, 1, .001) if need(10, u) > 38), 2)
    R["friction_that_38N_can_beat_empty"] = round(next(u for u in np.arange(0, 1, .001) if need(EMPTY, u) > 38), 2)
    stick = 25.0
    R["tips_N"] = {"flat on the board, empty": round(tip(BX1, GROUND)), "flat, 15 kg": round(tip(BX1, GROUND, 15 - EMPTY)),
                   "on two sticks 30 cm apart, empty": round(tip(DECK_X[1] + 30.5, GROUND - stick), 1), "on two sticks, 2 kg over the rear stick": None}
    m, x, z = body(); e = DECK_X[1] + 30.5; r = -185.5 - 30.5
    R["sticks"] = dict(front_ahead_of_deck=30, balance_behind_front_stick_mm=round(e - x), balance_behind_deck_front_mm=round(DECK_X[1] - x), front_end_touches_after_deg=round(math.degrees(math.asin(stick / (BX1 - e))), 1), rope_height_mm=round(ROPE_H + stick))
    a = math.atan((ROPE_H + stick - 20) / 4000); lv = (ROPE_H + stick) * math.cos(a) + (NOSE[0] - e) * math.sin(a)
    R["tips_N"]["on two sticks, 2 kg over the rear stick"] = round((m * (e - x) + 2 * (e - r)) * G / lv, 1)
    up = 95.0                                                  # a skateboard: wheels 39 cm apart, balance in the middle of them
    R["tips_N"]["on a skateboard, wheels 39 cm apart, balance in the middle"] = round(m * G * 0.195 / ((ROPE_H + up) / 1000), 0)
    R["row_3_deg_cart_10kg"] = [round(need(10, u, 3, h=ROPE_H + 100)) for u in MU["cart or skateboard on short grass"]]
    # winch
    R["seconds_per_m"] = [round(100 / v) for v in (6.9, 5.1, 4.5)]
    R["program_limit_0_or_1_spring_N"] = {"2 m": round(27.1 / 2, 1), "3 m": round(31.7 / 2, 1), "4.5 m": round(35.7 / 2, 1)}
    R["clamp"] = clamp_loads()
    # the blow of one spring is short: the sled (0.146 kg, 3.82 m/s, docs/rover recoil sums) against 6.3 kg on bars and cords that give
    J = 0.146 * 3.82; EI = 2300 * 0.45 * BAR_W * BAR_H ** 3 / 12; k = 3 * 48 * EI / 270 ** 3 * 1000; w = math.sqrt(k / LAUNCHER)
    R["blow_1_spring"] = dict(push_Ns=round(J, 2), blow_ms=round(J / 295 * math.pi / 2 * 1000, 1), swing_of_launcher_on_bars_ms=round(2 * math.pi / w * 1000),
                              pull_on_all_cords_N=[round(J * w), round(4 * J * w)], note="second number: bounces back and turns as well, factor 4; the steady sum above gives 350")
    # skateboard: how far it may lean to the side
    R["skateboard_side_lean_deg"] = round(math.degrees(math.atan(80 / (110 + 18 + 14 + 134))), 0)
    json.dump(R, open(os.path.join(HERE, "sums.json"), "w"), indent=1)
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
