#!/usr/bin/env python3
"""The motor side, built once in the head in the order of HOW_TO_BUILD_2_motor_side. The way in, the hex key and the iron are tried by base/tools/build_check.py (236 checks); here is what that does not ask:
the joint on the white wheel (how deep, how firm, what shows a mistake), prints that came out fat, wrong ways round, tools for the old cover screws, taking apart, screws and inserts.
MEASURED in the drawing's solids. The motor itself is GUESSED from photos (spec/params.py, MOTOR). Nothing was printed.

    cd base; GRAPPSTAR_BUILD=D51 /path/to/python -W ignore ../docs/review/attack_launcher/by_hand/by_motor.py        writes out_motor.txt beside this file"""
import math
import os
import sys

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "..", "..", "base"))
from cad.lib import prim, tf  # noqa: E402
from cad.parts import motor as MO, rig as RG  # noqa: E402
from tools import build_check as B  # noqa: E402
import manifold3d as mf  # noqa: E402

OUT = open(os.path.join(H, "out_motor.txt"), "w")


def say(*a):
    t = " ".join(str(x) for x in a)
    print(t, flush=True), OUT.write(t + "\n"), OUT.flush()


m = B.M()
m.screws, m.inserts = B.catalogue(m)
P = m.P
c = MO.cfg(P)
IV = np.linalg.inv(np.asarray(MO.M_motor(P)))
MM = {n: prim.place(m.sol["home"][n], IV) for n in m.sol["home"] if n.startswith("motor_")}          # the gearbox lies open side up, z = 0 its edge
box = lambda s: [np.array(q) for q in prim.bbox(s)]
up = lambda s, z: s.translate((0, 0, float(z)))
vol = lambda a, b: (a ^ b).volume()


def rise(s, there, hi=30.0):
    """how much higher than its place a part comes to lie when it can not go down (mm)"""
    for z in np.arange(0.0, hi, 0.2):
        if sum(vol(up(s, z), t) for t in there) < 1.0:
            return z
    return hi


def turned(s, ax, deg):
    b = box(s)
    p = np.array([0.0, 0.0, 0.5 * (b[0][2] + b[1][2])])
    return prim.place(s, tf.mul(tf.T(*p), tf.R(np.asarray(ax, float), deg), tf.T(*(-p))))


def joint():
    say("== the joint on the white wheel: how deep does each piece sit in the next (mm)? ==")
    pin_top = -c["crank_below_rim"]
    say(f"second pin of the wheel: stands {pin_top - c['z_wheel']:.1f} above the wheel, the disc is {c['z_disc'] - c['z_wheel']:.1f} thick there, the pin goes {min(pin_top, c['z_disc']) - c['z_wheel']:.1f} into it")
    free = 3 * MO.JG + float(c.get("cover_extra", 0))
    say(f"room up and down for the whole stack under the closed cover: {free:.1f}. So the disc can never lift off the pin by more than that: {min(pin_top, c['z_disc']) - c['z_wheel'] - free:.1f} stay in")
    say(f"blocks (disc in ring, ring in shaft) {MO.DOG_H:.1f} high in slots {MO.PUCK_T:.1f} deep, with all room on one side still {MO.DOG_H - MO.JG - free:.1f} in")
    say(f"cover: hole for the shaft {MO.FLOOR:.0f} long, plate {MO.PLATE_Y[1] - MO.PLATE_Y[0]:.0f} more; plastic under the head of the old screws {MO.EAR_T}")
    say(f"the plate's screw holes: {MO.BOLT_N} M3 at radius {MO.BOLT_R}; the cover on the gearbox: {len(c['ears_m'])} old screws at radius " + ", ".join(f"{math.hypot(x, y):.0f}" for x, y, _ in c["ears_m"]))
    say("\n== how firm? MPa in the plastic (CALCULATED), at 3 springs 2.4, at the two bits of filament breaking, and the motor blocked 6 (guess) and 12 (worst guess) N m at the wheel ==")
    fuse = 3.9
    h = min(pin_top, c["z_disc"]) - c["z_wheel"] - free
    dw = MO.DOG_W
    reach = MO.R_J - MO.DOG_R0
    for t in (2.4, fuse, 6.0, 12.0):
        fp = t / (c["crank_r"] / 1000)
        fd = t / (2 * 0.5 * (MO.R_J + MO.DOG_R0) / 1000)
        fs = t / (4 * MO.SCREW_R / 1000)
        dh = MO.DOG_H - MO.JG - free
        fe = t / (sum(math.hypot(x, y) for x, y, _ in c["ears_m"]) / 1000)
        fb = t / (MO.BOLT_N * MO.BOLT_R / 1000)
        say(f"   {t:4.1f} N m: second pin {fp:4.0f} N, presses {fp / (c['crank_d'] * h):4.1f} MPa on the disc; each block {fd:4.0f} N, presses {fd / (dh * reach):4.1f}, shears {1.5 * fd / (dw * reach):4.1f}; four screws instead of the pin {fs:4.0f} N each ({fs / (3 * 5.5):4.1f} MPa on the nylon); cover screws {fe:4.0f} N, plate screws {fb:4.0f} N each")
    # the wall between the slot and the edge / the middle hole
    w = c["crank_d"] / 2 + 0.15
    say(f"   wall of the disc between the pin's slot and the middle hole {c['crank_r'] - 1.5 - w - c['pin_d'] / 2 - 0.25:.1f} mm, to the outside {MO.R_J - c['crank_r'] - 1.5 - w:.1f} mm")
    say("   plain plastic (PLA) gives way at about 50 to 60 MPa pressed, 30 sheared (book values, whole print less)")


