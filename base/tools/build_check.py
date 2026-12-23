"""Can a student with two hands, one L-shaped hex key (2.5 mm) and a soldering iron really build the launcher in the order of the
building sheets, and take it apart again?

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m tools.build_check [only=way|screw|insert|wrong|hold|apart] [name=TEXT]

tools/build_order.py plays the big moves of the last stage and looks for a straight driver. This goes on from there (it uses its
path player and its list of screws) and follows EVERY step of tools/stages.py, stages 2 to 5:

  way     every part leaves its place backwards along the way it came, among the parts that are there at that moment
  screw   the L key both ways round (long arm in the head, short arm in the head) must be free over a turn of 60 degrees; the head must
          get to its seat; a finger must reach the screw while its tip stands in the hole; the 8 mm of screw must bite and not hit the ground
  insert  the soldering iron (tip 6 x 60, handle 20 thick behind it) reaches the brass insert when the sheet says so
  wrong   a part put in the wrong way round, or the left one for the right one: does the shape stop it?
  hold    which loose parts fall when nobody holds them, in the position the sheet asks for (two or more: a third hand)
  cure    the changes that docs/review/buildable.md proposes, tried on the shapes in memory
  apart   spring, line, fuse pins, soft bumper, contact levers: what has to come off first in the finished machine

Prints one line per check, ends with OK or the list of faults, exit 1 with faults. KNOWN: looked at and no fault, with the reason.
The first run builds the shapes (one minute) and remembers them in the temp folder until cad/ or spec/ changes."""
from __future__ import annotations

import fnmatch
import math
import multiprocessing as mp
import os
import pickle
import sys
import tempfile
import time

import numpy as np

os.environ.setdefault("GRAPPSTAR_BUILD", "D51")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                                          # noqa: E402
from tools import build_order as BO                                   # noqa: E402

KEY_R, KEY_LONG, KEY_SHORT = 1.45, 60.0, 20.0                         # the L key: 2.5 across flats, 2.9 across corners
HEAD_R, HEAD_H, SOCKET, SCREW_L = 2.75, 3.0, 1.5, 8.0                 # M3 x 8 with a round head
TIP_R, FINGER_R = 6.0, 7.0                                            # end of a finger on the key, finger beside the screw
IRON = (3.0, 60.0, 10.0, 100.0)                                       # tip radius, tip length, handle radius, handle length
SOFT = 0.5                                                            # mm a TPU part may be squeezed
LIMIT = BO.LIMIT
Z0 = (0.0, 0.0, 1.0)

STATES = dict(home=dict(cock=0.0, clutch=0.0), engaged=dict(cock=0.0, clutch=1.0), back=dict(cock=0.45, clutch=0.0), drawn=dict(cock=0.955, clutch=0.0))


# ------------------------------------------------------------------------------------------------ the shapes, remembered
def _pack(s):
    me = s.to_mesh64()
    return np.array(me.vert_properties)[:, :3], np.array(me.tri_verts)


def _unpack(q):
    import manifold3d as m3
    return m3.Manifold(m3.Mesh64(vert_properties=q[0], tri_verts=q[1]))


def load():
    """(P, {part: solid in its own frame}, {state: {part: 4x4}}, {part: material}, tools in the rail frame)"""
    from tools import print_sets
    from tools.params import load_params
    P = load_params()
    fn = os.path.join(tempfile.gettempdir(), f"grappstar_build_check_{print_sets._stamp()}.pkl")
    if not os.path.exists(fn):
        from tools import stages as S
        a, X = S.asm(P), S._tools(P)
        raw = dict(parts={n: _pack(p.solid) for n, p in a.parts.items()}, mat={n: p.material for n, p in a.parts.items()},
                   world={k: {n: np.asarray(m, float) for n, m in a.world(s).items()} for k, s in STATES.items()}, tools={k: _pack(v[0]) for k, v in X.items()})
        with open(fn + f".{os.getpid()}", "wb") as fh:
            pickle.dump(raw, fh)
        os.replace(fn + f".{os.getpid()}", fn)
    with open(fn, "rb") as fh:
        raw = pickle.load(fh)
    return P, {n: _unpack(q) for n, q in raw["parts"].items()}, raw["world"], raw["mat"], {n: _unpack(q) for n, q in raw["tools"].items()}


class M:
    """The machine: solids in the world for a state, the rail's directions, the screws."""

    def __init__(self):
        from cad.parts import launch_d54 as D, winch as W, motor as MO, hardware as HW, _frame_ebay_d51 as EB
        self.P, self.own, self.world, self.mat, X = load()
        P = self.P
        self.D, self.W, self.MO, self.HW, self.EB = D, W, MO, HW, EB
        self.R = D._LA()._rail_to_world(P, D.pitch(P))
        self.dz = float(P.LAYOUT["deck_top_z"])
        self.n = D.L(P)
        self.sol = {k: {n: prim.place(s, self.world[k][n]) for n, s in self.own.items()} for k in STATES}
        # nothing presses on the contact levers while they are put on (the model draws them pressed by the sled, the dart and the bumps)
        for nm, M_ in (("launch_sw_seated", tf.mul(self.R, D.lever_place(P, "seated"))), ("launch_sw_home", tf.mul(self.R, D.lever_place(P, "home"))), ("winch_sw_index", W.idx_place(P))):
            for k in STATES:
                self.sol[k][nm] = prim.place(self.own[nm], M_)
        ex = self.ext = self.world["home"]["launch_sleeve"]                # the same frame as the sleeve: the two screw holes stand in line
        cr = self.crk = tf.mul(ex, tf.T(0, 0, D.CRANK_Y))
        for k in STATES:
            self.sol[k]["crank_extension"], self.sol[k]["hand_crank"] = prim.place(X["crank_extension"], ex), prim.place(X["hand_crank"], cr)
        self.mat.update(crank_extension="PLA", hand_crank="PLA")
        # the crank on the winch's own shaft (stage 3)
        Mw = tf.mul(self.world["home"]["winch_shaft"], tf.T(0, 0, W.GEAR_HUB_Y0 - 0.5 + 12.5), tf.Rx(180))
        for k in STATES:
            self.sol[k]["crank_on_winch"] = prim.place(X["hand_crank"], Mw)
        self.mat["crank_on_winch"] = "PLA"
        # the big gear with its long gap up in the rail, as step 5 of sheet 4 leaves it (turned 16 degrees on from its place at rest)
        self.sol["gap"] = dict(self.sol["home"])
        ax = np.array(self.rp(self.n["cd"], 0, 0))
        for k in ("launch_big_gear", "launch_backstop"):
            self.sol["gap"][k] = prim.place(self.sol["home"][k], tf.mul(tf.T(*ax), tf.R((0, 1, 0), 16.0), tf.T(*(-ax))))
        self.screws = {}

    def r(self, *v):                                                   # rail direction -> world
        return tuple(float(x) for x in np.asarray(self.R)[:3, :3] @ np.asarray(v, float))

    def rp(self, *p):
        return tuple(float(x) for x in tf.apply(self.R, np.array([p], float))[0])

    def names(self, pats, no=()):
        return [n for n in self.sol["home"] if any(fnmatch.fnmatch(n, p) for p in pats) and not any(fnmatch.fnmatch(n, p) for p in no)
                and not n.startswith(("launch_line", "winch_line"))]


def depth_of(v):
    """How deep two parts are in each other: a flat overlap has twice its volume for each unit of its surface."""
    a = v.surface_area()
    return 2.0 * v.volume() / a if a > 1e-9 else 0.0


def near(m, st, names, lo, hi):
    """The parts that reach into a box, cut to it (small solids: every later test is quick)."""
    b = prim.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
    out = []
    for n in names:
        l2, h2 = prim.bbox(m.sol[st][n])
        if all(l2[k] < hi[k] and lo[k] < h2[k] for k in range(3)):
            q = m.sol[st][n] ^ b
            if q.volume() > 1e-3:
                out.append((n, q))
    return out


def hits(s, near_, lim=0.3):
    return [n for n, q in near_ if (s ^ q).volume() > lim]


