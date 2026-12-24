#!/usr/bin/env python3
"""A pull gauge without a luggage scale: which home-made one, and how good is it? python3 stick_scale.py
All CALCULATED, nothing was built. Wood differs a lot, that is why the student marks his own stick with bottles."""
import math
import random

G = 9.81
E_WOOD = (8000, 14000)          # N/mm2 along the grain, pine to beech, dry (usual book range, GUESSED for this stick)
BREAK = (55, 110)               # N/mm2 bending strength of a stick with straight grain; a knot can halve it


def bend(d, span, kg, e, back=None):
    """round stick, thickness d, cord in the middle, held at both ends. back: the cords of the triangle meet this far behind.
    Returns (bend in the middle mm, stress N/mm2)."""
    f, i, w = kg * G, math.pi * d ** 4 / 64, math.pi * d ** 3 / 32
    y = f * span ** 3 / (48 * e * i)
    push = f / 2 * (span / 2) / back if back else 0            # the triangle also squeezes the stick lengthwise
    y /= 1 - push / (math.pi ** 2 * e * i / span ** 2)
    return y, (f * span / 4 + push * y) / w


STICKS = ((20, 700, 15), (22, 900, 15), (25, 1000, 15), (28, 1300, 15), (10, 500, 3), (12, 700, 3))


def errors(kg, per, n=20000, seed=1):
    """how wrong is one reading at kg, 95 of 100 readings, in kg: the stick was marked with bottles before. per: mm of bend for each kg"""
    r = random.Random(seed); out = []
    for _ in range(n):
        read = r.gauss(0, .4) / per + r.gauss(0, .4) / per     # reading the paper rider and drawing the marks, 0.4 mm each
        wood = kg * r.gauss(0, .025)                           # wood gives a little more when pulled slowly, wetter, twice
        bottles = kg * r.gauss(0, .01)                         # bottles weighed on the kitchen scale
        slant = kg * (r.uniform(.97, 1.0) - .985)              # cord not quite square to the stick; marked on two tables, pulled with the triangle
        zero = r.uniform(-.1, .1) * min(1, kg / 5)             # own weight of the stick: hangs when it is marked, lies when it pulls
        out.append(read + wood + bottles + slant + zero)
    out.sort(key=abs)
    return abs(out[int(.95 * n)])


def rope(mu, deg): return math.exp(mu * math.radians(deg))


def main():
    print("other ways, for 15 kg at the ground")
    for name, deg in (("cord over one round edge, 90 degrees", 90), ("low round post, then over a branch, 180 degrees", 180)):
        a, b = rope(.1, deg), rope(.35, deg)
        print(f"  {name}: the bucket must weigh {15*a:.0f} to {15*b:.0f} kg (rubbing 0.10 to 0.35), so {100*(a-1):.0f} to {100*(b-1):.0f} % wrong, and the bucket falls when it lets go")
    print(f"  lever 1 to 4 on the kitchen scale (5 kg): 15 kg give {15/4:.2f} kg; arm lengths 100 and 400 mm, 2 mm wrong each: {100*(2/100+2/400):.1f} %; its foot must hold {15*3/4:.0f} kg sideways, 1 cm of way turns it {math.degrees(math.atan(10/100)):.0f} degrees")
    print("stick, thick mm, length mm, kg | bend at full pull, soft to stiff wood | stress | safety against breaking, poor to good wood")
    for d, s, k in STICKS:
        y0, y1 = (bend(d, s, k, e, s)[0] for e in E_WOOD); st = bend(d, s, k, E_WOOD[0], s)[1]
        print(f"  {d:2d} {s:5d} {k:3d} | {y0:4.1f} to {y1:4.1f} mm | {st:.0f} N/mm2 | {BREAK[0]/st:.1f} to {BREAK[1]/st:.1f}")
    print("the loops are moved until 5 kg bend the thick stick 7 to 9 mm, 1 kg the thin one 5 to 7 mm. One reading is then right, 95 of 100 times, to")
    print("  " + ", ".join(f"{errors(k, p):.1f} kg at {k} kg" for k, p in ((15, 1.6), (10, 1.6), (5, 1.6), (3, 6), (1, 6), (.5, 6))))
    y = bend(25, 1000, 15, 11000, 1000)[0]
    print(f"energy in the bent stick at 15 kg: {15*G*y/2000:.1f} J")
    print("the triangle as deep as the stick is long changes the bend by", f"{100*(bend(25,1000,15,11000,1000)[0]/bend(25,1000,15,11000)[0]-1):.1f} %, small enough to mark it on two tables")


if __name__ == "__main__":
    main()
