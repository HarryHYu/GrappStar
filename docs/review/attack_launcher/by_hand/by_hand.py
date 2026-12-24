#!/usr/bin/env python3
"""The launcher by hand, built once in the head in the order of BOOK_1 and BOOK_3 (tools/build_check.py follows the stage files, another order).
MEASURED in the drawing's solids; that the ready files hold the same solids is checked too. Nothing was printed.

    cd base; GRAPPSTAR_BUILD=D51 /path/to/python -W ignore ../docs/review/attack_launcher/by_hand/by_hand.py      about 5 minutes, writes out.txt beside this file
"""
import os
import sys

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "base"))
from cad.lib import prim, tf  # noqa: E402
from tools import build_check as B  # noqa: E402

OUT = open(os.path.join(H, "out.txt"), "w")


def say(*a):
    t = " ".join(str(x) for x in a)
    print(t, flush=True), OUT.write(t + "\n"), OUT.flush()


m = B.M()
m.screws, m.inserts = B.catalogue(m)
D, W = m.D, m.W
Z = (0.0, 0.0, 1.0)
s = lambda *v: [((0, 0, 0), Z, 0.0, tuple(float(x) for x in v))]
r = lambda *v: s(*m.r(*v))
y = lambda d: s(0, d, 0)
box = lambda n, st="home": [np.array(q) for q in prim.bbox(m.sol[st][n])]
FLOOR = m.dz                                                             # the feet stand here
BRG, DRV = ["launch_big_gear", "launch_backstop", "launch_key_backstop"], ["launch_drive_gear", "launch_sprag", "launch_key_sprag"]
FR = ["winch_frame"]
FI = ["winch_finger_*"]
WI = FR + FI + ["winch_drum", "winch_collar", "winch_shaft", "winch_bushing"]
AX = np.array([W.N(m.P)["d"][0], 0.0, W.N(m.P)["d"][1]])
helix = [(tuple(AX), (0, 1, 0), 360.0 * 60 / W.LEAD, (0.0, 60.0, 0.0)), *y(130)]
RS = {k: f"rail screw u {u:g} side -1" for k, u in enumerate(u for us in D.SCR_U for u in us)}
LS = {k: v.replace("side -1", "side 1") for k, v in RS.items()}
CR = ["crank_extension", "hand_crank"]
R, F_ = ["launch_rail_rear"], ["launch_rail_front"]
SR, SL = ["launch_side_r"], ["launch_side_l"]
AXLE, SLV, RINGS = ["launch_gear_stub"], ["launch_sleeve"], ["launch_spacer_*"]
BU, SLED = ["launch_bumper_*"], ["launch_carriage", "launch_carriage_yoke"]
BLK, DECK = ["launch_winch_key_*"], ["frame_deck_*"]
TWO = SR + AXLE + BRG + DRV + SLV
P15 = R + TWO + RINGS + SL
P17 = P15 + F_
M_w = tf.mul(m.world["home"]["winch_shaft"], tf.T(0, 0, W.CRANK_FACE), tf.Rx(180))
q = lambda M_, p: tuple(float(x) for x in tf.apply(np.asarray(M_), np.array([p], float))[0])
v = lambda M_, d: tuple(float(x) for x in np.asarray(M_)[:3, :3] @ np.asarray(d, float))
m.screws["crank on the winch"] = (q(M_w, (0, 13.0, D.CRANK_PIN_Z)), v(M_w, (0, 1, 0)), "crank_on_winch", "winch_shaft")

