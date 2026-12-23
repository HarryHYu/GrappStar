"""Sums 5 and 6: drilling in, and holding. Own wedge and own balance (closed form plus a search, no linear program).
SI units inside, soil: c Pa, phi deg, g N/m3."""
import math
import random

D, DEPTH, RAKE = 0.016, 0.0465, math.radians(49.75)
L_IN = DEPTH / math.sin(RAKE)
PIV_X, PIV_H, W = 0.050, 0.032, 2.50                      # arm axle: 50 mm behind the nose tip, 32 above the ground
ROPE_H, TAIL, NOSE, CGX = 0.018, 0.158, 0.015, 0.080
SPACE = 0.046
FLANK = 1.0                                               # 1: the upright flanks of the wedge hold by cohesion too; 0: they are cracked open
SOILS = {"settled": ((3e3, 8e3), (27, 33), (14e3, 18e3)), "dug bed": ((1e3, 3e3), (25, 31), (11e3, 14e3)),
         "damp sand": ((.5e3, 2e3), (32, 38), (16e3, 18e3)), "dry sand": ((0, .2e3), (30, 38), (14.5e3, 17e3)),
         "lawn": ((8e3, 18e3), (28, 35), (15e3, 18e3))}


def wedge(z, eta, c, phi, g, width, fan=True):
    """Push needed to shove a wedge of soil up and out, push pointing eta above level. Drill leans with its tip leading.
    Slip plane at e; the wedge widens sideways with half the friction angle. Weight part and cohesion part."""
    p = math.radians(phi)
    best = (1e9, 0, 0)
    for i in range(8, 60):
        e = math.radians(i)
        den = math.cos(e + p - eta)
        if den < 0.05:
            continue
        run = z / math.tan(e)
        side = run * math.tan(p / 2) if fan else 0.0
        over = z / math.tan(RAKE)                         # soil lying over the leaning drill
        vol = 0.5 * z * over * width + 0.5 * z * run * (width + 2 * side / 3)
        slip = z / math.sin(e) * (width + side)
        flank = FLANK * z * (run + over) * 0.5 * 2                # two upright flanks, cohesion only
        wt = g * vol * math.sin(e + p) / den
        co = c * (slip * math.cos(p) + flank * math.cos(p)) / den
        if wt + co < best[0]:
            best = (wt + co, wt, co)
    return best


def soil_force(z, eta, c, phi, g):
    """both drills: two single wedges, or one wide wedge round the pair, the smaller"""
    a, b = wedge(z, eta, c, phi, g, D), wedge(z, eta, c, phi, g, SPACE + D)
    return tuple(2 * v for v in a) if 2 * a[0] < b[0] else b


def hold(c, phi, g, lift=0.0, rise=5.0, mu=None):
    """largest rope pull. The soil force on the drills may be tilted by friction and adhesion on the drill, either way."""
    mu = math.tan(math.radians(0.7 * phi)) if mu is None else mu
    b = math.radians(rise)
    z = DEPTH - lift
    d_mu = math.radians(0.6 * phi)
    best = (0, "")
    for i in range(-10, 11):
        eta = math.pi / 2 - RAKE - d_mu * i / 10          # + friction: soil slides up the drill, force flatter
        f, wt, co = soil_force(z, eta, c, phi, g)
        dz = (wt * 0.67 + co * 0.55) / (f or 1) * z       # depth of the middle of the force
        x = PIV_X + (PIV_H + lift + dz) / math.tan(RAKE)
        # use a share q of the soil force; ground pushes up with N at place xn between nose and tail
        for q in [k / 40 for k in range(1, 41)]:
            rx, rz = q * f * math.cos(eta), q * f * math.sin(eta)
            # T cos b = rx + mu N ; N = W + rz - T sin b
            T = (rx + mu * (W + rz)) / (math.cos(b) + mu * math.sin(b))
            N = W + rz - T * math.sin(b)
            if N < 0:
                N, T = 0, rx / math.cos(b)
            # turning about the tail's edge on the ground, nose up is plus
            m = T * math.cos(b) * ROPE_H + rx * dz - W * (TAIL - CGX) - rz * (TAIL - x)
            if m <= 0 and T > best[0]:
                best = (T, "soil" if q == 1 else "nose tips up")
    return best


