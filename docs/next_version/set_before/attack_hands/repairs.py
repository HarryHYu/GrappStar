"""The repairs I propose for the parts that stay in the new layout, tried in the shapes of 9d52987f.  python repairs.py > repairs.txt"""
import build as B
import numpy as np
import trimesh

P, v = B.P, B.v
Y = P.U_IN + P.UT


def base():
    """tray: a window 20 wide in the side wall in front of the lower roller; the low block lower"""
    z = P.B0 + P.BT
    return P.cut(P.base(), P.box(P.RBX - 6, P.RBX + 14, -P.TYH - 1, -P.TYH + 3, z + 4, z + 40), P.box(P.TX0 - 1, P.TX0 + 15, -9.3, -5.1, z + 4, z + 40))


W_R, L_B = 3.2, 3.5                                              # roller's width, length of the bush it turns on


def roller():
    """3.2 instead of 4.6 wide, bore 2.8 instead of 1.7: turns on the bush"""
    a = [P.cyl(8, 0, .6), P.cyl(8, .59, W_R / 2, r2=7), P.cyl(7, W_R / 2 - .01, W_R - .59, r2=8), P.cyl(8, W_R - .6, W_R)]
    return P.cut(P.add(*a), P.cyl(2.8, -1, 9))


def bush():
    """the screw presses this tube against the insert, not the roller. A boss on the wall would hang in the air in the printer"""
    return P.cut(P.cyl(2.5, 0, L_B), P.cyl(P.FREE, -1, 9))


def washer():
    return P.cut(P.cyl(5.0, 0, .8), P.cyl(P.FREE, -1, 2))


def tower():
    """lips start 50 instead of 22 above the foot (the motor box is never lower than 62), two more rover screws 40 mm higher, a hole for the cable's paperclip at half way"""
    y = P.U_IN
    b = P.cut(P.tower(), *[P.box(P.U_X0 - 1, P.U_X0 + 6, *sorted((s * (y - 5), s * (y - 0.01))), P.T0 + 20, P.T0 + 50) for s in (-1, 1)])
    return P.cut(b, *[P.hole(P.FREE, (10, s * 11, P.T0 + 67), (40, s * 11, P.T0 + 67)) for s in (-1, 1)], P.hole(1.0, (-11, -y + 1, P.T0 + 157), (-11, -y - 9, P.T0 + 157)))


def cable(d):
    """from the lid's hole round the front edge of the -y wall to the paperclip outside at half way; free piece 110 mm, hangs in an arc. d: how far the motor box is up"""
    a = np.array([-3.0, -8.0, P.C0 + P.O_MF + P.K.MB[2] + 5 + d])
    e1, e2 = a + [0, 0, 6], np.array([-19.0, -10.0, a[2] + 6])
    c = np.array([-11.0, -Y - 2.5, P.T0 + 157])
    s = np.array([-19.0, -Y - 2.5, e2[2] + 0.0])
    free = 110.0 - 6 - 16 - np.linalg.norm(s - e2)
    span = np.linalg.norm(c - s)
    sag = np.sqrt(max(free ** 2 - span ** 2, 0)) * 0.6
    t = np.linspace(0, 1, 12)
    arc = [s + (c - s) * q + np.array([-0.35, -0.6, -0.72]) * sag * 4 * q * (1 - q) * 0.62 for q in t]
    pts = [a, e1, e2, s, *arc[1:]]
    return trimesh.util.concatenate([P.hole(1.2, p, q, 10) for p, q in zip(pts, pts[1:]) if np.linalg.norm(p - q) > 0.05]), free - span


if __name__ == "__main__":
    ok = lambda n, r: print(("goes   " if not r else "NOT    ") + n, r or "")
    b, t, ro, x, z = base(), tower(), roller(), P.RBX + 4, P.RBZ + 3
    print("base closed", b.is_watertight, "tower closed", t.is_watertight, "bodies", len(b.split()), len(t.split()))
    ro_y = lambda m, y: P.to_y(m, x, y, z)
    R, BU, W = ro_y(ro, 5.2 - 3.35), ro_y(bush(), 5.2 - L_B), ro_y(washer(), 5.2 - L_B - .8)
    ok("roller on its bush", {n: v(R, m) for n, m in dict(base=b, tower=t, bush=BU, washer=W).items() if v(R, m) > .1})
    side = lambda m, k: {**B.sweep(B.moved(m, (0, -k, 0)), (0, 0, 1), dict(base=b, tower=t)), **B.sweep(m, (0, -1, 0), dict(base=b, tower=t), far=k)}
    stack = P.add(R, BU, W)
    ok("roller, bush and washer on the screw, from above", side(stack, 0.1))
    ok("its screw, screwdriver", B.screw_goes((x, 5.2 - L_B - .8, z), (0, -1, 0), dict(base=b, tower=t, roller=R, washer=W)))
    for s in (-1, 1):
        for h, yy in ((14, 14.5), (27, 14.5), (67, 11)):
            ok(f"rover screw {h} above the foot, side {s:+d}, tower empty", B.screw_goes((P.U_X1, s * yy, P.T0 + h), (-1, 0, 0), dict(tower=t)))
    ok("iron for its insert through the window", {n: v(B.tool((x, 5.2, z), (0, -1, 0), "iron"), m) for n, m in dict(base=b).items() if v(B.tool((x, 5.2, z), (0, -1, 0), "iron"), m) > .5})
    print(f"screw M3 x 8 through washer 0.8 and bush {L_B}: {8 - .8 - L_B:.1f} mm in the insert. Roller loss {100 * 2 ** .5 * .25 * 2.5 / 7:.0f} % instead of 8 %")
    print("motor box: lowest", round(P.C0 + P.O_FL - P.T0, 1), "above the tower's foot; lips from 50")
    DL = dict(carriage=P.carriage(), lid=P.lid(), drum=P.drum(), finger=P.finger(), motor=P.motor())
    RA = P.rollers()[0]
    line = trimesh.util.concatenate([P.hole(1.0, (-6, 5, P.DLINE + 2), (P.RAX, 1, P.DLINE + 2)), P.hole(1.0, (P.RAX - 7, 1, P.DLINE - 6), (P.RBX + 4, 1, P.RBZ + 3))])
    for d in np.linspace(0, P.WAY + P.LIFT, 8):
        c, spare = cable(d)
        r = {n: round(v(c, P.up(m, d)), 1) for n, m in DL.items() if v(c, P.up(m, d)) > 1}
        r.update({n: round(v(c, m), 1) for n, m in dict(tower=t, base=b, upper_roller=RA, line=line).items() if v(c, m) > 1})
        ok(f"cable, motor box {d:.0f} up, {spare:.0f} mm of slack", {**r, **({"too short": round(spare)} if spare < 0 else {})})