def mistakes():
    say("\n== the joint put together wrong: how much too high does the cover then stand (mm)? The sheet's own sign is 'the cover lies on the edge all round' ==")
    G = [MM["motor_white_wheel"], MM["motor_wheel_pin"], MM["motor_gearbox"]]
    D, R, S_, C = MM["motor_disc"], MM["motor_puck"], MM["motor_shaft"], MM["motor_cover"]

    def stack(d, r, s):
        zd = rise(d, G)
        d = up(d, zd)
        zr = rise(r, [d]) if vol(r, d) >= 1 or zd else 0.0
        r = up(r, zr)
        zs = rise(s, [r])
        s = up(s, zs)
        return zd, zr, zs, rise(C, [d, r, s], 40.0)
    Z = (0, 0, 1)
    X = (1, 0, 0)
    for t, d, r, s in (("all right", D, R, S_), ("disc turned, the second pin not in its slot", turned(D, Z, 60), turned(R, Z, 60), turned(S_, Z, 60)), ("disc upside down", turned(D, X, 180), R, S_),
                       ("ring upside down", D, turned(R, X, 180), S_), ("ring a quarter turn round", D, turned(R, Z, 90), turned(S_, Z, 90)), ("shaft a quarter turn round", D, R, turned(S_, Z, 90)), ("ring forgotten", D, None, S_)):
        if r is None:
            z = min((rise(turned(s, Z, a), [d]) for a in (0, 90)), default=0)
            fall = 0.0
            for q in np.arange(0, 12, 0.2):
                if vol(up(turned(s, Z, 90), -q), d) > 1:
                    break
                fall = q
            say(f"   {t}: the shaft's foot drops {fall:.1f} too deep on the disc's own blocks, the cover closes: NOTHING shows on the cover")
            continue
        a = stack(d, r, s)
        say(f"   {t}: disc {a[0]:.1f}, ring {a[1]:.1f}, shaft {a[2]:.1f}, cover {a[3]:.1f} too high" + ("  -> seen" if a[3] > 1 or t == "all right" else "  -> NOT seen"))
    dt = [a for a in np.arange(-8, 8.01, 0.2) if vol(turned(D, Z, a), MM["motor_white_wheel"]) < 0.3]
    say(f"   the disc on the pin can be turned by hand to and fro {max(dt) - min(dt):.1f} degrees, that is {math.radians(max(dt) - min(dt)) * MO.R_J:.1f} mm at its edge; more: it is not on the pin or the pin is loose")
    say(f"   the disc's two blocks stand {box(D)[1][2]:.1f} above the gearbox's edge: two fingers can lift it out again")


