"""The sums of the concept.  python calc.py cache_folder   (needs build.py first, for the volumes)
D = data sheet, C = worked out from the drawing, G = guess."""
import sys, os, json, math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.path[1:1] = [os.path.join(here, *p) for p in (("..", "..", "src"), ("..", "..", "..", "..", "kedge", "soil"))]
from params import *
g = 9.81; R = math.radians; I = json.load(open(os.path.join(sys.argv[1], "info.json"))); v = {q["name"]: q["volume"]/1000 for q in I.values()}
def h(t): print("\n== " + t)
h("mass, g")
PETG, FILL = 1.27, {"cup": .9, "neck": .95, "gear_big": .85, "gear_small": 1, "thread_low": .95, "thread_top": .95, "drum": .8, "pawl": 1, "fingers": 1}
def pr(*n): return sum(v[k]*PETG*FILL.get(k, .55) for k in n)
RO = 1.6                                     # carbon tube
MASS = [("Screw: steel rod 10 mm", v["rod"]*7.85, "C"), ("Screw: thread, neck (printed), pins", pr("thread_low", "thread_top", "neck") + v["pins"]*7.85, "C"),
        ("Screw motor", 195, "D"), ("Winch motor", 195, "D"), ("Two encoders", 20, "G"), ("Pawl servo", 13.4, "D"),
        ("Carriage: housing, funnel, cup, gears, pulley", pr("housing", "funnel", "cup", "gear_big", "gear_small", "pulley_top"), "C"), ("Carriage: 2 bearings, steel ring, axle, screws", 2*18 + v["steel_ring"]*7.9 + 15, "G"),
        ("Mast: back plate, foot with fork, yoke", pr("plate", "foot", "yoke", "pulley_foot"), "C"), ("Mast: two carbon rails", 2*v["rail_L"]*RO, "C"), ("Mast: two flat springs, switches, screws", 60, "G"),
        ("Side slide: rods, end blocks, soft springs", 2*v["slide_rod_low"]*RO + pr("end_block_L", "end_block_R") + 15, "C"), ("Winch: drum, pawl, bearing, hub", pr("drum", "pawl") + 25, "G"), ("Line, 11 m of 1 mm", 9, "G"), ("Driver board, wires, box", 120, "G")]
