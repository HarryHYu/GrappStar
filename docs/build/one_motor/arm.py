"""Step 0: the balanced arm for the motor test, with its sums and its print file.  python arm.py -> arm.txt, step0_arm_PLA.3mf, stl/step0_arm.stl   CALCULATED
Shaft: 3 mm with one flat (2.5 mm over the flat), 29.97 mm tip to tip, box 9.94 wide, shoulder 0.5: 9.5 mm stick out on each side (kedge/CLAUDE.md, measured on the motor)."""
import os, sys, math, json, tempfile, zipfile, numpy as np, trimesh
from shapely.geometry import Point, box
from shapely.ops import unary_union
from trimesh.creation import extrude_polygon as ex
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H+"/../../.."); L = 100.; o = []; say = lambda t: (o.append(t), print(t))
hole = lambda g=0.: Point(0, 0).buffer(1.6+g, 64).intersection(box(-9, -9, 9, 1.12+g))
eye = [Point(s*L, 0).buffer(1.5, 32) for s in (1, -1)]
bar = unary_union([box(-L, -6, L, 6)]+[Point(s*L, 0).buffer(6, 48) for s in (1, -1)]+[Point(0, 0).buffer(8, 64)])
def arm():
    a = ex(bar.difference(unary_union([hole()]+eye)), 5.); b = ex(Point(0, 0).buffer(8, 64).difference(hole()), 4.01); b.apply_translation((0, 0, 4.99))
    m = trimesh.boolean.union([a, b], engine="manifold"); c = ex(hole(.4), .41); c.apply_translation((0, 0, -.01)); return trimesh.boolean.difference([m, c], engine="manifold")
if __name__ == "__main__":
    m = arm(); assert m.is_watertight; os.makedirs(H+"/stl", exist_ok=True); m.export(H+"/stl/step0_arm.stl"); w = math.sqrt(1.5**2-1)
    say(f"arm {np.ptp(m.vertices, axis=0).round(1).tolist()} mm, {m.volume*1.24e-3:.0f} g, both halves alike: its own weight does not count (middle of the weight {abs(m.center_mass[0]):.3f} mm off)")
    say(f"hub 9 mm on 9.5 mm of free shaft; its hole carries {40*8.6*w*w/2/1000:.2f} N m (no rubbing) to {40*8.6*w*(w/2+.25*2.5)/1000:.2f} (with); arm bends with {.21*1000/(5*12**2/6):.1f} MPa at 0.21 N m, plastic holds 40")
    for g in (60, 82, 150, 214): T = g/1000*9.81*.1; mA = lambda s: 23+157*T/s; say(f"{g:3d} g at 10 cm = {T:.3f} N m; current with a motor of 0.21 N m: {min(180, mA(.21)):.0f} mA, with one of 0.10: {'blocked' if T >= .1 else f'{mA(.1):.0f} mA'}; quarter turn upward about {90/(178/3.8)/max(.02, 1-T/.21):.0f} s")
    say(f"hole for the string 3 mm wide: the string hangs up to 1.5 mm off, error {1.5:.1f} %; scale 1 g in 82: 1.2 %; bag swinging: wait")
    open(H+"/arm.txt", "w").write("\n".join(o)+"\n")
    if "print" in sys.argv:
        sys.path.insert(0, R+"/base"); from tools import ready_to_print as T
        m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/4, [0, 0, 1])); c = m.bounds.mean(0); m.apply_translation([128-c[0], 128-c[1], -m.bounds[0][2]])
        with tempfile.TemporaryDirectory(dir=R) as d:
            f = d+"/step0_arm_PLA.3mf"; T.write(f, [("step0_arm", m.vertices, m.faces)], None)
            with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", '<config><object id="2"><metadata key="name" value="step0_arm"/></object></config>')
            j = T.Job(os.path.relpath(f, R), "PLA", brim="plate", brim_mm=5., walls=4, infill=100, out=os.path.relpath(H, R)); T.make(j); r = T.check(j, pictures=d)
        print({k: r.get(k) for k in ("time_h", "grams", "printed_box", "warnings", "notes", "bad", "filled")}); json.dump(r, open(H+"/slicer.json", "w"), indent=1)