# ------------------------------------------------------------------------------------------------ the steps of the sheets
def steps(m):
    """Every step of stages 2 to 5 in the order of tools/stages.py. A dict: id, t words, there (what is fixed or lies there already), new = list of
    (parts, way OUT of their place: legs like build_order's), screws, ins(erts), g gravity (world), st state, loose = parts not yet held by a screw
    although they are there, floor = a table under it all."""
    D, W = m.D, m.W
    s = lambda *v: [((0, 0, 0), Z0, 0.0, tuple(float(x) for x in v))]
    r = lambda *v: s(*m.r(*v))
    y = lambda d: s(0, d, 0)
    down, rdown = (0.0, 0.0, -1.0), m.r(0, 0, -1)
    GB = ["motor_gearbox", "motor_white_wheel", "motor_wheel_pin"]
    JOINT = ["motor_disc", "motor_puck", "motor_shaft"]
    WI = ["winch_frame", "winch_finger_*", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing"]
    RAIL, BRG = ["launch_rail_rear", "launch_rail_front"], ["launch_big_gear", "launch_backstop"]
    DRV = ["launch_drive_gear", "launch_sprag"]
    SLED = ["launch_carriage", "launch_carriage_yoke"]
    KEYS, DECK, PINS = ["launch_winch_key_*"], ["frame_deck_*"], ["launch_pin_*"]
    CORE = RAIL + ["launch_side_r", "launch_gear_stub"] + BRG
    L1 = CORE + DRV + ["launch_sleeve", "launch_spacer_*", "launch_side_l"]
    L2 = L1 + SLED + ["launch_bumper_*"]
    L3 = L2 + KEYS + WI
    L4 = L3 + DECK
    CR = ["crank_extension", "hand_crank"]
    ST = ["winch_bracket"]
    ID = ["winch_idler_1", "winch_idler_2", "winch_idler_3"]
    LV = ["launch_sw_*"]
    MU = GB + JOINT + ["motor_cover", "motor_plate", "motor_pinion", "drum_coupler", "drum_shaft"]
    S5 = L4 + ST + ["winch_gear"] + ID + ["winch_idler_bar"] + LV + MU + ["winch_sw_index"]
    BOX = ["frame_ebay", "frame_pcb_*", "frame_perfboard", "frame_fuse_20a", "frame_ebay_esp_clamp"]
    # the shaft of the winch: straight, but on the coarse screw it turns while it goes in (lead 45)
    ax = np.array([W.N(m.P)["d"][0], 0.0, W.N(m.P)["d"][1]])
    helix = lambda d: [(tuple(ax), (0, 1, 0), 360.0 * d / W.LEAD, (0.0, float(d), 0.0))]
    lift = 2.45
    noseup = [((D.BRG_X[1] - 1.0, 0, m.dz), (0, -1, 0), 0.5 * lift, (0.2, 0, 0.05)), ((D.BRG_X[1] - 1.0, 0, m.dz), (0, -1, 0), 0.5 * lift, (0, 0, 0)), *s(22.0, 0, 0.6), *s(0, 0, 60.0)]
    idx = [*y(-1.3), *s(-20.8, 0, -12.0), *s(30.0, 0, -52.0), *s(100.0, 0, 0)]
    q = []

    def add(id, t, there, new=(), screws=(), ins=(), g=down, st="home", held=(), dt=1.0, floor=True, base=None):
        q.append(dict(id=id, t=t, there=there, new=[(a if isinstance(a, list) else [a], b) for a, b in new], screws=list(screws), ins=list(ins), g=g, st=st, held=list(held), dt=dt, floor=floor, base=base))
    # stage 2, the motor lies on the table, open side up (up = world +y)
    up = (0.0, -1.0, 0.0)
    add("2.2", "3 inserts into the cover's front face", [], [], ins=["i cover 0", "i cover 1", "i cover 2"])
    add("2.4", "drive disc onto the white wheel", GB, [("motor_disc", y(60))], g=up)
    add("2.5", "the disc's 4 screws (only without a second pin)", GB + ["motor_disc"], [], screws=[f"disc {i}" for i in range(4)], g=up, held=GB)
    add("2.6", "loose ring, then the shaft", GB + ["motor_disc"], [("motor_puck", y(60)), ("motor_shaft", y(80))], g=up)
    add("2.7", "printed cover over the shaft", GB + JOINT, [("motor_cover", y(90))], screws=[f"cover ear {i}" for i in range(3)], g=up, held=GB)
    add("2.10", "motor plate over the shaft", GB + JOINT + ["motor_cover"], [("motor_plate", y(90))], screws=["plate 0", "plate 1", "plate 2"], g=up, held=GB + JOINT + ["motor_cover"])
    # stage 3, the winch frame stands on its floor
    add("3.1", "two soft fingers onto the front wall, from inside", ["winch_frame"], [("winch_finger_collar", [*r(-14, 0, 0), *r(0, 0, 80)]), ("winch_finger_drum", [*r(-14, 0, 0), *r(0, 0, 80)])],
        screws=["soft finger collar", "soft finger drum"], g=rdown, held=["winch_frame"])
    add("3.4", "drum and collar side by side into the wide space, from above", ["winch_frame", "winch_finger_*"], [("winch_drum", r(0, 0, 90)), ("winch_collar", r(0, 0, 90))], g=rdown, held=["winch_frame", "winch_finger_*"])
    add("3.5", "shaft in through the big round opening, turning on the coarse screw", ["winch_frame", "winch_finger_*", "winch_drum", "winch_collar"],
        [("winch_shaft", helix(60.0) + y(130))], g=rdown, held=["winch_frame", "winch_finger_*"], dt=4.0)
    add("3.6", "round bearing plate over the thick end", ["winch_frame", "winch_finger_*", "winch_drum", "winch_collar", "winch_shaft"], [("winch_bushing", y(70))], screws=["bushing"], g=rdown,
        held=["winch_frame", "winch_finger_*"])
    add("3.7", "hand crank onto the six sided end", WI, [("crank_on_winch", y(-60))], g=rdown, held=WI)
    # stage 4
    add("4.1", "inserts: rails, yoke, deck", [], [], ins=["i foot 0", "i foot 1", "i rear 0", "i rear 1", *[f"i rail {u:g}" for us in D.SCR_U for u in us], *[f"i yoke {i}{sg:+d}" for i in (0, 1) for sg in (1, -1)]])
    add("4.2", "bearings into the gears", ["launch_big_gear", "launch_drive_gear"], [("launch_backstop", y(-60)), ("launch_sprag", y(-60))], g=(0.0, 1.0, 0.0))
    RS = [f"rail screw u {u:g} side -1" for us in D.SCR_U for u in us]
    LS = [f"rail screw u {u:g} side 1" for us in D.SCR_U for u in us]
    add("4.3", "rails onto the right side plate, turned over, 4 screws", ["launch_side_r"], [("launch_rail_rear", y(110)), ("launch_rail_front", y(110))], screws=RS, g=(0.0, 1.0, 0.0), held=["launch_side_r"])
    add("4.4", "big gear up into the slot, axle in from outside, 2 screws", RAIL + ["launch_side_r"], [(BRG, [*s(0, 0, -40), *y(90)]), ("launch_gear_stub", y(-110))], screws=["gear axle flange +1", "gear axle flange -1"],
        held=RAIL + ["launch_side_r"], base=RAIL + ["launch_side_r"])
    add("4.5", "drive gear up into the slot, launch sleeve in from outside", CORE, [(DRV, [*r(-7, 0, 0), *s(0, 0, -45), *y(90)]), ("launch_sleeve", y(-130))], held=CORE, base=CORE)
    add("4.6", "two rings, left side plate, 4 screws", CORE + DRV + ["launch_sleeve"], [("launch_spacer_big", y(60)), ("launch_spacer_drive", y(60)), ("launch_side_l", y(120))], screws=LS, held=CORE)
    add("4.7a", "yoke onto the sled, 4 screws from below", ["launch_carriage"], [("launch_carriage_yoke", r(0, 0, 60))], screws=[f"yoke {i}{sg:+d}" for i in (0, 1) for sg in (1, -1)], g=m.r(0, 0, 1), held=["launch_carriage"])
    add("4.7b", "sled into the rail from the rear, all the way to the front", L1, [(SLED, r(-340, 0, 0))], held=L1, st="gap", dt=2.0)
    add("4.7c", "soft bumpers onto the pegs, the sled at the front as the sheet says", L1 + SLED, [("launch_bumper_l", r(-12, 0, 0)), ("launch_bumper_r", r(-12, 0, 0))], screws=["bumper side +1", "bumper side -1"], held=L1)
    for sd, b, k in (("l", 1, "left"), ("r", -1, "right")):
        there = L1 + SLED + ([] if sd == "l" else ["launch_bumper_l"])
        add("4.7d", f"the {k} bumper with the sled pushed back 11 cm (the rear end is still open)", there, [(f"launch_bumper_{sd}", [*r(-12, 0, 0), *r(0, 60 * b, 0)])], screws=[f"bumper side {b:+d}"], st="back",
            held=L1 + ([] if sd == "l" else ["launch_bumper_l"]))
    add("4.8a", "two square blocks into the pockets of the rail's rear end, which looks down; the winch is not there yet", L2, [("launch_winch_key_l", r(-60, 0, 0)), ("launch_winch_key_r", r(-60, 0, 0))], held=L1 + ["launch_bumper_*"], base=L2)
    add("4.8", "square blocks and the winch onto the rail's rear end, 2 screws", L2, [(KEYS, r(-60, 0, 0)), (WI, r(-90, 0, 0))], screws=["winch frame y -44.7", "winch frame y 44.7"], held=L2)
    add("4.9a", "small deck tile onto the big one, from above", ["frame_deck_1"], [("frame_deck_2", s(0, 0, 60))], held=["frame_deck_1"])
    add("4.9b", "launcher onto the deck: nose up, back under the bridges, nose down; 1 screw a foot", DECK, [(L3, noseup)], screws=["launcher foot y 184", "launcher foot y 96"], held=DECK + L3, dt=0.5)
    add("4.10", "extension, then the hand crank", L4, [("crank_extension", y(80)), ("hand_crank", y(80))], screws=["ext", "crank"], held=L4)
    add("4.s", "spring pins from outside, a screw from above right behind the flat plate", L4 + CR, [("launch_pin_gate_r", y(-60)), ("launch_pin_yoke_r", y(-60)), ("launch_pin_gate_l", y(60)), ("launch_pin_yoke_l", y(60))],
        screws=[f"spring pin {a} side {b:+d}" for a in ("front rail", "yoke") for b in (-1, 1)], held=L4 + CR)
    # stage 5: springs and crank off, the pins may stay
    add("5.1", "4 inserts into the deck, the launcher stands on it", L4 + PINS, [], ins=["i stand 0", "i stand 1", "i motor 0", "i motor 1"], held=L4 + PINS)
    add("5.2", "gear stand between the ridges, 2 screws", L4 + PINS, [(ST, [*s(0, 0, 4), *y(-110)])], screws=["gear stand x -146", "gear stand x -110"], held=L4 + PINS)
    B = L4 + PINS + ST
    add("5.3", "winch gear onto the winch's shaft, 1 screw", B, [("winch_gear", y(-70))], screws=["winch gear hub"], held=B)
    B = B + ["winch_gear"]
    add("5.4", "three gears onto the posts, the long bar, 2 screws", B, [(ID[0], y(-70)), (ID[1], y(-70)), (ID[2], y(-70)), ("winch_idler_bar", y(-80))], screws=[k for k in m.screws if k.startswith("gear bar")], held=B)
    B = B + ID + ["winch_idler_bar"]
    add("5.4x", "the bar does not go on: the 4 screws of the rear rail with the stand and the gears there", B, [], screws=RS[:2] + LS[:2], held=B)
    m.lev_l = [*r(0, 1.35, 0), *r(0, 0, 60), *r(0, 50, 0)]                 # there are 1.5 mm between the lever and the rear side of the ear: along the rail's wall, then up
    add("5.5a", "left contact lever on the front rail: its overhang lets it in from above only, along the wall", B, [("launch_sw_seated", m.lev_l)], screws=["ledge seated", "lever seated, contact", "lever seated, foot"], held=B, st="back", dt=0.65)
    add("5.5b", "right contact lever, straight from the side", B + ["launch_sw_seated"], [("launch_sw_home", y(-40))], screws=["ledge home", "lever home, contact", "lever home, foot"], held=B + ["launch_sw_seated"], st="back")
    B = B + LV
    U = GB + JOINT + ["motor_cover", "motor_plate"]
    add("5.6", "small gear, main gear, main shaft onto the motor unit, on the table", U, [("motor_pinion", y(60)), ("drum_coupler", y(90)), ("drum_shaft", y(130))], held=U)
    add("5.7", "motor unit in from the right, 2 screws", B, [(MU, y(-160))], screws=[k for k in m.screws if k.startswith("motor foot")], held=B)
    B = B + MU
    add("5.8", "third contact lever, in from the front and up, 1 screw", B, [("winch_sw_index", idx)], screws=["ledge index", "third lever, contact", "third lever, foot"], held=B, dt=0.65)
    B = B + ["winch_sw_index"]
    add("5.9", "crank with its extension for the test by hand", B, [(CR, y(90))], held=B)
    BX = BOX[1:]
    add("5.11", "boards into the box, on the table", ["frame_ebay"], [("frame_pcb_esp32", [*s(0, 0, 5), *s(6, 0, 0), *s(0, 0, 60)]), ("frame_ebay_esp_clamp", [*y(-12), *s(0, 0, 60)]), ("frame_pcb_bts7960", s(0, 0, 60)), ("frame_perfboard", s(0, 0, 60)), ("frame_fuse_20a", s(0, 0, 60))],
        screws=["esp bar", "driver 0", "driver 1"], held=["frame_ebay"])
    add("5.12", "box in from the left, forward under the bridges, 1 screw", B, [(BOX, [*s(-6.5, 0, 0), *y(160)])], screws=["box tab"], held=B)
    add("5.14", "lid in from the left, 1 screw", B + BOX, [("frame_ebay_lid", y(150))], screws=["box lid"], held=B + BOX)
    add("5.15", "Jetson into its rim", B + BOX + ["frame_ebay_lid"], [("base_jetson", [*s(0, 0, 4), *s(120, 0, 0)])], held=B + BOX)
    return q


# ------------------------------------------------------------------------------------------------ every screw, every insert
def catalogue(m):
    """screw id -> (a place near its seat, direction out, part its head sits on, part it bites into); insert id -> (mouth, direction out, part)."""
    D, W, MO, EB, P = m.D, m.W, m.MO, m.EB, m.P
    sc, ins = {}, {}
    wh = m.world["home"]
    q = lambda M_, p: tuple(float(x) for x in tf.apply(np.asarray(M_), np.array([p], float))[0])
    v = lambda M_, d: tuple(float(x) for x in np.asarray(M_)[:3, :3] @ np.asarray(d, float))
    REAR = lambda u: "launch_rail_rear" if u < D.U_SPLIT else "launch_rail_front"
    HB = [("rail screw", None), ("gear axle", ("launch_gear_stub", "launch_side_r")), ("bumper", None), ("spring pin", None), ("lever", None), ("launcher foot", None), ("winch frame", ("winch_frame", "launch_rail_rear")),
          ("winch gear hub", ("winch_gear", "winch_shaft")), ("gear bar", ("winch_idler_bar", "winch_bracket")), ("soft finger", None), ("box tab", ("frame_ebay", "frame_deck_*")), ("box lid", ("frame_ebay_lid", "frame_ebay")),
          ("gear stand", ("winch_bracket", "frame_deck_1")), ("motor foot", ("motor_plate", "frame_deck_1")), ("third lever", ("winch_sw_index", "winch_bracket"))]
    for nm, at, d, _ in BO.screws(P, wh):
        h = next(x for k, x in HB if nm.startswith(k))
        if h is None:
            right = "side -1" in nm
            if nm.startswith("rail screw"):
                h = ("launch_side_r" if right else "launch_side_l", REAR(float(nm.split()[3])))
            elif nm.startswith("bumper"):
                h = ("launch_bumper_r" if right else "launch_bumper_l", "launch_rail_front")
            elif nm.startswith("spring pin"):
                yk = "yoke" in nm
                h = ("launch_carriage_yoke" if yk else "launch_rail_front", f"launch_pin_{'yoke' if yk else 'gate'}_{'r' if right else 'l'}")
            elif nm.startswith("lever"):
                k = nm.split()[1].strip(",")
                h = (f"launch_sw_{k}", "launch_rail_front" if "foot" in nm else f"launch_sw_{k}")
            elif nm.startswith("launcher foot"):
                h = ("launch_side_l" if at[1] > m.n["Y0"] else "launch_side_r", "frame_deck_*")
            elif nm.startswith("soft finger"):
                h = ("winch_finger_" + nm.split()[2], "winch_frame")
        sc[nm] = (tuple(at), tuple(d), *h)
    for i, s_ in enumerate(D.YK_SCR_S):
        for sg in (1, -1):
            sc[f"yoke {i}{sg:+d}"] = (q(wh["launch_carriage"], (s_, sg * D.YK_SCR_Y, 56.0)), v(wh["launch_carriage"], (0, 0, -1)), "launch_carriage", "launch_carriage_yoke")
            ins[f"i yoke {i}{sg:+d}"] = (q(wh["launch_carriage_yoke"], (s_, sg * D.YK_SCR_Y, 59.75)), v(wh["launch_carriage"], (0, 0, -1)), "launch_carriage_yoke")
    a = math.radians(W.BUSH_SCREW_DEG[0])
    zb = prim.bbox(m.own["winch_bushing"])[1][2]
    sc["bushing"] = (q(wh["winch_bushing"], (20.2 * math.cos(a), 20.2 * math.sin(a), zb)), v(wh["winch_bushing"], (0, 0, 1)), "winch_bushing", "winch_frame")
    for i, (x, z) in enumerate(MO.bolt_xz(P)):
        sc[f"plate {i}"] = ((x, MO.PLATE_Y[0] + 3.0, z), (0, 1, 0), "motor_plate", "motor_cover")
        ins[f"i cover {i}"] = ((x, MO.PLATE_Y[0], z), (0, 1, 0), "motor_cover")
    mo = MO.cfg(P)
    MMo, Mdisc = MO.M_motor(P), wh["motor_disc"]
    for i, (x, y, _) in enumerate(mo["ears_m"]):
        sc[f"cover ear {i}"] = (q(MMo, (x, y, MO.EAR_T)), v(MMo, (0, 0, 1)), "motor_cover", None)                 # the motor's own screws, or M3 x 8
    for i, a in enumerate(MO.SCREW_A):
        a = math.radians(a)
        sc[f"disc {i}"] = (q(Mdisc, (MO.SCREW_R * math.cos(a), MO.SCREW_R * math.sin(a), mo["z_wheel"] + MO.UNDER)), v(Mdisc, (0, 0, 1)), "motor_disc", None)       # its hole is drilled
    for us in D.SCR_U:
        for u in us:
            ins[f"i rail {u:g}"] = (m.rp(u, D.Y1W, D.W_SCR), m.r(0, 1, 0), REAR(u))
    for i, (y, w) in enumerate(D.WINCH_SCREWS):
        ins[f"i rear {i}"] = (m.rp(D.U_REAR, y, w), m.r(-1, 0, 0), "launch_rail_rear")
    for tag, xy in (("foot", D.deck_holes(P)), ("stand", W.bracket_deck_holes(P)), ("motor", MO.DECK_SCREWS)):
        for i, (x, y) in enumerate(xy):
            ins[f"i {tag} {i}"] = ((float(x), float(y), m.dz), Z0, "frame_deck_2" if y > 140 else "frame_deck_1")
    # the fixed contact screws (A) in the ledges of the three levers
    wt = D._ledge_top(0.0)
    for nm, F, host in (("seated", tf.mul(m.R, D.lever_place(P, "seated")), "launch_rail_front"), ("home", tf.mul(m.R, D.lever_place(P, "home")), "launch_rail_front"), ("index", W.idx_place(P), "winch_bracket")):
        sc[f"ledge {nm}"] = (q(F, (D.SW_XC, D.SW_B / 2, wt)), v(F, (0, 0, 1)), host, host)
    F = W.idx_place(P)
    sc["third lever, contact"] = (q(F, (D.SW_XC, D.SW_B / 2, 9.4)), v(F, (0, 0, 1)), "winch_sw_index", "winch_sw_index")
    # crank and extension: one screw from the side each, through the cup into the six sided end
    E_, C_ = m.ext, m.crk
    sc["ext"] = (q(E_, (0, 13.0, D.HAND_SCR_Y)), v(E_, (0, 1, 0)), "crank_extension", "launch_sleeve")
    sc["crank"] = (q(C_, (0, 13.0, D.CRANK_PIN_Z)), v(C_, (0, 1, 0)), "hand_crank", "crank_extension")
    # in the electronics box
    Mb = wh["frame_ebay"]
    E = EB.E
    ex, ey, _ = E.PLACE["esp32"]
    bw, bl, _ = E.BOARD["esp32"]["pcb"]
    sc["esp bar"] = (q(Mb, (ex + bw + 5.0, ey + bl + 4.0, EB.ZC + 4.0)), Z0, "frame_ebay_esp_clamp", "frame_ebay")
    bx, by, _ = E.PLACE["bts7960"]
    for k, i in enumerate(EB.BTS_SCREWS):
        hx, hy = E.BOARD["bts7960"]["holes"][i]
        sc[f"driver {k}"] = (q(Mb, (bx + hx, by + hy, E.BTS_Z + 1.6)), Z0, "frame_pcb_bts7960", "frame_ebay")
    return sc, ins


def seat(m, st, at, d, on):
    """Where the screw's head comes to rest: the highest material of the held part(s) under a ring of the head's size."""
    at, d = np.asarray(at, float), np.asarray(d, float) / np.linalg.norm(d)
    F = tf.mul(tf.T(*at), m.D._z_to(d))
    ring = prim.place(prim.tube(HEAD_R - 0.1, 1.8, 26.0, z=-13.0), F)
    xs = [q for q in (ring ^ m.sol[st][n] for n in m.names([on])) if q.volume() > 0.05]
    area = math.pi * ((HEAD_R - 0.1) ** 2 - 1.8 ** 2)
    if not xs:
        return None
    for i in range(104):                                              # from outside: the first height where the ring lies on more than a crumb
        h = 13.0 - 0.25 * i
        slab = prim.place(prim.cyl(4.0, 0.25, z=h - 0.25), F)
        c = [slab ^ x for x in xs]
        if sum(q.volume() for q in c) > 0.33 * area * 0.25:
            top = max(float(((np.asarray(prim.mesh_of(q)[0]) - at) @ d).max()) for q in c if q.volume() > 0.05)
            return at + top * d
    return None


# ------------------------------------------------------------------------------------------------ the checks: each gives (ok, words, fault or None)
def way(m, s, i):
    """1. The parts leave their place backwards."""
    st = s["st"]
    parts, path = s["new"][i]
    mv = m.names(parts)
    there = [n for n in m.names(s["there"]) if n not in mv]
    for a, _ in s["new"][:i]:
        there += [n for n in m.names(a) if n not in there and n not in mv]
    sol = m.sol[st]
    rest = {}
    for v, a, b, _, _ in BO.play(sol, mv, there, [], 1.0):
        x = sol[a] ^ sol[b]
        rest[(a, b)] = (v, depth_of(x))
    bad, soft = [], []
    for v, a, b, k, bb in BO.play(sol, mv, there, path, s["dt"]):
        r0 = rest.get((a, b), (0.0, 0.0))[0]
        if v <= r0 + LIMIT:
            continue
        if "TPU" in (m.mat.get(a), m.mat.get(b)):
            t = max(depth_of(prim.place(sol[a], M_) ^ sol[b]) for M_ in list(BO.legs(path, s["dt"]))[:max(k + 1, 2)])
            (soft if t > SOFT else []).append(f"{a} / {b} squeezed {t:.1f} mm")
            continue
        bad.append(f"{a} hits {b} ({v:.0f} mm3, {_mm(path, s['dt'], k):.0f} mm from its place)")
    tight = [f"{a} already sits in {b} ({v:.1f} mm3, {t:.2f} mm deep)" for (a, b), (v, t) in rest.items() if t > (SOFT if "TPU" in (m.mat.get(a), m.mat.get(b)) else 0.02) and v > LIMIT]
    w = f"{'+'.join(parts)}"
    return not bad and not soft, w + (": " + "; ".join(bad + soft) if bad or soft else ": free") + (" | in place: " + "; ".join(tight) if tight else "")


def _mm(path, dt, k):
    """How far the parts have moved at position k of a way."""
    M_ = list(BO.legs(path, dt))[k]
    if any(l[2] for l in path):                                       # a way with a turn in it: along the axis only
        return abs(float(M_[1, 3]))
    return float(np.linalg.norm(M_[:3, 3]))


def key(m, st, there, S_, d, extra=()):
    """Turn (degrees, in one go) the L key has: {long arm in the head, short arm in the head}, with and without room for the finger tip."""
    d = np.asarray(d, float)
    F = tf.mul(tf.T(*S_), m.D._z_to(d))
    R_ = KEY_LONG + 14.0
    bb = np.array([S_ + a * d for a in (0.0, KEY_LONG + 8.0)])
    nb = near(m, st, there, bb.min(0) - R_, bb.max(0) + R_)
    nb += [("x", q) for q in extra]
    out = {}
    for nm, up, arm in (("long", KEY_LONG, KEY_SHORT), ("short", KEY_SHORT, KEY_LONG)):
        z0 = HEAD_H - SOCKET + 0.1
        stem = prim.cyl(KEY_R, up, z=z0)
        if hits(prim.place(stem, F), nb):
            out[nm] = (0, 0, sorted(set(hits(prim.place(stem, F), nb))))
            continue
        zc = z0 + up - KEY_R
        bar = prim.cylX(KEY_R, 0.0, arm, y=0.0, z=zc)
        tip = prim.cylX(TIP_R, arm - 8.0, arm + 2.0, y=0.0, z=zc)
        fr, ft, who = [], [], {}
        for k in range(36):
            T_ = tf.mul(F, tf.Rz(10.0 * k))
            h = hits(prim.place(bar, T_), nb)
            for n in h:
                who[n] = who.get(n, 0) + 1
            fr.append(not h)
            ft.append(not h and not hits(prim.place(tip, T_), nb))
        out[nm] = (_run(fr), _run(ft), sorted(who, key=lambda n: -who[n])[:2])
    return out


def _run(free):
    """Longest free turn in degrees out of 36 samples 10 degrees apart."""
    if all(free):
        return 360
    k = len(free)
    best = 0
    for a in range(k):
        n = 0
        while n < k and free[(a + n) % k]:
            n += 1
        best = max(best, n)
    return max(0, (best - 1) * 10)


def screw(m, s, nm, there=None):
    """2. One screw at its step."""
    at, d, on, into = m.screws[nm]
    st = s["st"]
    if there is None:
        there = m.names(s["there"] + [p for a, _ in s["new"] for p in a])
        if nm.startswith("ledge"):                                        # screw A goes in before the lever is there
            there = [n for n in there if n != {"seated": "launch_sw_seated", "home": "launch_sw_home", "index": "winch_sw_index"}[nm.split()[1]]]
        if "lever" in nm and "contact" in nm:                    # screw B is put into the lever on the table (the sheet's order)
            there = [on]
    S_ = seat(m, st, at, d, on) if into else np.asarray(at, float)           # into None: the motor's own metal or nylon, the seat is known
    if S_ is None:
        return False, f"screw {nm}: no seat for its head found"
    d = np.asarray(d, float) / np.linalg.norm(d)
    F = tf.mul(tf.T(*S_), m.D._z_to(d))
    bad, note = [], []
    lo = S_ - 12.0 - 30.0 * np.abs(d)
    nb = near(m, st, there, S_ - 30.0, S_ + 30.0)
    # the head on its way in: the last 14 mm straight
    h = hits(prim.place(prim.cyl(HEAD_R, HEAD_H + 11.0, z=0.05), F), nb)
    if h:
        bad.append("the head does not get to its seat: " + ", ".join(h))
    # the thread: does it bite, does the tip meet the ground
    if into:
        tgt = [n for n in m.names([into])]
        ring = prim.place(prim.tube(1.75, 1.42, SCREW_L, z=-SCREW_L), F)
        deep = 0.0
        for n in tgt:
            x = ring ^ m.sol[st][n]
            ir = [n2 for n2, (p, dd, n3) in m.inserts.items() if n3 == n and np.linalg.norm(np.cross(np.asarray(p) - S_, d)) < 1.0 and abs((np.asarray(p) - S_) @ d) < 8.0]
            if ir:                                                    # a brass insert: 5 long, from the mouth of its hole
                mouth = float((np.asarray(m.inserts[ir[0]][0]) - S_) @ d)
                deep = max(deep, min(5.0, SCREW_L + mouth))
            elif x.volume() > 0.05:
                deep = max(deep, x.volume() / (math.pi * (1.75 ** 2 - 1.42 ** 2)))
        if deep < 2.9:
            bad.append(f"only {deep:.1f} mm of thread bite")
        note.append(f"bites {deep:.1f} mm")
        core = prim.place(prim.cyl(1.2, SCREW_L, z=-SCREW_L), F)
        g = [(n, (core ^ q).volume()) for n, q in nb]
        g = [f"{n} {x / (math.pi * 1.44):.1f} mm" for n, x in g if x > 0.4]
        if g:
            bad.append("the screw is too long, its tip meets " + ", ".join(g))
    k = key(m, st, there, S_, d)
    turn = max(v[0] for v in k.values())
    turnf = max(v[1] for v in k.values())
    if turn < 60:
        bad.append("the L key cannot turn 60 degrees: " + "; ".join(f"{n} arm in the head {v[0]} deg ({', '.join(v[2])})" for n, v in k.items()))
    elif turnf < 60:
        note.append("the key turns, but hardly room for a finger tip on it")
    note.append(f"key long {k['long'][0]}, short {k['short'][0]} deg")
    # a finger beside the screw's head while the tip stands in the hole
    up = SCREW_L + 0.5 + 0.5 * HEAD_H
    fr = False
    for el in (0.0, 30.0, 60.0):
        for a in range(0, 360, 20):
            G = tf.mul(F, tf.T(0, 0, up), tf.Rz(a), tf.Ry(90.0 - el))
            if not hits(prim.place(prim.cyl(FINGER_R, 45.0, z=HEAD_R + FINGER_R * math.sin(math.radians(el))), G), nb):
                fr = True
                break
        if fr:
            break
    if not fr:
        note.append("NO FINGER reaches the screw: it must stick on the key")
    return not bad, f"screw {nm}: " + ("; ".join(bad) + " | " if bad else "") + ", ".join(note)


def insert(m, s, nm):
    """3. The iron comes straight in."""
    at, d, on = m.inserts[nm]
    there = m.names(s["there"]) or [on]
    if s["there"] and on not in there:
        there.append(on)
    at, d = np.asarray(at, float), np.asarray(d, float)
    a, l, b, h = IRON
    F = tf.mul(tf.T(*at), m.D._z_to(d))
    tool = prim.place(prim.cyl(a, l, z=5.2) + prim.cyl(b, h, z=5.0 + l), F)            # the insert still stands on its hole
    down_ = prim.place(prim.cyl(a, l, z=0.1) + prim.cyl(b, h, z=l), F)
    nb = [(n, m.sol[s["st"]][n]) for n in there]
    x = sorted(set(hits(tool, nb) + hits(down_, nb)))
    lean = None
    if x:
        for t in range(2, 32, 2):
            for az in range(0, 360, 15):
                G = tf.mul(F, tf.Rz(az), tf.Ry(t))
                if not hits(prim.place(prim.cyl(a, l, z=5.5) + prim.cyl(b, h, z=5.0 + l), G), nb):
                    lean = t
                    break
            if lean:
                break
    return not x, f"insert {nm}: " + ("the iron reaches it" if not x else "the straight iron meets " + ", ".join(x) + (f"; free only when it leans {lean} deg" if lean else "; no way even leaning 30 deg"))


def hold(m, s):
    """5. Which loose parts fall, in the position of the step, once they are in their place and before (or while) the screws go in?"""
    st, g = s["st"], np.asarray(s["g"], float)
    held = m.names(s["held"])
    new = [m.names(a) for a, _ in s["new"]]
    lying = [[n] for n in m.names(s["there"]) if n not in held]
    # bearings sit in their gears, the parts of one group stay together
    for a, b in (("launch_backstop", "launch_big_gear"), ("launch_sprag", "launch_drive_gear"), ("launch_carriage_yoke", "launch_carriage")):
        if [a] in lying and [b] in lying:
            lying.remove([a]), lying.remove([b]), lying.append([b, a])
    groups = lying + new
    alln = held + [n for q in groups for n in q]
    if not groups:
        return True, None
    sol = m.sol[st]
    a1 = np.cross(g, (0.3, 0.5, 0.81)); a1 /= np.linalg.norm(a1)
    a2 = np.cross(g, a1)
    dirs = [g] + [g * 0.71 + 0.71 * (math.cos(t) * a1 + math.sin(t) * a2) for t in np.radians(range(0, 360, 45))]
    dirs += [q for q in [np.array(m.r(e, 0, 0)) for e in (1, -1)] + [np.array((0.0, e, 0.0)) for e in (1.0, -1.0)] if q @ g > 0.3]
    top = max(float((np.asarray(prim.mesh_of(sol[n])[0]) @ g).max()) for n in alln) if s["floor"] else 1e9
    fall = []
    for q in groups:
        rest = [n for n in alln if n not in q]
        low = max(float((np.asarray(prim.mesh_of(sol[n])[0]) @ g).max()) for n in q)
        for e in dirs:
            if low + 2.0 * float(e @ g) > top + 0.05:
                continue
            if all(not _meet(sol, q, rest, e * k) for k in (0.7, 2.0)):
                fall.append("the winch" if "winch_frame" in q else "motor unit" if "motor_plate" in q and len(q) > 3 else q[0])
                break
    if s.get("base"):
        k = tips(m, m.names(s["base"]), g, st, STEEL)
        if k < 0:
            return False, f"THIRD HAND: what you build on FALLS OVER (its weight is {-k:.0f} mm outside its foot), one hand for that, one for {groups[0][0]}, one for {groups[-1][0]}"
    if not fall:
        return True, f"nothing falls" + (f" (lies there: {', '.join(q[0] for q in groups)})" if groups else "")
    n = len(fall)
    third = n > 1
    return not third, ("THIRD HAND: " if third else "one hand holds ") + ", ".join(fall) + ((" fall" if third else "") + (" while the screws go in" if s["screws"] else ""))


def _meet(sol, q, rest, sh):
    for n in q:
        s0, s1 = sol[n], sol[n].translate(tuple(float(x) for x in sh))
        lo, hi = prim.bbox(s1)
        for b in rest:
            l2, h2 = prim.bbox(sol[b])
            if all(lo[k] < h2[k] and l2[k] < hi[k] for k in range(3)):
                if (s1 ^ sol[b]).volume() > (s0 ^ sol[b]).volume() + 0.5:
                    return True
    return False


# ------------------------------------------------------------------------------------------------ 4. the wrong way round
def wrongs(m):
    """(what the student might do, parts, turn in the world, parts round it, free turn round an axis to look for a fit or None, what tells him)"""
    D, W, P = m.D, m.W, m.P
    w = m.world["home"]
    mid = lambda n: 0.5 * (np.array(prim.bbox(m.sol["home"][n])[0]) + np.array(prim.bbox(m.sol["home"][n])[1]))
    rot = lambda p, ax, deg: tf.mul(tf.T(*p), tf.R(np.asarray(ax, float), deg), tf.T(*(-np.asarray(p, float))))
    X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    u, wv = m.r(1, 0, 0), m.r(0, 0, 1)
    own = lambda n, a: tuple(np.asarray(w[n])[:3, :3] @ np.asarray(a, float))
    PL = ["launch_side_l", "launch_side_r"]
    ax_d = np.array([W.N(P)["d"][0], 0.0, W.N(P)["d"][1]])
    ax_m = mid("motor_pinion") * np.array([1, 0, 1])
    sw = lambda n, p: rot(np.array(m.rp(D.sw_root(P, n)[0], D.sw_root(P, n)[1] * (D.Y1W + 0.2 + D.SW_B / 2), D.sw_root(P, n)[2])), Y_, p)
    dx = m.sol["home"]
    swap = np.array(m.rp(m.n["cd"], 0, 0)) - np.array(m.rp(0, 0, 0))
    FR = ["winch_frame", "winch_finger_*"]
    return [
        ("one-way bearing the other way up in the big gear", ["launch_backstop"], rot(mid("launch_backstop"), own("launch_backstop", X_), 180), ["launch_big_gear", "launch_gear_stub"], None, "the test in step 2 of sheet 4 (which way it grips)"),
        ("one-way bearing the other way up in the drive gear", ["launch_sprag"], rot(mid("launch_sprag"), own("launch_sprag", X_), 180), ["launch_drive_gear", "launch_sleeve"], None, "the test in step 2 of sheet 4"),
        ("big gear with its bearing to the left", ["launch_big_gear", "launch_backstop"], rot(np.array(m.rp(m.n["cd"], 0, 0)), Z_, 180), ["launch_gear_stub", "launch_rail_*", *PL], None, ""),
        ("drive gear with its bearing to the left", ["launch_drive_gear", "launch_sprag"], rot(np.array(m.rp(0, 0, 0)), Z_, 180), ["launch_sleeve", "launch_rail_*", "launch_big_gear", *PL], None, ""),
        ("rear rail turned end for end on the right plate", ["launch_rail_rear"], rot(np.array(m.rp(-9.0, 0, D.W_LOC)), wv, 180), ["launch_side_r", "launch_side_l", "launch_rail_front"], None, ""),
        ("front rail turned end for end", ["launch_rail_front"], rot(np.array(m.rp(75.5, 0, D.W_LOC)), wv, 180), ["launch_side_r", "launch_side_l", "launch_rail_rear"], None, ""),
        ("plain ring and ring with a nose swapped: the nose ring on the axle", ["launch_spacer_drive"], tf.T(*swap), ["launch_big_gear", "launch_gear_stub", "launch_backstop", "launch_side_l"], None, "the left plate stands off"),
        ("plain ring and ring with a nose swapped: the plain ring on the sleeve", ["launch_spacer_big"], tf.T(*(-swap)), ["launch_drive_gear", "launch_sleeve", "launch_sprag", "launch_side_l"], None, "its partner does not fit, see the line above"),
        ("ring with a nose, nose outward", ["launch_spacer_drive"], rot(mid("launch_spacer_drive"), Z_, 180), ["launch_drive_gear", "launch_sleeve", "launch_sprag", "launch_side_l"], None, ""),
        ("yoke turned round on the sled", ["launch_carriage_yoke"], rot(np.array(m.rp(m.n["u_c_home"] + 61.0, 0, 60.0)), wv, 180), ["launch_carriage"], None, ""),
        ("sled with its yoke into the rail tail first", ["launch_carriage", "launch_carriage_yoke"], rot(np.array(m.rp(60.0, 0, 60.0)), wv, 180), ["launch_rail_rear", "launch_rail_front", *PL], None, "the half pipe looks backwards"),
        ("sled alone, teeth up", ["launch_carriage"], rot(np.array(m.rp(60.0, 0, 0.5 * sum(D.SLED_W))), u, 180), ["launch_carriage_yoke", "launch_rail_rear", "launch_rail_front"], None, ""),
        ("soft bumper upside down", ["launch_bumper_l"], rot(np.array(m.rp(100.0, D.BUMP_Y, D.STP_W)), u, 180), ["launch_rail_front", "launch_carriage_yoke"], None, "same thing either way"),
        ("winch upside down on the rail", ["winch_frame"], rot(np.array(m.rp(-178.0, 0, 33.0)), u, 180), ["launch_rail_rear", "launch_winch_key_*"], None, "sheet 4 step 8: holes do not line up"),
        ("drum the wrong way round (teeth to the wall with the big opening)", ["winch_drum"], rot(ax_d + np.array([0, 0.5 * sum(q[1] for q in prim.bbox(dx["winch_drum"])), 0]), X_, 180), FR + ["winch_shaft", "winch_collar"], None, ""),
        ("collar the wrong way round (teeth away from the drum)", ["winch_collar"], rot(ax_d + np.array([0, mid("winch_collar")[1], 0]), X_, 180), FR + ["winch_shaft", "winch_drum"], (ax_d, Y_), "test 1 of sheet 3: the drum never turns along"),
        ("drum and collar swapped in the wide space", ["winch_drum"], tf.T(0, -25.0, 0), FR, None, ""),
        ("soft finger upside down", ["winch_finger_drum"], rot(np.array(m.rp(-190.0, W.fingers(P)[1][1], W.FIN_FOOT)), u, 180), ["winch_frame"], None, ""),
        ("round bearing plate turned by half a turn", ["winch_bushing"], rot(ax_d, Y_, 180), ["winch_frame"], None, ""),
        ("winch gear with its hub inward", ["winch_gear"], rot(ax_d + np.array([0, mid("winch_gear")[1], 0]), X_, 180), ["winch_shaft", "winch_frame", "winch_bracket", "winch_idler_3", "winch_idler_bar"], (ax_d, Y_), ""),
        ("one of the three gears turned over", ["winch_idler_2"], rot(mid("winch_idler_2"), X_, 180), ["winch_bracket", "winch_idler_bar", "winch_idler_1", "winch_idler_3"], (mid("winch_idler_2"), Y_), "same thing either way"),
        ("long bar with its pockets outward", ["winch_idler_bar"], rot(mid("winch_idler_bar") * np.array([0, 1, 0]) + np.array([W.N(P)["row"][1][0], 0, W.N(P)["row"][1][1]]), tuple(np.array([W.N(P)["row"][2][0] - W.N(P)["row"][0][0], 0, W.N(P)["row"][2][1] - W.N(P)["row"][0][1]])), 180),
         ["winch_bracket", "winch_gear"], None, ""),
        ("small gear with its hub towards the plate", ["motor_pinion"], rot(ax_m + np.array([0, mid("motor_pinion")[1], 0]), X_, 180), ["motor_plate", "motor_shaft", "drum_coupler"], (ax_m, Y_), "the holes for the filament are at other places"),
        ("main gear turned round", ["drum_coupler"], rot(np.array([0, mid("drum_coupler")[1], 0]), X_, 180), ["motor_plate", "drum_shaft"], (np.zeros(3), Y_), ""),
        ("main shaft with its thin end inward", ["drum_shaft"], rot(np.array([0, mid("drum_shaft")[1], 0]), X_, 180), ["drum_coupler", "motor_plate", "launch_sleeve"], (np.zeros(3), Y_), ""),
        ("loose ring of the motor upside down", ["motor_puck"], rot(mid("motor_puck"), X_, 180), ["motor_disc", "motor_shaft", "motor_cover"], (ax_m, Y_), ""),
        ("cover (with the motor) turned by a third under the motor plate", ["motor_gearbox"], rot(ax_m, Y_, 120), ["motor_plate", "frame_deck_*", "launch_side_r", "winch_bracket"], None, "the can points another way than in the picture"),
        ("cover (with the motor) turned by two thirds", ["motor_gearbox"], rot(ax_m, Y_, 240), ["motor_plate", "frame_deck_*", "launch_side_r", "winch_bracket"], None, "the can points another way than in the picture"),
        ("left contact lever pointing forward", ["launch_sw_seated"], sw("seated", 180), ["launch_rail_front"], None, "screw B would look down"),
        ("spring pin turned by half a turn (its blind hole down)", ["launch_pin_yoke_r"], rot(np.array(m.rp(m.n["u_c_home"] + D.PIN_S, -57.0, D.PIN_W)), Y_, 180), ["launch_carriage_yoke"], None, "the screw from above does not go in"),
    ]


def wrong(m, i):
    t, parts, T_, there, spin, tells = wrongs(m)[i]
    sol = m.sol["home"]
    best = None
    for a in (range(0, 360, 6) if spin else (0,)):
        v = {}
        Q = tf.mul(tf.T(*spin[0]), tf.R(np.asarray(spin[1], float), a), tf.T(*(-np.asarray(spin[0], float))), T_) if spin else T_
        for p in parts:
            s = prim.place(sol[p], Q)
            for n in m.names(there):
                if n in parts:
                    continue
                x = (s ^ sol[n]).volume() - (sol[p] ^ sol[n]).volume()
                if x > 0.5:
                    v[n] = v.get(n, 0.0) + x
        if best is None or sum(v.values()) < sum(best.values()):
            best = v
        if not best:
            break
    k = sum(best.values())
    stop = k > 5.0
    return stop or bool(tells), t + ": " + (f"stopped by shape ({', '.join(f'{n} {x:.0f}' for n, x in sorted(best.items(), key=lambda q: -q[1])[:3])} mm3)" if stop else
                                             "NOT stopped by shape" + (f" ({k:.1f} mm3)" if k else "") + (f"; {tells}" if tells else "; nothing tells"))


# ------------------------------------------------------------------------------------------------ 6. the finished machine: what comes off
def aparts(m):
    """(words, function) for the five things that break first, everything else in its place (springs too)."""
    D, W, MO = m.D, m.W, m.MO
    ALL = [n for n in m.sol["home"] if not n.startswith(("launch_line", "winch_line", "motor_shear", "motor_disc_screws", "launch_dart", "crank", "hand"))]
    SP = [n for n in ALL if n.startswith("launch_spring")]
    leg = lambda *v: [((0, 0, 0), Z0, 0.0, tuple(float(x) for x in v))]
    y = lambda d: leg(0, d, 0)

    def move(parts, path, st="home", no=(), dt=1.0):
        there = [n for n in ALL if n not in m.names(no) and n not in m.names(parts)]
        return way(m, dict(st=st, there=there, new=[(parts, path)], dt=dt), 0)

    def scr(nm, st="home", no=()):
        s = dict(st=st, there=[], new=[])
        return screw(m, s, nm, there=[n for n in ALL if n not in m.names(no)])

    def both(*fs):
        def f():
            r = [g() for g in fs]
            return all(a for a, _ in r), " || ".join(b for _, b in r)
        return f
    SPR = ["launch_spring_*"]
    out = []
    for a, k in (("front rail", "gate"), ("yoke", "yoke")):
        for b, c in ((1, "l"), (-1, "r")):
            out.append((f"spring: pin {k} {c}", both(lambda a=a, b=b: scr(f"spring pin {a} side {b:+d}"), lambda k=k, c=c, b=b: move([f"launch_pin_{k}_{c}"], y(60 * b), no=[f"launch_spring_{c}_*", "launch_spring_m_*"]))))
    for b, c in ((1, "l"), (-1, "r")):
        p = [*leg(*m.r(-12, 0, 0)), *leg(*m.r(0, 60 * b, 0))]
        out.append((f"soft bumper {c}, sled at the front", both(lambda b=b: scr(f"bumper side {b:+d}", no=SPR), lambda c=c, p=p: move([f"launch_bumper_{c}"], p, no=SPR))))
        out.append((f"soft bumper {c}, springs off, sled half way back", both(lambda b=b: scr(f"bumper side {b:+d}", "back", SPR), lambda c=c, p=p: move([f"launch_bumper_{c}"], p, "back", SPR))))
    for nm, sg in (("seated", 1), ("home", -1)):
        p = m.lev_l if sg > 0 else y(-40)
        out.append((f"contact lever {nm}, springs on", both(lambda nm=nm: scr(f"lever {nm}, foot"), lambda nm=nm, p=p: move([f"launch_sw_{nm}"], p, dt=0.65))))
        out.append((f"contact lever {nm}, springs off", both(lambda nm=nm: scr(f"lever {nm}, foot", no=SPR), lambda nm=nm, p=p: move([f"launch_sw_{nm}"], p, no=SPR, dt=0.65))))
    idx = [*y(-1.3), *leg(-20.8, 0, -12.0), *leg(30.0, 0, -52.0), *leg(100.0, 0, 0)]
    out.append(("third lever, Jetson in its rim", both(lambda: scr("third lever, foot"), lambda: move(["winch_sw_index"], idx, dt=0.65))))
    out.append(("third lever, Jetson out", both(lambda: scr("third lever, foot", no=["base_jetson"]), lambda: move(["winch_sw_index"], idx, no=["base_jetson"], dt=0.65))))
    # the line: its knot sits inside the drum, on the shaft. The shaft comes out straight (the winch gear holds its six sided end), so the collar is turned
    # by hand meanwhile and walks along the coarse screw: it is left out here, its fit on the screw is step 3.5
    out.append(("line: the shaft out to the left, box in its place", both(lambda: scr("bushing"), lambda: scr("winch gear hub"), lambda: move(["winch_bushing"], y(70)), lambda: move(["winch_shaft"], y(190), no=["winch_bushing", "winch_collar"]))))
    NB = ["frame_ebay*", "frame_pcb_*", "frame_perfboard", "frame_fuse_20a"]
    out.append(("line: the same without the electronics box", both(lambda: scr("bushing", no=NB), lambda: scr("winch gear hub", no=NB), lambda: move(["winch_bushing"], y(70), no=NB), lambda: move(["winch_shaft"], y(190), no=NB + ["winch_bushing", "winch_collar"]))))
    out.append(("line: the winch gear's screw at any angle the gear can stand at", lambda: hub(m, ALL)))
    out.append(("line: then the drum up and out", lambda: move(["winch_drum"], leg(*m.r(0, 0, 90)), no=["winch_bushing", "winch_shaft"])))
    out.append(("fuse pins", lambda: fuse(m, ALL)))
    return out


def hub(m, ALL):
    """The motor holds the gears, so the screw in the winch gear's hub can point anywhere."""
    at, d, on, _ = m.screws["winch gear hub"]
    S_ = seat(m, "home", at, d, on)
    ax = np.array([m.W.N(m.P)["d"][0], 0.0, m.W.N(m.P)["d"][1]])
    bad = []
    for a in range(0, 360, 15):
        T_ = tf.mul(tf.T(*ax), tf.R((0, 1, 0), a), tf.T(*(-ax)))
        k = key(m, "home", [n for n in ALL if n not in ("winch_gear", "winch_shaft")], tuple(tf.apply(T_, S_[None, :])[0]), T_[:3, :3] @ np.asarray(d, float))
        if max(v[0] for v in k.values()) < 60:
            bad.append(a)
    return len(bad) <= 6, f"the key reaches it at {24 - len(bad)} of 24 angles" + (f" (not at {bad})" if bad else "")


def fuse(m, ALL):
    """The motor stops at any angle: over how much of a turn can a 40 mm piece of filament be pushed straight in from one side at least?"""
    MO = m.MO
    F = MO.M_shaft(m.P)
    lo = np.array([-120.0, 10.0, -140.0])
    near_ = near(m, "home", [n for n in ALL if n != "motor_shaft"], lo, np.array([60.0, 34.0, 60.0]))
    res, who = [], {}
    for k in range(2):
        ok = []
        for a in range(0, 360, 5):
            T_ = tf.mul(F, tf.T(0, 0, MO.PIN_Y[k]), tf.Rz(a), tf.Ry(90))
            need = prim.cyl(0.9, MO.PIN_L + 1.0, z=MO.HUB_R + 0.5)                             # the whole piece in front of its hole
            h = hits(prim.place(need, T_), near_, 0.05)
            for n in h:
                who[n] = who.get(n, 0) + 1
            ok.append(not h)
        res.append([ok[i] or ok[(i + 36) % 72] for i in range(72)])
    a = [100.0 * sum(r) / 72 for r in res]
    # both pins are 60 degrees apart on the same gear
    b = 100.0 * sum(res[0][i] and res[1][(i + 12) % 72] for i in range(72)) / 72
    return b > 90.0, f"a 40 mm piece goes in straight at {a[0]:.0f} % / {a[1]:.0f} % of all angles the motor can stop at, both at {b:.0f} %; in the way: {', '.join(sorted(who, key=lambda n: -who[n])[:4])}"


# ------------------------------------------------------------------------------------------------ 7. do the proposed changes help?
def tips(m, names, g, st="home", heavy=()):
    """How far (mm) the middle of the weight is inside the feet; below 0 it falls over. All plastic, `heavy` {part: g/cm3} else."""
    from scipy.spatial import ConvexHull
    g = np.asarray(g, float)
    a = np.cross(g, (0.3, 0.5, 0.81)); a /= np.linalg.norm(a)
    b = np.cross(g, a)
    pts, c, w = [], np.zeros(3), 0.0
    for n in names:
        v, f = prim.mesh_of(m.sol[st][n])
        k = np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])) / 6.0 * dict(heavy).get(n, 1.24)
        c += ((v[f[:, 0]] + v[f[:, 1]] + v[f[:, 2]]) / 4.0 * k[:, None]).sum(0)
        w += k.sum()
        pts.append(v)
    c /= w
    v = np.vstack(pts)
    v = v[v @ g > (v @ g).max() - 0.3]
    H = ConvexHull(np.c_[v @ a, v @ b])
    return float(-(H.equations[:, :2] @ np.array([c @ a, c @ b]) + H.equations[:, 2]).max())


