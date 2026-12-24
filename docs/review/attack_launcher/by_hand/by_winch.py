"""The winch alone on a table, no spring: sums behind BY_WINCH.md. Shapes and ways in: by_hand.py (pages 5 and 7), ../../attack_winch/. Nothing was printed.
   cd GrappStar; kedge/.venv/bin/python -B docs/review/attack_launcher/by_hand/by_winch.py > docs/review/attack_launcher/by_hand/out_winch.txt"""
import math, os, trimesh
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../..")
g, r_line, arm = 9.81, .0245, .110          # line on the drum: 5 kg give 1.20 N m (attack_winch/evidence/out/sums.txt, rubbing 0.15); long crank 110 mm
up, low = 44.6, 8.5          # mm: line over the board's upper edge, wood screws under it (the same file, from the drawing)
bottle, scale = 2.05, .15    # kg: 2 litres of water and the bottle; a luggage scale (GUESSED)
print("the bottle on the luggage scale, line over the board's far edge")
for mu, w in ((0, "a wheel"), (.15, "sticky tape over the edge, waxed line"), (.3, "bare wood")):
    e = math.exp(mu * math.pi / 2); T = (bottle + scale) * e
    print(f"  rubbing {mu:.2f} ({w}, GUESSED): line at the winch {T:.1f} kg while lifting, each wood screw {T * g * (up + low) / low / 2:.0f} N, hand on the crank {T / 5 * 1.20 / arm:.0f} N")
print("wood screw 3 x 20 in the end of soft wood holds about 100 to 250 N (GUESSED), in the end of chipboard less")
print("the scale hooked to something that does not move instead of a bottle:")
turn = 2 * math.pi * 22.4          # mm of line a turn: 14 cm (winch_rescue)
for s in (3, 6, 10):
    print(f"  line, knots and hook give {s:2d} mm: 2 kg are there after {s / turn * 360:.0f} degrees of the crank. A hand of 20 N makes {20 * arm / 1.20 * 5:.0f} kg, each wood screw {20 * arm / 1.20 * 5 * g * (up + low) / low / 2:.0f} N")
for n in ("winch_finger_drum", "winch_finger_collar"):
    v = trimesh.load(f"{R}/base/out/d51/pack/stl/{n}.stl").volume; print(f"{n}: {v / 1000 * 1.21:.1f} g of soft plastic if full")
