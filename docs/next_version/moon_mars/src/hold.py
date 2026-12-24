"""How hard does an anchor hold on Earth, Mars and the Moon? Two methods that share no formula. All CALCULATED, nothing tested.
Run:  python hold.py     (numpy, scipy; uses kedge/soil/*.py of this project). Writes hold.json. SI units.

Method 1  wedge: passive wedge with side crescents (kedge/soil/soil.py); for the present dart the full balance of dart_hold.py
Method 2  ploughs: scaled up from the 75 N that others MEASURED in dry sand, cohesion added with Caquot's rule (see m2)
          dart:    pile pressure of Broms and a moment balance about the tail edge done by hand (see dart2)
          screw:   Broms against Brinch Hansen"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, *[".."] * 4, "kedge", "soil"))
from soil import wedge, hansen, broms
import dart_hold as dh
G = dict(Earth=9.81, Mars=3.71, Moon=1.62)
# name: world, cohesion Pa, friction deg, density kg/m3.  Sources in MOON_MARS.md
SOILS = {
 "Earth, dry sand":        ("Earth", 0,    34, 1580),
 "Earth, settled loam":    ("Earth", 5000, 30, 1630),
 "Moon, soft crater rim":  ("Moon",  170,  35, 1400),
 "Moon, usual top soil":   ("Moon",  520,  42, 1500),
 "Mars, loose drift":      ("Mars",  200,  30, 1300),
 "Mars, usual soil":       ("Mars",  1000, 34, 1500),
 "Mars, crust":            ("Mars",  5800, 34, 1600)}
# deeper soil on the Moon is firmer: average of 0 to 30 cm (Lunar Sourcebook table 9.12); blended in between 15 and 30 cm depth
DEEP = {"Moon, usual top soil": (900, 46, 1580)}
R = math.radians
def par(s, d):
    w, c, ph, rho = SOILS[s]
    if d > .15 and s in DEEP: k = min(1, (d - .15) / .15); c, ph, rho = (u + k * (v - u) for u, v in zip((c, ph, rho), DEEP[s]))
    return c, ph, rho * G[w], G[w]

# ---- one plate or blade, width w, reaching down to depth d, pushed level; a = angle of the face
def m1(s, w, d, a=90):
    c, ph, g, _ = par(s, d); return wedge(d, w, a, ph, 0, c, g)[0]
def m2(s, w, d, a=45):
    """no wedge: starts from the MEASURED 75 N of the 250 g plough in dry sand and scales it with size and soil weight.
    Cohesion comes in through Caquot's rule: soil with cohesion c acts like loose soil under an extra load of c / tan(phi).
    The higher friction angle of the Moon is left out, so this one is on the careful side"""
    c, ph, g, _ = par(s, d); g0 = SOILS["Earth, dry sand"][3] * 9.81; d0 = D0
    size = (d / d0) ** 2 * (w + .7 * d) / (.08 + .7 * d0)
    return 75 * size * g / g0 * (1 + 2 * c / math.tan(R(ph)) / (g * d))

def _d0():
    lo, hi = .02, .3
    for _ in range(50): d = (lo + hi) / 2; lo, hi = (d, hi) if m1("Earth, dry sand", .08, d, 45) < 75 else (lo, d)
    return d
D0 = _d0()      # depth of the 250 g plough when it held 75 N: worked back, not measured
# ---- the present dart
def dart1(s, D=None, pitch=5):
    c, ph, g, gr = par(s, .05); D = dict(D or dh.DART); D["m"] = D["m"] * gr / 9.81          # dart_hold multiplies by 9.81
    return dh.hold(dict(c=c, phi=ph, g=g, mu=.5), D=D, pitch=pitch, model="wedge")["T"]
def dart2(s, m=.2551, w=.016, gap=.046, th=49.75, L=.0607, entry=77e-3, tail=156e-3, cg=80e-3, rope=18e-3):
    """by hand: level push H on the two drills at 2/3 of their depth, soil also presses the drill down (V = H / tan th);
    moments about the tail edge: rope lifts the nose, V and the weight hold it down. H also tips the nose up (it acts below the ground)"""
    c, ph, g, gr = par(s, .05); d = L * math.sin(R(th)); one = min(2 * broms(d, w, ph, c, g), broms(d, w + gap, ph, c, g))
    x = tail - (entry + .6 * L * math.cos(R(th))); z = .62 * d
    # a square push N on the drill: level part N sin th, down part N cos th. Balance about the tail edge (nose side positive down)
    Nmax = one / math.sin(R(th)); W = m * gr; lx, lz = math.cos(R(6)), math.sin(R(6))
    best = 0
    for i in range(401):
        N = Nmax * i / 400; V = N * math.cos(R(th)); H = N * math.sin(R(th))
        for fr in (0, .5):                                                       # friction of the tail edge on the ground
            # rope T from level balance: T lx = H + fr * (tail reaction); reaction = W + V + ... (rope lifts a little)
            T = (H + fr * (W + V)) / (lx + fr * lz)
            hold_down = V * x + W * (tail - cg); tip_up = T * lx * rope + H * z
            if tip_up <= hold_down: best = max(best, T)
    return best
# ---- a screw standing upright, turned in by the rover, pulled level at the ground
def screw1(s, D, L): c, ph, g, _ = par(s, L); return hansen(L, D, ph, c, g) * SHORT
def screw2(s, D, L): c, ph, g, _ = par(s, L); return broms(L, D, ph, c, g) * SHORT
SHORT = .33     # a short free post turns in the soil: about one third of the full side push is left (Broms: 0.5 g D L3 Kp / L against 1.5 g D L2 Kp)

def mean(a, b): return math.sqrt(a * b)
def need(m, g, slope, f): return m * g * (math.sin(R(slope)) + f * math.cos(R(slope)))

if __name__ == "__main__":
    out = {}
    d = D0; print("plough of 250 g: 75 N measured in dry sand means a depth of %.0f mm (worked back with method 1)" % (1e3 * d)); out["plough_depth"] = d
    k = 2 ** (1 / 3.); W2, D2 = .08 * k, d * k
    kinds = {"present dart (258 g)": (dart1, dart2),
             "plough 0.25 kg, 80 mm wide": (lambda s: m1(s, .08, d, 45), lambda s: m2(s, .08, d, 45)),
             "plough 0.5 kg, %.0f mm wide" % (1e3 * W2): (lambda s: m1(s, W2, D2, 45), lambda s: m2(s, W2, D2, 45)),
             "the same, but only half as deep": (lambda s: m1(s, W2, D2 / 2, 45), lambda s: m2(s, W2, D2 / 2, 45)),
             "wide light plough, 200 mm wide, 100 deep": (lambda s: m1(s, .2, .1, 45), lambda s: m2(s, .2, .1, 45)),
             "screw 45 mm, 300 deep, set by the rover": (lambda s: screw1(s, .045, .3), lambda s: screw2(s, .045, .3))}
    print("\n%-50s" % "hold in N: method 1 / method 2" + "".join("%24s" % s for s in SOILS))
    for n, (a, b) in kinds.items():
        row = {s: (a(s), b(s)) for s in SOILS}; out[n] = row
        print("%-50s" % n + "".join("%24s" % ("%.1f / %.1f" % v) for v in row.values()))
    print("\npull a rover needs, N: wheels turn slowly (0.3 of the weight), half dug in (0.6), dug in to the hubs with locked wheels (1.0)")
    out["need"] = {}
    for w in G:
        for m in (10, 20, 185):
            r = [need(m, G[w], *q) for q in ((0, .3), (20, .3), (30, .3), (20, .6), (0, 1.))]; out["need"][f"{w} {m}"] = r
            print("  %-6s %4d kg: level loose %5.0f | 20 deg %5.0f | 30 deg %5.0f | 20 deg half dug in %5.0f | sunk to the hubs %5.0f" % (w, m, *r))
    print("\nheaviest rover (kg) on a 20 degree soft slope, wheels turn slowly (0.3), middle of the two methods")
    out["kg20"] = {}
    for n in kinds:
        q = {s: mean(*[max(v, .01) for v in out[n][s]]) / need(1, G[SOILS[s][0]], 20, .3) for s in SOILS}; out["kg20"][n] = q
        print("%-50s" % n + "".join("%24.1f" % v for v in q.values()))
    # how big must a plough be for the stuck Mars rover (185 kg, sunk to the hubs)? Same shape, mass grows with length^3
    F = need(185, 3.71, 0, 1.)
    for s in ("Mars, loose drift", "Mars, usual soil"):
        k = 1
        while mean(m1(s, .08 * k, D0 * k, 45), m2(s, .08 * k, D0 * k, 45)) < F: k += .01
        print("%s: %.0f N needs a plough of %.1f kg, %.0f mm wide, %.0f mm deep" % (s, F, .25 * k ** 3, 80 * k, 1e3 * D0 * k)); out["big " + s] = [F, .25 * k ** 3, 80 * k, 1e3 * D0 * k]
    # pulled down a slope: flat wedge, weight tilted by the slope angle (upright smooth face, 15 cm deep)
    def tilt(s, sl, d=.15):
        c, ph, g, _ = par(s, d); f = lambda b: g * d * d / 2 / math.tan(b) * (math.cos(R(sl)) * math.tan(b + R(ph)) - math.sin(R(sl))) + c * d * (1 + 1 / math.tan(b) * math.tan(b + R(ph)))
        return min(f(R(x / 4)) for x in range(20, int(4 * (86 - ph))))
    for s in ("Earth, dry sand", "Mars, usual soil", "Moon, soft crater rim", "Moon, usual top soil"):
        q = [tilt(s, a) / tilt(s, 0) for a in (10, 20, 30)]; out["slope " + s] = q; print("anchor pulled down a slope of 10 / 20 / 30 degrees keeps %.0f / %.0f / %.0f %% of its level hold: %s" % (*[100 * v for v in q], s))
    # what share is cohesion?
    for s in ("Moon, usual top soil", "Mars, usual soil", "Earth, settled loam"):
        c, ph, g, _ = par(s, .1); t = wedge(.1, .1, 45, ph, 0, c, g)[0]; w0 = wedge(.1, .1, 45, ph, 0, 0, g)[0]; print("cohesion carries about %.0f %% of a 10 cm plate in: %s   c/(weight x depth) = %.1f" % (100 * (1 - w0 / t), s, c / g / .1)); out["coh " + s] = 1 - w0 / t
    json.dump(out, open(os.path.join(HERE, "hold.json"), "w"), indent=1)