STEEL = dict(launch_backstop=7.8, launch_sprag=7.8, motor_gearbox=4.5)


def cures(m):
    """(words, function): every change that docs/review/buildable.md asks for, played through with the shapes changed here in memory only."""
    D, W = m.D, m.W
    q = {s["id"]: s for s in steps(m)}
    leg = lambda *v: [((0, 0, 0), Z0, 0.0, tuple(float(x) for x in v))]
    y = lambda d: leg(0, d, 0)
    tile = ["frame_deck_1"]
    half = m.names(["launch_rail_*", "launch_side_r"]) + tile
    both = m.names(q["4.7b"]["there"])
    down = (0.0, 0.0, -1.0)

    def stand(names, t, g=down, least=5.0):
        return lambda: (lambda k: (k > least, f"{t}: " + (f"stands, {k:.0f} mm inside its feet" if k > 0 else f"FALLS OVER, {-k:.0f} mm outside its feet")))(tips(m, names, g, heavy=STEEL))

    def notch():
        a, b = "winch_frame", m.sol["home"]["winch_frame"]
        try:
            m.sol["home"][a] = b - prim.place(prim.box(-253.0, -232.0, -48.7, -20.0, W.FR_W0 - 1.0, W.FR_FLOOR + 1.0), m.R)
            return screw(m, q["4.8"], "winch frame y -44.7")
        finally:
            m.sol["home"][a] = b

    def bore():
        a, b = "launch_carriage", m.sol["home"]["launch_carriage"]
        cut = m.D.bolt("bore", (D.YK_SCR_S[1], -D.YK_SCR_Y, D.SLED_W[0]), (0, 0, -1), depth=9.0, head_depth=3.7, horizontal=True, extra=6.0)
        try:
            m.sol["home"][a] = b - prim.place(cut, m.world["home"][a])
            ok, w = screw(m, q["4.7a"], "yoke 1-1")
            return ok, w + f" (takes {(b.volume() - m.sol['home'][a].volume()):.1f} mm3 off the sled)"
        finally:
            m.sol["home"][a] = b
    mv = lambda parts, there, path, st="home", dt=1.0: (lambda: way(m, dict(st=st, there=there, new=[(parts, path)], dt=dt), 0))
    r = lambda *v: leg(*m.r(*v))
    up1 = [((D.BRG_X[1] - 1.0, 0, m.dz), (0, -1, 0), 2.45, (0.2, 0, 0.05)), *leg(22.0, 0, 0.6), *leg(0, 0, 60.0)]
    hld = lambda **k: (lambda: hold(m, dict(dict(st="home", g=down, floor=True, screws=[1], there=[], new=[], held=[]), **k)))
    return [
        ("winch screw on the right, a notch in the rear edge of the winch frame's floor", notch),
        ("screw A of the third lever before the motor unit", lambda: screw(m, dict(q["5.4"], new=[]), "ledge index", there=m.names(q["5.4"]["there"] + ["winch_idler_*"]))),
        ("fourth screw of the yoke, its hole opened through the edge beside it", bore),
        ("bumpers before the sled", mv(["launch_bumper_*"], both, r(-12, 0, 0))),
        ("then the sled, bumpers on", mv(["launch_carriage", "launch_carriage_yoke"], both + m.names(["launch_bumper_*"]), r(-340, 0, 0), "gap", 2.0)),
        ("bumper alone", hld(there=both, new=[(["launch_bumper_l"], None)], held=both)),
        ("half launcher on the big deck tile", stand(half, "on the tile")),
        ("the same with both gears", stand(half + m.names(["launch_big_gear", "launch_backstop", "launch_gear_stub", "launch_drive_gear", "launch_sprag", "launch_sleeve"]), "on the tile")),
        ("right plate onto the big deck tile: nose up, back under the bridge", mv(["launch_side_r"], tile, up1, dt=0.5)),
        ("its foot screw", lambda: screw(m, dict(st="home"), "launcher foot y 96", there=m.names(["launch_side_r"] + tile))),
        ("rear rail held, tile there", hld(there=["launch_side_r"] + tile, new=[(["launch_rail_rear"], None)], held=["launch_side_r"] + tile)),
        ("big gear and axle with the tile there", mv(["launch_big_gear", "launch_backstop"], half, [*leg(0, 0, -40), *y(90)])),
        ("left plate with only the big tile there", mv(["launch_side_l"], half + m.names(["launch_big_gear", "launch_drive_gear", "launch_gear_stub", "launch_sleeve", "launch_spacer_*"]), y(120))),
        ("both plates without the deck", stand(both, "on its two feet")),
        ("the motor unit alone on its foot", stand(m.names(["motor_*", "drum_coupler", "drum_shaft"]), "motor taken as 0.7 kg", least=-99.0)),
    ]


