"""Is the 5 kg cart right, does the printed one survive six rounds, is a toy good enough, and do pins and sticks go together?   python six_rounds.py > six_rounds.txt   (15 s)
CALCULATED, nothing printed, nobody has pulled. Strength: 50 MPa along the layers (guessed, careful), times 0.8 for about 100 loads (GUESSED), times 0.65 at 40 degrees (PLA_IN_THE_SUN, measured by others 25 to 40 % less)."""
from cart import *
import random, statistics as st
sys.path.append(os.path.join(HERE, "../which_ground")); sys.path.append(os.path.join(HERE, "../which_way"))
import sand_short as S
STOP, SIX = 15*9.81, 6*9.81; OK = 50.; TIRED, WARM = .8, .65; G = 9.81
# --- strength: every part gets its kg on the scale at which it breaks, cold and new
r = AX/2; y = np.linspace(-r, 4.6, 2001); w = 2*np.sqrt(np.maximum(r*r-y*y, 0)); A_ = np.trapezoid(w, y); c_ = np.trapezoid(w*y, y)/A_; ZA = np.trapezoid(w*(y-c_)**2, y)/max(c_+r, 4.6-c_)      # axle with its flat side
ZR = WW*RIM**2/6; SPAN = R*math.radians(62)*.97; ZT = 9*4.6**2/6; ZS = WW*9**2/6; g_ = .8+HUBH-WW+3; ARM = .8+HUBH/2
def one_wheel():
    """name, MPa for 1 N that this one wheel holds"""
    q = 1/(R*math.pi/2)
    return [("rim, one stone or root between two spokes", SPAN/8/ZR), ("rim, sand all along its front quarter", q*SPAN**2/12/ZR), ("spoke beside the pin", R/PR*(PR-HR-HUB)/ZS), ("thin spoke, when the pin sits between two spokes", R/PR*(PR-HUB)/ZT), ("locking pin", R/PR*g_/(PS**3/6)), ("axle", ARM/ZA)]
EYE = 13/STOP                      # deck_fe.txt: 13 MPa at 147 N
def breaks(per_N, share=1.): return OK/(per_N*share)/G
# --- 5 kg against the weight of rover and machine
DOOR = 25/1.5/G/3.45
def morning(R_, share, m, rounds=4, scatter=.235):
    """push = share of the weight; everything the sand does goes with the weight, the scale step of 0.1 kg does not"""
    k = m/5; p = max(0., R_.gauss(.7, .31))*k; f = min(5.5, max(1.5, R_.gauss(3.5, 1.4))); D_ = 1.5*k*math.exp(R_.gauss(0, .2)); q = lambda x: st.median(round(x*R_.gauss(1, .05), 1) for _ in range(3)); d, s = q(D_), q(D_*(1+p/f/k))
    return st.median(round(max(0., share*m-p)*math.exp(R_.gauss(0, scatter)), 1) for _ in range(rounds))+(max(0., 4*k*(s-d)/d)+.7*k)/2
def verdicts(m, move=0., bias=1., N=20000):
    """right / wrong / too close of 100. move = kg that these wheels add at 5 kg, bias = how much more a 3.45 kg cart needs for its weight"""
    R_ = random.Random(3); o = [0, 0, 0]
    for _ in range(N):
        s = 1.7*math.exp(R_.gauss(0, .7))/5; x = morning(R_, max(0., s+move/5), m)/m; o[2 if .42 <= x <= .58 else 0 if (x < .42) == (s*bias < DOOR) else 1] += 1
    return [100*x/N for x in o]
# --- pins and sticks: the wheel locks in one place only
def stick(sx, deg, side, off=10.5, thick=10., low=40, high=280):
    y0 = HALF+.8+HUBH; s = box(*sorted((side*off, side*(off+thick))), y0+.2, y0+.2+thick, -low, high); s.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 1, 0])); s.apply_translation((sx*XA, 0, R)); return s
def turned_wheel(sx, deg):
    m = place(wheel(), sx, 1); m.apply_translation((-sx*XA, 0, -R)); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [0, 1, 0])); m.apply_translation((sx*XA, 0, R)); return m
