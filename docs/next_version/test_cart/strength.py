"""Hand sums for the test cart.  python strength.py"""
from cart import *
W, J, PULL = 5*9.81, 3., 70.; q = W*J/4; print(f"5 kg with a jerk of 3: {W*J:.0f} N, {q:.0f} N a wheel; worst case two wheels carry all: {2*q:.0f} N\nPLA breaks at about 50 MPa along its layers, 25 allowed across them (careful, guessed)")
def sec(rs):
    """list of (width, z0, z1): area, middle, I"""
    A = sum(b*(t-u) for b, u, t in rs); c = sum(b*(t-u)*(t+u)/2 for b, u, t in rs)/A; I = sum(b*(t-u)**3/12+b*(t-u)*((t+u)/2-c)**2 for b, u, t in rs); return A, c, I, min(I/(max(t for _, _, t in rs)-c), I/(c-min(u for _, u, _ in rs)))
r = AX/2; y = np.linspace(-r, 4.6, 2001); w = 2*np.sqrt(np.maximum(r*r-y*y, 0)); A = np.trapezoid(w, y); c = np.trapezoid(w*y, y)/A; Z = np.trapezoid(w*(y-c)**2, y)/max(c+r, 4.6-c); arm = .8+HUBH/2
o = [("axle, bending at the deck", 2*q*arm/Z, 50)]
span = R*math.radians(62)*.97; Zr = WW*RIM**2/6; o += [("wheel rim between two spokes, one wheel's share", q*span/8/Zr, 50), ("wheel rim, double share", 2*q*span/8/Zr, 50), ("spoke pressed", 2*q/(4.6*9), 50)]
for f, t in ((PULL/2, "pull of 70 N, two wheels hold it"), (PULL, "pull of 70 N, ONE wheel holds it"), (3*PULL/2, "jerk 210 N, two wheels hold it")): F = f*R/PR; g = .8+HUBH-WW+3; o.append((f"locking pin, {t}: {F:.0f} N", F*g/(PS**3/6), 50)); 
F = PULL*R/PR; o += [("spoke from the hub to the pin, ONE wheel holds 70 N", F*(PR-HR-HUB)/(WW*9**2/6), 50), ("frame round the pin, one side wall takes all, ONE wheel", F*SLOT/4/(WW*4.6**2/6), 50), ("hole in the ear pressed by the pin", F/(PS*EAR), 50)]
h = TOP-T/2-TIE[1]; A, c, I, Zs = sec([(4, BELLY, TOP-T), (12, TOP-T, TOP)])
for f, t in ((PULL, "70 N"), (3*PULL, "210 N")): o += [(f"spine behind the eye, {t}", f*h/Zs+f/A, 50), (f"eye, {t} from 30 degrees to the side, across the layers", f*.5*h/(20*100/6)+f*.87*h/(10*400/6), 25)]
net = 2*HALF-2*(30+25); A, c, I, Zd = sec([(6.4+4, BELLY, TOP-T), (net, TOP-T, TOP)]); o.append(("deck between the axles, jerk of 3, in the windows", W*J*BASE/8/Zd, 50)); sag = 5*W*BASE**3/(384*3000*I)
bad = 0
for n, s, lim in o: print(f"  {n:62s} {s:5.1f} MPa of {lim}: factor {lim/s:4.1f}")
print(f"deck sags {sag:.1f} mm under 5 kg")
print("\nTipping over the front wheels, hard ground, level pull at the eye:")
for m in (2, 3, 5): print(f"  {m} kg: rear wheels lift at {m*9.81*BASE/2/TIE[1]:.0f} N = {m*BASE/2/TIE[1]:.1f} kg on the scale")
print(f"  dug in to the axles the eye is {TIE[1]-R:.1f} mm above the sand and the wheels push {R/2:.0f} mm below it: 5 kg lifts at {5*9.81*BASE/2/(TIE[1]-R+R/2):.0f} N, 2 kg at {2*9.81*BASE/2/(TIE[1]-R+R/2):.0f} N")
print("  sideways, bottles on it (weight point about 125 mm high): falls at a slope of %.0f degrees" % math.degrees(math.atan((HALF+10)/125)))
