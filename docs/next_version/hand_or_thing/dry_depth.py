"""Second look, made before reading IS_THE_SAND_DRY: 10 or 12 cm of dry sand under and around the cart.   python dry_depth.py > dry_depth.txt
CALCULATED by hand formulas (passive wedge, slip lines, rubbing), every input GUESSED in the ranges below. No soil was touched.
Cart 5 kg on 4 wheels, 10 cm high, 3 to 5 cm wide, sunk 5 cm. Pull = sand in front of the wheel + rubbing below (locked), or sand in front - what the turning rim pushes (turned).
All in per cent and kg against the same cart in deep dry loose sand."""
import numpy as np, math, sys, os
r = np.random.default_rng(1); N = 20000; G = 9.81; W = 5*G/4; Z = .05; U = r.uniform
b, phi, gam = U(.03, .05, N), np.radians(U(30, 34, N)), U(14000, 15200, N); side, back, grip = U(1.3, 2.2, N), U(.4, .9, N), U(.75, 1., N); dig = U(.0, .02, N)
def pull(phi=phi, gam=gam, c=0., bite=None):
    """kg of the whole cart: locked, turned. c = stickiness of the fill in Pa; bite = damp floor (1000 Pa sticky) at this depth in m"""
    kp = np.tan(math.pi/4+phi/2)**2*(1+.45*np.tan(phi)/.6)                                        # some rubbing on the wheel
    f = lambda z: (.5*kp*gam*z**2+2*c*np.sqrt(kp)*z)*b*side; mean = (1+back)/2                     # rear wheels run in a track
    A = b*Z; lock = f(Z)*mean+W*np.tan(phi)*.8+c*A*.5; z = Z+dig; thrust = W*np.tan(phi)*grip+c*A
    if bite is not None: thrust = thrust+np.where(z+.25*b > bite, 1000*A*.5, 0)                     # the rim stirs a quarter of its width deeper
    return 4*lock/G, np.maximum(0, 4*(f(z)*mean-thrust)/G)
def spiral(B, phi, d):
    s = min(1, math.sin(d)/math.sin(phi)); a = math.pi/4+phi/2-.5*(d+math.asin(s)); q = math.pi/2+phi-a; r0 = B*math.sin(a)/math.sin(math.pi-a-q); m = r0*math.sin(q); t = 0
    while q+t < math.pi*3/4+phi/2: m = max(m, r0*math.exp(t*math.tan(phi))*math.sin(q+t)); t += .01
    return m
P = lambda x: " / ".join(f"{q:.1f}" for q in np.percentile(x, (10, 50, 90)))
if __name__ == "__main__":
    k = r.integers(0, N, 4000); below = {n: np.array([spiral(b[i], phi[i], math.radians(r.uniform(*t))) for i in k])*100 for n, t in {"locked": (18, 28), "turned": (8, 28)}.items()}
    print("low / middle / high of 10, 50, 90 of 100\n(1) ground gives way down to, cm under the surface"); D = {"locked": 5+below["locked"], "turned": 5+100*dig[k]+below["turned"]}
    for n, v in D.items(): print(f"  {n}: {P(v)} | deeper than 10 cm in {100*np.mean(v>10):.0f}, than 12 in {100*np.mean(v>12):.0f}, than 18 in {100*np.mean(v>18):.0f} of 100")
    w = Z*np.tan(math.pi/4+phi/2)*100; print(f"  wedge at the surface: in front and to the side {P(w)} cm, with a curved base up to {1.6*np.max(w):.0f}")
    L0, T0 = pull(); print(f"  the formula's own pulls, only to see the size: locked {P(L0)} kg, turned {P(T0)} kg\n(2, 3) change against deep dry loose sand, kg (locked | turned)")
    C = {"floor damp at 10 cm": dict(bite=.10), "floor damp at 12 cm": dict(bite=.12), "damp stirred in, stickiness 50 Pa": dict(c=50.), "damp stirred in, 100 Pa": dict(c=100.), "damp stirred in, 200 Pa": dict(c=200.), "damp stirred in, 400 Pa": dict(c=400.), "not stirred, settled: 3 degrees and 4 % heavier": dict(phi=phi+math.radians(3), gam=gam*1.04), "dry fill all the same, 1 degree looser": dict(phi=phi-math.radians(1))}
    for n, q in C.items(): l, t = pull(**q); print(f"  {n:48s} {P(l-L0)} ({100*np.median(l/L0-1):+.0f} %) | {P(t-T0)}")
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../which_ground")); import turned_decides as M, random
    print("(4) limits 2.1 and 2.9: of 100 mornings possible / too close / none, if the trench adds a bias to the turned pull"); 
    for B in (-.4, -.2, 0., .2, .4, .7):
        o = []
        for T in (1.7, 2.5, 3.0):
            R = random.Random(7); v = [M.morning(R, max(.0, T+B)) for _ in range(6000)]; o.append(f"{100*np.mean([x < 2.1 for x in v]):3.0f} /{100*np.mean([2.1 <= x <= 2.9 for x in v]):3.0f} /{100*np.mean([x > 2.9 for x in v]):3.0f}")
        print(f"  bias {B:+.1f} kg:  truth 1.7: {o[0]}   truth 2.5: {o[1]}   truth 3.0: {o[2]}")