def fat():
    say("\n== every outline d mm too wide a side (print pose, 0.6 mm layers): overlap in mm3 of parts that must go together. Under 1 = goes ==")
    from tools import stages as S
    a = S.asm(P)
    pt = {n: np.asarray(p.print_tf, float) for n, p in a.parts.items()}

    def fatp(n, d):
        s = m.own[n]
        if not d:
            return m.sol["home"][n]
        q = prim.place(s, pt[n])
        b = box(q)
        out, dz = [], 0.6
        for i in range(int(np.ceil((b[1][2] - b[0][2]) / dz))):
            cs = q.slice(b[0][2] + (i + 0.5) * dz).offset(d)
            if not cs.is_empty():
                out.append(cs.extrude(dz * 1.001).translate((0, 0, b[0][2] + i * dz)))
        f = mf.Manifold.batch_boolean(out, mf.OpType.Add)
        return prim.place(prim.place(f, np.linalg.inv(pt[n])), m.world["home"][n])
    ds = (0.0, 0.05, 0.10, 0.15, 0.20)
    PAIR = [("drive disc over the wheel's pins", "motor_disc", ["motor_white_wheel", "motor_wheel_pin"]), ("ring on the disc", "motor_puck", ["motor_disc"]), ("shaft on the ring", "motor_shaft", ["motor_puck"]),
            ("shaft in the cover's hole", "motor_shaft", ["motor_cover"]), ("shaft in the plate's hole", "motor_shaft", ["motor_plate"]), ("small gear on the shaft", "motor_pinion", ["motor_shaft"]),
            ("main gear on the plate's stub", "drum_coupler", ["motor_plate"]), ("main shaft in the main gear", "drum_shaft", ["drum_coupler"]), ("main shaft in the launch sleeve", "drum_shaft", ["launch_sleeve"]),
            ("three gears on their posts", "winch_idler_1", ["winch_bracket"]), ("winch gear on the winch shaft", "winch_gear", ["winch_shaft"]), ("long bar on posts and hub", "winch_idler_bar", ["winch_bracket", "winch_gear"]),
            ("small gear's teeth in the main gear", "motor_pinion", ["drum_coupler"]), ("gears' teeth, 1 and 2", "winch_idler_1", ["winch_idler_2"]), ("gears' teeth, 2 and 3", "winch_idler_2", ["winch_idler_3"]), ("gear 3 and winch gear", "winch_idler_3", ["winch_gear"]),
            ("gear stand between its ridges", "winch_bracket", ["frame_deck_1"]), ("motor plate between its ridges", "motor_plate", ["frame_deck_1"]), ("left lever on the rail", "launch_sw_seated", ["launch_rail_front"])]
    cache = {}
    g = lambda n, d: cache.setdefault((n, d), fatp(n, d) if n not in ("motor_white_wheel", "motor_wheel_pin") else m.sol["home"][n])
    say(" " * 40 + "".join(f"{d:9.2f}" for d in ds))
    for t, n, ot in PAIR:
        cache.clear()                                  # the grown solids are big: keep no more than one row of them
        # each part may shift 0.3 along its shaft: faces that only touch are no fit
        r = []
        for d in ds:
            q = sum((g(o, d) for o in ot[1:]), g(ot[0], d))
            s = g(n, d)
            w = {"launch_sw_seated": (0, 1, 0), "winch_bracket": (0, 0, 1), "motor_plate": (0, 0, 1)}.get(n, (0, 1, 0))
            r.append(min((s.translate(tuple(float(e * k) for k in w)) ^ q).volume() for e in (-0.45, -0.3, 0, 0.3, 0.45, 0.8)))
        say(f"   {t:37s}" + "".join(f"{x:9.1f}" for x in r))
    for d in ds:
        say(f"   filament hole drawn 2.2: at {d:.2f} fat {2.2 - 2 * d:.1f} wide; the filament is 1.75")


def tools():
    say("\n== the old cover screws: which tool reaches the head at the bottom of its hole? ==")
    C = MM["motor_cover"]
    for i, (x, y, d) in enumerate(c["ears_m"]):
        deep = c["z_front"] - MO.EAR_T
        say(f"   hole {i + 1}: {MO.HEAD_D:.0f} wide, {deep:.0f} deep")
    say("   a cross or star bit 6.4 thick, a hex key: yes. A nut spanner (socket) for a six sided head of 7 mm is about 10 thick, for 8 mm about 11: NO, the hole is 9")
    say(f"   the old steel cover is about 1 mm thick, ours {MO.EAR_T} under the head: each old screw bites {MO.EAR_T - 1:.1f} mm less, about 3 turns of M3 less" + "  (GUESSED: nobody knows the old screws)")


