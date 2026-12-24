"""THE HONEST QUESTION: can one small drill motor on a 2, 3 or 5 kg rover drive a 10 cm screw in, or does the rover lift or turn itself instead?   python holds.py
Soils, hardness and the two ways of getting in come from ../../soil_hardness and ../../system_sum/reached.py.  New here: the motor must also turn the feed (a coarse thread that pushes the screw down), and the push may only be what the rover's weight allows.
GUESSED: friction, wheelbases, screw 6 cm behind the rear wheels, machine 0.45 kg.  CALCULATED: the rest.  MEASURED: the hardness (by others, other gardens), the motor's current at 8 V."""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, H+p) for p in ("/../../soil_hardness", "/..", "/../../../../kedge/soil")]; sys.dont_write_bytecode = True
import model as mo; from stick import stick
from multiprocessing import Pool
G = 9.81; ROV = {2: .20, 3: .24, 5: .30}; EXTRA, BEHIND = .45, .06
STOP, STALL = .13, (.26, .36); PITCH = .008; OUT = 11.5
def lift(m, slope=0.):
    """N of push at which the rear wheels lift: the rover tips over its front wheels.  slope > 0: nose uphill.  Weight point midway, 6 cm high (G)"""
    a = math.radians(slope); L = ROV[m]; return (m+EXTRA)*G*(math.cos(a)*L/2+math.sin(a)*.06)/(L+BEHIND)
def feed(P, r, mu): t = math.atan(PITCH/(2*math.pi*r)); return P*r*math.tan(t+math.atan(mu/math.cos(math.radians(45))))     # N m that the feed thread takes for a push P
FIT = 1.1*.85                                      # system team (hold_checked, helper/attack-dart 0f54c6e7): 66 pulls measured by others are 1.1 x this formula; 0.85 for the thread (G).  The much lower formula "broms" did not fit and is out
def lever(L):
    """share of the hold that is left because the line pulls ABOVE the ground: 6 mm when all the way in, more when it stops early (short stiff stick, even soil pressure)"""
    e = .006+(.1-L); return (math.hypot(L+2*e, L)-(L+2*e))/((math.sqrt(2)-1)*L)
def shp(taper): return mo.shape(lambda s: 2e-3*(.7+(4.2-.7)*min(1, s*1e3/taper)), lambda s: 2e-3*(.7+(4.2-.7)*min(1, s*1e3/taper)+(OUT/2-4.2)*min(1, max(0, (s*1e3-6)/28))), 0, .1)
def go(a):
    """depth reached, why it stopped, largest push and torque.  way 0, 1: the kit's strict and kind; 2: the system team's"""
    nm, taper, Pmax, Tmax, r, mu, way = a; sh = shp(taper); o = []; rg = np.random.default_rng(7)
    for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=60):
        x = rg.uniform(size=2); L = .002; pk = tk = 0.; why = "in"; R_, part = .1*5**x[0], .15+.45*x[1]; tau0 = .8*so["c"]*so["rem"]; tp = math.tan(math.radians(so["phi"])); s = mo._s
        while L < .1-1e-6:
            if way < 2: need, grip, T = mo.state(so, sh, L, 1., bool(way))
            else:
                m = s <= L; z = L-s[m]; c, D = sh["core"][m], sh["out"][m]; tau = tau0+so["g"]*z*tp*.6; dA = np.diff(np.r_[0, np.maximum.accumulate(c)])*np.maximum.accumulate(c)*math.pi/2
                need = (mo.q_at(so, z)*dA).sum()*R_; grip = (tau*math.pi*D*np.clip(part+(1-part)*z/.05, part, 1)*.5e-3).sum(); T = (tau*math.pi*D**2/2*.5e-3).sum()
            P = max(0., need-grip); Tq = T+(feed(P, r, mu) if r else .25*2.6e-3*Pmax)
            if P > Pmax: why = "rover lifts"; break
            if Tq > Tmax: why = "motor"; break
            pk, tk = max(pk, P), max(tk, Tq); L += .002
        o.append((L*1e3, why, pk, tk, float(stick(L, OUT/1e3, so["c"], so["phi"], so["g"], "hansen"))*lever(L)*FIT, float(stick(L, OUT/1e3, so["c"], so["phi"], so["g"], "broms"))*lever(L)))
    return a, o
