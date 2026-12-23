"""Throw, recoil, first bite, energy, and the small-model rule. CALCULATED. Run: python flight.py  (writes flight.json)"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); G = dict(Earth=9.81, Mars=3.71, Moon=1.62); out = {}
def fly(v, deg, g, h=.4, rho=0., m=.252, CdA=.0025, line=0.0):
    """step by step with air; line = kg/m of line picked up"""
    x, z = 0., h; vx, vz = v * math.cos(math.radians(deg)), v * math.sin(math.radians(deg)); t = 0; dt = 5e-4; top = h
    while z > 0:
        s = math.hypot(vx, vz); k = .5 * rho * CdA * s / m + line * s / m * .5; vx -= k * vx * dt; vz -= (g + k * vz) * dt; x += vx * dt; z += vz * dt; t += dt; top = max(top, z)
    return x, t, top
def closed(v, deg, g, h=.4): a = math.radians(deg); return v * math.cos(a) / g * (v * math.sin(a) + math.sqrt((v * math.sin(a)) ** 2 + 2 * g * h))
rho = dict(Earth=1.2, Mars=.016, Moon=0.)
print("the present dart, 7.3 m/s, 45 degrees, line of 0.8 g/m")
for w, g in G.items():
    x, t, top = fly(7.3, 45, g, rho=rho[w], line=.0008); print("  %-5s %.1f m far (formula without air and line %.1f), %.1f s, %.1f m high" % (w, x, closed(7.3, 45, g), t, top)); out["throw " + w] = [x, t, top]
print("speed and energy for a throw of 10 m with 0.5 kg, and what it does to the rover")
for w, g in G.items():
    lo, hi = 1, 20
    for _ in range(40): v = (lo + hi) / 2; lo, hi = (v, hi) if fly(v, 45, g, rho=rho[w], m=.5, line=.0008)[0] < 10 else (lo, v)
    p = .5 * v; e = .5 * .5 * v * v
    for M in (10, 20): V = p * .707 / M; s = V * V / (2 * .5 * g); out[f"recoil {w} {M}"] = [v, e, V, s]; print("  %-5s %4.1f m/s, %5.1f J; %d kg rover pushed back %.2f m/s, slides %.0f mm; push downward %.1f N s" % (w, v, e, M, V, 1e3 * s, p * .707))
# first bite: sinking under its own weight, Moon: q = 163 d^1.86 (Pa, mm), Connolly and Carrier 2023
for m, area in ((.25, 1e-4), (.5, 2e-4)):
    q = m * 1.62 / area; d = (q / 163) ** (1 / 1.86); print("Moon: %.2f kg on a %.0f mm2 edge: %.1f kPa, sinks %.0f mm by weight alone" % (m, area * 1e6, q / 1e3, d)); out["bite %.2f" % m] = d
# push needed for a 10 mm rod 100 mm deep on the Moon, same law
q = 163 * 100 ** 1.86; print("Moon: resistance 10 cm deep %.0f kPa, a 10 mm rod needs %.0f N; a 20 kg rover weighs %.0f N" % (q / 1e3, q * math.pi * .005 ** 2, 20 * 1.62)); out["rod"] = q * math.pi * .005 ** 2
# model rule: same soil, length / k, k = g_Earth / g. c / (rho g L) stays the same, forces go with L^2 (= rho g L^3)
for w in ("Moon", "Mars"):
    k = 9.81 / G[w]; print("model for the %s: every length divided by %.2f, forces times %.1f, masses times %.0f, speed the same, time times %.2f" % (w, k, k * k, k ** 3, k)); out["model " + w] = k
# energy: one rescue of a 20 kg rover, 10 m up a 20 degree soft slope, 50 N line
E = {"thrower: 0.5 kg, 10 m on the Moon, springs 40 % good": out["recoil Moon 20"][1] / .4, "pull 10 m at 25 N, winch 35 % good": 25 * 10 / .35, "pull the plough 1 m in and 1 m back at 50 N": 100 / .35,
     "warm up a 0.4 kg winch motor from 120 K to 220 K (steel, 400 J/kg K)": .4 * 400 * 100, "computer and cameras 10 W for 15 minutes": 9000}
for k, v in E.items(): print("  %-70s %7.0f J  %.2f Wh" % (k, v, v / 3600))
print("  sum %.1f Wh" % (sum(E.values()) / 3600)); out["energy"] = E
json.dump(out, open(os.path.join(HERE, "flight.json"), "w"), indent=1)
