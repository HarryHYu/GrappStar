"""How deep does watering get, how long does it take to go in, and what does dry ground ask of the garden pieces?   python water.py > water.txt   CALCULATED, nothing tried.
Available water (mm of water in a metre of soil) and speed of going in: FAO, r4082e03 and s8684e0a. A dry top holds less than the 'empty' of that table: extra 0.3 to 0.5 of it GUESSED."""
import math
SOIL = dict(sand=((25, 100), (20, 30)), loam=((100, 175), (10, 20)), clay=((175, 250), (1, 5)))
print("litres on a square metre (= mm) -> wet down to, cm; hours to go in once the top is wet")
for n, ((a, b), (v0, v1)) in SOIL.items(): print(f"  {n:5s}"+"   ".join(f"{L} l: {L/(b*1.5)*100:3.0f} to {L/(a*1.3)*100:3.0f} cm, {L/v1:.1f} to {L/v0:.0f} h" for L in (10, 20, 30, 40)))
print("needed: pieces go 8 cm deep, the soil they push on goes a little deeper, so 15 cm (my choice)")
for n, ((a, b), _) in SOIL.items(): print(f"  {n:5s} 15 cm: {.15*a*1.3:.0f} to {.15*b*1.5:.0f} l on a square metre")
for nm, w, l in (("pull field 2.0 x 1.6 m with 30 cm more all round", 2.6, 2.2), ("drill or small screw, one spot 50 x 50 cm", .5, .5), ("rod or drill, row of ten spots, 2.2 x 0.4 m", 2.2, .4)): print(f"  {nm}: {w*l:.2f} square metres, at 30 l: {30*w*l:.0f} l = {30*w*l/10:.1f} cans of 10 l")
A = lambda d: math.pi*d*d/4
print("\ndry hard ground, 2 to 5 MPa (project's own estimate) against 1 MPa settled and moist: kg to press a piece straight in, no hammer")
for n, d in (("thick stick 25 mm", 25), ("middle stick 18 mm", 18)): print(f"  {n}: only the first 1 cm of the point " + ", ".join(f"{q} MPa {q*A(d*10/18)/9.81:.0f} kg" for q in (1, 2, 5)) + "; to 8 cm " + ", ".join(f"{q} MPa {q*A(d)/9.81:.0f} kg" for q in (1, 2, 5)))
