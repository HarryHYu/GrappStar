"""Every print file that gets printed first: does it stand, does anything start in the air, plate contact, thinnest place, time, grams, settings inside.
    python check.py            slices all with PrusaSlicer, writes check.json          python check.py page     writes PRINT_ALL.md from check.json
PrusaSlicer is not Bambu Studio: times and grams are for comparing, not for planning. Needs prusa-slicer, numpy, trimesh, shapely, scipy, networkx."""
import collections, glob, json, os, re, subprocess, sys, tempfile, zipfile
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../../..")); sys.path.insert(0, ROOT + "/base")
import numpy as np
P = "docs/next_version/faster_print/"
GROUPS = [("First week (print these first)", [P + "print_these_next/0*.3mf"]), ("The one drill for the hand test", ["docs/next_version/drill_bite/print/*.3mf"]),
          ("The plastic dart: whole plates", ["kedge/pack_v37/*.3mf"]), ("The plastic dart: spare pieces", [P + "spares/ready/*.3mf"]),
          ("The red ones repaired", [P + "print_all/fixed/*.3mf"]),
          ("Desk model", ["testkit/desk_model/*.3mf"]), ("Classroom set", ["testkit/classroom/*.3mf"]), ("Sled", ["testkit/sled/*.3mf"])]


def settings(z):
    if "Metadata/project_settings.config" not in z.namelist(): return None
    return json.loads(z.read("Metadata/project_settings.config"))


