"""Newest way of the line: from the front end of the rail along its top to the scoop. Does it lie on something beside the red bar? Does it pass over the bar?"""
from lib import *
import sys; sys.path.insert(0, B+"/../../one_scoop"); import scoop_cad as SC
bar = S("red_bar"); rail = S("rail_rear")+S("rail_front"); xe = rail.bounding_box()[3]
print("red bar on the rail: y", [round(v, 1) for v in ((bar ^ Manifold.cube((400, 60, 60)).translate((0, -60, .3))).bounding_box()[1::3])], "; right edge of the rail's top y", round((rail ^ Manifold.cube((20, 200, 3)).translate((130, -100, -3))).bounding_box()[1], 1), "-> width left for the line beside the bar: 0 mm")
top = bar.bounding_box()[5]; pu = S("pusher")
for f in (.70, .60):
    p = SC.par(f, keelx=1.5); s = man(SC.solid(p)).rotate((0, 0, 180)); b = s.bounding_box(); s = s.translate((0, 0, 4.05-b[2])); lo, hi = 0., 260.
    for _ in range(18): c = (lo+hi)/2; lo, hi = (c, hi) if (s.translate((c, 0, 0)) ^ pu).volume() > .5 else (lo, c)
    s = s.translate((hi, 0, 0)); ztop = s.bounding_box()[5]; q = s ^ Manifold.cube((400, 40, 2)).translate((-100, -20, ztop-1.5)); xa = q.bounding_box()[3]
    z = ztop*(xe-149)/(xe-xa); print(f"scoop {f}: highest place z {ztop:.0f} at x {xa:.0f}; line pulled straight from there to the rail's end passes the bar at z {z:.0f}; bar's top {top:.0f}, lifted 20.5 to come out {top+20.5:.0f}; room {z-top-20.5:.0f} mm")