lift = 2.45
nose = [((D.BRG_X[1] - 1.0, 0, m.dz), (0, -1, 0), 0.5 * lift, (0.2, 0, 0.05)), ((D.BRG_X[1] - 1.0, 0, m.dz), (0, -1, 0), 0.5 * lift, (0, 0, 0)), *s(22.0, 0, 0.6), *s(0, 0, 60.0)]
# (page, words, there already, new: (parts, way out), screws, state, step in mm)
BOOK = [
    ("5.3", "drum and collar from above", FR, [(["winch_drum"], r(0, 0, 90)), (["winch_collar"], r(0, 0, 90))], [], "home", 1),
    ("5.4", "shaft, turned into the collar", FR + ["winch_drum", "winch_collar"], [(["winch_shaft"], helix)], [], "home", 4),
    ("5.5", "round bearing plate", FR + ["winch_drum", "winch_collar", "winch_shaft"], [(["winch_bushing"], y(70))], ["bushing"], "home", 1),
    ("5.6", "crank on the winch", [n for n in WI if n not in FI], [(["crank_on_winch"], y(-60))], [], "home", 1),
    ("7.1", "round plate and shaft out again WITH the crank still on", FR + ["winch_drum", "winch_collar"], [(["winch_shaft", "crank_on_winch"], helix)], [], "home", 4),
    ("7.2", "soft fingers", FR, [(["winch_finger_collar"], [*r(-14, 0, 0), *r(0, 0, 80)]), (["winch_finger_drum"], [*r(-14, 0, 0), *r(0, 0, 80)])], ["soft finger collar", "soft finger drum"], "home", 1),
    ("7.4a", "drum, collar with the fingers in", FR + FI, [(["winch_drum"], r(0, 0, 90)), (["winch_collar"], r(0, 0, 90))], [], "home", 1),
    ("7.4b", "shaft, plate, crank and its screw", FR + FI + ["winch_drum", "winch_collar"], [(["winch_shaft"], helix), (["winch_bushing"], y(70)), (["crank_on_winch"], y(-60))], ["bushing", "crank on the winch"], "home", 4),
    ("11.2", "big gear against the plate, axle from outside", SR, [(BRG, y(90)), (AXLE, y(-110))], ["gear axle flange +1", "gear axle flange -1"], "home", 1),
    ("11.3", "drive gear beside it, sleeve from outside", SR + BRG + AXLE, [(DRV, y(90)), (SLV, y(-130))], [], "home", 1),
    ("11.4", "extension and crank", TWO, [(["crank_extension"], y(80)), (["hand_crank"], y(80))], [], "home", 1),
    ("13.2", "rings, crank off", TWO, [(["launch_spacer_big"], y(60)), (["launch_spacer_drive"], y(60))], [], "home", 1),
    ("13.3", "left plate, crank and extension off", TWO + RINGS, [(SL, y(120))], [], "home", 1),
    ("13.3x", "left plate, crank and extension still ON", TWO + RINGS + CR, [(SL, y(150))], [], "home", 1),
    ("13.3y", "left plate, only the extension still ON", TWO + RINGS + ["crank_extension"], [(SL, y(150))], [], "home", 1),
    ("13.t", "extension and crank on again", TWO + RINGS + SL, [(["crank_extension"], y(80)), (["hand_crank"], y(80))], [], "home", 1),
    ("15.3", "rear rail, 2 screws from outside", SR, [(R, y(110))], [RS[0], RS[1]], "home", 1),
    ("15.4", "big gear up into its slot, axle", SR + R, [(BRG, [*s(0, 0, -40), *y(90)]), (AXLE, y(-110))], ["gear axle flange +1", "gear axle flange -1"], "home", 1),
    ("15.5", "drive gear, sleeve", SR + R + BRG + AXLE, [(DRV, [*r(-7, 0, 0), *s(0, 0, -45), *y(90)]), (SLV, y(-130))], [], "home", 1),
    ("15.6", "rings, left plate, 2 screws", R + TWO, [(["launch_spacer_big"], y(60)), (["launch_spacer_drive"], y(60)), (SL, y(120))], [LS[0], LS[1]], "home", 1),
    ("15.6b", "extension and crank", P15, [(["crank_extension"], y(80)), (["hand_crank"], y(80))], [], "home", 1),
    ("15.t2", "sled in from the front, gap of the big gear up", P15 + CR, [(["launch_carriage"], r(330, 0, 0))], [], "gap", 2),
    ("17.2x", "left plate off with crank and extension ON", R + TWO + RINGS + CR, [(SL, y(150))], [], "home", 1),
    ("17.2s", "left plate off with the sled in the rail", R + TWO + RINGS + ["launch_carriage"], [(SL, y(150))], [], "back", 1),
    ("17.3", "front rail from above, then to the right, 2 screws", R + TWO, [(F_, [*y(9), *s(0, 0, 90)])], [RS[2], RS[3]], "gap", 1),
    ("17.3r", "the same with the rings on", R + TWO + RINGS, [(F_, [*y(9), *s(0, 0, 90)])], [], "gap", 1),
    ("17.3s", "the same with the rings on and the sled still in", R + TWO + RINGS + ["launch_carriage"], [(F_, [*y(9), *s(0, 0, 90)])], [], "back", 1),
    ("17.3b", "left plate on, 4 screws", R + TWO + RINGS + F_, [(SL, y(120))], [LS[0], LS[1], LS[2], LS[3]], "gap", 1),
    ("17.4", "bumpers, 1 screw each", P17, [(["launch_bumper_l"], [*r(-12, 0, 0), *r(0, 60, 0)]), (["launch_bumper_r"], [*r(-12, 0, 0), *r(0, -60, 0)])], ["bumper side +1", "bumper side -1"], "home", 1),
    ("17.4b", "yoke onto the sled, 4 screws", ["launch_carriage"], [(["launch_carriage_yoke"], r(0, 0, 60))], [f"yoke {i}{g:+d}" for i in (0, 1) for g in (1, -1)], "home", 1),
    ("17.5", "sled in from the rear", P17 + BU, [(SLED, r(-340, 0, 0))], [], "gap", 2),
    ("17.6", "winch with its blocks, 2 screws", P17 + BU + SLED, [(WI + BLK, r(-90, 0, 0))], ["winch frame y -44.7", "winch frame y 44.7"], "home", 1),
    ("17.7", "extension and crank, 1 screw each", P17 + BU + SLED + BLK + WI, [(["crank_extension"], y(80)), (["hand_crank"], y(80))], ["ext", "crank"], "home", 1),
    ("19.2", "tiles together", ["frame_deck_1"], [(["frame_deck_2"], s(0, 0, 60))], [], "home", 1),
    ("19.4", "feet under the bridges with the crank on, 1 screw a foot", DECK, [(P17 + BU + SLED + BLK + WI + CR, nose)], ["launcher foot y 184", "launcher foot y 96"], "home", 0.5),
    ("B3", "spring pins, the crank on", P17 + BU + SLED + BLK + WI + CR + DECK, [(["launch_pin_gate_r"], y(-60)), (["launch_pin_yoke_r"], y(-60)), (["launch_pin_gate_l"], y(60)), (["launch_pin_yoke_l"], y(60))],
     [f"spring pin {a} side {b:+d}" for a in ("front rail", "yoke") for b in (-1, 1)], "home", 1),
]


