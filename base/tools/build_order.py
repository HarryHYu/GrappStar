"""Can the machine really be put together in the order of the build steps? Every move of the build order is played backwards:
the moving parts leave their place along the path a hand would take, and nothing else may be in the way.

python -m tools.build_order [OUT]        (GRAPPSTAR_BUILD=D51)

A move = (name, moving parts, parts not there yet, path). A path is a list of legs (rotation axis point, axis, degrees, shift), the
position is interpolated along each leg. Overlaps the assembly allows in the finished state count too, so soft parts that are
pushed on straight (bumpers, fingers) are left out. Prints one line per move; exit 1 when something is in the way (LIMIT mm3)."""
from __future__ import annotations

import fnmatch
import json
import math
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                                          # noqa: E402

MIN_DRIVER = 45.0                                                     # mm: a short driver or the L key fits
LIMIT = 0.6                                                           # mm3: numeric noise of touching faces


def _match(names, pats):
    return [n for n in names if any(fnmatch.fnmatch(n, p) for p in pats)]


def legs(path, step):
    """4x4 matrices along the path (cumulative)."""
    M = np.eye(4)
    yield M
    for at, axis, deg, shift in path:
        L = max(np.linalg.norm(shift), abs(deg) * 2.0)
        k = max(1, int(math.ceil(L / step)))
        for i in range(1, k + 1):
            f = i / k
            m = tf.T(*(f * np.asarray(shift, float)))
            if deg:
                p = np.asarray(at, float)
                m = tf.mul(m, tf.T(*p), tf.R(np.asarray(axis, float), f * deg), tf.T(*(-p)))
            yield tf.mul(m, M)
        m = tf.T(*np.asarray(shift, float))
        if deg:
            p = np.asarray(at, float)
            m = tf.mul(m, tf.T(*p), tf.R(np.asarray(axis, float), deg), tf.T(*(-p)))
        M = tf.mul(m, M)


def play(solids, moving, there, path, step=2.0):
    """Worst overlap along the path: list of (volume, part a, part b, position number, box)."""
    m = {n: solids[n] for n in moving}
    out = {}
    fb = {n: prim.bbox(solids[n]) for n in there}
    for i, M in enumerate(legs(path, step)):
        for a, s in m.items():
            q = prim.place(s, M)
            lo, hi = prim.bbox(q)
            for b in there:
                l2, h2 = fb[b]
                if any(lo[k] >= h2[k] - 1e-3 or l2[k] >= hi[k] - 1e-3 for k in range(3)):
                    continue
                v = q ^ solids[b]
                vol = v.volume()
                if vol > LIMIT and vol > out.get((a, b), (0,))[0]:
                    out[(a, b)] = (vol, a, b, i, [round(float(x), 1) for x in np.ravel(prim.bbox(v))])
    return sorted(out.values(), reverse=True)


