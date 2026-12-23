"""Hold per gram against depth for the ideas that were not measured by others, two methods each, five soils (middle soil of each class).
Uses the project's own formulas in kedge/soil/soil.py (wedge, Hansen, Broms). Pull is level at the ground."""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."]*4, "kedge", "soil"))
from soil import wedge, hansen, broms
MID = {"dry sand": (0, 33, 15.5e3), "damp sand": (1200, 34, 16.5e3), "dug bed": (2000, 28, 12.5e3), "settled loam": (5000, 30, 16e3), "firm lawn": (12000, 32, 16.5e3)}
HARD = {"dry sand": .15, "damp sand": .5, "dug bed": .2, "settled loam": .8, "firm lawn": 1.5}     # MPa, push needed on a point, middle of the first 10 cm. GUESSED (SOIL_CHECK 4.3 for bed and lawn)
def wall(z1, z2, w, c, phi, g):
    """Rankine wall between depth z1 and z2, made wider by 0.26*2*z2 for the sides (Ovesen form for loose ground)"""
    Kp = math.tan(math.radians(45+phi/2))**2; return (w+.52*z2)*(.5*g*(Kp-1/Kp)*(z2**2-z1**2) + 2*c*(math.sqrt(Kp)+1/math.sqrt(Kp))*(z2-z1))
def plate(z2, h, w, c, phi, g, a=90, d=20): z1 = max(z2-h, 0); return wedge(z2, w, a, phi, d, c, g)[0] - (wedge(z1, w, a, phi, d, c, g)[0] if z1 > .002 else 0)
def screw_up(z, D, c, phi, g):      # straight up: soil cylinder on the thread / cone of 0.5 phi
    s = math.pi*D*z*(c + .5*.5*g*z*math.tan(math.radians(phi))); t = math.tan(math.radians(phi/2)); R = D/2+z*t; V = math.pi*z/3*(R*R+R*D/2+D*D/4); return s, g*V + c*math.pi*(R+D/2)*z*.5

if __name__ == "__main__": print("N (method 1 / method 2) at depth 50, 100, 150, 200 mm; N per gram at 100 mm; push to get in at 100 mm")
IDEAS = {
 "steel peg 6 mm, upright": (lambda z: math.pi*9*z*1e3*7.85e-3+4, lambda z, s: (hansen(z, .006, s[1], s[0], s[2]), broms(z, .006, s[1], s[0], s[2])), lambda z: 28e-6),
 "four pegs 3 mm, 40 mm apart": (lambda z: 4*math.pi*2.25*z*1e3*7.85e-3+12, lambda z, s: tuple(min(4*q, wedge(z, .12, 90, s[1], 0, s[0], s[2])[0]) for q in (hansen(z, .003, s[1], s[0], s[2]), broms(z, .003, s[1], s[0], s[2]))), lambda z: 28e-6),
 "plate 100 x 100 x 2 mm, upright": (lambda z: 24+20, lambda z, s: (plate(z, .1, .1, *s), wall(max(z-.1, 0), z, .1, *s)), lambda z: 100*.6e-6),
 "scoop plate at 37 deg, 200 cm2": (lambda z: 147, lambda z, s: (plate(z, .087, .147, *s, a=37), .5*wall(max(z-.087, 0), z, .147, *s)), lambda z: 30*.5e-6),
 "printed screw 30 mm, pulled up": (lambda z: 35+z*1e3*.45, lambda z, s: screw_up(z, .03, *s), lambda z: 5e-6),
 "line alone buried, 0.6 mm x 1 m": (lambda z: 1, lambda z, s: (s[2]*z*math.pi*.0006*.3*1+0*s[0], (s[2]*z*.3+.3*s[0])*math.pi*.0006), lambda z: 0)}
for n, (m, f, a) in (IDEAS.items() if __name__ == "__main__" else ()):
    print("\n"+n)
    for k, s in MID.items():
        v = [f(z, s) for z in (.05, .1, .15, .2)]; print(f"  {k:13}", "  ".join(f"{x:6.1f} /{y:6.1f}" for x, y in v), f"| {v[1][0]/m(.1):5.2f} /{v[1][1]/m(.1):5.2f} N/g | push {HARD[k]*1e6*a(.1):5.1f} N")
