"""Screws and brass inserts of the D51 build (D55): ONE list, made from the same hole lists the parts are cut with.

What is in hand: 40 brass inserts M3 x 4 x 5 (the dart needs 7 and its fit test 6, so the base may use HAVE_INSERTS_BASE = 27)
and M3 x 8 screws (number unknown). Nothing is bought.

    rows(P)      one dict per joint: stage, place (plain words), part (the part the screws hold), screws, inserts, into, why
    refs(P)      part name -> bought_ref for the parts list
    by_stage(P)  stage -> new screws and inserts
    check(P)     list of faults: more than 27 inserts, a hole that is not where the list says
    TRY_INSERTS  inserts in the parts that are printed twice (PLA to try, PPA-CF to stay): in new ones twice, or pulled out and used again

An insert only where a joint is opened often or a screw is really pulled; everywhere else the screw goes straight into a
2.6 mm hole in the plastic. This file is no subsystem (it has no parts/joints/kin)."""
from __future__ import annotations

import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

HAVE_INSERTS, DART_INSERTS, DART_COUPON_INSERTS, HAVE_INSERTS_BASE = 40, 7, 6, 27
COUPON_INSERTS = 1                          # the fit test's bar (it stays in it; its two screws are used again)
TRY_INSERTS = {2: 3, 4: 4}                  # stage: inserts in the PLA cover (plate 2d) and in the PLA yoke (4f), each printed again in PPA-CF
STAGE_NAMES = {1: "1 fit test", 2: "2 motor", 3: "3 winch by hand", 4: "4 launcher", 5: "5 everything together"}


def rows(P):
    import launch_d54 as D
    import motor as MO
    import winch as W
    from . import _frame_ebay_d51 as EB
    out = []

    def add(stage, place, part, screws, inserts, into, why):
        out.append(dict(stage=stage, place=place, part=part, screws=int(screws), inserts=int(inserts), into=into, why=why))
    add(2, "motor plate onto the printed gearbox cover", "motor_plate", MO.BOLT_N, MO.BOLT_N, "insert in the cover", "carries the motor")
    add(2, "drive disc onto the white wheel", "motor_disc", len(MO.SCREW_A), 0, "the white nylon wheel", "with the steel pin still on the wheel they only hold the disc on")
    add(3, "bearing plate on the winch frame", "winch_bushing", len(W.BUSH_SCREW_DEG), 0, "plastic", "a peg takes the turning")
    add(3, "the two soft fingers, through their feet into the winch frame", "winch_finger_*", 2, 0, "plastic", "they rub all the time")
    add(5, "winch gear, from the side through its hub into the shaft", "winch_gear", 1, 0, "plastic", "the flats take the turning")
    add(5, "bar over the gears, into the first and the last post", "winch_idler_bar", 2, 0, "plastic", "keeps the gears on and at their distance")
    add(4, "yoke onto the sled", "launch_carriage", 2 * len(D.YK_SCR_S), 2 * len(D.YK_SCR_S), "insert in the yoke", "the hardest working moving joint")
    add(4, "side plates onto the rail", "launch_side_*", 2 * sum(len(u) for u in D.SCR_U), sum(len(u) for u in D.SCR_U), "insert in the rail on the left, plastic on the right", "square lugs take the load; the left plate comes off to change parts")
    add(4, "axle of the big gear, through its flange into the right side plate", "launch_gear_stub", 2, 0, "plastic", "this axle carries the bearing that holds the drawn sled")
    add(4, "spring pins, from above, 2 at the yoke and 2 at the front rail", "launch_pin_*", 4, 0, "the pin", "a pin that comes out lets a spring fly")
    add(4, "soft bumpers, from outside into the square pegs", "launch_bumper_*", 2, 0, "plastic", "holds only their own weight")
    add(4, "extension of the hand crank on the launch sleeve 1, crank on the extension 1", "launch_sleeve", 2, 0, "plastic", "for the tests by hand")
    add(4, "launcher's feet, front", "launch_side_*", 2 * len(D.FOOT_SCREWS_X), 2 * len(D.FOOT_SCREWS_X), "insert in the deck", "the bridges on the deck take the pull; comes off often")
    add(5, "two contact levers on the rail (3 each: foot, moving contact, fixed contact)", "launch_sw_*", 6, 0, "plastic", "no load")
    add(4, "winch frame onto the rail's rear end", "winch_frame", len(D.WINCH_SCREWS), len(D.WINCH_SCREWS), "insert in the rail", "the tow pulls on it")
    add(5, "motor plate's foot", "motor_plate", len(MO.DECK_SCREWS), len(MO.DECK_SCREWS), "insert in the deck", "comes off often")
    add(5, "gear stand", "winch_bracket", len(W.bracket_deck_holes(P)), len(W.bracket_deck_holes(P)), "insert in the deck", "the tow pulls on it")
    add(5, "third contact lever, on the gear stand", "winch_sw_index", 3, 0, "plastic", "no load")
    add(5, "electronics box: tab on the deck 1, lid 1, bar over the ESP32 1, motor driver 2", "frame_ebay", sum(EB.HARDWARE.values()), 0, "plastic", "no load")
    return out


