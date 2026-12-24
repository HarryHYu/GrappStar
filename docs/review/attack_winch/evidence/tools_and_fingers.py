"""Tools: straight driver (shank 6 mm) and L key at every screw of the hand winch; the soft fingers; the line's knot; what touches the table."""
from wlib import *; import itertools
fr, sh, dr, pl, ci, co, ck, fd, fc = (S[k] for k in ("frame", "shaft", "drum", "plate", "cin", "cout", "crank", "fdrum", "fcol")); Y0 = n["Y0"]
RI = tf.mul(INV, tf.I4)
def pt(u, y, ww): return tf.apply(RI, np.array([[u, y, ww]], float))[0]
def cyl_from(p, d, r, L, off=0.):
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross((0, 0, 1), d); 
    R = np.eye(3) if np.linalg.norm(a) < 1e-6 else None
    x = np.cross(d, (0, 1, 0)) if abs(d[1]) < .9 else np.cross(d, (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); M = np.column_stack([x, y, d, np.array(p)+d*off]); return m3.Manifold.cylinder(L, r, r, 24).transform(M)
back = pt(-10, 0, 0)-pt(0, 0, 0); back = back/np.linalg.norm(back)
print("direction 'to the rear' in the drum's frame", back.round(2))
full = {"frame": fr, "shaft": sh, "drum": dr, "plate": pl, "collar": co, "soft finger drum": fd, "soft finger collar": fc}; empty = {"frame": fr}
def reach(tag, p, d, there, head):
    for r, nm in ((2.0, "driver shank 4 mm"), (3.0, "6 mm"), (4.0, "8 mm")):
        L_ = next((L for L in range(120, 4, -4) if all(ov(cyl_from(p, d, r, L, head), o) < .3 for o in there.values())), 0); blk = [k for k, o in there.items() if ov(cyl_from(p, d, r, 120, head), o) > .3]
        print(f"   {tag}, {nm}: straight room {L_} mm", blk or "")
for (y, ww) in D.WINCH_SCREWS:
    t = W.FR_LUG if y > 0 else W.FR_FRONT; p = pt(w["u_block"]-t, y, ww); print("wall screw y", y, "at", p.round(1)); reach("frame empty", p, back, empty, 0.5); reach("winch complete", p, back, full, .5)
print("soft fingers' screws, frame empty")
for nm, yc, bk in W.fingers(m["P"]): p = pt(w["u_block"]-W.FR_FRONT-bk-W.FIN_T0, yc, W.FIN_FOOT); reach(nm, p, back, {**empty, "itself": fd if nm == "drum" else fc, "other": fc if nm == "drum" else fd}, .2)
print("SOFT FINGERS the wrong way: turned round (foot's other side up) or upside down do they sit?")
b = bb(fd)
print("SOFT FINGER, how far pressed: drum", round(ov(fd, dr), 1), "mm3, collar", round(ov(fc, ci), 1), "mm3")
print("way of drum and collar from behind and above with the soft fingers in place, overlap with them (they bend):", [round(max(ov((dr+ci).translate((-.7*q, -.7*q, 3.)), f) for f in (fd, fc)), 1) for q in (30, 20, 10, 5, 0)])
print("SPACE for a finger tip (12 mm) between drum's rim and round wall:", round(bb(dr)[2]-0, 1), "; collar out and middle wall", round(co.min_gap(fr, 30), 2))
print("frame stands on its floor; lowest part besides the frame, up is -y: frame", bb(fr)[4], "others", {k: bb(o)[4] for k, o in full.items() if k != 'frame'}, "crank circle radius 123 reaches", round(110+13-(bb(fr)[4]), 0), "mm under the floor")
