"""Second look, state 79a9d97e: band path in front of the foot, rear foot under the blow, red bar and scoop, tray, print files."""
from lib import *
import sys, glob; sys.path.insert(0, B+"/../../one_scoop"); import scoop_cad as SC
foot = S("rear_foot"); rf = to_rail(foot); rr = S("rail_rear"); h = S("hook")+S("hook", True); sl, pu, bl, pin, bar = (S(n) for n in ("sled", "pusher", "hook_block", "hook_pin", "red_bar")); rails = rr+S("rail_front")
def rod(a, b, r):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; x = np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0)); x /= np.linalg.norm(x); M = np.column_stack([x, np.cross(d, x), d, a]); return Manifold.cylinder(L, r, r, 16).transform(M)
print("1 a way for the band: over both hooks, through the notches, then under the rail IN FRONT of the foot")
for xu in (-2., 0., .5, 1.):
    r = .7; p = [(-2, 20.8, 11), (-2, 25.3, .8), (-2, 25.3, -4.3), (xu, 15.3, -24.8), (xu, -15.3, -24.8), (-2, -25.3, -4.3), (-2, -25.3, .8), (-2, -20.8, 11), (-2, 20.8, 11)]
    band = Manifold.batch_boolean([rod(a, b, r) for a, b in zip(p, p[1:])], __import__("manifold3d").OpType.Add)
    print(f"   under the rail at x {xu}:", {n: round((band ^ s).volume(), 1) for n, s in (("foot", rf), ("rail", rr), ("sled drawn", sl), ("sled 0.9 further back", sl.translate((-.9, 0, 0))), ("block", bl), ("pusher", pu))}, "loop", round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))), "mm round")
print("2 rear foot, 1000 N along the rail at its step: stress across the layers at each height (deck frame, layers lie flat)")
X, _, Z = deck_xyz(-10, 0, -6); print(f"   step at x {X:.1f}, height {Z:.1f} mm over the deck")
worst = []
for z in np.arange(1, Z-3, 1.):
    m = foot.slice(float(z)); polys = m.to_polygons(); A = Sx = Ixx = 0; pts = []
    for q in polys:
        x, y = q[:, 0], q[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1); c = x*y2-x2*y; A += c.sum()/2; Sx += ((x+x2)*c).sum()/6; Ixx += ((x*x+x*x2+x2*x2)*c).sum()/12; pts += [x]
    # only the block that carries the step (|y| < 12.5), the two side posts belong to the screws
    m = m ^ __import__("manifold3d").CrossSection.square((300, 25), True); A = Sx = Ixx = 0; pts = []
    for q in m.to_polygons():
        x, y = q[:, 0], q[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1); c = x*y2-x2*y; A += c.sum()/2; Sx += ((x+x2)*c).sum()/6; Ixx += ((x*x+x*x2+x2*x2)*c).sum()/12; pts.append(x)
    if A < 1: continue
    x = np.concatenate(pts); c = Sx/A; I = Ixx-A*c*c; Fx, Fz = 1000*math.cos(T), 1000*math.sin(T); M = Fx*(Z-z) - Fz*(X-c); s = max(Fz/A+abs(M)*(x.max()-c)/I if M < 0 else Fz/A+abs(M)*(c-x.min())/I, 0); worst.append((round(s, 1), float(z), round(A), round(x.min(), 1), round(x.max(), 1)))
worst.sort(reverse=True); print("   three worst (MPa, height, area, from x, to x):", worst[:3], " 25 allowed")
Fx, Fz = 891., 454.; b = foot.bounding_box(); xs = (-8, 16); c0 = deck_xyz(-39, 0, 0)[0]
print(f"   foot plate x {b[0]:.0f} to {b[3]:.0f}; deck screws at x {c0-8:.0f} and {c0+16:.0f}, all four; it wants to tip forward over its front edge x {b[3]:.0f}: pull M = {Fx*Z:.0f} N mm forward, {Fz*(b[3]-X):.0f} from the lift")
M = Fx*Z+Fz*(b[3]-X); arms = [b[3]-(c0-8), b[3]-(c0+16)]; k = M/(2*sum(a*a for a in arms)); print("   pull in each deck screw (rear pair, front pair):", [round(k*a) for a in arms], "N if this foot carries all")
print("3 red bar, 26 high, against the leaving scoop")
for f in (.70, .60):
    s = man(SC.solid(SC.par(f, keelx=1.5))).rotate((0, 0, 180)); q = s.bounding_box(); s = s.translate((0, 0, 4.05-q[2])); lo, hi = 0., 260.
    for _ in range(18): c = (lo+hi)/2; lo, hi = (c, hi) if (s.translate((c, 0, 0)) ^ pu).volume() > .5 else (lo, c)
    s = s.translate((hi+.05, 0, 0)); g = next((float(d) for d in np.arange(0, 30, .25) if (s.translate((float(d), 0, 0)) ^ bar).volume() > 1), None); v = s.translate((g+1, 0, 0)) ^ bar; q = v.bounding_box(); print(f"   scoop {f}: meets the bar after {g} mm, at height z {q[2]:.1f} to {q[5]:.1f}, y {q[1]:.0f} to {q[4]:.0f}; the bar in its sockets", round((bar ^ rails).volume(), 1), "mm3")
    for lean in (5, 10, 15):                                   # does the scoop climb over it when it is thrown up in front?
        t = rot(s, lean, (s.bounding_box()[0]+5, 4.)); print(f"      front thrown up {lean} deg: still stopped" if any((t.translate((float(d), 0, 0)) ^ bar).volume() > 1 for d in np.arange(0, 60, 2)) else f"      front thrown up {lean} deg: passes over")
print("4 files"); 
for f in sorted(glob.glob(B+"/print/*.stl")):
    m = trimesh.load(f); n = os.path.basename(f)[:-4]; o = tri(n); e = m.extents.round(1); print(f"   {n:12s} closed {m.is_volume}, bodies {len(m.split())}, same volume as drawn {abs(m.volume-o.volume) < 1}, {e.tolist()}, on the bed {(m.section((0,0,1),(0,0,m.bounds[0][2]+.1)).to_2D()[0].area):.0f} mm2")