tot = 0
for n, m, k in MASS: tot += m; print(f"{n:52s}{m:6.0f}  {k}")
scr = MASS[0][1] + MASS[1][1]; car = 205 + MASS[6][1] + MASS[7][1]; print(f"SUM {tot:.0f} g; the screw that stays behind {scr:.0f} g; carriage without screw {car:.0f} g; printed parts solid would be {sum(v[k['name']]*PETG for k in I.values() if k['printed']):.0f} g")
KIT = tot/1000; Wc, Ws = car/1000*g*math.cos(R(LEAN)), scr/1000*g*math.cos(R(LEAN))
h("push, wheels, tipping")
axle_x = AXLE; cgkit = 30.                                 # screw enters at x = 0, rear axle at AXLE, set's balance point about 3 cm from the screw (G)
P = (M_ROBOT*g*WB/2)/(WB + axle_x) + KIT*g*(WB + axle_x - cgkit)/(WB + axle_x)
print(f"hardest push: {P:.0f} N, then the rear wheels lift (the robot turns over its front axle); without the weight of the set {M_ROBOT*g*WB/2/(WB + axle_x):.0f} N")
need = lambda f, s: M_ROBOT*g*(math.sin(R(s)) + f*math.cos(R(s)))
line_h = (SEAT_LOW + FUN_Z - 2)*math.cos(R(LEAN)) - 31*math.sin(R(LEAN)); print(f"line leaves the robot {line_h:.0f} mm above the ground")
tipM = M_ROBOT*g*WB/2 - KIT*g*(axle_x - cgkit); print(f"pull that lifts the front wheels, level ground: {tipM/line_h:.0f} N; if it left at 120 mm: {tipM/120:.0f} N; without the set {M_ROBOT*g*WB/2/line_h:.0f} N")
h("lift spring and line pull along the mast")
print(f"carriage {Wc:.1f} N, screw {Ws:.1f} N along the mast; spring {SPRING:.0f} N"); Tr = SPRING - Wc - Ws; print(f"on the road the locked line carries {Tr:.1f} N and presses the screw into the cup with {2*Tr + Wc - SPRING:.1f} N")
print(f"carriage comes down when the line pulls more than {(SPRING - Wc)/2:.1f} N; push on the ground = line pull - {Tr:.1f} N; for 60 N push the line pulls {60 + Tr:.0f} N")
print(f"most the set can lift the loose screw with: {(SPRING - Wc)/2 - Ws:.1f} N above its own weight. Else the thread must climb by itself")
h("torque")
GR = Z_GEAR/Z_PIN; print(f"gear {GR}: short time {M_SHORT*GR*.95:.1f}, stall {M_STALL*GR*.95:.1f}, long time {M_LONG*GR*.95:.1f} N m on the screw (needed by the study: 1.5 to 2.3 in loam, 2.0 to 3.3 in firm loam)")
rpm = lambda T: M_RPM*(1 - T/M_STALL); t = L_SCREW/PITCH/(rpm(2.0/GR/.95)/GR)*60; print(f"15 turns at 2 N m: {t:.0f} s, {.2 + (M_AMP - .2)*2.0/GR/.95/M_STALL:.1f} A"); Tq = M_SHORT*GR*.95
F = Tq*1000/(MOD*Z_GEAR/2); print(f"gear tooth {F/(11*MOD*.36):.0f} MPa at {Tq:.1f} N m, {F*M_STALL/M_SHORT/(11*MOD*.36):.0f} at stall (printed PETG breaks at about 40 to 50)")
arc = 2*math.pi*9.25 - SLOT_W; t_ = R_NECK - R_BORE; J = arc*t_**3/3; print(f"slotted neck: {Tq*1000*t_/J:.1f} MPa, twists {math.degrees(Tq*1000*95/(700*J)):.0f} degrees; pin on dog {Tq*1000/2/19:.0f} N; robot turns only if wheels slip: {.4*(M_ROBOT + KIT)*g*.2:.0f} N m against {Tq:.1f}")
print(f"steel rod in bending, 200 N pull: study says 16 N m, {16000*5/(math.pi*10**4/64):.0f} MPa")
h("mast stiffness (two carbon tubes 12 x 10, E 90 GPa G)")
EI = 90e3*math.pi/64*(12**4 - 10**4); free = lambda s: max(0, s + 80 - PLATE_Z1); Tl = 60 + Tr
M0 = Tl*44; print(f"free length above the back plate at the top: {free(SEAT_HIGH):.0f} mm. Bending by the push {M0/1000:.1f} N m: top moves {M0*free(SEAT_HIGH)**2/2/(2*EI):.1f} mm")
w = max((((SEAT_HIGH - s)/L_SCREW)**2*3300/76*free(s)**3/(3*EI), s) for s in range(int(SEAT_DOCK), int(SEAT_HIGH))); print(f"twist by the screw's torque (grows with depth squared to 3.3 N m): each rail bends {w[0]:.1f} mm at worst, seat {w[1]} mm, that is {math.degrees(2*w[0]/76):.1f} degrees")
Fr = 150*(ROD_Z[1] - 82)/(ROD_Z[1] - ROD_Z[0]); print(f"150 N pull: lower side rod carries {Fr:.0f} N, bends {Fr/2*61*(3*192**2 - 4*61**2)/(24*EI):.1f} mm, {Fr/2*61*6/(EI/90e3):.0f} MPa")
h("winch")
layers, left, r = [], 10700, DR_R + .5
while left > 0: L = 31*2*math.pi*r; layers.append((r, min(L, left))); left -= L; r += .9
print("line on the drum:", ", ".join(f"r {a:.1f}: {b/1000:.1f} m" for a, b in layers), "| 10 m outside + 0.7 m in the mast"); r1 = layers[-1][0]
rub = math.exp(.12*math.pi/2)*1.04**2; print(f"rubbing: 90 degrees over the steel ring (friction 0.12, G) and two pulleys: x {rub:.2f}")
for F in (56, 100, 125, 150):
    for r in (DR_R + .5, r1): T = F*rub*r/1000; print(f"  {F} N at r {r:.1f}: {T:.2f} N m on the motor, {rpm(T)*math.pi/30*r/10:.1f} cm/s, {.2 + (M_AMP - .2)*T/M_STALL:.1f} A", "over the short time limit" if T > M_SHORT else "")
print(f"most pull at the short time limit: {M_SHORT*1000/rub/(DR_R + .5):.0f} N on the empty drum, {M_SHORT*1000/rub/r1:.0f} N on the full drum; long time: {M_LONG*1000/rub/(DR_R+.5):.0f} / {M_LONG*1000/rub/r1:.0f} N"); print(f"paying out by motor: {M_RPM*math.pi/30*(DR_R + .5)/10:.0f} to {M_RPM*math.pi/30*r1/10:.0f} cm/s; 10 m take about {10700/(M_RPM*math.pi/30*12):.0f} s")
print(f"ratchet tooth at 300 N line pull: {300*r1/18.5:.0f} N on 4.5 mm width"); print("pull needed, 17 kg + set not counted: slope 30 firm", round(need(.2, 30)), "sand 15", round(need(.3, 15)), "half dug in", round(need(.6, 0)))
h("hold of the 30 mm screw, both textbook ways, middle value, N (16 random soils)")
try:
    import numpy as np; from stake import stake; from ranges import draw
    def hold(cl, th, zp):
        o = []
        for md in ("low", "broms"):
            rng = np.random.default_rng(1); q = []
            for _ in range(16): so, kw = draw(rng, cl); q.append(stake(so, .3, .03, th, zp, 8, model=md, n=14))
            o.append(np.median(q))
        return math.sqrt(o[0]*o[1])
    for cl in ("dry firm sand", "damp sand", "dug loose bed", "settled moist loam"): a = [hold(cl, *q) for q in ((75, 0), (75, -.02), (90, -.02), (75, -PIN_Z/1000))]; print(f"{cl:20s} lean 15, line at the ground {a[0]:.0f} | at 2 cm (this design) {a[1]:.0f} | upright, at 2 cm {a[2]:.0f} | lean 15, line at the head {a[3]:.0f}")
except ImportError as e: print("skipped:", e)