if __name__ == "__main__":
    print("A. WHAT BREAKS FIRST: kg on the scale, solid print. Stop 15 kg locked, 6 kg turned; we expect 4.3 kg locked (2.5 to 11.5)")
    print(f"{'':52s} one wheel holds all            two share      four share\n{'':52s} new, cold / tired / tired, 40 deg")
    for n, s in one_wheel(): a = breaks(s); print(f"  {n:50s} {a:5.0f} / {a*TIRED:4.0f} / {a*TIRED*WARM:4.0f} {'':14s} {2*a*TIRED:4.0f} {'':10s} {4*a*TIRED:4.0f}")
    a = breaks(EYE); print(f"  {'eye for the cord (all wheels)':50s} {a:5.0f} / {a*TIRED:4.0f} / {a*TIRED*WARM:4.0f}")
    print(f"  side push at the bottom of one wheel (wiggling it in): axle {OK*ZA/R/G:.0f} kg, a spoke at the hub {OK*4.6*9**2/6/(R-HUB)/G:.0f} kg")
    T = OK*ZT/(R-HUB)*2*R/1000; print(f"  sticks tied to two thin spokes: a spoke breaks at {T:.1f} N m = {T/.28/G:.1f} kg at the top of ONE stick. Normal turning needs 0.6 N m = {.6/.28/G:.2f} kg")
    print(f"  rear wheels lift, dug in to the axles, 5 kg: {5*9.81*BASE/2/(TIE[1]-R+R/2)/G:.0f} kg; 3.45 kg: {3.45*9.81*BASE/2/(TIE[1]-R+R/2)/G:.0f} kg")
    print(f"\nB. 5 KG OR LESS? Door = {DOOR:.3f} of the weight: at 5 kg {DOOR*5:.2f} kg, at 3.45 kg {DOOR*3.45:.2f} kg. Four turned pulls, right / wrong / too close of 100")
    for m, b in ((5, 1.), (5, 1.08), (3.45, 1.), (10, 1.)): print(f"  cart {m:5.2f} kg{', small rover needs 8 % more for its weight' if b > 1 else '':46s}" + " / ".join(f"{x:.0f}" for x in verdicts(m, 0, b)))
    print("\nC. OTHER WHEELS: turned pull of the toy lies so many kg beside the printed cart's. Right / wrong / too close of 100")
    for mv in (-.8, -.4, -.2, 0, .2, .4, .8): print(f"  {mv:+.1f} kg   " + " / ".join(f"{x:.0f}" for x in verdicts(5, mv)))
    print("  locked, best guess: printed 9.5 x 1.4 cm " + f"{S.locked(9.5, 1.4, 5):.1f} kg; " + "; ".join(f"{d} x {b} cm {S.locked(d, b, 5):.1f}" for d, b in ((8, 1.4), (12, 1.4), (10, 3), (5, 2), (15, 4))))
    e = 4*math.cos(math.radians(30)); print(f"  four stick ends beside locked wheels, {e:.1f} cm deep, 1.2 cm wide: {S.wall(2*e, 1.2)/2:.1f} to {S.wall(2*e, 1.2):.1f} kg more on LOCKED, nothing on the door")
    print("\nD. PINS AND STICKS. mm3 of overlap in the drawing, 0 = free. Front / rear wheel, right side")
    fixed = add(deck(), *[put_axle(a, b) for a in (-1, 1) for b in (-1, 1)]); P = {s: put_pin(s, 1) for s in (-1, 1)}
    f = lambda v: " / ".join(f"{x:.0f}" for x in v)
    print("  sticks off, pin in its hole (thick spoke level): " + f([both(turned_wheel(s, 0), P[s]) for s in (1, -1)]))
    # offset = how far the wheel stands forward of the place where the pin fits its hole. Sheet: stick along the thick spoke, 10 o'clock
    def free_roll(s, at):
        ok = [k for k in range(at-4, at+40) if both(turned_wheel(s, k), P[s]) < 1]; i = min(ok, key=lambda k: abs(k-at)); j = i
        while j+1 in ok: j += 1
        return i-at, j-at
    for t, w in (("thick spoke", {1: 30, -1: -150}), ("two thin spokes", {1: -29, -1: -32})):
        q = {s: free_roll(s, w[s]) for s in (1, -1)}; print(f"  stick on the {t}, 10 o'clock: the pin goes in, but BETWEEN two spokes (wheel moved {q[1][0]} / {q[-1][0]} degrees). Then the wheel rolls on by {q[1][1]-q[1][0]} / {q[-1][1]-q[-1][0]} degrees = {math.radians(q[1][1]-q[1][0])*R/10:.1f} / {math.radians(q[-1][1]-q[-1][0])*R/10:.1f} cm at the rim until it is held")
    print("  stick on the thick spoke, pin in its HOLE: sticks lie level, front stick through rear stick " + f([both(stick(1, -90, 1), stick(-1, -90, 1))]))
    def worst(s, d, off):
        k = stick(s, d, s, off); a = [both(k, fixed)]
        for q in range(0, 91, 15):
            p = put_pin(s, 1, False); p.apply_translation((-s*(XA-PR), 0, -R)); p.apply_transform(trimesh.transformations.rotation_matrix(math.radians(TURN(s)*q), [0, 1, 0])); p.apply_translation((s*(XA-PR), 0, R)); a.append(both(k, p))
        return max(a)
    print("  stick on the two thin spokes, 11 o'clock, pin in its HOLE, pushed in and turned: " + f([worst(1, -31, 10.5), worst(-1, -28, 10.5)]))
    for off in (10.5, 14, 17): print(f"  the same at 10 o'clock, stick {off} mm beside the middle of the wheel: " + f([worst(1, -60, off), worst(-1, -60, off)]))
