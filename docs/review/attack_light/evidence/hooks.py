from lib import *
h = S("hook"); sl = S("sled"); pu = S("pusher"); bl = S("hook_block")
m = tri("hook"); c = m.center_mass; dx, dz = c[0]-PIN[0], c[2]-PIN[1]; g = 6.8e-3*9.81
print(f"1 weight of a hook: middle {dx:.1f} mm in front of its pin, {dz:.1f} above. On the 27 deg rail it turns {'SHUT' if dx*math.cos(T) > dz*math.sin(T) else 'OPEN'} with {g*(dx*math.cos(T)-dz*math.sin(T)):.2f} N mm; hangs still shut until the rail stands at {math.degrees(math.atan2(dx,dz)):.0f} deg")
print("2 sled comes from the front, hook lies shut: first touch and where it pushes")
for d in np.arange(20, 0, -.25):
    v = sl.translate((float(d), 0, 0)) ^ h
    if v.volume() > .3:
        b = v.bounding_box(); z = (b[2]+b[5])/2; x = (b[0]+b[3])/2
        print(f"   sled still {d:.2f} mm in front of its place, touch at x {x:.1f}, z {b[2]:.1f} to {b[5]:.1f}; the pin is at z 6.5: the push to the rear, {6.5-z:.1f} mm under the pin, turns the hook {'DOWN (it blocks)' if z < 6.5 else 'up'}"); break
for a in range(0, 20):
    H = rot(h, a, PIN)
    if max((sl.translate((float(d), 0, 0)) ^ H).volume() for d in np.arange(0, 20, 1.)) < .3: print(f"   the hook has to be held {a} deg up by hand until the sled is in its place"); break
print("   front face of the nose:", [f"z {z}: x {max(p[:,0].max() for p in (h ^ Manifold.cube((60, 30, .4)).translate((-10, 0, z))).project().to_polygons()):.1f}" for z in (1.2, 4, 8, 11)])
print("3 is the hook pushed shut by the spring? lever in mm (+ shut), contact height z, lean of the touching faces")
for z in (1.0, 2.5, 4.0): print(f"   z {z}:", {l: round((6.6+20)*math.sin(math.radians(l))-(6.5-z)*math.cos(math.radians(l)), 1) for l in (15, 12, 9, 6)}, "deg lean")
print("   rubbing at 0.2 adds", round(.2*(26.6*math.cos(math.radians(15))+4*math.sin(math.radians(15))), 1), "mm on the shut side; 0.4 mm of print error on the 3.9 mm high face changes the lean by", round(math.degrees(math.atan(.4/3.9)), 1), "deg")
print("4 how far in: overlap of nose and window edge in height:", "nose reaches down to z 0.9, the edge starts at 0.5 and ends at 4.0")
for up in (0, .4, .8, 1.5, 2, 3):
    H = rot(h, math.degrees(up/26.6), PIN); d = next((d for d in np.arange(0, 12, .25) if (sl.translate((float(d), 0, 0)) ^ H).volume() > .5), None); print(f"   nose {up} mm too high (dirt under it, bad print): sled stops after {d} mm")
print("5 the screw that is the pin: seat y 25, 8 long: reaches y 17. Hook from y 11.7 to 20, outer holder 21 to 26, inner holder 7.4 to 11")
F = F_SP; print(f"   it never reaches the inner holder. So it stands out from ONE side: {F*(23-15.85):.0f} N mm, steel {F*(23-15.85)/(math.pi*2.4**3/32):.0f} MPa (fine); only {20-17} mm of it in the insert")
print("6 cord: force at z 40 to open one loaded hook, rubbing 0.2 / 0.3 / 0.5:", [round(F*(3.0+u*26.7)/33.5, 1) for u in (.2, .3, .5)], "N")
