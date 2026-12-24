"""Attack on the battery bay, dart round 11. MEASURED on the final shapes (kedge/out39, the test box and the collar out of the print files).
   /tmp/v2/bin/python cells.py > out/cells.txt"""
import numpy as np, trimesh, manifold3d as m3, sys, os
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../.."); O = R + "/kedge/out39/"; ZC = -9.0; XS = 61.0
mf = lambda v, f: m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
def part(n): z = np.load(O + n + ".npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True); return mf(t.vertices, t.faces)
def box(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
cyl = lambda d, x0, x1, y=0, z=ZC: m3.Manifold.cylinder(x1-x0, d/2, d/2, 96).rotate((0, 90, 0)).translate((x0, y, z))
fr, co = part("frame"), part("spring_collar"); grow = lambda a, e: a.minkowski_sum(m3.Manifold.cube((2*e, 2*e, 2*e), True)) if e > 0 else a
g = trimesh.load(R + "/kedge/pack_v39/print_now/ready/round11_soft_parts_TPU.3mf"); print("collar: drawing", round(co.volume(), 2), "mm3, print file", [round(q.volume, 2) for q in g.geometry.values() if 50 < q.volume < 70])
ov = lambda a, b: (a ^ b).volume()
print("\n1. COLLAR PUT IN EVERY WAY (lowered from above into its pocket in the real body). Overlap where it should end, mm3; and how high it stops, mm")
c0 = (60.55, 0, ZC); T = co.translate((-c0[0], 0, -ZC))
W = {"right": T, "upside down": T.rotate((180, 0, 0)), "front to back": T.rotate((0, 0, 180)), "front to back and upside down": T.rotate((0, 180, 0)), "lying on its side, corner up": T.rotate((90, 0, 0)), "on its other side": T.rotate((-90, 0, 0))}
way = fr ^ box(56, 64, -14, 14, -22, 12)
for n, w in W.items():
    e = ov(w.translate(c0), fr); h = 0.
    for u in np.arange(20, -.01, -.1):                               # sinks until it meets something; it may shift 0.2 to a side
        if min(ov(w.translate((c0[0]+a, b, ZC+u)), way) for a in (0, -.1) for b in (0, -.2, .2)) > .05: h = u+.1; break
    print(f"   {n:32s} {e:6.2f}   stops {h:4.1f} above its place")
print("\n2. COLLAR PRINTED BADLY")
for e in (0, .1, .2, .3, .4):
    q = grow(co, e); print(f"   {e:.1f} a side too fat: hole {6-2*e:.1f}, {.8+2*e:.1f} thick, overlap with its pocket {ov(q, fr):6.2f} mm3; stands {max(0, q.bounding_box()[3]-XS):.2f} mm in front of the hard wall")
print("   a warped one (corner up by w) stands w in front of the wall until the cell presses it flat: 0.8 mm TPU, a few newtons")
print("\n3. CELL BACKWARDS: way from the spring's metal to the rim. Spring's end fills the hole, cell and collar pushed apart as far as they can")
ring0 = 8.0
for hole in (6.0, 6.4, 6.8):
    for rim, what in ((8.0, "bare rim from 8.0 mm on (the drawing's guess)"), (7.0, "rim from 7.0 on, a narrow button"),):
        s = hole/2 + .2 + .27 + 0                                      # collar 0.2 off, cell 0.27 off the middle
        side = rim/2 - s; print(f"   hole {hole:.1f}, {what}: sideways {side:+.2f} mm{'  -> it can touch, if the end comes 0.7 past the collar' if side < 0 else ''}")
print("   collar forgotten, spring the right way round: its wide coils (9 mm) reach the rim (from 8 mm on) by", (9-8)/2+.27, "mm sideways; they must come as far forward as the button's top less 0.72")
print("\n4. HOW MUCH THE SOFT BRIDGE IS SQUEEZED")
bay = 138.04-61.0; H = lambda b, c1, c2, pl, st: b + pl + c1 + st + c2; new = 1.8+1.2+.5
print(f"   bay, hard wall to the floor of the rear pocket {bay:.2f}; bridge new {new:.2f} + plate 0.5 + cell 36.87 + strip 0.3 + cell 36.87 = {H(new, 36.87, 36.87, .5, .3):.2f}; legs are flat after 1.8")
for what, b, d, pl, wall in (("as drawn", 0, 0, .5, 0), ("both cells 0.5 longer", 0, 1.0, .5, 0), ("one cell 0.5 longer", 0, .5, .5, 0), ("both cells 0.5 longer, thick plate 0.8", 0, 1.0, .8, 0), ("both cells 0.5 shorter", 0, -1.0, .5, 0),
    ("both 0.35 shorter", 0, -.7, .5, 0), ("thin plate 0.3, walls 0.2 off", 0, 0, .3, -.2), ("walls 0.4 off (bay longer)", 0, 0, .5, -.4), ("bridge stays 0.3 flat (tired)", .3, 0, .5, 0), ("bridge stays 0.5 flat", .5, 0, .5, 0),
    ("bridge 0.5 flat, walls 0.2, plate 0.3", .5, 0, .3, -.2)):
    s = new - b + pl + 73.74 + d + .3 - bay + wall; free = 1.8-b
    print(f"   {what:42s} squeezed {s:+.2f} mm, about {max(0, min(s, free))*8.5:4.1f} N {'  -> DOES NOT GO IN (legs flat after %.1f)' % free if s > free else '  -> contact can open at a landing (needs 0.3)' if s < .295 else ''}")
print("   (needs 0.3: the team's own model, kedge/round11/checks/cells_compare.txt: 0.3 opens in 0 of 162 landings, 0.1 in 47, 0.2 of gap in 162)")
