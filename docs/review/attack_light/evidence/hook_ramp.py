"""The smallest repair of the hooks: a ramp under the front of the nose. Does the sled then lift them by itself, and do they still hold?"""
from lib import *
h = S("hook"); sl = S("sled")
cut = Manifold.hull_points(np.array([(x, y, z) for y in (0., 40.) for x, z in ((8.3, .8), (11.6, 5.2), (12.5, 5.2), (12.5, .0), (8.3, .0))]))
h2 = h - cut; print("taken off", round(h.volume()-h2.volume()), "mm3 of", round(h.volume()), "; flat left under the nose from x 6.0 to 8.3")
need = []
for d in np.arange(16, -.1, -.5):
    a = next((a for a in np.arange(0, 20, .25) if (rot(h2, float(a), PIN) ^ sl.translate((float(d), 0, 0))).volume() < .05), None); need.append(a)
print("angle the hook needs while the sled comes in (0.5 mm steps):", [float(q) for q in need])
print("largest jump between two steps:", max(abs(a-b) for a, b in zip(need, need[1:]) if a <= b), "deg; it needs", max(need), "deg at most; the hook has room for 14")
u = math.atan2(4.4, 3.3); up = math.cos(u)*31.5; back = math.sin(u)*3.5
for mu in (.2, .3, .5): print(f"   push on the ramp, rubbing {mu}: lifts with {31.5*(math.cos(u)-mu*math.sin(u)) - 3.5*(math.sin(u)+mu*math.cos(u)):.1f} mm of lever (plus = opens)")
print("holds after the repair: sled stops after", next(d for d in np.arange(0, 9, .25) if (sl.translate((float(d), 0, 0)) ^ h2).volume() > .5), "mm")
F = F_SP; print(f"nose, {F:.0f} N on the lower 2.5 mm:", round(6*F*2/(8.3*3.5**2), 1), "MPa of 40")
