"""Garden pieces, drill stand and 10 cm screw in the hands of a student: where does each one break first, does the hole or the cord suffer, does it fit.
    kedge/.venv/bin/python docs/next_version/anchor_tests/hands/hands.py > hands.txt
CALCULATED from the real shapes. GUESSED: PLA breaks at 25 MPa across the layers, 50 along; soil pushes evenly (earth) or more with depth (sand)."""
import math
import os
import sys

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(H, "../../../.."))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(H, ".."), os.path.join(H, "../../drill_bite/guide"), os.path.join(R, "kedge")]
import pieces as Q                                                # noqa: E402

G, ACROSS, ALONG = 9.81, 25.0, 50.0
STOP = dict(thick_stick=15, long_screw=15, middle_stick=15, wide_screw=15, thin_stick=5, dart_drill=5)
BODY, EARTH = {}, {}
E_PLA, E_NAIL = 2.8e3, 2.0e5


def section(cs):
    """area, smallest I about its own middle, largest distance from the middle, second moment for turning"""
    A = Sx = Sy = Ix = Iy = Ixy = 0.0
    P = cs.to_polygons()
    for p in P:
        x, y = p[:, 0], p[:, 1]
        x1, y1 = np.roll(x, -1), np.roll(y, -1)
        c = x * y1 - x1 * y
        A += c.sum() / 2
        Sx += ((y + y1) * c).sum() / 6
        Sy += ((x + x1) * c).sum() / 6
        Ix += ((y * y + y * y1 + y1 * y1) * c).sum() / 12
        Iy += ((x * x + x * x1 + x1 * x1) * c).sum() / 12
        Ixy += ((x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y) * c).sum() / 24
    mx, my = Sy / A, Sx / A
    Ix, Iy, Ixy = Ix - A * my * my, Iy - A * mx * mx, Ixy - A * mx * my
    lo = (Ix + Iy) / 2 - math.hypot((Ix - Iy) / 2, Ixy)
    r = max(np.hypot(p[:, 0] - mx, p[:, 1] - my).max() for p in P)
    return A, lo, r, Ix + Iy


def moments(L, e, kind, wide=lambda z: 1.0):
    """bending (for a pull of 1 N, e above the ground) against depth, short stiff stick that turns in the soil"""
    dz = L / 2000
    z = (np.arange(2000) + 0.5) * dz                                         # the point is narrow: the soil presses less there
    w = (np.ones_like(z) if kind == "earth" else z) * np.array([wide(q) for q in z])
    lo, hi = L / 2, L
    for _ in range(60):
        a = (lo + hi) / 2
        s = np.where(z < a, 1.0, -1.0) * w
        lo, hi = (a, hi) if (s * (z + e)).sum() < 0 else (lo, a)
    p = s / (s.sum() * dz)
    shear = 1 - np.cumsum(p) * dz
    return z, np.maximum(e + np.cumsum(shear) * dz, 0)


def upright(n, s, hollow=False):
    kg = STOP[n]
    F, L, e = kg * G, Q.UP[n]["deep"], Q.GROUND - Q.CORD
    worst = []
    for kind in ("earth", "sand"):
        z, m = moments(L, e, kind, Q.outline(n))
        for zi, mi in zip(z[::40], m[::40]):
            if zi > L - 6:
                continue
            cs = s.slice(Q.GROUND + zi)
            if hollow:
                cs = cs - cs.offset(-1.7, Q.m3.JoinType.Round, 2, 32)
            A, I, r, J = section(cs)
            core = Q.core(n)(zi)
            M = F * mi
            nail = 0.0
            if n == "dart_drill" and Q.GROUND + zi < Q.NAIL[1]:
                In = math.pi * 3 ** 4 / 64
                nail = E_NAIL * In / (E_NAIL * In + E_PLA * I)
            worst.append((M * (1 - nail) * core / min(I, math.pi * (core ** 4 - (max(core - 1.7, 0) ** 4 if hollow else 0)) / 4) * (1.3 if "c0" in Q.UP[n] else 1.0), zi, kind, M * nail * 1.5 / (math.pi * 3 ** 4 / 64) if nail else 0))
    a = max(worst)
    EARTH[n] = max(w for w in worst if w[2] == "earth")[0]
    BODY[n] = max(w for w in worst if w[1] < L - Q.UP[n]["point"])
    neck = min(section(s.slice(q))[1] / section(s.slice(q))[2] for q in np.arange(Q.GROUND - 6.5, Q.GROUND - 0.5, 0.5))
    return a, F * e / neck, max(w[3] for w in worst)