def one(f):
    import trimesh
    from shapely.ops import unary_union
    from shapely import maximum_inscribed_circle
    from tools import ready_to_print as R
    z = zipfile.ZipFile(os.path.join(ROOT, f)); c = settings(z); ms = z.read("Metadata/model_settings.config").decode() if "Metadata/model_settings.config" in z.namelist() else ""
    parts = R.read(os.path.join(ROOT, f)); g = lambda k, d: (c[k][0] if isinstance(c[k], list) else c[k]) if c and k in c else d
    lh = float(g("layer_height", .2)); walls = int(g("wall_loops", 2)); fill = g("sparse_infill_density", "15%"); brim = 0 if g("brim_type", "no_brim") == "no_brim" else float(g("brim_width", 5))
    per = [float(x) for x in re.findall(r'key="brim_width" value="([\d.]+)"', ms)]; brim = max([brim] + (per if re.search('key="brim_type" value="(outer|outer_and)', ms) else []))
    sup = g("enable_support", "0") == "1" or 'key="enable_support" value="1"' in ms; plastic = g("filament_type", "TPU" if "TPU" in f else "PETG" if "PETG" in f else "PLA")
    air, thin, tall = [], (99., ""), []
    for name, v, t in parts:
        m = trimesh.Trimesh(v, t, process=True); z0, z1 = m.bounds[:, 2]; hs = np.arange(z0 + .1, z1, .2)
        low = m.section(plane_origin=[0, 0, z0 + .1], plane_normal=[0, 0, 1]); contact = sum(p.area for p in low.to_2D(to_2D=np.eye(4))[0].polygons_full) if low else 0.
        tall.append((round(float(z1 - z0), 1), round(float(contact)), name))
        prev = None
        for s, h in zip(m.section_multiplane([0, 0, 0], [0, 0, 1], hs), hs):
            if s is None: prev = None; continue
            polys = list(s.polygons_full)
            for q in polys:
                if prev is not None and not q.buffer(.6).intersects(prev) and q.area > 1.: air.append((name, round(float(h - z0), 1)))
                if 1. < h - z0 < z1 - z0 - 1. and q.area > 1.:
                    d = 2 * maximum_inscribed_circle(q, .05).length
                    if d < thin[0]: thin = (round(float(d), 2), f"{name} at {h - z0:.0f} mm")
            if polys: prev = unary_union(polys)
    with tempfile.TemporaryDirectory() as d:
        a = np.vstack([v for _, v, _ in parts]); m = trimesh.util.concatenate([trimesh.Trimesh(v, t, process=False) for _, v, t in parts]); m.export(d + "/a.stl")
        cfg = dict(printer_technology="FFF", nozzle_diameter=.4, filament_diameter=1.75, layer_height=lh, first_layer_height=.2, perimeters=walls, fill_density=fill, fill_pattern="rectilinear", perimeter_generator="classic",
                   extrusion_width=.42, first_layer_extrusion_width=.5, top_solid_layers=5, bottom_solid_layers=3, support_material=int(sup), support_material_style="organic", support_material_threshold=30, support_material_buildplate_only=1,
                   brim_type="outer_only", brim_width=brim, skirts=0, bed_shape="-20x-20,300x-20,300x300,-20x300", max_print_height=300, filament_max_volumetric_speed=3.6 if plastic == "TPU" else 12, external_perimeter_speed=200, perimeter_speed=300,
                   first_layer_speed=50, slowdown_below_layer_time=8, min_print_speed=20, cooling=1, use_relative_e_distances=1, layer_gcode="G92 E0")
        open(d + "/c.ini", "w").write("".join(f"{k} = {v}\n" for k, v in cfg.items()))
        r = subprocess.run(["prusa-slicer", "--export-gcode", "--load", d + "/c.ini", "--dont-arrange", "-o", d + "/a.gcode", d + "/a.stl"], capture_output=True, text=True, timeout=1500)
        if r.returncode: return dict(file=f, error=(r.stderr or r.stdout)[-300:])
        x = y = 0.; F = 1000.; typ = ""; lz = 0.; T = collections.defaultdict(float); first = vol = sv = 0.; total = ""
        for ln in open(d + "/a.gcode"):
            if ln.startswith(";TYPE:"): typ = ln[6:].strip()
            elif ln.startswith(";Z:"): lz = float(ln[3:])
            elif ln.startswith("; estimated printing time (normal"): total = ln.split("=")[1].strip()
            elif ln.startswith(("G1 ", "G0 ")):
                q = {k: float(val) for k, val in re.findall(r"([XYZEF])(-?[\d.]+)", ln.split(";")[0])}; F = q.get("F", F); nx, ny = q.get("X", x), q.get("Y", y); dist = np.hypot(nx - x, ny - y); e = q.get("E", 0); T[lz] += dist / (F / 60)
                if e > 0 and dist > 0:
                    vol += e * 2.405; first += e * 2.405 / .2 if lz <= .21 else 0; sv += e * 2.405 if typ.startswith("Support") else 0
                x, y = nx, ny
    top = max(T); fast = min(t for k, t in T.items() if k > top - 8 and k <= top - .4) if len(T) > 10 else 99.
    s = sum(int(n) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[u] for n, u in re.findall(r"(\d+)([dhms])", total))
    return dict(file=f, settings=bool(c), parts=len(parts), plastic=plastic, layer=lh, walls=walls, fill=fill, brim=brim, support=sup, air=sorted({n for n, _ in air}), thin=thin, tall=max(tall), low=min(tall, key=lambda q: q[1]),
                minutes=round(s / 60), grams=round(vol / 1000 * {"TPU": 1.21, "PETG": 1.27}.get(plastic, 1.24), 1), first_mm2=round(first), support_cm3=round(sv / 1000, 2), top_layer_s=round(fast, 1),
                size=[int(round(float(q))) for q in np.ptp(a, axis=0)], bed=bool(a[:, :2].min() >= -.1 and a[:, :2].max() <= 256.1 and a[:, 2].max() <= 256))