NAMES = {"settled loam": "settled garden soil", "dug bed": "dug bed", "damp sand": "damp sand", "firm lawn": "lawn", "dry sand": "dry sand"}
def show(o, need):
    d = np.array([q[0] for q in o]); w = [q[1] for q in o]; hi, lo = np.array([q[4] for q in o]), np.array([q[5] for q in o]); return d, w, hi, lo
if __name__ == "__main__":
    print("1. PUSH.  Level / nose 15 deg uphill / downhill, N at which the rear wheels lift"); [print(f"  {m} kg + {EXTRA} kg: {lift(m):.0f} / {lift(m, 15):.0f} / {lift(m, -15):.0f} N.  I use two thirds, level: {lift(m)*2/3:.0f} N") for m in ROV]
    print("2. TURNING.  The motor's reaction wants to turn the rover on the spot.  Rear wheels nearly off the ground, front wheels hold with friction 0.4")
    for m, L in ROV.items(): F = (m+EXTRA)*G-lift(m)*2/3; print(f"  {m} kg: the wheels hold {.4*(m+EXTRA)*G*L/2:.2f} N m at the least, the motor gives {STOP} at the stop, {STALL[1]} at stall.  Factor {.4*(m+EXTRA)*G*L/2/STALL[1]:.1f} at stall")
    print("3. THE FEED TAKES FROM THE MOTOR, N m at 5 / 10 / 15 N of push"); [print(f"  thread radius {r*1e3:.1f} mm, friction {mu}: "+" / ".join(f"{feed(P, r, mu):.3f}" for P in (5, 10, 15))) for r in (.01145,) for mu in (.2, .35)]
    J = [(nm, t, round(lift(m)*2/3, 2), STOP, r, .3, w) for nm in NAMES for t in (48, 68) for m in ROV for r in (.01145,) for w in (0, 1, 2)]
    with Pool(4) as p: R = dict(p.map(go, J, chunksize=2))
    print("\nPULLED ABOVE THE GROUND: share of the hold left when it stops at 100 / 80 / 60 / 40 mm:", " / ".join(f"{100*lever(q/1e3):.0f} %" for q in (100, 80, 60, 40)))
    print("\n4. DOES IT GET IN AND HOLD?  180 cases each (60 soils, three ways of counting), feed by thread, stop at 0.13 N m, two thirds of the push\n  middle depth (worst / best way of counting), share all the way in, rover lifts first, motor stands first | middle hold at that depth, line at the neck, N | share of cases that hold the level need x 1.5, wheel share 0.3 and 0.5")
    out = {}
    for nm in NAMES:
        for t in (48, 68):
            for m in ROV:
                a = [R[(nm, t, round(lift(m)*2/3, 2), STOP, .01145, .3, w)] for w in (0, 1, 2)]; o = sum(a, []); d, w, hi, lo = show(o, 0); md = [np.median([q[0] for q in x]) for x in a]; k = [[100*np.mean(h >= f*(m+EXTRA)*G*1.5) for h in (hi, lo)] for f in (.3, .5)]
                print(f"  {NAMES[nm]:20s} {'short' if t == 48 else 'long '} point, {m} kg: {np.median(d):3.0f} mm ({min(md):3.0f} / {max(md):3.0f}), in {100*np.mean(d > 98):3.0f} %, lifts {100*np.mean([q == 'rover lifts' for q in w]):3.0f} %, motor {100*np.mean([q == 'motor' for q in w]):3.0f} % | {np.median(hi):4.0f} N | 0.3: {k[0][0]:3.0f} %, 0.5: {k[1][0]:3.0f} %")
