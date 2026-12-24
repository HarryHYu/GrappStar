"""Play after print errors, how crooked it may stand, wire.  python plays.py > plays.txt
u = what the printer takes away on each side of a gap (both parts together), mm."""
import math

import build as B
import numpy as np
import trimesh

P, v = B.P, B.v
ROT = lambda m, deg, z, ax=(0, 1, 0): (lambda k: (k.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), ax, (0, 0, z))), k)[1])(m.copy())


def nut(play):
    """only the nut, with this play in place of FITR"""
    z = P.B0
    return P.cut(P.cyl(P.RO + 4.2, z, z + P.NUT), P.ridge(z - 3.0, z + P.NUT + 8, P.RR + play, P.RO + play, 1.5, play - 0.05))


def bar():
    z = P.C0
    return P.ridge(z + P.O_TH, z + P.O_COL, P.RR, P.RO, 1.5)


def crooked(play, d=55.0):
    """largest tilt of the spindle in its nut, degrees, before 1 mm3 is cut"""
    if play <= 0.02:
        return 0.0
    n, s, best = nut(play), P.up(B.C.rz(bar(), d / P.PITCH * 360), d), 0.0
    for a in np.arange(0.2, 4.01, 0.2):
        if v(ROT(s, a, P.B0 + P.NUT / 2), n) > 1.0:
            break
        best = a
    return best


if __name__ == "__main__":
    fits = [("spindle in the nut", P.FITR), ("T head in its slot, sideways", 0.25), ("T head in its slot, lengthways", 0.30), ("drum on its journal", 0.25), ("journal in the motor box", 0.25), ("motor's shaft in the spindle", 0.25), ("motor in its box", 0.20),
            ("motor box in the tower", 0.35), ("base blocks in the tower", 0.25), ("roller on its screw", P.FREE - 1.5)]
    us = (0.1, 0.2, 0.3, 0.4)
    print("PLAY LEFT ON EACH SIDE, mm, when the printer takes u from the gap (drawn " + "/ u = " + " / ".join(map(str, us)) + ").  JAMS below 0.05")
    for n, f in fits:
        print(f"  {n:<34} {f:.2f}   " + "  ".join(f"{f - u:5.2f}{' JAMS' if f - u < 0.049 else '     '}" for u in us))
    print("\nHOW CROOKED may the spindle stand in the nut (shapes): " + ", ".join(f"play {q:.2f}: {crooked(q):.1f} deg" for q in (0.05, 0.1, 0.2, 0.3, 0.45, 0.6)))
    print(f"tower's holes for the base: {P.FREE - 1.5:.1f} mm of play on 17.5 mm: up to {math.degrees(2 * (P.FREE - 1.5) / 17.5):.1f} deg; its feet stand {P.T0 - P.B0 - P.BT:.1f} mm above the plate on 36 mm: {math.degrees((P.T0 - P.B0 - P.BT) / 36):.1f} deg")
    h = P.C0 + P.O_FL + P.WAY - P.B0 - P.NUT / 2
    print(f"tower 1 deg crooked: motor box {h:.0f} mm above the nut is {h * math.tan(math.radians(1)):.1f} mm beside its place")
    print("\nLOAD when the rover (3 kg and machine 0.45) at 0.3 m/s is stopped by the screw in the ground")
    I = math.pi / 4 * (P.RR ** 4 - 5.5 ** 4)
    k = 3 * 3000 * I / 112 ** 3
    E = 0.5 * 3.45 * 0.3 ** 2 * 1000
    print(f"  spindle alone as the spring, {k:.0f} N/mm: {math.sqrt(2 * E * k):.0f} N; if soil gives way 2 mm too: {E / 2:.0f} N")
    for n, F in (("ground screw's neck, all the way in (lever 14 mm)", 40 * 54 / 14), ("ground screw's neck, 4 cm out", 40 * 54 / 46), ("spindle at the nut, across the layers", 25 * I / P.RR / 112), ("wheels slip (friction 0.5)", 0.5 * 3.45 * 9.81), ("tower screws at the rover, 600 N each, 13 mm apart", 2 * 600 * 13 / 150)):
        print(f"  {n:<52} gives way at {F:.0f} N")
    m, H = 0.15, 0.30
    e = m * 9.81 * H * 1.5
    print(f"FALLS OVER: motor box, motor and spindle {m * 1000:.0f} g, {H * 100:.0f} cm above the turning point, {e:.2f} J; stopped in 3 mm: {e / 0.003:.0f} N at the top, {e / 0.003 * 0.18 * 1000 / 13 / 2:.0f} N on each upper screw at the rover (holds about 600 GUESSED); with one more pair 40 mm higher {e / 0.003 * 0.16 * 1000 / 53 / 2:.0f} N")
