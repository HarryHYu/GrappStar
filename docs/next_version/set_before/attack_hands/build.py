"""Puts the machine of ../machine together part by part: every part, screw, screwdriver and soldering iron along a straight way.  python build.py
mm. A step goes when nothing already built is cut by more than TOL mm3 on the whole way."""
import math
import os
import sys

import numpy as np
import trimesh

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "machine"))
sys.dont_write_bytecode = True
np.seterr(all="ignore")
import check as C                                                # noqa: E402
import parts as P                                                # noqa: E402

TOL = 0.5
SCREW_L = 8.0


def v(a, b):
    return C.v(a, b)


def moved(m, t):
    m = m.copy()
    m.apply_translation(t)
    return m


def sweep(part, way, built, far=160.0, step=4.0):
    """part comes from way*far to its place. Returns {name: (largest overlap mm3, at which distance)}"""
    way = np.array(way, float) / np.linalg.norm(way)
    bad = {}
    for s in [*np.arange(0, min(12.0, far + 0.05), 1.0), *np.arange(12, far + 0.1, step), far]:
        q = moved(part, way * s)
        for n, b in built.items():
            o = v(q, b)
            if o > max(TOL, bad.get(n, (0,))[0]):
                bad[n] = (round(o, 1), round(float(s)))
    return bad


def tool(at, out, kind="driver"):
    """What stands on the screw head at 'at', pointing along 'out' away from it: a hex key or screwdriver (blade 4 mm thick, 60 long, handle 20 mm thick),
    a short key (only 20 mm of blade, no handle: an L key), or a soldering iron (7 mm thick, 60 long)"""
    a, o = np.array(at, float), np.array(out, float) / np.linalg.norm(out)
    if kind == "driver":
        return trimesh.util.concatenate([P.hole(2.0, a + o * 0.3, a + o * 60), P.hole(10.0, a + o * 60, a + o * 140)])
    if kind == "L key":
        return P.hole(1.6, a + o * 0.3, a + o * 20)
    return trimesh.util.concatenate([P.hole(2.2, a + o * 0.3, a + o * 12), P.hole(3.5, a + o * 12, a + o * 70), P.hole(8.0, a + o * 70, a + o * 140)])


def screw_goes(at, out, built, kind="driver"):
    """at = under side of the head. The screw comes along out, then the tool stays on it."""
    a, o = np.array(at, float), np.array(out, float) / np.linalg.norm(out)
    s = trimesh.util.concatenate([P.hole(2.75, a + o * 0.05, a + o * 3), P.hole(1.2, a - o * 7.9, a + o * 0.1)])
    r = {("screw", n): x for n, x in sweep(s, o, built, far=150.0).items()}
    t = tool(a + o * 3, o, kind)
    r.update({(kind, n): round(v(t, b), 1) for n, b in built.items() if v(t, b) > TOL})
    return r


