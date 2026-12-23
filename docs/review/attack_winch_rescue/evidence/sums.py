"""Own sums on the hand winch and the first hour throw. CALCULATED; G = GUESSED.   python sums.py > sums.txt"""
import math
g = 9.81
print("1 crank let go. Energy = pull x stretch / 2 (line 1.5 m: EA 18,750 N; cart and anchor spring back 10 to 30 mm in all, G)")
J = .5*.040*.024**2+.5*.1*.012**2+.031*.045**2                      # drum, collar and shaft, crank, as in winch_rescue/sums.py
for kg in (2.5, 3, 5, 7):
    F = kg*g; line = F*1500/18750
    E = [F*d/2000 for d in (line, 10, 30)]; print(f"   {kg} kg: line alone stretches {line:.1f} mm, {E[0]:.2f} J; with cart and anchor {E[1]:.2f} to {E[2]:.2f} J; handle {', '.join(f'{math.sqrt(2*e/J)*.06:.1f}' for e in E)} m/s")
print("   compare: a wooden ruler of 30 g at 6 m/s is 0.5 J. A knock on the knuckle, no broken bone")
print("2 pencil, 7 mm wood, 40 MPa (G). Force = torque / 38 mm, lever 15.5 mm to the wall as in their sum")
Z = math.pi*7**3/32; r = 24.1
for kg in (2, 3, 3.5, 5, 7):
    s = kg*g*r/38*15.5/Z; print(f"   {kg} kg: laid on slowly {s:.1f} MPa, factor {40/s:.1f}; laid on at once (twice the force) factor {20/s:.1f}")
I = math.pi*7**4/64; k = 3*10000*I/15.5**3; Fb = 40*Z/15.5; print(f"   it breaks at {Fb:.0f} N; energy it can take until then {Fb*Fb/2/k/1000:.3f} J (E 10,000 MPa, G): a crank that runs into it from a free fall always breaks it")
print("3 tipping: 3 kg cart lifts its rear wheels at", round(3*g*98/47), "N =", round(3*98/47, 1), "kg on the scale; the sheet stops at 7")
print("4 first hour: sock with 90 g of coins, 105 g in all (G)")
for v in (4, 5, 7): print(f"   {v} m/s: {.0525*v*v:.1f} J, over 5 cm2 of soft sock {.0525*v*v/5:.2f} J/cm2 (US toy limit 0.25)")
print("   farthest: line 4.5 m, tied; free flight at 10 m/s, 45 deg:", round(100/g, 1), "m, so the line is the limit: 4.5 m from the tray")
print("   comes back when the line catches: at most half of its energy (G):", round(math.sqrt(.5)*5, 1), "m/s at 5 m/s")
