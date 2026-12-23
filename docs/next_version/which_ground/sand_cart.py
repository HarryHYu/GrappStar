"""The two printed sides of the test cart: two locked wheels and a beam in one piece, lying flat.  python sand_cart.py  (cadquery, trimesh)
Also puts both sides and the flat plough of the garden test on one plate."""
import cadquery as cq, trimesh, os
R, W, BASE, AXLE = 35, 16, 150, 72          # wheel radius, width, axle to axle, axle to underside of the board (mm)
def side():
    s = cq.Workplane("XY").pushPoints([(0, 0), (BASE, 0)]).circle(R).extrude(W)
    for x in (0, BASE): s = s.union(cq.Workplane("XY").center(x, AXLE/2).rect(20, AXLE).extrude(W))
    s = s.union(cq.Workplane("XY").center(BASE/2, AXLE-7).rect(BASE+60, 14).extrude(W))
    for x in (-20, BASE/2, BASE+20): s = s.cut(cq.Workplane("XY").center(x, AXLE-7).circle(3).extrude(W))   # cords round the board
    s = s.cut(cq.Workplane("XY").center(BASE+18, 0).circle(4).extrude(W))                                     # pull here, at axle height
    for x in (0, BASE):                                                                                      # line that shows the axle's height
        for z in (0, W-.8): s = s.cut(cq.Workplane("XY").workplane(offset=z).center(x, 0).rect(56, 1.6).extrude(.8))
    return s
if __name__ == "__main__":
    s = side(); assert s.solids().size() == 1; cq.exporters.export(s, "stl/sand_cart_side.stl", tolerance=.05)
    m = trimesh.load("stl/sand_cart_side.stl"); a = m.copy(); a.apply_translation([-a.bounds[0][0]+14, -a.bounds[0][1]+8, 0])
    b = m.copy(); b.apply_translation([-b.bounds[0][0]+14, -b.bounds[0][1]+8+115, 0])
    p = trimesh.load("../anchor_tests/stl/flat_plough.stl"); p.apply_translation([-p.bounds[0][0]+107, -p.bounds[0][1]+22, -p.bounds[0][2]])   # between the wheels of the first side
    assert all(trimesh.boolean.intersection([p, q]).volume < 1e-6 for q in (a, b)) and trimesh.boolean.intersection([a, b]).volume < 1e-6
    t = trimesh.util.concatenate([a, b, p]); assert all(x.is_watertight for x in (a, b, p)); t.export("stl/sand_day_plate.stl"); print("side", m.extents, "plate", t.bounds.round(1).tolist())