# ------------------------------------------------------------------------------------------------ all of it
KNOWN = {
    "3.4 drum and collar": "one hand holds the two side by side, the other pushes the shaft in",
    "soft bumper l, sled at the front": "springs off and the sled pushed back, next line",
    "soft bumper r, sled at the front": "springs off and the sled pushed back, next line",
    "contact lever home, springs on": "springs off first, next line",
    "third lever, Jetson in": "Jetson out first, next line",
}                                                            # start of a line -> why it is no fault
_JOBS = []


def count(m):
    """Is every screw of the parts list in this check? (The four of the drive disc count, the motor's own cover screws do not.)"""
    a, b = len([k for k in m.screws if not k.startswith("cover ear")]), m.HW.totals(m.P)["screws"]
    ia, ib = len(m.inserts), m.HW.totals(m.P)["inserts"] - m.HW.COUPON_INSERTS
    return a == b and ia == ib, f"this check knows {a} of {b} screws and {ia} of {ib} inserts of the parts list"


def jobs(m):
    J = []
    for s in steps(m):
        for i in range(len(s["new"])):
            J.append(("way", f"{s['id']} {s['t']}", lambda s=s, i=i: way(m, s, i)))
        for nm in s["screws"]:
            J.append(("screw", s["id"], lambda s=s, nm=nm: screw(m, s, nm)))
        for nm in s["ins"]:
            J.append(("insert", s["id"], lambda s=s, nm=nm: insert(m, s, nm)))
        if s["new"]:
            J.append(("hold", f"{s['id']} {s['t']}", lambda s=s: hold(m, s)))
    for i, w in enumerate(wrongs(m)):
        J.append(("wrong", "", lambda i=i: wrong(m, i)))
    for t, f in aparts(m):
        J.append(("apart", t, f))
    J.append(("screw", "", lambda: count(m)))
    for t, f in cures(m):
        J.append(("cure", t, f))
    return J


