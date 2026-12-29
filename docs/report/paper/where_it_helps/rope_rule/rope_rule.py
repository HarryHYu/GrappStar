"""How high may the rope leave the rover? The formula, the table, and checks against the big sum and against pull.py. CALCULATED, NOT TESTED.  python rope_rule.py -> rope_rule.txt"""
import math, os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE+"/../target", HERE+"/../../../../../jetson_smart"]; from target import *; from smart_rover.pull import Rover, tipping_pull
HERE = os.path.dirname(os.path.abspath(__file__))
cos, sin = lambda b: math.cos(math.radians(b)), lambda b: math.sin(math.radians(b))
def height(a, z, x, b=0.): return 2/3*(a*cos(b)+z*sin(b))/(x*cos(b)+sin(b))
def model(M): L = .3*(M/5)**(1/3); deck = L/2; return L, .06*(M/5)**.29, deck, (M*.35*L+deck+.05)/(M+1)          # wheelbase, wheel radius, deck, balance point with a 1 kg kit in the middle of the deck
def middle(M, two): return float(grain(M, 1.)[2])+.25*.2/.7 if two else .43


if __name__ == "__main__":
    o = ["CALCULATED, NOT TESTED. Centimetres above the floor on hard ground. Model rover, kit of 1 kg in the middle of the deck. Middle pull, wheels in to the axles, turning.", "  kg wheelbase axle deck | a third | level, 10, 20 degrees: set 1 | set 2 | winch 60 N | really tips at a third, of 100: set 1 level, 20 deg, blocked | set 2 the same"]
    for M_ in (3., 5., 7., 10., 20., 30.):
        L, R, deck, z = model(M_); tips = []
        for two in (False, True):
            w = rovers(40000, 7, P, (M_,), two); S, D, T = ground(w, np.ones(40000)); live = ~w["dead"]; tips += [100*(((D-T)*cos(b)+sin(b))[live] > (L/2*cos(b)+z*sin(b))/(L/3)).mean() for b in (0, 20)]+[100*(S > 1.5).mean()]
        h = [100*height(L/2, z, middle(M_, two), b) for two in (False, True) for b in (0, 10, 20)]; o.append(f"{M_:4.0f} {100*L:6.0f} {100*R:6.0f} {100*deck:4.0f} | {100*L/3:4.0f}    | "+" ".join(f"{q:3.0f}" for q in h[:3])+" | "+" ".join(f"{q:3.0f}" for q in h[3:])+f" | {100*2/3*(M_+1)*G*L/2/60:3.0f} | "+" ".join(f"{q:3.0f}" for q in tips))
    o.append("\nCHAIN, light launcher cocked by hand, of 100 that need more than reversing: the anchor saves")
    for two in (False, True):
        w = rovers(40000, 1, P, two=two); k = more(w); o.append(f"  set {1+two}: "+", ".join(f"{100*r:.0f} cm {100*play(w, P, **dict(M['light launcher, cocked by hand'], rope=r))['anchor'][k].mean():.1f}" for r in (.55, .21, .18, .12, .10, .08))+f", a third {100*play(w, P, **dict(M['light launcher, cocked by hand'], rope='third'))['anchor'][k].mean():.1f}")
    r = Rover(); m, a, z, h, over = r.balance(); o.append(f"\nAGAINST pull.py (today's launcher, {m:.0f} kg, a {100*a:.1f} cm, rope {100*h:.0f} cm up), N: level and 20 degrees")
    for s in (4., 1.): t = math.atan((h-.02)/s); o.append(f"  anchor {s:.0f} m away: pull.py {tipping_pull(r, s):.1f} and {tipping_pull(r, s, 20):.1f}, formula "+" and ".join(f"{m*G*(a*cos(b)+z*sin(b))/(h*math.cos(t)+over*math.sin(t)):.1f}" for b in (0, 20)))
    o.append("\nTWO ROVERS FROM THEIR MAKERS' FILES (wheelbase, balance point, mass; no measured tipping pull found)")
    for nm, m, a, z, L in (("Husky", 46.0, .2554, .194, .512), ("Jackal", 18.4, .119, .131, .262)): o.append(f"  {nm}: {m:.0f} kg, a {100*a:.1f} cm; a third {100*L/3:.0f} cm, by its own balance point {100*2/3*a:.0f} cm; from 30 cm it would tip at {m*G*a/.3:.0f} N = {a/.3:.2f} of its weight")
    o.append("\nWHERE THE ROPE LEAVES, anchor 2 cm deep: lever in cm for an exit 10 cm ahead of the front axle, over it, 10 cm behind it")
    for h in (.30, .18):
        for s in (4., 1.): t = math.atan((h+.02)/s); o.append(f"  {100*h:.0f} cm high, anchor {s:.0f} m away: "+", ".join(f"{100*(h*math.cos(t)+e*math.sin(t)):.1f}" for e in (.1, 0, -.1)))
    open(HERE+"/rope_rule.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
