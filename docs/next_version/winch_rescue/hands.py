"""The hand winch, foot, short crank and test cart in the hands: what fails first at 5 kg and at the pencil's 3 kg, solid and at 15 %, fits, a drop from the table.
    python3 docs/next_version/winch_rescue/hands.py > docs/next_version/winch_rescue/hands.txt
CALCULATED. GUESSED: PLA breaks at 25 MPa across the layers, 50 along (sums.py uses 15 and 40, allowed), E 2800; 15 %: only 4 walls = 1.7 mm carry; hold of a screw 300 N."""
import math

import sums as S

G, X, A, E, WALL = 9.81, 25.0, 50.0, 2800.0, 1.7
hol = lambda d: 1 - max(0.0, (d - 2 * WALL) / d) ** 4                         # round bar of thickness d, share of its strength with 4 walls only


def rows(kg, m=5.0):
    F = kg * G
    d = {n: (s, a) for n, s, a in S.stresses(F, S.r_pack(m))}
    g = lambda k: next(v[0] for n, v in d.items() if n.startswith(k))
    one = F * 47.5 / 28.0                                                     # locked wheel: force at its pin when ONE wheel holds the pull
    hand = F * S.r_pack(m) / 60.0
    return [("pencil, load laid on slowly (only for a pause)", g("pencil"), 40.0, 1.0), ("collar's teeth, root", g("collar's teeth, root"), X, 1.0), ("shaft", g("shaft"), X, hol(19.8)),
            ("crank's arm beside the hub", g("short crank, arm beside"), A, 0.55), ("crank's handle at its root", hand * 24.0 / (math.pi * 17 ** 3 / 32 * (1 - (7 / 17) ** 4)), X, 1.0),
            ("2 screws winch to foot (N)", g("each of the 2"), 300.0, 1.0), ("deck round the foot's 4 screws", g("each of the 4"), A, 1.0),
            ("cart's locking pin, ONE wheel locked", one * 5.8 / (8.0 ** 3 / 6), A, 0.8), ("cart's axle, 3.5 kg and the pull down", (3.5 * G / 4 + F * 47 / 196 / 2) * 8.8 / 110.0, A, 0.75),
            ("wheel's rim between two spokes, jerk of 3", 29.1 * 3.5 / 5, A, 1.0)]


if __name__ == "__main__":
    for kg in (5, 3):
        print(f"AT {kg} KG ON THE SCALE, 5 m on the drum                    stress    breaks at   times, solid   times, 15 %")
        for n, s, a, q in sorted(rows(kg), key=lambda r: r[2] / r[1]):
            print(f"  {n:<48} {s:6.1f}   {a:6.0f}      {a / s:6.1f}        {a / s * q:6.1f}")
    print("\nTHE LINE ON THE DRUM: it goes into a 2 mm hole with a sharp edge. What is left of 5 kg there after n turns round the drum (slippery line on plastic 0.10, GUESSED 0.08 to 0.15)")
    print("  " + ", ".join(f"{n} turns {5 * math.exp(-0.10 * 2 * math.pi * n):.1f} kg ({5 * math.exp(-0.15 * 2 * math.pi * n):.1f} to {5 * math.exp(-0.08 * 2 * math.pi * n):.1f})" for n in (0, 1, 3, 5)))
    print(f"  one turn on the empty drum is {2 * math.pi * 20.5 / 10:.0f} cm")
    print("\nPLAY LEFT A SIDE, mm (drawn / printer off by 0.2 / by 0.3)")
    for n, f in (("shaft in the two walls", .25), ("drum on the shaft", .30), ("round bearing plate in the big wall", .20), ("collar's thread, sides / top", .30), ("long crank on the winch's shaft", .30), ("long crank on the launcher's end or its extension", .20), ("short crank on the winch's shaft (was 0.30)", .35), ("cart: axle in the deck's ears", .15), ("cart: wheel on its axle", .35), ("cart: locking pin", .35)):
        print(f"  {n:<48} {f:.2f} / {f - .2:5.2f} / {f - .3:5.2f}" + ("   sticks already at 0.2" if f - .2 < .03 else "   sticks at 0.3" if f - .3 < .03 else ""))
    print("\nFALLS FROM A TABLE, 75 cm, on stone")
    W, L = math.pi * 17 ** 3 / 32 * (1 - (7 / 17) ** 4), 36.0
    Fh = X * W / L
    U = Fh ** 2 * L ** 3 / (6 * E * W * 8.5) / 1000
    r = A * 14 * 2.6 ** 2 / 6
    print(f"  the crank's handle breaks at {Fh:.0f} N on its end, that is {U:.2f} J")
    for n, g in (("crank alone", 31), ("drum alone", 40), ("winch with foot and crank", 330), ("cart empty", 300), ("cart with the winch and 3 kg of sand", 3500)):
        print(f"  {n:<38} {g / 1000 * G * .75:5.2f} J")
    print(f"  a wheel's rim between two spokes breaks at about {r * 8 / 50:.0f} N")