def apart():
    say("\n== taking the motor's joint apart, from the finished machine ==")
    ALL = [n for n in m.sol["home"] if not n.startswith(("launch_line", "winch_line", "motor_shear", "motor_disc_screws", "launch_dart", "launch_spring", "crank", "hand"))]
    MU = m.names(["motor_gearbox", "motor_white_wheel", "motor_wheel_pin", "motor_disc", "motor_puck", "motor_shaft", "motor_cover", "motor_plate", "motor_pinion", "drum_coupler", "drum_shaft"])
    y = lambda d: [((0, 0, 0), (0, 0, 1), 0.0, (0.0, float(d), 0.0))]
    no = lambda *q: [n for n in ALL if n not in q and n not in MU]
    for t, there in (("motor unit out to the right, all in place", no()), ("the same, third lever off first", no("winch_sw_index")), ("the same, Jetson and third lever off first", no("winch_sw_index", "base_jetson"))):
        ok, w = B.way(m, dict(there=there, new=[(MU, y(-160))], st="home", dt=1), 0)
        say(f"   {t}: {'ok   ' if ok else 'BLOCK'} {w[:260]}")
    for k in [k for k in m.screws if k.startswith("motor foot")]:
        for t, there in (("all in place", ALL), ("Jetson out", [n for n in ALL if n != "base_jetson"])):
            ok, w = B.screw(m, dict(st="home", there=[], new=[]), k, there=there)
            say(f"   {k}, {t}: {'ok   ' if ok else 'FAULT'} {w}")
    U = ["motor_gearbox", "motor_white_wheel", "motor_wheel_pin", "motor_disc", "motor_puck", "motor_shaft", "motor_cover", "motor_plate"]
    for t, there, new, d in (("main shaft and main gear off", U + ["motor_pinion"], ["drum_coupler", "drum_shaft"], 130), ("small gear off", U, ["motor_pinion"], 60), ("plate off", U[:-1], ["motor_plate"], 90), ("cover off", U[:-2], ["motor_cover"], 90),
                             ("shaft off", U[:-3], ["motor_shaft"], 80), ("ring off", U[:-4], ["motor_puck"], 60), ("disc off", U[:3], ["motor_disc"], 60)):
        ok, w = B.way(m, dict(there=there, new=[(new, y(d))], st="home", dt=1), 0)
        say(f"   {t}: {'ok   ' if ok else 'BLOCK'} {w[:200]}")
    for nm in ("plate 0", "plate 1", "plate 2"):
        ok, w = B.screw(m, dict(st="home", there=[], new=[]), nm, there=U + ["motor_pinion"])
        say(f"   screw {nm} with the small gear still on: {'ok   ' if ok else 'FAULT'} {w}")
    # the brass inserts that must come out of the plain cover
    say(f"   brass in the plain cover: 3, they go into the black one")


def count():
    say("\n== screws and inserts, step by step ==")
    A = {"part A, plate on the cover": 3, "part A, disc without a second pin (only then)": 4}
    B_ = {"gear stand": 2, "wire screw A of the third lever": 1, "winch gear": 1, "long bar": 2, "left lever A B C": 3, "right lever A B C": 3, "motor unit's foot": 2, "third lever B C": 2, "bar over the computer board": 1, "motor driver": 2, "box tab": 1, "lid": 1}
    for k, v in {**A, **B_}.items():
        say(f"   {k}: {v}")
    say(f"   part A {sum(A.values())}, part B {sum(B_.values())}, together {sum(A.values()) + sum(B_.values())}; inserts 3 + 4 = 7")
    t = m.HW.totals(P)
    say(f"   parts list of the drawing: {t}")
    say(f"   base/spec: inserts in hand {m.HW.HAVE_INSERTS}, dart {m.HW.DART_INSERTS} + its fit test {m.HW.DART_COUPON_INSERTS}")


if __name__ == "__main__":
    for k in sys.argv[1:] or ["joint", "mistakes", "fat", "tools", "apart", "count"]:
        globals()[k]()
