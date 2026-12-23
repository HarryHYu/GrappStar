from lib import *
import sys
sys.path.insert(0, os.path.join(B, "../../one_scoop"))
bar1 = S("red_bar"); bar0 = bar1.translate((-49, 0, 0)); sl, pu = S("sled"), S("pusher"); rr = S("rail_rear")+S("rail_front"); hk = S("hook")+S("hook", True)
import scoop_cad as SC
for f in (.70, .60):
    m = SC.solid(SC.par(f, keelx=1.5)); print("scoop", f, m.extents.round(0), round(m.volume*1.24e-3), "g")
    s = man(m).rotate((0, 0, 180)); b = s.bounding_box(); s = s.translate((0, 0, 4.05-b[2])); s0 = b
    lo, hi = 0., 260.
    for _ in range(18):
        c = (lo+hi)/2; lo, hi = (c, hi) if (s.translate((c, 0, 0)) ^ pu).volume() > .5 else (lo, c)
    s = s.translate((hi+.05, 0, 0)); b = s.bounding_box(); print("  seated: x", round(b[0]), "to", round(b[3]), " y", round(b[1]), round(b[4]), " z to", round(b[5]))
    print("  red bar in the REAR holes with the scoop on:", round((s ^ bar0).volume()), "mm3 in the way;  FRONT holes:", round((s ^ bar1).volume()))
    for up in (0, 5, 10, 15, 20, 25, 30, 40, 60): 
        if (s ^ bar0.translate((0, 0, up))).volume() < .5: print("    rear bar is free of the scoop only when lifted", up, "mm"); break
    print("  hooks opened 14 deg touch the scoop:", round((s ^ (rot(S('hook'), 14, PIN)+rot(S('hook', True), 14, PIN))).volume(), 1))
    print("  sled with scoop drawn from the front, rail and rings free on the way:", max(round((s.translate((float(d), 0, 0)) ^ (rr+S('bumper_TPU')+S('bumper_TPU', True))).volume(), 1) for d in np.arange(0, STROKE+1, 163/8)))
print("bar pins reach", round(-bar1.bounding_box()[2]), "mm under the rail's top: it has to be lifted that far to come out")
g = [round(max(0, (bar1.translate((0, 0, u)) ^ rr).volume()), 1) for u in (0, 5, 10, 21)]; print("play of the bar in its holes: 0.3 mm on each side; overlap while lifting", g)
