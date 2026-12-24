"""Attack on the key of the ON plug, dart round 11. MEASURED on the final shapes kedge/out39 (the print file is compared first).
How far out of the CHARGE socket does the plug stop, when it is pushed there by mistake: whole key, thin key, finger broken off?
d = mm that the plug is still away from fully in. Mouth of the socket = 4.95. The pins end 0.2 under the mouth (JST's drawing): under about 4 the metal can touch, 0 = in.
   /tmp/v2/bin/python key.py > out/key.txt"""
import numpy as np, trimesh, manifold3d as m3, itertools, sys, os
from multiprocessing import Pool
R = os.path.abspath(os.path.dirname(__file__) + "/../../../.."); O = R + "/kedge/out39/"
mf = lambda v, f: m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
def part(n): z = np.load(O + n + ".npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True); return mf(t.vertices, t.faces)
def box(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
PLUG = box(152.05, 159.1, 1.9, 5.98, -16.35, -10.65) + box(159.0, 159.8, 1.1, 6.78, -17.15, -9.85)
for z_ in (-14.75, -12.25): PLUG = PLUG - box(150, 158.5, 4.45-.6, 4.45+.6, z_-.6, z_+.6)          # its two holes for the pins (a solid plug would stop on the pins and prove nothing)
def socket(n):
    y0, y1, z0, z1 = (1.05, 6.8, -17.2, -9.8) if n == 2 else (-6.8, -1.05, -17.2, -7.3); s = 1 if n == 2 else -1; a, b = sorted((s*6.0, s*1.85))
    m = box(150, 157, y0, y1, z0, z1) - box(152.05, 158, a, b, z0+.8, z1-.8)
    for i in range(n): m = m + box(151, 156.8, s*4.45-.32, s*4.45+.32, z0+2.45+2.5*i-.32, z0+2.45+2.5*i+.32)
    return m
KEY = part("on_key"); OB = (part("frame") + socket(2) + socket(3)) ^ box(146, 175, -20, 20, -24, 2); COV = part("tail_plate") ^ box(146, 175, -20, 20, -24, 2)
def thin(k, e):                                                     # every outside e smaller: the key common with itself pushed to all sides
    for v in ((e,0,0),(-e,0,0),(0,e,0),(0,-e,0),(0,0,e),(0,0,-e)): k = k ^ k.translate(v)
    return k
def broken(x): return KEY - box(140, x, 7.6, 12, -17, -12)
KEYS = {"whole": KEY, "printed 0.2 a side too thin": thin(KEY, .2), "printed 0.4 a side too thin": thin(KEY, .4), "finger broken, 4 mm left": broken(153.3), "finger broken, 2 mm left": broken(155.3), "finger broken at its root": broken(157.4), "no key at all, bare plug": None}
def job(a):
    k, cover, turn, over = a; A = PLUG if KEYS[k] is None else KEYS[k] + PLUG; ob = OB + COV if cover else OB; w = (9., None)
    for up, tilt, yaw, dy, dz in itertools.product((0, 1), (-15, 0, 15), (-15, 0, 15), (-.8, 0, .8), (-.6, 0, .6)):
        if over and (tilt or yaw or dy or dz): continue
        q = A.translate((-157, -4.45, 13.5)); q = q.rotate((180, 0, 0)) if turn else q; q = q.rotate((0, tilt, yaw)).translate((157, -4.45+dy, -13.5+2.5*up+dz))
        for d in np.arange(0, 9, .25):
            if d >= w[0]: break
            if (q.translate((float(d), 0, 0)) ^ ob).volume() < .02: w = (float(d), (up, tilt, yaw, dy, dz)); break
    return w
if __name__ == "__main__":
    f = trimesh.load(R + "/kedge/pack_v39/print_now/ready/round11_key_PLA.3mf"); print("print file against drawing, mm3:", round(sum(g.volume for g in f.geometry.values()), 2), round(KEY.volume(), 2))
    J = [(k, c, t, 0) for k in KEYS for c in (1, 0) for t in (0, 1)]
    with Pool(4) as p: W = p.map(job, J, chunksize=1)
    print("\nplug pushed at the CHARGE socket, best of 162 ways to hold it: mm it still stands out (4.95 = at the mouth, under 4 = can touch the pins, 0 = in)")
    print(f"{'key':30s} cover on: upright, turned over | cover off: upright, turned over")
    for i, k in enumerate(KEYS): print(f"{k:30s} " + "   ".join(f"{W[4*i+j][0]:5.2f}" for j in range(4)))
    ob = OB + COV; print("\nat its OWN socket, straight: overlap with body, cover and charge socket, mm3; key whole / thin / 0.2 and 0.3 a side too fat")
    fat = lambda e: KEY.minkowski_sum(m3.Manifold.cube((2*e, 2*e, 2*e), True)) if hasattr(KEY, "minkowski_sum") else None
    o2 = (part("frame") + socket(3) + part("tail_plate")) ^ box(146, 175, -20, 20, -24, 2)
    for nm, k in (("whole", KEY), ("0.2 too fat", fat(.2)), ("0.3 too fat", fat(.3)), ("0.4 too fat", fat(.4))):
        if k is not None: print(f"   {nm:12s} {max((k.translate((float(d),0,0)) ^ o2).volume() for d in np.arange(0, 12, 1.)):.2f}")
    # the broken piece stays in the slot: can it move on inward or does it block the next key?
    pc = KEY ^ box(140, 157.4, 7.6, 12, -17, -12); far = next((float(d) for d in np.arange(0, 12, .25) if (pc.translate((-float(d), 0, 0)) ^ o2).volume() > .02), 12.)
    print(f"\nbroken finger left in its slot: {pc.volume():.1f} mm3; it can slide {far:.2f} mm further in before it meets something (the next key needs {157.4-150.5:.1f})")
    c = 1.2; b = 2.95; L = 157.5 - 150.5; print(f"finger {c} x {b}, {L:.0f} mm long: sideways push at its end that breaks it at 50 MPa: {50*b*c*c/6/L:.1f} N (CALCULATED), about {50*b*c*c/6/L*102:.0f} g")