def moves(P):
    """The build order backwards is the order of taking apart; each entry: name, moving, already there, path, step."""
    import launch_d54 as D
    dz = float(P.LAYOUT["deck_top_z"])
    deck = ["frame_deck_*"]
    launcher = ["launch_side_*", "launch_rail_*", "launch_big_gear", "launch_backstop", "launch_drive_gear", "launch_sprag", "launch_key_*", "launch_gear_stub",
                "launch_sleeve", "launch_spacer_*", "launch_sw_*", "launch_carriage*"]
    winch = ["winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "winch_gear", "winch_line_pack"]
    stand = ["winch_bracket", "winch_idler_*"]
    motor = ["motor_*", "drum_coupler", "drum_shaft"]
    box = ["frame_ebay", "frame_ebay_lid"]
    rail = np.array([math.cos(math.radians(D.pitch(P))), 0.0, math.sin(math.radians(D.pitch(P)))])
    Z = (0, 0, 0)
    lift = 2.45                                                           # nose up: the feet clear the 3 mm step
    out = [
        ("launcher onto the deck (nose up, back under the bridges, nose down)", launcher, deck,
         [((D.BRG_X[1] - 1.0, 0, dz), (0, -1, 0), 0.5 * lift, (0.2, 0, 0.05)), ((D.BRG_X[1] - 1.0, 0, dz), (0, -1, 0), 0.5 * lift, (0, 0, 0)), (Z, (0, 0, 1), 0.0, (22.0, 0, 0.6)), (Z, (0, 0, 1), 0.0, (0, 0, 60.0))], 0.5),
        ("winch onto the rail's rear end", winch, deck + launcher, [(Z, (0, 0, 1), 0.0, tuple(-60.0 * rail))], 2.0),
        ("electronics box in from the left, tongues under the bridges", ["frame_ebay"], deck + launcher + winch + stand + motor + ["winch_sw_index"],
         [(Z, (0, 0, 1), 0.0, (-6.5, 0, 0)), (Z, (0, 0, 1), 0.0, (0, 150.0, 0))], 2.0),
        ("lid of the box, in from the left", ["frame_ebay_lid"], deck + launcher + winch + stand + motor + ["winch_sw_index", "frame_ebay", "frame_p*", "frame_f*"],
         [(Z, (0, 0, 1), 0.0, (0, 140.0, 0))], 2.0),
        ("gear stand down onto the deck", ["winch_bracket"], deck + launcher + winch + box, [(Z, (0, 0, 1), 0.0, (0, 0, 4.0)), (Z, (0, 0, 1), 0.0, (0, -90.0, 0))], 2.0),
        ("three gears and the bar onto the posts", ["winch_idler_*"], deck + launcher + winch + box + ["winch_bracket"], [(Z, (0, 0, 1), 0.0, (0, -60.0, 0))], 1.0),
        ("motor unit in from the right", motor, deck + launcher + winch + box + stand, [(Z, (0, 0, 1), 0.0, (0, -100.0, 0))], 1.0),
        ("third contact lever onto the gear stand", ["winch_sw_index"], deck + launcher + winch + box + stand + motor, [(Z, (0, 0, 1), 0.0, (0, -1.3, 0)), (Z, (0, 0, 1), 0.0, (-20.8, 0, -12.0)), (Z, (0, 0, 1), 0.0, (30.0, 0, -52.0)), (Z, (0, 0, 1), 0.0, (100.0, 0, 0))], 0.65),
        ("Jetson into its rim", ["base_jetson"], deck + launcher + winch + box + stand + motor + ["winch_sw_index"], [(Z, (0, 0, 1), 0.0, (0, 0, 4.0)), (Z, (0, 0, 1), 0.0, (120.0, 0, 0))], 2.0),
    ]
    return out


def screws(P, asm_world):
    """Every screw with the machine as far as it is built at that moment: (name, head's place, direction out, parts there)."""
    import launch as LA
    import launch_d54 as D
    import motor as MO
    import winch as W
    from cad.parts import _frame_ebay_d51 as EB
    dz = float(P.LAYOUT["deck_top_z"])
    n = D.L(P)
    R = LA._rail_to_world(P, D.pitch(P))
    r = lambda p: tuple(tf.apply(R, np.array([p], float))[0])
    d = lambda v: tuple(np.asarray(R)[:3, :3] @ np.asarray(v, float))
    deck = ["frame_deck_*"]
    launcher = ["launch_side_*", "launch_rail_*", "launch_big_gear", "launch_drive_gear", "launch_gear_stub", "launch_sleeve", "launch_spacer_*"]
    sled = ["launch_sw_*", "launch_carriage*", "launch_bumper_*"]
    winch = ["winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "winch_gear", "winch_line_pack", "winch_finger_*"]
    box = ["frame_ebay", "frame_ebay_lid"]
    motor = ["motor_*", "drum_coupler", "drum_shaft"]
    allp = deck + launcher + sled + winch + box + ["winch_bracket", "winch_idler_*"] + motor
    out = []
    for us in D.SCR_U:
        for u in us:
            for sg in (1, -1):
                out.append((f"rail screw u {u:g} side {sg}", r((u, sg * (D.YP - 5.0), D.W_SCR)), d((0, sg, 0)), launcher))
    # D59: the screws that took the place of the bits of filament
    for sx in (1, -1):
        out.append((f"gear axle flange {sx:+d}", r((n["cd"] + sx * D.STUB_SCR_R, -D.YP - 3.0, 0.0)), d((0, -1, 0)), launcher))
    ue = D.ear_u(P)
    for sg in (1, -1):
        out.append((f"bumper side {sg:+d}", r((ue - D.STP_H / 2, sg * (D.BUMP_Y + D.BUMP_OD / 2 - 4.0), D.STP_W)), d((0, sg, 0)), launcher + sled))
    for sg in (1, -1):
        for nm, u in (("yoke", n["u_c_home"] + D.PIN_S), ("front rail", D.gate_pin_u(P))):
            out.append((f"spring pin {nm} side {sg:+d}", r((u, sg * D.KEEP_Y, D.WING_TOP)), d((0, 0, 1)), launcher + sled + ["launch_pin_*"]))
    for nm in ("seated", "home"):
        u, sg, w = D.sw_root(P, nm)
        out.append((f"lever {nm}, foot", r((u, sg * (D.Y1W + 0.2 + D.SW_B), w)), d((0, sg, 0)), launcher + sled))
        out.append((f"lever {nm}, contact", r((u - D.SW_XC, sg * (D.Y1W + 0.2 + D.SW_B / 2), w + 9.6)), d((0, 0, 1)), launcher + ["launch_sw_*"]))
    for x, y in D.deck_holes(P):
        out.append((f"launcher foot y {y:.0f}", (x, y, dz + D.FOOT_T - 5.0), (0, 0, 1), deck + launcher + sled))
    for y, w in D.WINCH_SCREWS:
        t = W.FR_LUG if y > 0 else W.FR_FRONT
        out.append((f"winch frame y {y:g}", r((D.U_REAR - 3.2, y, w)), d((-1, 0, 0)), deck + launcher + sled + winch))
    Mw = asm_world["winch_shaft"]
    q = tf.apply(Mw, np.array([[0.0, W.HEX_AF / 2 + 3.0, W.GEAR_SCR_Y - 0.0]], float))[0]
    v = np.asarray(Mw)[:3, :3] @ np.array([0.0, 1.0, 0.0])
    out.append(("winch gear hub", tuple(q), tuple(v), deck + launcher + sled + winch))
    for x, z in (W.N(P)["row"][0], W.N(P)["row"][-1]):
        out.append((f"gear bar x {x:.0f}", (x, W.BAR_Y[0], z), (0, -1, 0), deck + launcher + sled + winch + box + ["winch_bracket", "winch_idler_*"]))
    for nm, yc, back in W.fingers(P):
        out.append((f"soft finger {nm}", r((W.N(P)["u_block"] - W.FR_FRONT - back - 3.0, yc, W.FIN_FOOT)), d((-1, 0, 0)), ["winch_frame", "winch_finger_*"]))
    M = EB.E.place_bay(dict(layout={}, main=""), [], P.FRAMEWORK["ebay"], None)
    b = lambda q: tuple(tf.apply(M, np.array([q], float))[0][:2])
    out.append(("box tab", (*b((*EB.TAB_SCREW, 0)), dz + EB.TAB[3]), (0, 0, 1), deck + launcher + sled + winch + box))
    out.append(("box lid", (*b((*EB.LID_SCREW, 0)), dz + EB.H), (0, 0, 1), deck + launcher + sled + winch + box))
    for x, y in W.bracket_deck_holes(P):
        out.append((f"gear stand x {x:g}", (x, y, dz + W.BR_FOOT_T - 5.0), (0, 0, 1), deck + launcher + sled + winch + box + ["winch_bracket"]))
    for x, y in MO.DECK_SCREWS:
        out.append((f"motor foot x {x:g}", (x, y, dz + 3.0), (0, 0, 1), allp))
    Q = W.idx_place(P)
    q = tf.apply(Q, np.array([[0, 0, 0], [D.SW_XC, D.SW_B / 2, 9.6]], float))
    out.append(("third lever, foot", tuple(q[0]), tuple(-Q[:3, 1]), allp + ["winch_sw_index", "base_jetson"]))
    return out


def reach(solids, at, out, there, r=2.8, L=110.0):
    """Free length (mm) above a screw's head for a straight driver of radius r, and what ends it."""
    import launch_d54 as D
    M = tf.mul(tf.T(*at), D._z_to(np.asarray(out, float)))
    c = prim.place(prim.cyl(r, L - 0.4, z=0.4), M)
    best = (L, "")
    ax = np.asarray(M)[:3, 2]
    for n in there:
        x = c ^ solids[n]
        if x.volume() > 0.3:
            v = np.asarray(prim.mesh_of(x)[0], float)
            h = float(((v - np.asarray(at)) @ ax).min())
            if h < best[0]:
                best = (h, n)
    return best


def main():
    from tools.params import load_params
    from tools.assembly import Assembly
    P = load_params()
    asm = Assembly.load(P)
    W = asm.world({})
    sol = {n: prim.place(p.solid, W[n]) for n, p in asm.parts.items() if "spring" not in n and "launch_line" not in n and n != "launch_dart"}
    rep, bad = [], 0
    only = [a for a in sys.argv[1:] if a.startswith("only=")]
    for name, mv, there, path, step in [] if "screws" in sys.argv else moves(P):
        if only and only[0][5:] not in name:
            continue
        m = _match(sol, mv)
        t = [n for n in _match(sol, there) if n not in m]
        r = play(sol, m, t, path, step)
        # what the finished place itself allows (sliding fits drawn tight) is not in the way
        rest = {(a, b): v for v, a, b, _, _ in play(sol, m, t, [], step)}
        r = [q for q in r if q[0] > rest.get((q[1], q[2]), 0.0) + LIMIT]
        print(("  ok   " if not r else "  BLOCKED ") + name)
        for v, a, b, i, bb in r[:8]:
            print(f"        {a} hits {b}: {v:.1f} mm3 at position {i}, {bb}")
        rep.append(dict(move=name, ok=not r, hits=[dict(a=a, b=b, mm3=round(v, 1), at=i, box=bb) for v, a, b, i, bb in r]))
        bad += bool(r)
    for name, at, d, there in [] if only else screws(P, W):
        L, by = reach(sol, at, d, _match(sol, there))
        ok = L >= MIN_DRIVER
        print(("  ok   " if ok else "  BLOCKED ") + f"screw {name}: {L:.0f} mm free" + (f" (then {by})" if by else ""))
        rep.append(dict(move="screw " + name, ok=ok, free_mm=round(L, 1), then=by))
        bad += not ok
    outs = [a for a in sys.argv[1:] if not a.startswith("only=") and a != "screws"]
    if outs:
        json.dump(rep, open(os.path.join(outs[0], "build_order.json"), "w"), indent=1)
    print("BUILD ORDER " + ("OK" if not bad else f"BLOCKED at {bad} moves"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