def walk():
    say("== every step of the books: the way in, the screws, a finger ==")
    say("   the way is played backwards; 'x' and 's' lines try what the page did not forbid")
    for page, words, there, new, scr, st, dt in BOOK:
        S = dict(there=there, new=new, st=st, dt=dt)
        for i in range(len(new)):
            ok, w = B.way(m, S, i)
            say(f"p.{page:6s} {'ok   ' if ok else 'BLOCK'} {words}: {w}")
        for nm in scr:
            ok, w = B.screw(m, S, nm)
            say(f"p.{page:6s} {'ok   ' if ok else 'FAULT'}    {w}")


def piles():
    say("\n== page 15 and 17: how high may the piles of books be? (mm above the table the feet stand on) ==")
    low = lambda n, st="home", d=0.0: box(n, st)[0][2] - d - FLOOR
    say(f"left pile:  drive gear on its way up, lowest {low('launch_drive_gear', d=45.0):.0f}; at its place {low('launch_drive_gear'):.0f}; big gear on its way up {low('launch_big_gear', d=40.0):.0f}")
    say(f"left plate comes down over the ends straight from the side: its foot stands on the table, so the left pile has to go away first")
    say(f"right pile: sleeve goes in from outside, lowest {low('launch_sleeve'):.0f}; gear axle {low('launch_gear_stub'):.0f}")
    for k in RS:
        at = m.screws[RS[k]][0]
        say(f"   rail screw {k}: {at[2] - FLOOR:.0f} high, at x {at[0]:.0f}")
    f = m.sol["home"]["launch_side_r"] ^ prim.box(-500, 500, -500, 500, FLOOR - 1, FLOOR + 3)
    a, b = prim.bbox(f)
    say(f"foot of the right plate: x {a[0]:.0f} to {b[0]:.0f}, y {a[1]:.0f} to {b[1]:.0f}; plate itself x {box('launch_side_r')[0][0]:.0f} to {box('launch_side_r')[1][0]:.0f}")
    rf = m.sol["home"]["launch_rail_front"]
    for x in (110, 130, 150, 170, 190):
        c = rf ^ prim.box(x - 1, x + 1, -500, 500, -500, 500)
        a, b = prim.bbox(c)
        say(f"   under the front rail at x {x}: {a[2] - FLOOR:.0f} above the table, y {a[1]:.0f} to {b[1]:.0f}")
    low1 = (0.0, 0.0, -1.0)
    for w, n, st in (("p.15 right plate, rear rail", SR + R, "home"), ("p.15 + both gears, axle, sleeve", R + TWO, "home"), ("p.15 finished", P15 + CR, "home"), ("p.15 finished, sled at the rear", P15 + CR + ["launch_carriage"], "drawn"),
                     ("p.17 right plate, both rails, gears", R + F_ + TWO + RINGS, "gap"), ("p.17 left plate on", P17, "home"), ("p.17 bumpers and sled in front", P17 + BU + SLED, "home"),
                     ("p.17 with the winch", P17 + BU + SLED + BLK + WI + CR, "home"), ("p.17 with the winch, sled drawn", P17 + BU + SLED + BLK + WI + CR, "drawn")):
        say(f"   stands {B.tips(m, m.names(n), low1, st, B.STEEL):6.1f} mm inside its feet: {w}")


