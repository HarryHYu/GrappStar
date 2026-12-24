"""How deep does the sand give way under the cart, and how much dry sand does one trench need?   python how_deep.py > how_deep.txt      CALCULATED, nothing measured.
1. The wheel stands in the sand up to its axle: half its height.
2. While a helper turns it, the rim runs 10 cm and the cart goes 4: it digs itself in further, 1.5 cm (guessed).
3. Under a narrow strip that is pressed down, the ground slides away along a curved line. Deepest point of that line (textbook, Prandtl and Meyerhof):
   width x cos(f) x e^((45 + f/2) x tan f) / (2 x cos(45 + f/2)), f = angle of friction, 34 degrees for loose dry sand, 38 at most. The narrow side of the wheel's print decides."""
import math
def slide(width, f=34):
    r = math.radians(f); a = math.radians(45 + f / 2); return width * math.cos(r) * math.exp(a * math.tan(r)) / (2 * math.cos(a))
L, B, D = 1.2, .5, .12
if __name__ == "__main__":
    for n, high, wide in (("printed cart, wheels 9.5 cm high, 1.4 wide", 9.5, 1.4), ("toy, 10 high, 2 wide", 10, 2.), ("toy, 10 high, 3 wide", 10, 3.), ("toy, 12 high, 3 wide", 12, 3.)):
        a, b = (high / 2 + 1.5 + slide(wide, f) for f in (34, 38)); print(f"{n:46s} stands {high / 2:4.1f} cm deep, digs 1.5, slides {slide(wide):.1f} to {slide(wide, 38):.1f} below: {a:4.1f} to {b:4.1f} cm")
    V = L * B * D; print(f"\nOne trench {100 * L:.0f} x {100 * B:.0f} x {100 * D:.0f} cm: {1000 * V:.0f} litres, about {1550 * V:.0f} kg of dry sand. Damp sand out: the same again.")
    for t in (.03, .04, .06): own = L * B * t; print(f"dry top {100 * t:.0f} cm thick: scrape {(V - own) / t:.1f} square metres around it, the trench has {1000 * own:.0f} litres of its own")
    print(f"Before: 8 pulls x 80 litres turned over = 640 litres. One trench: 2 x {1000 * V:.0f} moved once, then only stirred.")