def grade(r):
    """(colour, reasons, repair)"""
    red, yel = [], []
    if "error" in r: return "red", ["PrusaSlicer could not slice it"], "look at it in Bambu Studio"
    if not r["settings"]: red.append("no print settings inside")
    if r["air"] and not r["support"]: red.append("starts in the air without support: " + ", ".join(r["air"][:3]))
    if not r["bed"]: red.append("larger than the plate or outside it")
    h, c, n = r["tall"]
    if r["brim"] == 0 and h > 10 and h * h > 25 * max(c, 1): red.append(f"tall on a small foot and no brim ({n}: {h} mm on {c} mm2)")
    elif r["brim"] == 0 and r["low"][1] < 20: yel.append(f"very small foot and no brim: {r['low'][2]}, {r['low'][1]} mm2")
    if h * h > 100 * max(c, 1) and r["brim"]: yel.append(f"tall on a small foot: {n}, {h} mm on {c} mm2 (brim {r['brim']:g})")
    if r["support"] and r["support_cm3"] > .05: yel.append(f"support to take off, {r['support_cm3']:g} cm3")
    if r["thin"][0] < .8: yel.append(f"thin place {r['thin'][0]} mm ({r['thin'][1]})")
    if r["top_layer_s"] < 4 and h > 30: yel.append(f"top layers {r['top_layer_s']} s: may come out soft")
    col = "red" if red else "yellow" if yel else "green"
    fix = []
    if not r["settings"]: fix.append("use the file of the same name in print_all/fixed")
    elif red: fix.append("see Repairs below")
    if any("soft" in y for y in yel): fix.append("check the top; soft: print two, or a cooling ring")
    if any("support" in y for y in yel): fix.append("sheet Take_the_supports_off")
    if any("thin place" in y or "foot" in y for y in yel): fix.append("lift it off slowly, look before use")
    return col, red + yel, "; ".join(fix) or "none"


def page():
    D = json.load(open(H + "/check.json")); out = ["# Every print file: green, yellow, red", "",
        "Sliced with PrusaSlicer and the settings inside each file (a file without settings: the program's own 0.2 mm, 2 walls, 15 %, no brim, no support). **Not Bambu Studio. Nothing here was printed.** Time and grams: for comparing only.",
        "**Green:** nothing found. **Yellow:** prints, but look at the named place. **Red:** do not print it as it is."]
    for title, pats in GROUPS:
        rows = [r for r in D if any(glob.fnmatch.fnmatch(r["file"], p) for p in pats)]
        out += ["", f"## {title}", "", "| File | | Hours:min | g | On the plate, mm2 | Thinnest, mm | Support, cm3 | Settings inside | Why | Repair |", "|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            col, why, fix = grade(r); n = os.path.basename(r["file"])[:-4]; L = f"[{n}](../../../../{r['file']})" if r.get("settings") else n + " (" + os.path.dirname(r["file"]) + ")"          # a file without settings is named, not linked: nobody shall open it from here
            if "error" in r: out.append(f"| {L} | **red** | | | | | | | {why[0]} | {fix} |"); continue
            out.append(f"| {L} | **{col}** | {r['minutes'] // 60}:{r['minutes'] % 60:02d} | {r['grams']:g} | {r['first_mm2']} | {r['thin'][0]} | {r['support_cm3']:g} | {'yes' if r['settings'] else '**no**'} | {'; '.join(why) or 'nothing found'} | {fix} |")
    out += ["", "## Read with care", "", "- The red files are the old ones without settings. Each has a repaired copy under the same name in `fixed/` (made by `fixed.py`): only settings, brim, the place on the bed, and for the two drills a cooling ring. No shape changed.",
            "- A thinnest place far under 0.4 mm (the frame) is the program seeing a sharp edge of the shape, not a wall.", "- A spare piece that is yellow for its top layers is small or thin at the top: look at it, do not print it again for that alone.",
            "- Drive back, luggage scale, tow test, fair and ten pulls have no print file: nothing to check there."]
    out += ["", "## What only Bambu Studio can show", "", "- The real time and grams, and the warnings it gives before printing.",
            "- Where ITS support goes (tree support differs from PrusaSlicer's), and whether 'floating region' is named.", "- Whether the profile of the loaded plastic fits (TPU on the X2D: which nozzle, how slow).",
            "- The two nozzles: which one a file takes, and the purge when two colours share a plate.", "- How it really sticks: that only the printer shows.", ""]
    open(H + "/PRINT_ALL.md", "w", encoding="utf-8").write("\n".join(out)); print(collections.Counter(grade(r)[0] for r in D))


if __name__ == "__main__":
    if sys.argv[1:] != ["page"]:
        F = [os.path.relpath(f, ROOT) for _, pats in GROUPS for p in pats for f in sorted(glob.glob(os.path.join(ROOT, p)))]
        with ProcessPoolExecutor(os.cpu_count() or 2) as ex:
            D = []
            for r in ex.map(one, F): D.append(r); print(r["file"], r.get("minutes"), r.get("error", "")[:100], flush=True)
        json.dump(D, open(H + "/check.json", "w"), indent=0)
    page()