def bearings():
    say("\n== pages 4, 8, 9 and BOOK_3: can the bearing be pushed out again? ==")
    for g, b, k in (("launch_drive_gear", "launch_sprag", "launch_key_sprag"), ("launch_big_gear", "launch_backstop", "launch_key_backstop")):
        G, Q = m.own[g], m.own[b]
        gw, bw = m.sol["home"][g], m.sol["home"][b]
        a, c = prim.bbox(bw)
        mid = 0.5 * (np.array(a) + np.array(c))
        ins = [r_ / 4 for r_ in range(20, 110) if (prim.place(prim.cyl(r_ / 4, 200, z=-100), tf.mul(tf.T(*mid), tf.Rx(90))) ^ (gw)).volume() < 0.5]
        say(f"{b}: {c[1] - a[1]:.1f} wide, {c[0] - a[0]:.1f} across; the hole right through its gear has radius {max(ins) if ins else 0:.1f}: a thumb pushes on the steel from behind up to there")
        # outer ring starts at about 20 mm radius of 23.5
        S = dict(there=[g], new=[([b, k], y(-60))], st="home", dt=1)
        say("   out towards the right with its key:", B.way(m, S, 0)[1])


def turns():
    say("\n== goes in the wrong way round? (mm3 in the way, turned half a turn) ==")
    mid = lambda n: 0.5 * (box(n)[0] + box(n)[1])
    rot = lambda p, ax, deg: tf.mul(tf.T(*p), tf.R(np.asarray(ax, float), deg), tf.T(*(-np.asarray(p, float))))
    X, Y, U, V = (1, 0, 0), (0, 1, 0), m.r(1, 0, 0), m.r(0, 0, 1)
    for t, n, ax, there in (("soft finger, top end down", "winch_finger_drum", U, FR + ["winch_drum", "winch_collar", "winch_shaft"]), ("soft finger, top end down", "winch_finger_collar", U, FR + ["winch_drum", "winch_collar", "winch_shaft"]),
                            ("soft finger, flat side to the wall", "winch_finger_drum", V, FR + ["winch_drum"]), ("soft finger, back to front", "winch_finger_drum", Y, FR + ["winch_drum"]),
                            ("spring pin half a turn", "launch_pin_yoke_r", Y, ["launch_carriage_yoke"]), ("spring pin half a turn", "launch_pin_gate_r", Y, F_),
                            ("extension, ends exchanged", "crank_extension", X, SLV)):
        c = mid(n)
        best = 1e9
        for d1 in np.arange(-3, 3.1, 1.0):
            for d2 in np.arange(-3, 3.1, 1.0):
                for d3 in (0.0,) if "pin" in n else (-2.0, 0.0, 2.0):
                    so = prim.place(m.sol["home"][n], tf.mul(tf.T(d1, d3, d2), rot(c, ax, 180)))
                    best = min(best, sum((so ^ m.sol["home"][k]).volume() for k in m.names(there)))
        say(f"   {t} ({n}): {best:.1f}")
    for n in ("winch_finger_drum", "winch_finger_collar"):
        a, b = prim.bbox(prim.place(m.sol["home"][n], np.linalg.inv(np.asarray(m.R))))
        hw = m.screws["soft finger " + n.split("_")[-1]][0]
        h = tf.apply(np.linalg.inv(np.asarray(m.R)), np.array([hw], float))[0]
        say(f"   {n} in the rail's directions: u {a[0]:.1f} to {b[0]:.1f}, y {a[1]:.1f} to {b[1]:.1f}, w {a[2]:.1f} to {b[2]:.1f}; its screw at u {h[0]:.1f} y {h[1]:.1f} w {h[2]:.1f}")
    # does the pin's hole go through?
    for n, nm in (("launch_pin_yoke_r", "spring pin yoke side -1"), ("launch_pin_gate_r", "spring pin front rail side -1")):
        at, d = np.array(m.screws[nm][0]), np.array(m.screws[nm][1])
        rod = prim.place(prim.cyl(1.2, 60, z=-40), tf.mul(tf.T(*at), D._z_to(d)))
        x = rod ^ m.sol["home"][n]
        say(f"   {n}: under its hole {x.volume() / (np.pi * 1.44):.1f} mm of plastic (0 = the hole goes right through)")