def turn(s, lo, hi):
    """N m at which the piece twists off (15 MPa between the layers), weakest place"""
    b = (99.0, 0)
    for q in np.arange(lo, hi, 1.0):
        cs = s.slice(q)
        A, I, r, J = section(cs)
        rc = math.sqrt(A / math.pi)
        b = min(b, (15.0 * min(J, math.pi * rc ** 4 / 2) / max(rc, 0.1) / 1000, q))
    return b


def main():
    p = print
    P = Q.make()
    p("1. UPRIGHT PIECES at their stop weight, cord 5 mm above the ground")
    for n in STOP:
        (s, z, k, _), neck, nail = upright(n, P[n])
        (sh, zh, kh, _), _, _ = upright(n, P[n], True)
        upright(n, P[n])
        p(f"   {n:<13} in earth {ACROSS / EARTH[n]:4.1f} times; worst: {STOP[n]:>2} kg: {s:4.1f} MPa at {z:2.0f} mm under the ground ({k}), {ACROSS / s:3.1f} times to break = {STOP[n] * ACROSS / s:3.0f} kg; groove of the cord {neck:4.1f} MPa; 15 % grid, only the walls: {sh:4.1f} MPa, {ACROSS / sh:3.1f} times" + (f"; nail {nail:.0f} MPa" if nail else ""))
    s = P["dart_drill"]
    b = upright("dart_drill", s) and BODY["dart_drill"]
    p(f"   dart_drill, 5 kg, without its thin last 14 mm: {b[0]:.1f} MPa at {b[1]:.0f} mm, {ACROSS / b[0]:.1f} times. The weak place is just under the end of the nail, and the point below it")
    old = STOP["dart_drill"]
    STOP["dart_drill"] = 1.5
    E = globals()["E_NAIL"]
    globals()["E_NAIL"] = 0.0
    (q, z, k, _), _, _ = upright("dart_drill", s)
    p(f"   dart_drill without the nail, 1.5 kg: {q:.1f} MPa at {z:.0f} mm, breaks at {1.5 * ACROSS / q:.1f} kg")
    globals()["E_NAIL"] = E
    STOP["dart_drill"] = old
    F = 15 * G
    p("2. PLATE AND PLOUGHS at 15 kg")
    a = Q.PLATE["side"]
    M = F / 2 * a / 4
    W = (a - 2 * Q.PLATE["hole"]) * Q.PLATE["t"] ** 2 / 6
    p(f"   plate: bends across the two holes {M / W:.0f} MPa, times 2.5 at the hole's edge {2.5 * M / W:.0f} of {ALONG:.0f} (along the layers): {ALONG / (2.5 * M / W):.1f} times")
    t, (u, h), r = Q.PL["fin"], Q.PL["tow"], Q.PL["hole"] / 2
    net = 2 * (7 - r * math.sqrt(2)) * t
    foot = 47.0
    for n, ok in (("flat plough", ALONG), ("folded plough", ACROSS)):
        p(f"   {n}: arm's eye {3 * F / net:.0f} MPa with the notch, {ok / (3 * F / net):.1f} times; foot of the arm {F * h / (t * foot ** 2 / 6):.0f} MPa; pulled 20 degrees to the side: {F * math.sin(math.radians(20)) * h / (foot * t ** 2 / 6) + F * h / (t * foot ** 2 / 6):.0f} MPa of {ACROSS:.0f} (across the layers of the flat one), {ACROSS / (F * math.sin(math.radians(20)) * h / (foot * t ** 2 / 6) + F * h / (t * foot ** 2 / 6)):.1f} times")
    p("3. TURNING. A screwdriver 8 mm goes ACROSS through the head (hole 9 mm), it is a lever: no slot that could round off")
    for n in ("long_screw", "wide_screw", "dart_drill"):
        w, d, c = Q.UP[n]["w"], Q.UP[n]["deep"], Q.UP[n]["c0"]
        for soil, tau in (("dug bed", 0.005), ("settled soil", 0.015), ("lawn", 0.040)):
            need = tau * math.pi * w * d * w / 2 / 1000
            T, q = turn(P[n], Q.GROUND - 6, Q.GROUND + d - 16)
            p(f"   {n:<11} {soil:<13} needs up to {need:4.2f} N m (stickiness {1000 * tau:.0f} kPa GUESSED); two hands 5 cm from the middle: {need / 0.1:3.0f} N each; twists off at {T:.1f} N m, {q - Q.GROUND:.0f} mm under the ground")
    for T in (0.25, 1.0, 3.0):
        f = T * 1000 / (2 * 8.0)
        p(f"   at {T} N m the screwdriver presses the hole's two ends with {f:.0f} N: {f / (6.0 * 3.0):.1f} MPa of 50")
    p("   THE 10 cm SCREW of set_before (core 8.4, flat side), six sided head 7.4 in the handle:")
    for T in (0.13, 0.25):
        arm = 7.4 / math.sqrt(3) - 0.9
        f = T * 1000 / 6 / arm
        J = 0.208 * 7.4 ** 3
        p(f"   {T} N m: each corner {f:.0f} N on a strip 15 x 0.8 mm: {f / 12:.1f} MPa of 50; head twisted {T * 1000 / J:.1f} MPa; if the handle is 0.4 loose and touches only 2 corners: {3 * f / 12:.1f} MPa")
    p("4. THE CORD, 1 mm Dyneema, breaks at about 100 kg new (GUESSED from the packet, 70 to 120)")
    for n, legs, corner in (("groove of the sticks", 2, 10.0), ("two holes of the plate, printed edge", 2, 0.3), ("eye of the plough", 2, 0.4)):
        for kg in (5, 15):
            T = kg * G / legs
            p(f"   {n:<38} {kg:>2} kg: {T:3.0f} N a side, round a corner of {corner} mm it presses the PLA with {T / 0.8 / max(corner, 0.5):4.0f} MPa" + ("  -> the plastic gives way and rounds itself, a dent of about half a mm" if T / 0.8 / max(corner, .5) > ALONG else ""))
    stand()


