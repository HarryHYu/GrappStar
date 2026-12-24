"""Winding back, tipping, strength, one motor.  python sums.py      G = guessed.  PLA: 25 MPa across the layers, 40 along (G)"""
import math, parts as P
T, MU = .13, .3; W = 16.; r = [5.6+.5]; L = [0.]
while L[-1] < 5000: L.append(L[-1]+2*math.pi*r[-1]*13); r.append(r[-1]+.87)
roll = lambda F: 1-math.sqrt(2)*.25*1.5/7                                        # one roller, line bent 90 deg, on an M3 screw
eff = .87**2*.88                                    # 13 % in each roller when it turns on a printed tube (another team; as drawn the screw clamps the roller), 12 % in the drum's bearings                                                             # and the drum's bearings
print(f"drum: 5 m of 1 mm line need {len(L)-1} layers, outside {r[len(L)-2]+.5:.1f} mm (flange 12.2)"); print("pull at the line, motor stopped at 0.13 N m, losses in rollers and bearings", f"{100-100*eff:.0f} %:", ", ".join(f"{l/1000:.1f} m wound {T/a*1000*eff:.0f} N" for l, a in zip(L, r)))
print("time to wind 1 m at 60 turns a minute, small drum:", round(1000/(2*math.pi*6.1)), "s")
G = 9.81
for m, b in ((2, .20), (3, .24), (5, .30)): M = m+.45; print(f"{m} kg: need {.3*M*G:.0f} N at a wheel share of 0.3, {.5*M*G:.0f} at 0.5.  Pulled backward, line {P.RBZ+3-6.5:.0f} mm high, 14 cm behind the rear wheels: tips at {M*G*b/2/.131:.0f} N level, {M*G*b/2/(.131*math.cos(.17)+.14*math.sin(.17)):.0f} N with the line 10 deg down")
R = []
def st(n, s, ok): R.append((ok/s, n, s, ok))
D = P.C0
st("ground screw: neck, 25 N where the line sits, stopped 40 mm too early", 25*46/54, 40); st("ground screw: neck twisted at the motor's stall", 360/(.208*7.4**3), 20); st("T head pressed in its slot at stall", 360/7.4/(4.3*5), 40)
st("lips of the T slot, pull 20 N up (screw out of the ground)", 20/2*2.6*6/(7.4*3.5**2), 25)
I = math.pi*(P.RR**4-5.5**4)/4; st("spindle: test pull 25 N at its lower end, bends at the nut", 25*112*P.RR/I, 25); st("spindle: wall over the head, push of 22 N", 22/(4*30), 25)
st("nut: thread flanks, push of 22 N", 22/(math.pi*2*11.5*2.5*2), 40); st("journal of the drum, 25 N, hollow for the steel shaft", 25*15*3.6/(math.pi*(3.6**4-1.67**4)/4), 25)
st("teeth of the drum at stall", 360/10/3/(2*5), 40); st("arm of the upper roller, line 25 N twice", 36*17*6/(4*12**2)/1, 25)
st("tower on its 4 screws: test pull 25 N at the ground, 15 cm lower", 25*150/27/2/(3*4), 40); st("shaft screws, N m they hold (friction 0.15, 300 N each) against 0.13", .13, 2*2*300*.15*1.42/1e3/1)
for f, n, s, ok in sorted(R): print(f"  factor {f:5.1f}  {n}: {s:.2g} of {ok:.2g}")
print("tilt: play 0.3 mm in the nut over 20 mm lets the spindle's lower end move", round(.3*2/20*112, 1), "mm to each side")
print("motor: 13.8 turns down, 14.3 up, at 60 a minute about 15 s each")
