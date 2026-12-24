"""NOT PRINTED ON PURPOSE (TIPS.md): makes a small V scoop, 43 minutes, 6.5 g by the slicer, no warnings.   BAMBU_HOME=... python make_v.py    -> small_scoop_v.stl, small_scoop_v_PLA.3mf, files.json"""
import json, tempfile, zipfile; from tip3d import *; HE = H+"/../scoop_edge"; sys.path.insert(0, HE); from slice_edge import *
def piece_v(p):
    m = mesh(p); m.apply_transform(SC.to_print(p)); b = trimesh.creation.box((900, 900, 400)); b.apply_translation([0, 0, 200]); m = trimesh.boolean.intersection([m, b], engine="manifold"); c = (m.bounds[0]+m.bounds[1])/2; m.apply_translation([128-c[0], 128-c[1], -m.bounds[0][2]]); return m
if __name__ == "__main__":
    H = os.path.dirname(os.path.abspath(__file__)); name = "small_scoop_v"; p = SC.par(.25, edge=.3, vee=math.radians(20)); m = piece_v(p); m.export(f"{H}/{name}.stl"); print("one body", m.is_watertight, m.body_count, "size", np.round(m.extents, 1), "on the plate, mm2", round(m.area_faces[(m.face_normals[:, 2] < -.99) & (m.triangles_center[:, 2] < .05)].sum(), 1))
    with tempfile.TemporaryDirectory(dir=R) as d:
        f = f"{d}/{name}_PLA.3mf"; T.write(f, [(name, m.vertices, m.faces)], None)
        with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", f'<config><object id="2"><metadata key="name" value="{name}"/></object></config>')
        j = T.Job(os.path.relpath(f, R), "PLA", brim="plate", brim_mm=8., walls=2, infill=100, out=os.path.relpath(H, R), more={"outer_wall_line_width": "0.35"}); T.make(j); r = T.check(j)
    J = {name: {**{k: r.get(k) for k in ("time_h", "grams", "bad", "warnings", "supports", "program")}, "one body": bool(m.is_watertight and m.body_count == 1)}}; print(J); json.dump(J, open(H+"/files.json", "w"), indent=1)
