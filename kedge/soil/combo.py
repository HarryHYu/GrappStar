"""9. The two cheap changes together, and the arm angle in soils where the drills are torque limited"""
from changes import *
from drill_in import torque, STALL
for nm, d in (("today", DART), ("60 deg", D(theta=60)), ("7 mm longer", D(tip=109.63)), ("60 deg and 7 mm longer", D(theta=60, tip=109.63))):
    v = [med(cl, d, {}) for cl in ("dry loose sand", "dry firm sand", "damp sand", "dug loose bed", "settled moist loam")]
    L = (d["tip"] - 32 / math.sin(R(d["theta"]))) / 1e3; t = [torque(L, d["theta"], c * 1e3, 30, 16e3, .75) for c in (5, 8)]
    print(f"{nm:24s} depth {d['tip']*math.sin(R(d['theta']))-32:.0f} mm, in soil {L*1e3:.0f} mm:", " ".join(f"{x:.1f}" for x in v), "N; torque per drill c 5 / 8 kPa: %.3f / %.3f N m" % tuple(t), flush=True)
