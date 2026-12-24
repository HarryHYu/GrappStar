"""Can the leg motor's shaft stay uncut (29.97 mm tip to tip) in the printed plastic dart?  Against the CAD (kedge/out37).  python uncut.py -> uncut.txt"""
import sys, os, numpy as np, trimesh; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../dart_one_evening"); from paths import M
o = []; say = lambda t: (o.append(t), print(t))
def V(a, b): r = trimesh.boolean.intersection([a, b], engine="manifold"); return (0., None) if r.is_empty else (r.volume, r.bounds)
def mv(m, d): m = m.copy(); m.apply_translation(d); return m
def shaft(h): s = M("leg_shaft").copy(); v = s.vertices.copy(); v[:, 1] *= h/9.5; s.vertices = v; return s
for h, n in ((9.5, "CUT, 4.5 mm stay"), (29.97/2, "UNCUT, 10 mm on each side")):
    s = shaft(h); say(n)
    for k, t in (("frame", "body"), ("cap_L", "left cap"), ("cap_R", "right cap"), ("leg_coupler_L", "left six-sided piece"), ("leg_coupler_R", "right six-sided piece"), ("righting_leg", "leg")):
        v, b = V(M(k), s); say(f"  in its place, {t}: " + ("free" if v < .02 else f"{v:.1f} mm3 in the way, y {b[0][1]:.1f} to {b[1][1]:.1f}"))
    w = max((V(M("frame"), mv(s, (0, 0, -d)))[0], d) for d in range(0, 31)); say(f"  motor comes in from below: " + ("free all the way" if w[0] < .02 else f"the body is in the way, worst {w[0]:.0f} mm3 at {w[1]} mm below"))
    w = max((V(mv(M("righting_leg"), (0, 0, d)), s)[0], d) for d in np.arange(0, 15, .5)); say(f"  leg comes down from above over the shaft: " + ("free all the way" if w[0] < .02 else f"in the way, worst {w[0]:.0f} mm3 at {w[1]} mm above its place"))
for s, n in ((1, "left"), (-1, "right")):
    a, b = sorted((s*9., s*15.3)); t = trimesh.creation.box((3.5, b-a, 27.5)); t.apply_translation((33, (a+b)/2, -2.2)); v, q = V(M("frame"), t); say(f"notch the {n} wall would need: 3.5 mm wide, {np.ptp(q, axis=0)[1]:.1f} deep, {np.ptp(q, axis=0)[2]:.0f} mm high, {v:.0f} mm3 of plastic, inside a gap of about 20 mm")
say("Tilting in: the shaft is 30 mm long, the gap 19.8, so the motor would have to lean 49 degrees; the pocket round its gear box leaves 0.3 mm a side.")
open(H+"/uncut.txt", "w").write("\n".join(o)+"\n")