def pocket():
    say("\n== how much of the pocket is closed behind the steel (percent of a ring 1 mm wide)? ==")
    for g, b in (("launch_drive_gear", "launch_sprag"), ("launch_big_gear", "launch_backstop")):
        G, (a, c) = m.sol["home"][g], box(b)
        e = box(g)[1][1]
        o = []
        for r0 in (9, 10, 12, 15, 18, 19, 22):
            ring = prim.place(prim.tube(r0 + 1, r0, e - c[1]), tf.mul(tf.T(0.5 * (a[0] + c[0]), c[1], 0.5 * (a[2] + c[2])), tf.Rx(-90)))
            o.append(f"radius {r0}: {100 * (ring ^ G).volume() / ring.volume():.0f}")
        say(f"   {g}: " + ", ".join(o) + "  (6 % of it is a step 0.8 mm deep, the rest that is open in the big gear are the two holes for a pencil)")


def fingers():
    say("\n== soft finger turned about its own screw, pushed against the wall: mm3 in the frame, mm3 of rubbing on drum or collar ==")
    for n in ("winch_finger_drum", "winch_finger_collar"):
        p = np.array(m.screws["soft finger " + n.split("_")[-1]][0])
        for deg in (0, 90, 180, 270):
            so = prim.place(m.sol["home"][n], tf.mul(tf.T(*p), tf.R(np.asarray(m.r(1, 0, 0), float), deg), tf.T(*(-p))))
            at = lambda d: so.translate(tuple(float(q_) for q_ in m.r(d, 0, 0)))
            fr = m.sol["home"]["winch_frame"]
            best = min(((at(d) ^ fr).volume(), d) for d in np.arange(-3, 0.1, 0.5) if (at(d + 0.6) ^ fr).volume() > (at(d) ^ fr).volume() + 3)
            say(f"   {n} turned {deg}: {best[0]:.1f} in the frame, rubs {sum((at(best[1]) ^ m.sol['home'][k]).volume() for k in ('winch_drum', 'winch_collar')):.0f}")


