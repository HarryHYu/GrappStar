"""Third look, state dac5ef34. The joint plate again: does the overlap with print error sit in the keys or only on the big flat face, where the plate simply stands off?"""
from lib import *
def fat(s, d): return s.minkowski_sum(Manifold.cube((2*d,)*3, True)) if d else s
sp, rr = S("splice"), S("rail_rear")+S("rail_front")
for d in (.05, .1, .12, .15, .2):
    print(f"{d:.2f} too fat on every face; plate standing off by 0, 0.1, 0.2, 0.3, 0.4 mm:", [round((fat(sp, d).translate((0, o, 0)) ^ fat(rr, d)).volume(), 1) for o in (0, .1, .2, .3, .4)], "mm3 in the way")
