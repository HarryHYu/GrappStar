"""Print files with every setting, sliced by the real Bambu Studio when BAMBU_STUDIO is set.  python plate.py cart_1_deck / cart_2_wheels"""
import tempfile, zipfile
from cart import *; RP = os.path.abspath(HERE+"/../../.."); sys.path.insert(0, RP+"/base"); from tools import ready_to_print as T
P = printed(); rot = lambda m: (lambda q: (q.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1])), q.apply_translation(-q.bounds[0]), q)[-1])(m.copy())
KITS = dict(cart_1_deck=[("deck", P["deck"], 10, 40)], cart_2_wheels=[(f"wheel_{i+1}", P["wheel"], 10+105*(i % 2), 8+101*(i//2)) for i in range(4)]+[(f"pin_{i+1}", rot(P["pin"]), 214, 6+47*i) for i in range(4)]+[(f"axle_{i+1}", P["axle"], 12+50*i, 220) for i in range(4)])
if __name__ == "__main__":
    KIT = sys.argv[1]; ms = []
    for n, m, x, y in KITS[KIT]: m = m.copy(); m.apply_translation((x, y, 0)); ms.append((n, m))
    for i, (a, p) in enumerate(ms):
        assert (p.bounds[:, :2] > 3).all() and (p.bounds[:, :2] < 253).all(), (a, p.bounds)
        for b, q in ms[i+1:]:
            if (p.bounds[0, :2] < q.bounds[1, :2]+3).all() and (q.bounds[0, :2] < p.bounds[1, :2]+3).all(): from scipy.spatial import cKDTree; g = cKDTree(p.vertices[:, :2]).query(q.vertices[:, :2])[0].min(); assert g > 3, (a, b, g)
    with tempfile.TemporaryDirectory(dir=RP) as d:
        f = f"{d}/{KIT}_PLA.3mf"; T.write(f, [(n, m.vertices, m.faces) for n, m in ms], None)
        with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", "<config>"+"".join(f'<object id="{2*i+2}"><metadata key="name" value="{n}"/></object>' for i, (n, _) in enumerate(ms))+"</config>")
        j = T.Job(os.path.relpath(f, RP), "PLA", brim=None, walls=4, infill=100, out=os.path.relpath(HERE, RP), more={"layer_height": "0.28"}); T.make(j); r = T.check(j, pictures=HERE+"/img")
    print(KIT, {k: r.get(k) for k in ("time_h", "grams", "printed_box", "supports", "warnings", "notes", "bad", "program")}); json.dump(r, open(f"{HERE}/slicer_{KIT}.json", "w"), indent=1, default=str)