def board():
    say("\n== page 7, test 3: the winch on the end of a board ==")
    Ri = np.linalg.inv(np.asarray(m.R))
    a, b = prim.bbox(prim.place(m.sol["home"]["winch_frame"], Ri))
    say(f"frame in the rail's directions: u {a[0]:.1f} to {b[0]:.1f}, y {a[1]:.1f} to {b[1]:.1f}, w {a[2]:.1f} to {b[2]:.1f}")
    for nm in ("winch frame y -44.7", "winch frame y 44.7"):
        at, d = np.array(m.screws[nm][0]), np.array(m.screws[nm][1])
        h = tf.apply(Ri, at[None])[0]
        say(f"   {nm}: hole {h[2] - a[2]:.1f} above the frame's lowest point, {b[2] - h[2]:.1f} below its highest")
        S_ = B.seat(m, "home", at, d, "winch_frame")
        F = tf.mul(tf.T(*S_), D._z_to(d))
        for name, rs, ls, rh in (("screwdriver 6 thick, 80 long, handle 25", 3, 80, 12.5), ("screwdriver 6 thick, 100 long, handle 30", 3, 100, 15), ("bit in a short holder 11 thick", 5.5, 60, 25)):
            t = prim.place(prim.cyl(rs, ls, z=3) + prim.cyl(rh, 90, z=3 + ls), F)
            for w, there in (("winch with drum, no crank", WI), ("with the crank on", WI + ["crank_on_winch"])):
                h_ = B.hits(t, [(n, m.sol["home"][n]) for n in m.names(there)])
                say(f"      {name}, {w}: {'free' if not h_ else 'hits ' + ', '.join(h_)}")
    c = prim.bbox(m.sol["home"]["crank_on_winch"])
    cr = m.sol["home"]["crank_on_winch"]
    vs = np.asarray(prim.mesh_of(cr)[0])
    rad = np.hypot(vs[:, 0] - AX[0], vs[:, 2] - AX[2])
    far = vs[rad > 45]
    say(f"   the crank reaches {rad.max():.0f} from its shaft; past 45 mm from the shaft it stands at y {far[:, 1].min():.0f} to {far[:, 1].max():.0f}, the frame ends at y {box('winch_frame')[0][1]:.0f}")
    ax_w = tf.apply(Ri, np.array([[AX[0], 140.0, AX[2]]]))[0]
    say(f"   the shaft is {ax_w[2] - a[2]:.0f} above the frame's lowest point: the handle goes {rad.max() - (ax_w[2] - a[2]):.0f} below the table top")


def files():
    say("\n== the ready files hold the solids of the drawing (marks sunk), and every part is on a plate by then ==")
    import trimesh
    rd = os.path.join(H, "..", "..", "..", "..", "base", "print_sets", "ready")
    ORDER = ["1a_winch", "1b_winch", "2_launcher_soft", "6a_sled", "6b_big", "PLA_4_of_7", "PLA_3_of_7", "7a_rear", "7b_dummy", "5a_front", "5b_wide", "5c_small", "PLA_2_of_7"]
    NEED = [(1, "winch_shaft winch_drum winch_collar winch_bushing winch_frame launch_drive_gear hand_crank"), (2, "winch_finger_drum winch_finger_collar launch_bumper_l launch_bumper_r"),
            (3, "launch_carriage launch_gear_stub launch_sleeve crank_extension launch_big_gear"), (4, "launch_side_r launch_spacer_big launch_spacer_drive"), (5, "launch_side_l launch_winch_key_l launch_winch_key_r launch_pin_gate_l"),
            (6, "launch_rail_rear"), (7, "launch_rail_front launch_carriage_yoke frame_deck_2"), (8, "frame_deck_1")]
    PL = {1: ORDER[:2], 2: ORDER[2:3], 3: ORDER[3:5], 4: ORDER[5:6], 5: ORDER[6:7], 6: ORDER[7:9], 7: ORDER[9:12], 8: ORDER[12:]}
    for k, names in NEED:
        got = []
        for pat in PL[k]:
            f = [x for x in os.listdir(rd) if x.startswith(("1_", "2_")) and pat in x][0]
            sc = trimesh.load(os.path.join(rd, f))
            for g in sc.dump() if hasattr(sc, "dump") else [sc]:
                for b in g.split(only_watertight=False) if False else [g]:
                    got.append((abs(b.volume), np.sort(b.extents)))
        for n in names.split():
            so = m.own[n] if n in m.own else m.sol["home"][n]
            vol = so.volume()
            e = min(got, key=lambda g: abs(g[0] - vol))
            say(f"   plate {k}: {n}: drawing {vol:.0f} mm3, file {e[0]:.0f} ({100 * (e[0] - vol) / vol:+.2f} %)" + ("" if abs(e[0] - vol) < 0.02 * vol else "   ??"))


if __name__ == "__main__":
    pick = sys.argv[1:] or ["walk", "piles", "bearings", "pocket", "turns", "fingers", "board", "files"]
    for k in pick:
        globals()[k]()
