"""Soil resistance formulas, written from scratch (SI units, angles in degrees on the outside). Run it to see the checks.
wedge()   three dimensional passive wedge in front of a leaning narrow blade (McKyes and Ali 1977 geometry, own force balance)
hansen()  Brinch Hansen 1961: pressure on a pile pushed sideways in soil with friction and cohesion (upright pile)
broms()   what the project's dart_anchor.py uses: 3 Kp g z + (3 + 0.5 z/D) c  (upright pile)
albert()  measured drag on an upright rod in glass beads, Albert et al. 1999
ovesen()  short upright anchor plate reaching the surface: Rankine wall x wider equivalent plate (Das textbook form)"""
import math, numpy as np
R = math.radians
def cot(x): return 1 / math.tan(x)

def wedge(d, w, alpha, phi, delta, c, g, q=0.0, side=True, level=False, smax=None):
    """d depth, w width (m), alpha blade angle from the horizontal on the loaded side (deg), delta angle of the force to the blade's normal
    (+ = the soil slides up the blade, blade is pushed DOWN by V = P cos(alpha + delta) > 0), c Pa, g N/m3, q Pa on the surface.
    level=True: the force on the soil is horizontal (blade and body move the wedge together). smax: cap on each side crescent (m).
    returns H (horizontal), V (down force on the blade), rupture length ahead of the tip, best slip angle"""
    a, ph, de = R(alpha), R(phi), R(delta); best = None
    for b in np.radians(np.arange(8, 80, 0.25)):
        ab = a + de
        if b + ph >= math.pi / 2 - 0.02: break
        r = d * (cot(a) + cot(b)); s = d * math.sqrt(max(0, cot(b) ** 2 + 2 * cot(a) * cot(b))) if side else 0.0
        if smax is not None: s = min(s, smax)
        den = (0.0 if level else cot(ab)) + cot(b + ph)
        W = g * d * r / 2 * (w + 2 * s / 3)
        C = c * d * (1 + cot(b) * cot(b + ph)) * (w + s)
        Q = q * r * (w + s)
        H = (W + C + Q) / den
        # W, Q: weight carried by the slip plane; C: cohesion on the slip plane (area d/sin b x (w + s)), both sides included
        if H > 0 and (best is None or H < best[0]): best = (H, 0.0 if level else H * cot(ab), d * cot(b), math.degrees(b))
    return best

def hansen_K(phi, zD):
    if phi < 0.5: 
        a = 2.57 / (8.12 - 2.57) * 2 * math.sin(R(45)); return 0.0, (2.57 + 8.12 * a * zD) / (1 + a * zD)
    p = R(phi); t = math.tan(p); up = math.tan(math.pi / 4 + p / 2); dn = math.tan(math.pi / 4 - p / 2)
    Kq0 = math.exp((math.pi / 2 + p) * t) * math.cos(p) * up - math.exp(-(math.pi / 2 - p) * t) * math.cos(p) * dn
    Kc0 = (math.exp((math.pi / 2 + p) * t) * math.cos(p) * up - 1) / t
    Nc = (math.exp(math.pi * t) * up ** 2 - 1) / t; Kci = Nc * (1.58 + 4.09 * t ** 4); K0 = 1 - math.sin(p); Kqi = Kci * K0 * t
    aq = Kq0 / (Kqi - Kq0) * K0 * math.sin(p) / math.sin(math.pi / 4 + p / 2); ac = Kc0 / (Kci - Kc0) * 2 * math.sin(math.pi / 4 + p / 2)
    return (Kq0 + Kqi * aq * zD) / (1 + aq * zD), (Kc0 + Kci * ac * zD) / (1 + ac * zD)

def hansen(d, w, phi, c, g, n=200):
    z = (np.arange(n) + .5) * d / n; k = np.array([hansen_K(phi, zz / w) for zz in z]); return float(((k[:, 0] * g * z + k[:, 1] * c) * w).sum() * d / n)

def broms(d, w, phi, c, g, n=200):
    z = (np.arange(n) + .5) * d / n; Kp = math.tan(R(45 + phi / 2)) ** 2
    return float(((3 * Kp * g * z * (phi > 0) + np.minimum(3 + .5 * z / w, 9) * c) * w).sum() * d / n)

def albert(d, w, eta=2.43, rho=2500): return eta * rho * 9.81 * w * d ** 2
def ovesen(d, w, phi, g, dense=False):
    Kp = math.tan(R(45 + phi / 2)) ** 2; k = 0.42 if dense else 0.26
    return .5 * g * d * d * (Kp - 1 / Kp) * (w + k * 2 * d)

if __name__ == "__main__":
    Kp = math.tan(R(60)) ** 2
    print("wide smooth wall, phi 30: wedge %.1f, Rankine %.1f N" % (wedge(.1, 1, 90, 30, 0, 0, 15e3, side=False)[0], .5 * Kp * 15e3 * .01))
    print("same with c 10 kPa:       wedge %.1f, Rankine %.1f N" % (wedge(.1, 1, 90, 30, 0, 10e3, 15e3, side=False)[0], .5 * Kp * 15e3 * .01 + 2 * 1e4 * math.sqrt(Kp) * .1))
    print("against Chi and Kushwaha 1989 (c 10 kPa, phi 30, 15 kN/m3, smooth, 50 wide): their McKyes / their finite elements")
    for d, a, ref in ((.1, 90, "700 / 660"), (.1, 60, "290 / 290"), (.1, 45, "140 / 230"), (.2, 90, "2490 / 1920"), (.2, 60, "1020 / 950"), (.2, 45, "450 / 830")):
        print(f"  depth {d*1000:.0f}, {a} deg: wedge {wedge(d, .05, a, 30, 0, 1e4, 15e3)[0]:.0f} N, upright Hansen {hansen(d, .05, 30, 1e4, 15e3):.0f}, Broms {broms(d, .05, 30, 1e4, 15e3):.0f}; paper {ref}")
    print("Hansen K (phi 0, deep) should be 0 and 8.1:", hansen_K(0.6, 500), hansen_K(0, 500), " phi 30 z/D 10:", hansen_K(30, 10))