def _run_job(i):
    t = time.time()
    kind, head, f = _JOBS[i]
    try:
        ok, w = f()
    except Exception as e:                                             # a check that breaks is a fault too, not a silent pass
        ok, w = False, f"the check itself failed: {type(e).__name__}: {e}"
    return i, ok, w, time.time() - t


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    only = [x[5:] for x in a if x.startswith("only=")]
    name = [x[5:] for x in a if x.startswith("name=")]
    m = M()
    m.screws, m.inserts = {}, {}
    m.screws, m.inserts = catalogue(m)
    _JOBS[:] = [j for j in jobs(m) if not only or j[0] in only]
    n = int(os.environ.get("JOBS", 0)) or min(4, os.cpu_count() or 1)
    with mp.get_context("fork").Pool(n) as pool:                       # the shapes are inherited, only words come back
        res = {r[0]: r[1:] for r in pool.imap_unordered(_run_job, range(len(_JOBS)))}
    TITLE = dict(way="1. The way in", screw="2. Screws, the key, a finger", insert="3. Brass inserts", wrong="4. The wrong way round", hold="5. Who holds it", apart="6. Taking apart", cure="7. The changes proposed in docs/review/buildable.md, tried here")
    bad, done = [], 0
    for kind in TITLE:
        rows = [i for i, j in enumerate(_JOBS) if j[0] == kind]
        if rows:
            print("\n" + TITLE[kind])
        for i in rows:
            ok, w, t = res[i]
            if w is None:
                continue
            line = f"{_JOBS[i][1]}: {w}" if _JOBS[i][1] else w
            if name and name[0] not in line:
                continue
            done += 1
            why = next((v for k, v in KNOWN.items() if line.startswith(k)), None)
            print(("  ok    " if ok else "  known " if why else "  FAULT ") + line + (f"  [{why}]" if why and not ok else "") + (f"  ({t:.0f} s)" if t > 20 else ""))
            if not ok and not why:
                bad.append(line)
    print(f"\nBUILD CHECK {done} checks: " + ("OK" if not bad else f"{len(bad)} faults"))
    for b in bad:
        print("  - " + b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
