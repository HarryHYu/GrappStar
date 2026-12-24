#!/usr/bin/env python3
"""The stick scale checked by a second way: python3 stick_check.py
stick_scale.py uses the formula of the school book for small bends. Here the stick is cut into 400 pieces and bent step by step, as far as it
goes, with the triangle that squeezes it. Then everything that differs between the marking (bottles, two tables) and the pull (hand, garden).
CALCULATED. Numbers for wood, thread and hands are GUESSED ranges. Nobody has built the stick."""
import math
import random

G = 9.81


def big_bend(d, half, kg, e, depth=None, offset=0.0, crooked=0.0, n=200):
    """one half of the stick at a time. Returns the way between the middle and the straight line from loop to loop, mm.
    depth: the triangle's point is so far behind the middle (None: two tables). offset: middle loop so far beside the middle. crooked: bow of the free stick, mm."""
    ei, f, L = e * math.pi * d ** 4 / 64, kg * G, 2 * half
    sides, way = (half + offset, half - offset), []
    for a, b in (sides, sides[::-1]):
        v = f * b / L                                             # share of this end, along the pull
        y_end, x_end = 0.0, a
        for _ in range(60):                                       # the end's place is not known before: again until it stands still
            h = v * x_end / max(depth - y_end, 1.0) if depth else 0.0      # the triangle pulls the end inward
            x = y = 0.0; th = 0.0; ds = a / n; X = Y = 0.0
            for i in range(n):
                y0 = crooked * (((i + .5) / n) ** 2)              # the free stick is already bowed
                m = v * (x_end - x) + h * (y_end + crooked - y - y0)
                th += m / ei * ds; x += math.cos(th) * ds; y += math.sin(th) * ds
            if abs(x - x_end) + abs(y - y_end) < 1e-7: break
            x_end, y_end = x, y
        way.append((y_end, x_end))
    (ya, xa), (yb, xb) = way
    # middle loop beside the middle: the stick turns a little, the straight line is measured where the ruler stands
    return (ya * xb + yb * xa) / (xa + xb)


def thread_push(rub, pull, half):
    """the paper rider rubs with rub newton, the thread is tight with pull newton: so far does the rider hold the thread back, mm"""
    return rub * half / (2 * pull)


def errors(kg, film, quick, check_kg, per=1.6, n=40000, seed=2, half=500):
    """half the width that holds 95 of 100 readings, and the middle error, kg. film: thread read from the film, else a rider pushed by the thread"""
    r, o = random.Random(seed), []
    for _ in range(n):
        bend = kg * per
        rel = r.gauss(0, .01)                                     # the same wood twice, the same pull
        rel += r.gauss(0, .01)                                    # weights of the bottles
        rel -= r.uniform(.005, .02) if quick else r.uniform(.02, .05)       # creep: bottles hang longer than 5 s, so the marks lie too far
        rel += r.uniform(.010, .022)                              # the triangle squeezes the stick, the tables did not
        rel += r.uniform(-.01, .01)                               # rubbing on the edges of the tables
        damp = r.uniform(-.05, .05)                               # wetter or drier wood than on the day of the marks
        limit = 1.0 / (check_kg * per)                            # the morning check finds more than 1 mm
        while abs(damp + r.gauss(0, .4) / (check_kg * per)) > limit: damp = r.uniform(-.05, .05)
        rel += damp
        mm = r.gauss(0, .4) + r.gauss(0, .4) + r.uniform(-.3, .3) # mark, reading, eye or phone not straight above
        if not film: mm += thread_push(r.uniform(.05, .3), r.uniform(2, 5), half) - thread_push(r.uniform(.05, .3), r.uniform(2, 5), half)
        o.append(kg * rel + mm / per)
    mid = sum(o) / n; o = sorted(abs(x) for x in o)
    return o[int(.95 * n)], mid


def main():
    book = lambda d, half, kg, e: kg * G * (2 * half) ** 3 / (48 * e * math.pi * d ** 4 / 64)
    print("1. big bend, step by step, against the school formula (25 mm, loops 50 cm from the middle, 11000 N/mm2)")
    for kg in (2, 5, 10, 15):
        b, t, z = book(25, 500, kg, 11000), big_bend(25, 500, kg, 11000), big_bend(25, 500, kg, 11000, 1000)
        print(f"   {kg:2d} kg: formula {b:.2f}, two tables {t:.2f}, with the triangle {z:.2f} mm: the triangle shows {100*(z/t-1):.1f} % too much")
    z = big_bend(25, 500, 15, 11000, 1000)
    print(f"2. lines not alike: triangle only 60 cm deep {100*(big_bend(25,500,15,11000,600)/z-1):+.1f} %, 150 cm {100*(big_bend(25,500,15,11000,1500)/z-1):+.1f} %; middle loop 2 cm beside the middle {100*(big_bend(25,500,15,11000,1000,20)/z-1):+.1f} %")
    q = big_bend(25, 500, 15, 11000, 1000, 0, 10) / z - 1
    print(f"3. stick 10 mm crooked: {100*q:+.1f} %, if the ruler always points to the hands")
    tape = 2000 * math.pi * 12.65 ** 3 * .3 / (11000 * math.pi * 25 ** 4 / 64)
    print(f"4. tape round the middle: {100*tape:.1f} % stiffer there, the marks are made with it: no error")
    print("5. rider: rubs with 0.05 to 0.3 N, thread tight with 2 to 5 N: it holds the thread back by " + f"{thread_push(.05,5,500):.1f} to {thread_push(.3,2,500):.0f} mm, 1.6 mm are 1 kg")
    a = math.radians(10)
    print(f"6. pull 10 degrees beside: stick and triangle turn by themselves until middle loop, triangle point and cord lie in one line. Held by force: {100*(math.cos(a)-1):.1f} %. Cord rising 10 degrees: the stick shows the pull along the cord, the level part is {100*(math.cos(a)-1):.1f} %, and {100*math.sin(a):.0f} % pull the piece UP")
    print("7. all together, one reading, 95 of 100 within / middle error, kg")
    for name, w in (("page as it was: rider, marks slow, morning check 5 kg", (False, False, 5)), ("only the film instead of the rider", (True, False, 5)), ("new page: film, marks quick, morning check 10 kg", (True, True, 10))):
        print(f"   {name}: " + ", ".join(f"{k} kg: {errors(k, *w)[0]:.1f} / {errors(k, *w)[1]:+.1f}" for k in (5, 10, 15)))
    print("   thin stick, 6 mm for 1 kg, loops 30 cm, film, morning check 2 kg: " + ", ".join(f"{k} kg: {errors(k, True, True, 2, 6, half=300)[0]:.2f}" for k in (.5, 1, 3)))


if __name__ == "__main__":
    main()
