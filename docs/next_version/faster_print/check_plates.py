"""Checks the four proposed plates and gives the hours and grams, solid and proposed, from two slicers with the same speeds.
   BAMBU_STUDIO=... BAMBU_WORK=... python check_plates.py       (prusa-slicer in the path). Writes plates/check.json"""
import os, sys, json, re, shutil, subprocess, tempfile, zipfile, collections, math
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import make_plates as M
from make_plates import R, HERE, ROOT, PLATES
from tools import stage_kit as K
AREA = math.pi * 1.75 ** 2 / 4

def shapes_only(fn, d):
    """the file without its solid blocks, for the reader of the project's own tools"""
    with zipfile.ZipFile(fn) as z: f = {n: z.read(n) for n in z.namelist()}
    ms = ET.fromstring(f["Metadata/model_settings.config"]); mods = {p.get("id") for p in ms.iter("part") if p.get("subtype") == "modifier_part"}
    s = f["3D/3dmodel.model"].decode()
    s = "\n".join(x for x in s.split("\n") if not ("<component " in x and re.search(r'objectid="(\d+)"', x).group(1) in mods))
    f["3D/3dmodel.model"] = s.encode(); g = os.path.join(d, "bare.3mf"); R.save(g, f)
    return R.read(g), len(mods)

def bambu(fn, src, d, filament=None):
    """opens the file as it is and slices it"""
    log = R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, fn)
    with zipfile.ZipFile(os.path.join(d, "s.3mf")) as z: pl = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
    m = {x.get("key"): x.get("value") for x in pl.findall("metadata")}
    return dict(h=int(m["prediction"]) / 3600, g=float(m["weight"]), outside=m.get("outside"), warnings=R.messages(log)[0],
                names={int(o.get("identify_id")): o.get("name") for o in pl.findall("object")}, gcode=os.path.join(d, "plate_1.gcode"))

def density(gcode, name, v, t):
    """plastic laid down in a clear middle piece of each solid block and in the free plate, against a full print (layers 0.2)"""
    if name != "frame_deck_1": return {}
    from islands import islands, SIZE
    tile = int(name[-1]); a, sh = M.tile_frame(tile, v); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); isl = islands(tile)
    lines = collections.defaultdict(list); x = y = z = 0.0
    rx = re.compile(r"([XYE])(-?\d*\.?\d+)"); W, H = [int(s) + 2 for s in SIZE[tile]]; got = np.zeros((W, H)); z = 0.0; feat = ""; on = False
    for ln in open(gcode, errors="replace"):
        if ln.startswith("; Z_HEIGHT:"): z, on = float(ln.split(":")[1]), True
        elif ln.startswith("; FEATURE:"): feat = ln[11:].strip()
        elif ln[:3] in ("G1 ", "G2 ", "G3 "):
            p = dict(rx.findall(ln.split(";")[0])); nx, ny, e = float(p.get("X", x)), float(p.get("Y", y)), float(p.get("E", 0))
            if on and e > 0 and 2.1 < z < 6.1 and feat != "Brim" and (nx != x or ny != y):
                n = max(2, int(math.hypot(nx - x, ny - y) / .25)); s = (np.arange(n) + .5) / n
                X, Y = x + (nx - x) * s - sh[0], y + (ny - y) * s - sh[1]
                i, j = (X * c + Y * q).astype(int), (-X * q + Y * c).astype(int); k = (i >= 0) & (j >= 0) & (i < W) & (j < H)
                np.add.at(got, (i[k], j[k]), e / n * AREA)
            x, y = nx, ny
    got /= 4.0                                                         # mm3 per mm2 over 4 mm height -> share of full
    from trimesh import load
    pg = load(f"{ROOT}/base/out/d51/pack/stl/frame_deck_{tile}.stl").section([0, 0, 1], [0, 0, 4.0])
    pg = (pg.to_2D(to_2D=np.eye(4)) if hasattr(pg, "to_2D") else pg.to_planar(to_2D=np.eye(4)))[0].polygons_full
    from shapely import contains_xy, union_all
    pg = union_all(pg).buffer(-4.0); I, J = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5, indexing="ij"); inside = contains_xy(pg, I, J)
    free, bl = inside.copy(), []
    for x0, x1, y0, y1 in isl:
        b = inside & (I > x0 + 1) & (I < x1 - 1) & (J > y0 + 1) & (J < y1 - 1)
        if b.sum() > 20: bl.append(round(float(got[b].mean()), 2))
        free &= ~((I > x0 - 4) & (I < x1 + 4) & (J > y0 - 4) & (J < y1 + 4))
    return dict(solid_blocks=bl, rest_of_the_plate=round(float(got[free].mean()), 2))