PAIRS = {"launch_sw_*": ("launch_sw_home", "launch_sw_seated"), "launch_pin_*": ("launch_pin_yoke_l", "launch_pin_yoke_r", "launch_pin_gate_l", "launch_pin_gate_r"),
         "launch_bumper_*": ("launch_bumper_l", "launch_bumper_r"), "winch_finger_*": ("winch_finger_collar", "winch_finger_drum")}


def _names(part, parts):
    import fnmatch
    return [p for p in parts if fnmatch.fnmatch(p, part)]


def refs(P):
    """Part name (or pattern) -> bought_ref. A row for a pattern is shared equally between its two parts."""
    out = {}
    for r in rows(P):
        s, i = r["screws"], r["inserts"]
        keys = [r["part"]]
        if r["part"] == "launch_side_*":
            keys, s, i = ["launch_side_l", "launch_side_r"], s // 2, i // 2
        elif r["part"] in PAIRS:
            keys = list(PAIRS[r["part"]])
            s, i = s // len(keys), i // len(keys)
        for k in keys:
            a, b = out.get(k, (0, 0))
            out[k] = (a + s, b + i)
    return {k: "; ".join(([f"{a} x M3x8 screw"] if a else []) + ([f"{b} x M3 heat-set insert"] if b else [])) for k, (a, b) in out.items()}


def dress(P, parts):
    """Writes the screws and inserts into bought_ref of a module's printed parts."""
    r = refs(P)
    for p in parts:
        if p.name in r:
            p.bought_ref = r[p.name]
    return parts


def by_stage(P):
    out = {k: dict(screws=0, inserts=0) for k in STAGE_NAMES}
    out[1]["inserts"] = COUPON_INSERTS
    for r in rows(P):
        out[r["stage"]]["screws"] += r["screws"]
        out[r["stage"]]["inserts"] += r["inserts"]
    return out


def totals(P):
    b = by_stage(P)
    i = sum(v["inserts"] for v in b.values())
    return dict(screws=sum(v["screws"] for v in b.values()), inserts=i, inserts_all_new=i + sum(TRY_INSERTS.values()))


def _hole(solid, p, d, r, depth):
    """Is there a round hole of radius r at p going in along -d, `depth` deep, with plastic round it?"""
    import launch_d54 as D
    from cad.lib import prim, tf
    M = tf.mul(tf.T(*p), D._z_to(d))
    pin = prim.place(prim.cyl(r - 0.12, depth - 0.6, z=-depth + 0.3), M)
    ring = prim.place(prim.tube(r + 1.0, r + 0.35, depth - 2.4, z=-depth + 0.6), M)
    return (pin ^ solid).volume() < 0.05 and (ring ^ solid).volume() > 0.85 * ring.volume()


