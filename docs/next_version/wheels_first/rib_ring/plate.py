"""Print files (3MF, every setting inside) for the ready sizes, or for your own.  Sliced by the real Bambu Studio when BAMBU_STUDIO is set.
    python plate.py                        the four ready sizes
    python plate.py 120 30 hard            your wheel: pieces for as many wheels as fit on one plate"""
import json, tempfile, zipfile
from rib_ring import *
from shapely.affinity import translate
RP = os.path.abspath(HERE+"/../../../.."); sys.path.insert(0, RP+"/base"); from tools import ready_to_print as T
def lay(s, p, bed=(6., 250.)):
    """as many whole wheels as fit, at most 4: the pieces stand one behind the other like bowls"""
    q = 360/s.parts; p = spin(p, -(90-q/2)); p.apply_translation(-p.bounds[0]); f = unary_union([Polygon(t[:, :2]) for t in p.triangles if abs(np.linalg.det(t[1:, :2]-t[0, :2])) > 1e-6]).buffer(0)
    step = next(x for x in np.arange(5, 300, .5) if f.distance(translate(f, x)) >= 3); w, h = p.extents[:2]; room = bed[1]-bed[0]
    cols, rows = int((room-w)//step)+1, int((room+3)//(h+3)); n = min(4, cols*rows//s.parts); n = 2 if n == 3 else n
    if not n: raise SystemExit("One ring does not fit on the plate.")
    return n, [(f"ring_{i//s.parts+1}_piece_{i % s.parts+1}", p.copy().apply_translation((bed[0]+step*(i//rows), bed[0]+(h+3)*(i % rows), 0))) for i in range(n*s.parts)]
def make(tag, s):
    p = s.piece(); assert p.is_watertight and p.body_count == 1; n, ms = lay(s, p); name = f"rib_{tag}_{n}_wheels" if tag else s.name()+f"_{n}_wheels"; tell(s, p)
    with tempfile.TemporaryDirectory(dir=RP) as d:
        f = f"{d}/{name}_PLA.3mf"; T.write(f, [(a, m.vertices, m.faces) for a, m in ms], None)
        with zipfile.ZipFile(f, "a") as z: z.writestr("Metadata/model_settings.config", "<config>"+"".join(f'<object id="{2*i+2}"><metadata key="name" value="{a}"/></object>' for i, (a, _) in enumerate(ms))+"</config>")
        j = T.Job(os.path.relpath(f, RP), "PLA", brim=None, walls=4, infill=100, out=os.path.relpath(HERE, RP), more={"layer_height": "0.28"}); T.make(j); r = T.check(j, pictures=HERE+"/img")
    r["wheels"] = n; print("  ", name, {k: r.get(k) for k in ("time_h", "grams", "printed_box", "supports", "warnings", "notes", "bad", "program")}, "filled", min(r.get("filled", {0: 0}).values()), flush=True); json.dump(r, open(f"{HERE}/slicer_{name}.json", "w"), indent=1, default=str)
    p.apply_translation(-p.bounds[0]); os.makedirs(HERE+"/stl", exist_ok=True); p.export(f"{HERE}/stl/{'rib_'+tag if tag else s.name()}_piece.stl")
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[2] in ("hard", "soft"): make("", Ring(float(a[0]), float(a[1]), a[2] == "soft"))
    elif len(a) == 1: [make(t, s) for t, s, _ in SIZES if t == a[0]]
    elif not a: [make(t, s) for t, s, _ in SIZES]
    else: raise SystemExit(__doc__)
