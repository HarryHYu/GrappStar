"""What does Bambu Studio say when somebody changes one thing in the files of the first week? The real program slices every variant.   python slice.py   writes said.json
BAMBU_STUDIO, BAMBU_WORK as in ../make_plates.py, BAMBU_PROFILES=.../profiles/BBL (the program's own presets). About five minutes. Then page.py."""
import json, os, re, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/.."); import make_plates as M, check_plates as C
R = M.R; FP = os.environ.get("BAMBU_PROFILES", "")
FILES = ["01a_garden_first_three", "02_small_screw_and_key", "03_white_card"]
ROLL = {"basic": "Bambu PLA Basic", "matte": "Bambu PLA Matte"}
# what he did: (roll, process preset or None = the settings of the file stay, support)
DID = {"nothing": ("", None, 0), "basic": ("basic", None, 0), "matte": ("matte", None, 0), "support": ("", None, 1), "basic+support": ("basic", None, 1),
       "draft": ("", "0.24mm Standard", 0), "draft+basic": ("basic", "0.24mm Standard", 0), "draft, settings kept": ("", "0.24mm Standard", 0), "shapes": ("", "0.20mm Standard", 0), "shapes+basic": ("basic", "0.20mm Standard", 0), "shapes+matte": ("matte", "0.20mm Standard", 0)}
def one(a):
    n, k = a; roll, process, support = DID[k]
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        with zipfile.ZipFile(f"{H}/../print_these_next/{n}.3mf") as z: f = {q: z.read(q) for q in z.namelist()}
        c = json.loads(f["Metadata/project_settings.config"])
        def take(kind, name, skip=()):
            m = 0
            for q, v in R.flatten(FP, kind, name).items():
                if q in c and q not in skip and type(v) is type(c[q]) and (not isinstance(v, list) or len(v) == len(c[q])) and v != c[q]: c[q] = v; m += 1
            assert m, (name, "changes nothing")
        if roll: take("filament", ROLL[roll] + " @BBL X2D 0.4 nozzle"); c["filament_settings_id"] = [ROLL[roll] + " @BBL X2D 0.4 nozzle"]
        mine = {q: c[q] for q in c["different_settings_to_system"][0].split(";") if q}
        if process:
            take("process", process + " @BBL X2D", ("name", "from", "inherits", "instantiation", "setting_id", "type"))
            if k == "draft, settings kept": c.update(mine)
            else: c.update({q: v for q, v in dict(brim_type="auto_brim", brim_width="5").items() if q in mine})          # not in the preset: then the program takes its own first value
            q = "Metadata/model_settings.config"; f[q] = f[q] if k == "draft, settings kept" else re.sub(rb'\s*<metadata key="(?:brim_type|brim_width|layer_height|wall_loops|sparse_infill_density|sparse_infill_pattern)" value="[^"]*"/>', b"", f[q])
        if support: c["enable_support"] = "1"
        f["Metadata/project_settings.config"] = json.dumps(c).encode(); g = d + "/a.3mf"; R.save(g, f)
        r = C.bambu(g, None, d); t = open(d + "/plate_1.gcode", errors="replace").read()
        say = lambda q: re.search(rf"(?m)^; {q} = (.*)$", t)[1]
        return dict(file=n, did=k, min=round(r["h"] * 60), g=round(r["g"], 1), layer=say("layer_height"), infill=say("sparse_infill_density"), walls=say("wall_loops"), roll=say("filament_settings_id").strip('"').split(" @")[0], support=say("enable_support"), brim=say("brim_type"), warnings=r["warnings"])
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: L = list(ex.map(one, [(n, k) for n in FILES for k in DID]))
    json.dump(dict(program="Bambu Studio 02.09.02.65, X2D 0.4 nozzle", said=L), open(H + "/said.json", "w"), indent=0)
    for r in L: print(f"{r['file']:26s} {r['did']:14s} {r['min'] // 60} h {r['min'] % 60:02d}  {r['g']:6.1f} g  {r['layer']} {r['infill']} walls {r['walls']} {r['roll']} support {r['support']} {r['brim']} {r['warnings'] or ''}")