def stand():
    p = print
    import guide_cad as C
    p("5. DRILL STAND")
    S, Rr, D = C.stand(), C.rod(), C.drill("R")
    z = C.HUB_BACK - 34
    pocket = D.slice(z)

    def room(a):
        c, g = Rr.rotate((0, 0, a)).slice(z), 0.0
        while g < 1 and (c.offset(g + .01, Q.m3.JoinType.Round, 2, 48) ^ pocket).area() < .005:
            g += .01
        return g
    p(f"   gap a side: rod in tube {C.P['rt'] - C.P['rod']:.2f} mm; drill's thick end in tube {S.min_gap(D, 5):.2f}; rod's six sided end in the nut pocket {max(room(a) for a in range(60)):.2f}. With 0.2 of print error the six sided end sticks, with 0.3 the thick end too: file them")
    r = C.P["leg"]
    foot = np.array([C.P["foot"], -C.P["pivot"] + 2.5, 0])
    n = math.hypot(foot[0], foot[1])
    lever, high = n - C.P["rt"] - 2.5, 64.0
    W = math.pi * r ** 3 / 4
    lean = math.degrees(math.atan2(lever, high))
    p(f"   leg: {2 * r:.1f} mm thick, stands out {lever:.0f} mm, prints leaning {lean:.0f} degrees; bends at its root and breaks at {ACROSS * W / lever / G:.1f} kg on ONE foot (25 MPa); 8.4 mm thick: {ACROSS * math.pi * 4.2 ** 3 / 4 / lever / G:.1f} kg")
    for kg in (0.17, 0.45, 1.1):
        e = kg * G * 0.13
        p(f"   falls over with {kg} kg: about {e:.2f} J; a leg takes {ACROSS ** 2 / (2 * 2800) * math.pi * r * r * math.hypot(lever, high) / 4 / 1000:.2f} J before it breaks")
    p("   cap: M3 x 8 through a cap of 1.5 to 2 mm: 6 mm left, 5 of them in the insert. Turning right at the cap tightens this screw and loosens the BOTTLE in its cap a little: screw it tight first")


if __name__ == "__main__":
    main()
