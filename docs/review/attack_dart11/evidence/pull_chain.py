"""The program fails and the winch pulls on: what gives first? CALCULATED by hand sums from the team's own numbers (base/out/d51/physics, base/spec/params.py, kedge/phys39, docs/rover/ROVER_FIT.md).
All pulls in N in the rope at the dart. G = GUESSED. Nothing measured.   python3 pull_chain.py > out/pull_chain.txt"""
import json, os, math
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../.."); D = json.load(open(R + "/base/out/d51/physics/d51_physics.json")); M = json.load(open(R + "/base/out/d51/physics/motor_chain.json")); r = D["reel"]
full, empty = r["line_at_shear_pin_n"]["full"], r["line_at_shear_pin_n"]["empty"]; main = D["two_springs"]["cock"]["shear_pin_nm"]; stall = D["two_springs"]["cock"]["wiper_stall_nm"]
per = {"full drum (27 mm)": full/main, "nearly empty (20 mm)": empty/main}; k = main/M["break_nm"]                          # rope per N m on the main shaft; main shaft per N m on the small gear
print("1. HOW HARD CAN IT PULL? motor guess 6 N m at the white wheel (4.5 to 12)")
for nm, p in per.items():
    print(f"   {nm:22s} motor held still {p*stall*.75:4.0f} / {p*stall:4.0f} / {p*stall*2:4.0f}   program: trips at 40, never over 50")
    for n in (2, 1): lo, hi = M["pins"][str(n)]; print(f"   {'':22s} {n} bit{'s' if n > 1 else ' '} of filament in the small gear cut at {p*k*lo:4.0f} to {p*k*hi:4.0f}")
print("\n2. THE CHAIN, lowest first")
C = [("soil lets go: dry sand / dug bed / settled soil", "3-14 / 10-28 / 20-60", "dart comes out, drills and all, back along the rope"),
     ("rover tips onto its nose, 3 / 5 / 10 / 15 kg, level, 30 cm between axles", "22 / 27 / 40 / 53", "rover falls forward, slowly. Rope goes slack"),
     ("drill's sleeve, 17 mm from its open end, one drill alone / both (SLEEVE_OWN.md)", "20-44 / 40-88", "drill stays in the ground, dart without it flies back"),
     ("bits of filament in the small gear, two (today)", f"{per['full drum (27 mm)']*k*M['pins']['2'][0]:.0f}-{empty:.0f}", "drum turns free, rope goes slack. Nothing flies: the GOOD fuse"),
     ("rope post in the dart, limit 124 (ends held firmly: 250)", "124-250", "dart stays in the ground, the bare rope end whips back"),
     ("arms' stop, black", "208", "never before the others"),
     ("winch's three equal gears, PLA, factor 1.7 at 251 N on the drum", "about 390", "never, as long as filament is in"),
     ("rope at its knot (667 N new; a knot leaves about 40 to 50 %, G)", "270-330", "never, as long as filament is in"),
     ("two screws of the winch frame, 247 N each at 251 N, insert holds 600", "about 560", "never"), ("motor plate, factor 6.7 at the filament's limit", "over 700", "never")]
for a, b, c in C: print(f"   {b:22s} {a:78s} {c}")
print("   sleeve: 20 MPa to 30 MPa, the dart team's sum, the lower of two. Post: the design limit (20 MPa across the layers) to ends built in")
print("\n3. WHAT FLIES, AND HOW FAST. Rope 9 m, energy as in HAZARD_ANALYSIS (0.6 J at 50 N, grows with the square)")
for F, m, w in ((40, .253, "dart, soil lets go at the program's limit"), (60, .253, "dart, best soil"), (60, .239, "dart less one drill"), (88, .239, "dart less one drill"), (150, .253, "dart, hard root, program dead"), (200, .253, "dart, program dead")):
    E = .6*(F/50)**2; print(f"   {F:3d} N: {E:4.1f} J, {w:42s} {math.sqrt(2*E/m):4.1f} m/s")
print("\n4. ONE BIT OF FILAMENT IN PLACE OF TWO: does it still do the work? Load on the small gear in N m, one bit holds 1.35 to 1.92")
one = D["one_spring"]["cock"]["torque_nm_full"]/D["two_springs"]["cock"]["torque_nm_full"]*M["cases"]["two springs"]["T_pinion"]
for nm, t in (("draw 1 spring", one), ("draw 2 springs", M["cases"]["two springs"]["T_pinion"]), ("draw 3 springs", M["cases"]["three springs"]["T_pinion"]), ("pull 30 N, full drum", M["cases"]["tow 40 N"]["T_pinion"]*.75), ("pull 40 N, full drum", M["cases"]["tow 40 N"]["T_pinion"]), ("pull 50 N, full drum", M["cases"]["tow 50 N"]["T_pinion"])):
    print(f"   {nm:22s} {t:.2f}   one bit: factor {1.35/t:.1f} to {1.92/t:.1f}   two bits: {2.69/t:.1f} to {3.85/t:.1f}")