def check(P, asm=None):
    """Faults (an empty list = good). With asm the parts of the assembly are checked: does every insert of the list have its
    4 mm hole and every screw into plastic its 2.6 mm hole, in the solid that is printed?"""
    out = []
    t = totals(P)
    rs = {(r["stage"], r["part"]): r["inserts"] for r in rows(P)}
    if TRY_INSERTS != {2: rs[(2, "motor_plate")], 4: rs[(4, "launch_carriage")]}:
        out.append(f"TRY_INSERTS {TRY_INSERTS} does not match the cover's and the yoke's inserts")
    if t["inserts_all_new"] > HAVE_INSERTS_BASE:
        out.append(f"{t['inserts_all_new']} brass inserts (with new ones in the parts printed twice), but only {HAVE_INSERTS_BASE} are free for the base (40 in hand, the dart and its coupon take {DART_INSERTS + DART_COUPON_INSERTS})")
    if asm is None:
        return out
    import re
    n_s = n_i = 0
    for p in asm.parts.values():
        for a, b in re.findall(r"(\d+) x (M3x8 screw|M3 heat-set insert)", p.bought_ref or "") if p.printed else ():
            if "screw" in b:
                n_s += int(a)
            else:
                n_i += int(a)
    if (n_s, n_i + COUPON_INSERTS) != (t["screws"], t["inserts"]):
        out.append(f"the parts list says {n_s} screws and {n_i} inserts, the hole lists {t['screws']} and {t['inserts'] - COUPON_INSERTS} (plus the coupon's {COUPON_INSERTS})")
    dz = float(P.LAYOUT["deck_top_z"])
    W = asm.world({})
    from cad.lib import prim, tf, fits
    decks = [prim.place(p.solid, W[n]) for n, p in asm.parts.items() if n.startswith("frame_deck_")]
    want = []
    for m in asm.modules.values():
        if hasattr(m, "deck_holes"):
            want += [(x, y) for x, y in m.deck_holes(P)]
    n_deck = sum(r["inserts"] for r in rows(P) if "deck" in r["into"])
    if len(want) != n_deck:
        out.append(f"the modules ask for {len(want)} inserts in the deck, the list has {n_deck}")
    for (x, y) in want:
        if not any(_hole(s, (x, y, dz), (0, 0, 1), fits.M3_INSERT_D / 2, 5.0) for s in decks):
            out.append(f"no insert hole in the deck at ({x:.1f}, {y:.1f})")
    # every insert hole of the build: count the 4 mm holes that the solids really have at the listed places
    import launch_d54 as D
    import motor as MO
    rail = {n: asm.parts[n].solid for n in ("launch_rail_rear", "launch_rail_front")}
    for (y, w) in D.WINCH_SCREWS:
        if not _hole(rail["launch_rail_rear"], (D.U_REAR, y, w), (-1, 0, 0), fits.M3_INSERT_D / 2, 5.0):
            out.append(f"no insert hole in the rail's rear end at y {y}, w {w}")
    for us, nm in zip(D.SCR_U, ("launch_rail_rear", "launch_rail_front")):
        for u in us:
            for sg in (1, -1):
                if not _hole(rail[nm], (u, sg * D.Y1W, D.W_SCR), (0, sg, 0), (fits.M3_INSERT_D if sg > 0 else fits.M3_TAP_D) / 2, 5.0):
                    out.append(f"no screw hole in {nm} at u {u}, side {sg}")
    yk = asm.parts["launch_carriage_yoke"].solid
    for sc in D.YK_SCR_S:
        for sg in (1, -1):
            if not _hole(yk, (sc, sg * D.YK_SCR_Y, 59.75), (0, 0, -1), fits.M3_INSERT_D / 2, 5.0):
                out.append(f"no insert hole in the yoke at s {sc}, side {sg}")
    cv = prim.place(asm.parts["motor_cover"].solid, W["motor_cover"])
    for (x, z) in MO.bolt_xz(P):
        if not _hole(cv, (x, MO.PLATE_Y[0], z), (0, 1, 0), fits.M3_INSERT_D / 2, 5.0):
            out.append(f"no insert hole in the motor cover at x {x:.1f}, z {z:.1f}")
    return out
