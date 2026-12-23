"""Where does the loose line have to go? Straight pull from the scoop's line hole to the notch, for every place of the scoop: what stands in the way."""
from lib import *
import sys; sys.path.insert(0, B+"/../../one_scoop"); import scoop_cad as SC
sl, pu = S("sled"), S("pusher")
leg = to_rail(S("front_leg")); xm = deck_xyz(394, 0, -3.5)[0]; zr = deck_xyz(394, 0, 0)[2]+2
tl = lambda q: np.array(to_rail(Manifold.cube((.002,)*3).translate(tuple(np.array(q, float)-.001))).bounding_box()[:3])
notch = tl((xm, -77, zr-7.4)); print("bottom of the notch in the rail frame", notch.round(0), "; opening at the top 16 wide, 8 deep; deck height", round(zr-8))
rail = {"rail": S("rail_rear")+S("rail_front"), "right ring": S("bumper_TPU", True), "red bar": S("red_bar"), "front leg": leg, "block": S("hook_block"), "hooks": S("hook")+S("hook", True)}
for f in (.70, .60):
    p = SC.par(f); m = SC.solid(p); s = man(m).rotate((0, 0, 180)); b = s.bounding_box(); s = s.translate((0, 0, 4.05-b[2])); e = SC.eye(p); e = np.array([-e[0], 0, e[2]+4.05-b[2]])
    lo, hi = 0., 260.
    for _ in range(18): c = (lo+hi)/2; lo, hi = (c, hi) if (s.translate((c, 0, 0)) ^ pu).volume() > .5 else (lo, c)
    s = s.translate((hi, 0, 0)); e[0] += hi; b = s.bounding_box(); print(f"\nscoop {f}: line hole at x {e[0]:.0f}, z {e[2]:.0f}; widest edge leads, to y +-{b[4]:.0f} at x {b[3]:.0f}; free length hole to notch {np.linalg.norm(notch-e):.0f} mm")
    side = min((round(d), leg.min_gap(s.translate((float(d), 0, 0)), 30)) for d in range(120, 330, 10)); g = min(leg.min_gap(s.translate((float(d), 0, 0)), 30) for d in range(120, 330, 10)); print(f"  smallest gap of the scoop to the notch's arm while it passes: {g:.1f} mm; pushed 3 mm to the right {min(leg.min_gap(s.translate((float(d), -3., 0)), 30) for d in range(120, 330, 10)):.1f}")
    last = None
    for d in range(0, 480, 10):
        E = e+[d, 0, 0]; v = notch-E; L = np.linalg.norm(v); u = v/L; q = E+u*9
        x = np.cross([0, 0, 1], u); x /= np.linalg.norm(x); R = np.column_stack([x, np.cross(u, x), u]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = q
        cyl = Manifold.cylinder(L-9-14, .6, .6, 10).transform(M[:3, :4]); sd = min(d, 241)
        hit = [("scoop at rail frame "+str(np.round((lambda c: (np.array(c[:3])+c[3:])/2)((cyl ^ s.translate((float(d), 0, 0))).bounding_box())-[d, 0, 0]).tolist())) for _ in (0,) if (cyl ^ s.translate((float(d), 0, 0))).volume() > .05] + [k for k, w in {**rail, "sled": sl.translate((sd, 0, 0)), "pusher": pu.translate((sd, 0, 0))}.items() if not (k == "red bar" and d) and not (k == "front leg") and (cyl ^ w).volume() > .05]
        if hit != last: print(f"  scoop {d:3d} mm on: straight line {L:3.0f} mm, slack {np.linalg.norm(notch-e)-L:4.0f}; in the way: {hit or 'nothing'}"); last = hit
t = tri("line_tray"); print("\ntray: floor z 27.2, walls to 43, front lip to 32, inner wall beside the pawl's tab to 35; the tab stands to z", tri("pawl").bounds[1][2], "=", round(tri("pawl").bounds[1][2]-27.2, 1), "mm above the floor")
