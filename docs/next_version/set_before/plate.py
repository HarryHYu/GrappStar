"""All parts on one plate, print file with every setting, opened and sliced by the real Bambu Studio when BAMBU_STUDIO is set (base/tools/ready_to_print.py).  python plate.py set_before_1_by_hand / set_before_2_slide"""
import sys, tempfile, zipfile
from kit import *; R = os.path.abspath(HERE+"/../../.."); sys.path.insert(0, R+"/base"); from tools import ready_to_print as T
P = printed(); rot = lambda m: (lambda q: (q.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1])), q.apply_translation(-q.bounds[0]), q)[-1])(m.copy())
KITS = dict(set_before_1_by_hand=[("handle", rot(P["handle"]), 60, 70), ("screw", rot(P["screw"]), 90, 65), ("screw_spare", rot(P["screw"]), 118, 65), ("eye", P["eye"], 146, 70)],
            set_before_1b_long_point=[("long_point", rot(P["screw_long_point"]), 100, 65), ("long_point_spare", rot(P["screw_long_point"]), 130, 65)],
            set_before_2_slide=[("foot", P["base"], 12, 12), ("carriage", rot(P["carriage"]), 144, 12), ("rail_1", P["rail"], 14, 150), ("rail_2", P["rail"], 14, 172), ("coupler", P["coupler"], 62, 20), ("motor_floor", P["motor_floor"], 48, 104)])
if __name__ == "__main__":
    KIT = sys.argv[1]; LAY = KITS[KIT]; ms = []
    for n, m, x, y in LAY: m = m.copy(); m.apply_translation((x, y, 0)); ms.append((n, m))
    for i, (a, p) in enumerate(ms):
        assert (p.bounds[:, :2] > 4).all() and (p.bounds[:, :2] < 252).all(), a
        for b, q in ms[i+1:]:
            if (p.bounds[0] < q.bounds[1]+3).all() and (q.bounds[0] < p.bounds[1]+3).all():
                g = min(np.linalg.norm(p.vertices[:, None, :2][::3]-q.vertices[None, ::3, :2], axis=2).min(), 99); assert g > 4, (a, b, g)
    out = os.path.relpath(HERE, R); layer = os.environ.get("LAYER", "0.28")
    with tempfile.TemporaryDirectory(dir=R) as d:
        f = f"{d}/{KIT}_PLA.3mf"; T.write(f, [(n, m.vertices, m.faces) for n, m in ms], None)
        with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", "<config>"+"".join(f'<object id="{2*i+2}"><metadata key="name" value="{n}"/></object>' for i, (n, _) in enumerate(ms))+"</config>")
        j = T.Job(os.path.relpath(f, R), "PLA", brim=["coupler", "rail_*"] if "slide" in KIT else ["screw*", "long*"], brim_mm=5., walls=int(os.environ.get("WALLS", 4)), infill=100, out=out, more={} if layer == "0.2" else {"layer_height": layer}); T.make(j); r = T.check(j, pictures=HERE+"/img")
    print({k: r.get(k) for k in ("time_h", "grams", "printed_box", "brim", "supports", "warnings", "notes", "bad", "program")}); json.dump(r, open(HERE+f"/slicer_{KIT}.json", "w"), indent=1, default=str)