def prusa(parts, light, brim, d, tag):
    """the same plate for PrusaSlicer, blocks included, with the project's own speeds (base/tools/stage_kit.py)"""
    obj, items, conf = "", "", '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'
    for k, (n, v, t) in enumerate(parts):
        vs, ts, vol = [v], [t], [(0, len(t) - 1, False)]
        for bv, bt in (M.blocks(n, v) if light else []):
            a = sum(map(len, ts)); ts.append(bt + sum(map(len, vs))); vs.append(bv); vol.append((a, a + len(bt) - 1, True))
        V, T = np.vstack(vs), np.vstack(ts)
        obj += f'<object id="{k+1}" type="model"><mesh><vertices>' + "".join('<vertex x="%.6f" y="%.6f" z="%.6f"/>' % tuple(p) for p in V) + "</vertices><triangles>" \
            + "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(p) for p in T) + "</triangles></mesh></object>\n"
        items += f'<item objectid="{k+1}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1"/>\n'; conf += f' <object id="{k+1}" instances_count="1">\n  <metadata type="object" key="name" value="{n}"/>\n'
        if light and n == "frame_deck_1":
            conf += "".join(f'  <metadata type="object" key="{a}" value="{b}"/>\n' for a, b in dict(perimeters=6, fill_density="30%", fill_pattern="cubic").items())
        for a, b, mod in vol:
            conf += f'  <volume firstid="{a}" lastid="{b}">\n   <metadata type="volume" key="name" value="v{a}"/>\n' \
                + ('   <metadata type="volume" key="modifier" value="1"/>\n   <metadata type="volume" key="volume_type" value="ParameterModifier"/>\n   <metadata type="volume" key="fill_density" value="100%"/>\n   <metadata type="volume" key="fill_pattern" value="rectilinear"/>\n' if mod else '   <metadata type="volume" key="volume_type" value="ModelPart"/>\n') + "  </volume>\n"
        conf += " </object>\n"
    fn = os.path.join(d, tag + ".3mf")
    R.save(fn, {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        "3D/3dmodel.model": '<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">\n<metadata name="slic3rpe:Version3mf">1</metadata>\n<metadata name="Application">PrusaSlicer-2.7.2</metadata>\n<resources>\n' + obj + "</resources>\n<build>\n" + items + "</build>\n</model>\n",
        "Metadata/Slic3r_PE_model.config": conf + "</config>\n"})
    tempfile.tempdir = d                       # its memory of old slices: one for each plate, they run side by side
    s = K.slice_3mf(fn, "PLA", "100 %", brim=8.0 if brim else False)
    tempfile.tempdir = None
    assert s.get("ok"), s
    return dict(h=s["time_h"], g=s["grams"], warnings=s["warnings"])

def check(new):
    src, job, bad = M.parts_of(new), M.job_of(new), []; fn = R.outer(job); r = dict(file=new, parts=[n for n, *_ in src])
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d, tempfile.TemporaryDirectory(dir=R.workdir()) as e:
        got, nmod = shapes_only(fn, d); r["solid_blocks_in_file"] = nmod; r["moved_mm"] = round(float(R.same_place(src, got)), 4)
        vol = max(abs(R.volume(a[1], a[2]) / R.volume(b[1], b[2]) - 1) for a, b in zip(sorted(src, key=lambda q: q[0]), sorted(got, key=lambda q: q[0]))); r["volume_off"] = round(vol, 7)
        if r["moved_mm"] > .002 or vol > 1e-4: bad.append("a shape or its place changed")
        if nmod != sum(len(M.blocks(n, v)) for n, v, _ in src): bad.append("solid blocks lost")
        b = bambu(shutil.copy(fn, os.path.join(d, "ready.3mf")), src, d); r.update(h=round(b["h"], 2), g=round(b["g"], 1), warnings=b["warnings"])
        bad += b["warnings"] + (["outside the plate"] if b["outside"] != "false" else [])
        use, lines, gc, box = R.gcode(b["gcode"]); names = b["names"]
        if len(src) == 1: k = next(iter(names), 0); names = {k: src[0][0]}; lines = [(k, *q[1:]) for q in lines]; use = {k: use.get(k) or use[None]}
        br, feet, pic = R.first_layer(lines, names, 8.0); r["on_the_plate_mm2"] = {a: round(q) for a, q in feet.items()}
        r["brim"] = {a: dict(wide=round(q["wide"], 1), ring=round(q["ring_there"], 2), to_other=round(q["to_other_part"], 1)) for a, q in br.items()}
        if job.brim and (set(br) != {n for n, *_ in src} or any(q["ring_there"] < .85 or q["to_other_part"] < .3 for q in br.values())): bad.append("brim")
        if any(feet.get(n, 0) < 50 for n, *_ in src): bad.append("a part does not stand on the plate")
        r["filled"] = {names[l]: round(sum(x for k, x in f.items() if k != "Brim") * AREA / .98 / next(R.volume(v, t) for n, v, t in src if n == names[l]), 2) for l, f in use.items() if l in names}
        if any(q < .95 for n, q in r["filled"].items() if n != "frame_deck_1"): bad.append("a part that must be solid is not")
        r["density"] = {n: density(b["gcode"], n, v, t) for n, v, t in src if n == "frame_deck_1"}
        if any(min(q["solid_blocks"]) < .90 for q in r["density"].values()): bad.append("a solid block is not solid")        # a full print measures 0.93 to 1.00 here: the flow is set to 0.98, screw recesses
        r["profile"] = {k: gc.get(k) for k in ("printer_settings_id", "print_settings_id", "filament_settings_id", "layer_height")}
        os.makedirs(os.path.join(HERE, "sums", "first_layers"), exist_ok=True); pic.save(os.path.join(HERE, "sums", "first_layers", new[:-4] + ".png"))
        r["prusa_solid"], r["prusa"] = prusa(src, False, job.brim, e, "a"), prusa(src, True, job.brim, e, "b")
    r["bad"] = bad
    return r
if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex: res = list(ex.map(check, PLATES))
    for r in res: print(json.dumps({k: v for k, v in r.items() if k not in ("profile",)}))
    json.dump(res, open(os.path.join(HERE, "plates", "check.json"), "w"), indent=1)
    print("PLATES", "OK" if not any(r["bad"] for r in res) else "NOT OK")