def torque(c, phi, g, z=DEPTH, stir=1.0):
    """drill: soil sticks and rubs on the cylinder round the thread; thread and point add a quarter"""
    ln = z / math.sin(RAKE)
    p = math.tan(math.radians(phi))
    t = 0.0
    n = 50
    for i in range(n):
        s = (i + .5) / n * ln
        d = D if ln - s > 0.014 else D * max(.1, (ln - s) / .014)
        t += (stir * c + g * s * math.sin(RAKE) * 0.7 * p) * math.pi * d * d / 2 * ln / n
    return 1.25 * t


def pct(a, p):
    a = sorted(a)
    return a[int(p * (len(a) - 1))]


def draw(cls):
    (c0, c1), (p0, p1), (g0, g1) = SOILS[cls]
    return random.uniform(c0, c1), random.uniform(p0, p1), random.uniform(g0, g1)


if __name__ == "__main__":
    random.seed(2)
    print("HOLD, N: middle of the class | 10 % / middle / 90 % of 150 random soils (0-8 mm of drill out, rope 3-8 deg)")
    for k, ((c0, c1), (p0, p1), (g0, g1)) in SOILS.items():
        mid = hold((c0 + c1) / 2, (p0 + p1) / 2, (g0 + g1) / 2)
        T = [hold(*draw(k), lift=random.uniform(0, .008), rise=random.uniform(3, 8))[0] for _ in range(150)]
        print("  %-9s %5.1f %-13s | %5.1f %5.1f %5.1f" % (k, *mid, pct(T, .1), pct(T, .5), pct(T, .9)))
    FLANK = 0.0
    for k in SOILS:
        random.seed(2)
        T = [hold(*draw(k), lift=random.uniform(0, .008), rise=random.uniform(3, 8))[0] for _ in range(150)]
        print("  flanks cracked: %-9s %5.1f %5.1f %5.1f" % (k, pct(T, .1), pct(T, .5), pct(T, .9)))
    FLANK = 1.0
    print("one soil by hand, c 5 kPa, 28 deg, 18 kN/m3:", "%.1f N %s" % hold(5e3, 28, 18e3))

    print("\nDRILL TORQUE each, N m: soil keeps 0.3 / 0.6 / 1.0 of its cohesion where the screw turns")
    for k in SOILS:
        r = random.Random(3)
        random.seed(3)
        a = [draw(k) for _ in range(300)]
        lo, md, hi = [pct([torque(*s, stir=q) for s in a], p) for q, p in ((.3, .1), (.6, .5), (1.0, .9))]
        print("  %-9s low %.3f  middle %.3f  high %.3f" % (k, lo, md, hi))
    # drill motor: 100 rpm at 12 V, pair 0.065 A free and 0.70 A held at 8 V
    for V in (7.4, 8.0):
        R = 8 / .35
        w = 100 * V / 12 * 2 * math.pi / 60
        ke = (V - .0325 * R) / w
        t = (V / R - .0325) * ke
        print("  motor at %.1f V held: ideal %.2f, with 50 to 75 %% through the gears %.2f to %.2f N m; the 67 %% stop: %.2f to %.2f" % (V, t, .5 * t, .75 * t, .5 * t * .64, .75 * t * .64))
    print("\nPUSH on one point at first touch")
    La = (PIV_H + DEPTH) / math.sin(RAKE)
    a0 = math.asin(PIV_H / La)
    xt = PIV_X + La * math.cos(a0)
    n = W * (0.0823 - NOSE) / (xt - NOSE) / 2
    print("  arm %.0f deg, point %.0f mm behind the nose, load %.2f N, along the drill %.2f N" % (math.degrees(a0), xt * 1000, n, n * math.sin(a0)))
    for P in (0, 2, 3, 5):
        print("  rope %d N: along the drill %.2f N" % (P, n * math.sin(a0) + P / 2 * math.cos(a0)))
    print("  needed for 4 mm of point (0.6 mm to about 2.1 mm wide, 3.5 mm2; half to all of it):")
    for nm, q0, q1 in (("dug bed", .1, .3), ("moist settled", .3, 1.0), ("lawn", .5, 1.5), ("dry crust", 2, 5)):
        print("    %-14s %.2f to %.1f N" % (nm, .5 * q0 * 3.5, q1 * 3.5))
