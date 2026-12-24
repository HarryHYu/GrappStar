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
# What turning leaves of the push, MEASURED by others (../../drill_bite/turning/TURNING.md): R = c + (1 - c)/(1 + k u), u = speed of the core's surface / speed down.  Low and high end of c; k 0.3 to 1.1
LEFT = {"dry sand": (.08, .23), "damp sand": (.08, .35), "dug bed": (.13, .5), "settled loam": (.13, .5), "firm lawn": (.13, .7)}
def go(a):
    """depth reached, why it stopped, push, torque, hold.  way 0, 1: how the thread pulls, first and second team.  A third way let the push shrink to nothing by turning; tests by others refute it, it is out"""
    nm, taper, Pmax, Tmax, r, mu, way, *k = a; more = k[0] if k else 1.; sh = shp(taper); o = []; rg = np.random.default_rng(11); s = mo._s; lu = lambda b: math.exp(rg.uniform(math.log(b[0]), math.log(b[1])))
    for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=240):
        c0, k0, part = lu(LEFT[nm]), lu((.3, 1.1)), .15+.45*rg.uniform(); Rl = lambda d: c0+(1-c0)/(1+k0*math.pi*d/PITCH); L = .002; pk = tk = 0.; why = "in"; tau0 = .8*so["c"]*so["rem"]; tp = math.tan(math.radians(so["phi"]))
        while L < .1-1e-6:
            m = s <= L; z = L-s[m]; c, D = sh["core"][m], sh["out"][m]; q = mo.q_at(so, z); C = np.maximum.accumulate(c); dA = np.diff(np.r_[0, C])*math.pi/2
            if way == 0:
                tau = tau0+so["g"]*z*tp*(.5 if so["sand"] else .6); e = D > 0; need = (q*dA*c*Rl(c)).sum()+(float(mo.q_at(so, float(np.mean(z[e]))))*float((D[e]-c[e]).max(initial=0))/2*.0012*Rl(OUT/1e3) if e.any() else 0.); grip = (tau*math.pi*D*.5e-3).sum(); T = (tau*math.pi*np.where(e, D, .5*c)**2/2*.5e-3).sum()
            else: tau = tau0+so["g"]*z*tp*.6; need = (q*dA*C*Rl(c)).sum(); grip = (tau*math.pi*D*np.clip(part+(1-part)*z/.05, part, 1)*.5e-3).sum(); T = (tau*math.pi*D**2/2*.5e-3).sum()
            P = max(0., need-grip); Tq = more*T+(feed(P, r, mu) if r else .25*2.6e-3*Pmax)
            if P > Pmax: why = "rover lifts"; break
            if Tq > Tmax: why = "motor"; break
            pk, tk = max(pk, P), max(tk, Tq); L += .002
        h = min(49., float(stick(L, OUT/1e3, so["c"], so["phi"], so["g"], "hansen"))*lever(L)*FIT); o.append((L*1e3, why, pk, tk, h, h))
    return a, o
NAMES = {"settled loam": "settled garden soil", "dug bed": "dug bed", "damp sand": "damp sand", "firm lawn": "lawn", "dry sand": "dry sand"}
def show(o, need):
    d = np.array([q[0] for q in o]); w = [q[1] for q in o]; hi, lo = np.array([q[4] for q in o]), np.array([q[5] for q in o]); return d, w, hi, lo
if __name__ == "__main__":
    print("1. PUSH.  Level / nose 15 deg uphill / downhill, N at which the rear wheels lift"); [print(f"  {m} kg + {EXTRA} kg: {lift(m):.0f} / {lift(m, 15):.0f} / {lift(m, -15):.0f} N.  I use two thirds, level: {lift(m)*2/3:.0f} N") for m in ROV]
    print("2. TURNING.  The motor's reaction wants to turn the rover on the spot.  Rear wheels nearly off the ground, front wheels hold with friction 0.4")
    for m, L in ROV.items(): F = (m+EXTRA)*G-lift(m)*2/3; print(f"  {m} kg: the wheels hold {.4*(m+EXTRA)*G*L/2:.2f} N m at the least, the motor gives {STOP} at the stop, {STALL[1]} at stall.  Factor {.4*(m+EXTRA)*G*L/2/STALL[1]:.1f} at stall")
    print("3. THE FEED TAKES FROM THE MOTOR, N m at 5 / 10 / 15 N of push"); [print(f"  thread radius {r*1e3:.1f} mm, friction {mu}: "+" / ".join(f"{feed(P, r, mu):.3f}" for P in (5, 10, 15))) for r in (.01145,) for mu in (.2, .35)]
    J = [(nm, t, round(lift(m)*2/3, 2), STOP, r, .3, w) for nm in NAMES for t in (48, 68) for m in ROV for r in (.01145,) for w in (0, 1)]
    with Pool(4) as p: R = dict(p.map(go, J, chunksize=2))
    print("\nPULLED ABOVE THE GROUND: share of the hold left when it stops at 100 / 80 / 60 / 40 mm:", " / ".join(f"{100*lever(q/1e3):.0f} %" for q in (100, 80, 60, 40)))
    print("\n4. DOES IT GET IN AND HOLD?  480 cases each (240 soils, two ways of counting), feed by thread, stop at 0.13 N m, two thirds of the push\n  middle depth (worst / best way of counting), share all the way in, rover lifts first, motor stands first | middle hold at that depth, never more than the 49 N of the plastic, line at the neck, N | share of cases that hold the level need x 1.5, wheel share 0.3 and 0.5")
    out = {}
    for nm in NAMES:
        for t in (48, 68):
            for m in ROV:
                a = [R[(nm, t, round(lift(m)*2/3, 2), STOP, .01145, .3, w)] for w in (0, 1)]; o = sum(a, []); d, w, hi, lo = show(o, 0); md = [np.median([q[0] for q in x]) for x in a]; k = [[100*np.mean(h >= f*(m+EXTRA)*G*1.5) for h in (hi, lo)] for f in (.3, .5)]
                print(f"  {NAMES[nm]:20s} {'short' if t == 48 else 'long '} point, {m} kg: {np.median(d):3.0f} mm ({min(md):3.0f} / {max(md):3.0f}), in {100*np.mean(d > 98):3.0f} %, lifts {100*np.mean([q == 'rover lifts' for q in w]):3.0f} %, motor {100*np.mean([q == 'motor' for q in w]):3.0f} % | {np.median(hi):4.0f} N | 0.3: {k[0][0]:3.0f} %, 0.5: {k[1][0]:3.0f} %")
    print("\n5. WHAT WOULD HELP?  3 kg rover, settled soil, long point: middle depth, all the way in, holds the level need x 1.5 at 0.3")
    for t_, P_, T_, nm in (("as it is", lift(3)*2/3-0, .13, "settled loam"), ("all the push there is, wheels just not lifting", lift(3)*.95-0, .13, "settled loam"), ("a person, 15 N by hand", 14.7, .5, "settled loam"), ("a person, 40 N by hand", 40., .5, "settled loam"), ("dug bed, as it is", lift(3)*2/3-0, .13, "dug bed")):
        q = sum([go((nm, 68, P_, T_, .0045 if P_ < 30 else 0, .3, w))[1] for w in (0, 1)], []); print(f"  {t_:58s} {np.median([x[0] for x in q]):3.0f} mm, in {100*np.mean([x[0] > 98 for x in q]):3.0f} %, holds {100*np.mean([x[4] >= .3*3.45*G*1.5 for x in q]):3.0f} %")
