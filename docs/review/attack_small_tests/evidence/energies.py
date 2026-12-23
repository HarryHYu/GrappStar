"""Energy in the small tests. Everything CALCULATED; stretch of the cords and way of the pieces GUESSED from ordinary values, marked G.  python energies.py > energies.txt"""
import math
g = 9.81
print("1 cord 3 m, energy at the stop kilos: E = F x stretch / 2")
CORDS = {"1 mm Dyneema line (EA 18,750 N, as in HAZARD_ANALYSIS part 2)": 18750, "polyester or cotton, stretches 3 % at 15 kg (G)": 147/.03, "nylon, stretches 10 % at 15 kg (G)": 147/.10, "elastic cord, 60 % at 15 kg (G)": 147/.6}
print("   what flies takes at most half of it (G): speed of a 20 g printed piece")
for n, EA in CORDS.items():
    r = []
    for kg in (5, 7, 10, 15):
        F = kg*g; E = F*F*3/(2*EA); r.append(f"{kg} kg {E:5.2f} J, {math.sqrt(E/.02):4.1f} m/s")
    print(f"   {n}: "+" | ".join(r))
print("   compare: hard toy without a soft tip 0.08 J at most (ISO 8124-1, as in HAZARD_ANALYSIS); dart from one spring 2.3 J")
print("2 a printed piece that snaps at its stop: energy bent into the plastic = F x way / 2, way 3 to 6 mm (G)")
for n, kg, m in (("ten centimetre screw", 5, 15), ("the same, long point", 3, 15), ("fork screws", 1.5, 18), ("thick stick or long screw", 15, 15)):
    E = [kg*g*w/2000 for w in (3, 6)]; print(f"   {n}, {kg} kg: {E[0]:.2f} to {E[1]:.2f} J; a 1 g splinter with a tenth of it: {math.sqrt(2*E[1]*.1/.001):.0f} m/s")
print("3 scale of 150 g (G) torn out of the hand, takes half of the cord's energy")
for n, EA in CORDS.items(): print(f"   {n[:28]}: at 15 kg {math.sqrt((15*g)**2*3/(2*EA)/.15):.1f} m/s, {(15*g)**2*3/(4*EA):.1f} J")
print("4 the person: pulls F, it lets go. The arms and the weight behind the pull go on for 0.2 s (G) before a foot catches it. 60 kg (G)")
for kg in (2.5, 5, 7, 15): v = kg*g/60*.2; lean = math.degrees(math.atan(kg*g/(60*g))) ; print(f"   {kg} kg: backwards with {v:.2f} m/s; leaning {lean:.0f} deg = {1000*math.sin(math.radians(lean)):.0f} mm of the middle of the body behind the feet")
print("5 hammer 300 g (G), 4 to 6 m/s (G):", [round(.5*.3*v*v, 1) for v in (4, 6)], "J on a thumb; pebble 60 g from 7 cm:", round(.06*g*.07, 2), "J")
print("6 bottle of 1.55 kg from the slide's tray (331 mm):", round(1.55*g*.33, 1), "J on a toe; cart with 5 kg from a table of 75 cm:", round(5*g*.75), "J")
print("7 drill point under 1 kg of push, flat of 0.6 mm:", round(g/(math.pi*.3**2)), "MPa; skin gives way at a sharp point under a few N (G)")
for d, n in ((4, "4 mm rod"), (8, "8 mm rod")): print(f"   nail test {n} at 4.5 kg: {4.5*g/(math.pi*d*d/4):.1f} MPa")
print("8 depth in the ground: drill 40 to 100 mm, stick and long screw 80, plate and spade cut 80, ten centimetre screw 100, fork screws 150 (their neck at the ground), rod of the nail test 100, sand lanes loosened 200 mm")