def main():
    G, SP, DR, B, T, CA, L, FI, M = P.ground(), P.spindle(), P.drum(), P.base(), P.tower(), P.carriage(), P.lid(), P.finger(), P.motor()
    RA, RB = P.rollers()
    d = P.WAY + P.LIFT
    up = lambda m, q=d: P.up(m, q)
    y = P.U_IN + P.UT
    rows = []

    def say(n, r):
        rows.append((n, r))
        print(("goes      " if not r else "NOT       ") + n, r or "")
    zc = P.C0 + P.O_COL + P.COL / 2 - 1
    for s, dz in ((1, 3.4), (-1, -3.4)):
        say("iron: insert in the spindle's collar", {n: round(v(tool((s * 12.7, 0, zc + dz), (s, 0, 0), "iron"), b), 1) for n, b in dict(spindle=SP).items() if v(tool((s * 12.7, 0, zc + dz), (s, 0, 0), "iron"), b) > TOL})
    irons = [("base, side block", (x, s * (P.U_IN - .25), P.B0 + P.BT + 6), (0, s, 0), B) for s in (-1, 1) for x in (-7.5, 10)]
    irons += [("base, lower roller", (P.RBX + 4, 5.2, P.RBZ + 3), (0, -1, 0), B), ("tower, upper roller", (P.RAX, 3.4, P.DLINE - 6), (0, -1, 0), T), ("motor box, finger", (-13, 0, P.C0 + P.O_FL + 3.4), (-1, 0, 0), CA)]
    for n, a, o, b in irons:
        q = v(tool(a, o, "iron"), b)
        say("iron: insert in the " + n, {"itself": round(q, 1)} if q > TOL else {})
    say("drum on the spindle, from above", sweep(DR, (0, 0, 1), dict(spindle=SP)))
    say("motor box over the journal, from above", sweep(CA, (0, 0, 1), dict(spindle=SP, drum=DR)))
    say("motor from above", sweep(M, (0, 0, 1), dict(spindle=SP, drum=DR, box=CA)))
    unit = dict(spindle=SP, drum=DR, box=CA, motor=M)
    for s, dz in ((1, 3.4), (-1, -3.4)):
        say(f"shaft screw {'+' if s > 0 else '-'}", screw_goes((s * 9.4, 0, zc + dz), (s, 0, 0), {k: m for k, m in unit.items() if k != "motor"}))
    say("lid from above", sweep(L, (0, 0, 1), unit))
    unit["lid"] = L
    for p in P.LID:
        say("lid screw", screw_goes((*p, P.C0 + P.O_MF + P.K.MB[2] + 3.2), (0, 0, 1), unit))
    say("finger from the front", sweep(FI, (-1, 0, 0), unit))
    unit["finger"] = FI
    say("finger screw", screw_goes((-16.2, 0, P.C0 + P.O_FL + 3.4), (-1, 0, 0), {k: m for k, m in unit.items() if k != "finger"}))
    U = {k: up(m) for k, m in unit.items()}
    HM = up(C.heads()[1])
    whole = trimesh.util.concatenate([*U.values(), HM])
    for z, side in ((P.T0 + 14, -1), (P.T0 + 27, -1), (P.T0 + 14, 1), (P.T0 + 27, 1)):
        say(f"tower to the rover, screw z {z - P.T0:.0f} side {side:+d}, tower EMPTY", screw_goes((P.U_X1, side * 14.5, z), (-1, 0, 0), dict(tower=T)))
    full = {**U, "tower": T, "base": B}
    r = {}
    for k, m in {**U, "heads": HM}.items():
        q = sweep(m, (0, 0, 1), dict(tower=T), far=240.0, step=6.0)
        r.update({(k, n): x for n, x in q.items()})
    say("whole unit into the tower, from above", r)
    say("base from below (spindle turned by hand)", sweep(B, (0, 0, -1), dict(tower=T), far=60))
    for s in (-1, 1):
        for x in (-7.5, 10):
            say("base screw", screw_goes((x, s * y, P.B0 + P.BT + 6), (0, s, 0), full))
    for side in (-1, 1):
        for z in (14, 27):
            say(f"REPAIR: rover screw z {z} side {side:+d} when all is built", screw_goes((P.U_X1, side * 14.5, P.T0 + z), (-1, 0, 0), full, "L key" if False else "driver"))
    say("upper roller from the side", sweep(RA, (0, -1, 0), full))
    say("upper roller's screw", screw_goes((P.RAX, 3.3 - P.RL_W, P.DLINE - 6), (0, -1, 0), full))
    say("lower roller, along its axis", sweep(RB, (0, -1, 0), full))
    say("lower roller, from above then sideways", {**sweep(moved(RB, (0, -P.SCREWROOM if hasattr(P, 'SCREWROOM') else -6, 0)), (0, 0, 1), full), **sweep(RB, (0, -1, 0), full, far=6)})
    a = (P.RBX + 4, 5.1 - P.RL_W, P.RBZ + 3)
    say("lower roller's screw, screwdriver", screw_goes(a, (0, -1, 0), full))
    say("lower roller's screw, short L key", {k: x for k, x in screw_goes(a, (0, -1, 0), full, "L key").items() if k[0] == "L key"})
    for s in (-1, 1):
        say("peg of the rubber band", screw_goes((4, s * (y + 3), P.T1 - 6), (0, s, 0), full))
    k = P.WAY - 16
    ang = k / P.PITCH * 360
    sp, g = C.rz(SP, ang, k), C.rz(G, ang, k)
    w = np.array([math.sin(math.radians(ang)), -math.cos(math.radians(ang)), 0])
    say("ground screw into the slot, two turns down", sweep(g, w, dict(spindle=sp, base=B, tower=T), far=120))
    # repair of the motor without taking the tower apart
    for q in (0.0, 30.0, 60.0, P.WAY):
        for s, dz in ((1, 3.4), (-1, -3.4)):
            o = {n: P.up(m, q) for n, m in unit.items() if n not in ("spindle", "motor")}
            turn = 180.0 if s > 0 else 0.0
            sp = C.rz(SP, turn, q)
            say(f"REPAIR: shaft screw {s:+d} from the front, spindle {q:.0f} up", screw_goes((-9.4, 0, zc + dz + q), (-1, 0, 0), {**o, "spindle": sp, "tower": T, "base": B, "roller_up": RA, "roller_low": RB}))
    say("REPAIR: motor out upward, lid off", sweep(up(M), (0, 0, 1), {**{n: m for n, m in full.items() if n not in ("motor", "lid")}}))
    for p in P.LID:
        say("REPAIR: lid screw in the tower", screw_goes((*p, P.C0 + P.O_MF + P.K.MB[2] + 3.2 + d), (0, 0, 1), full))
    return rows


if __name__ == "__main__":
    main()
