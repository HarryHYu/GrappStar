"""Attacks print files: everything is read from the 3MF itself. python attack.py shape|slice [words]   (BAMBU_STUDIO, BAMBU_WORK as in ../make_plates.py)
shape: closed meshes, parts, on the bed, contact, room, distances, thin places, starts in the air, tall and thin. slice: the real Bambu Studio, with the settings
inside the file; a file without settings gets those its sheet asks for (HAND below). Writes shape.json / slice.json"""
import os, sys, json, math, re, zipfile, tempfile, shutil, collections
import xml.etree.ElementTree as ET
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "../../../..")); sys.path.insert(0, ROOT + "/base")
from tools import ready_to_print as R
NV, RD = "docs/next_version/", "base/print_sets/ready/"
D11 = os.environ.get("DART11", "kedge/pack_v39/print_now")          # until helper/dart11 is merged: a folder with its two files
FILES = [NV + "anchor_tests/GARDEN_PULL_TEST_plate_PLA.3mf", NV + "anchor_tests/do_not_print/LONG_SCREW_TEST_plate_PLA.3mf", NV + "set_before/set_before_1_by_hand_PLA.3mf", NV + "set_before/set_before_1b_long_point_PLA.3mf",
         NV + "set_before/set_before_2_slide_PLA.3mf", NV + "one_scoop/quick_scoop_PLA.3mf", NV + "one_scoop/middle_scoop_PLA.3mf", NV + "drill_bite/plate/DRILL_ENDS_1_with_knob_PLA.3mf",
         NV + "drill_bite/plate/DRILL_ENDS_2_real_hub_PLA.3mf", NV + "faster_print/black/FIRST_BLACK_PIECE_PPACF_with_brim.3mf", "base/stages/0_measuring_card/measuring_card.3mf",
         "kedge/pack_v37/3_dart_soft_parts_TPU.3mf", RD + "3_dart_soft_parts_TPU.3mf", D11 + "/round11_try_today_hard_pieces_PLA.3mf", D11 + "/round11_try_today_soft_pieces_TPU.3mf",
         RD + "0_try_the_keys_first_PLA_with_brim.3mf"] + [RD + f"1_launcher_by_hand_PLA_{i}_of_7{b}.3mf" for i, b in zip(range(1, 8), ("_with_brim", "", "", "", "_with_brim", "_with_brim", "_with_brim"))] \
        + [RD + "2_launcher_soft_parts_TPU.3mf"] + [RD + f"3_launcher_motor_side_PLA_{i}_of_4_with_brim.3mf" for i in range(1, 5)] + [RD + "4_launcher_after_motor_photos_PLA.3mf", RD + "5_launcher_strong_parts_PPACF_with_brim.3mf", RD + "6_motor_strong_parts_PPACF.3mf"] \
        + [NV + f for f in ("test_cart/cart_1_deck_PLA.3mf", "test_cart/cart_2_wheels_PLA.3mf", "wheel_test/table_plate_common_PLA.3mf", "table_test/table_test_plate_PLA.3mf", "moon_mars/table_test/TABLE_TEST_plate_PLA.3mf",
                             "drill_bite/guide/DRILL_GUIDE_PLA.3mf", "winch_rescue/winch_rescue_PLA.3mf", "drop_test/DROP_TEST_plate_PLA.3mf", "tests/WEEKEND_TEST_all_parts_PLA.3mf")]
def path(f):          # the long launcher plates moved into a folder of their own on 24 Dec 2026
    g = f if os.path.isabs(f) else os.path.join(ROOT, f); h = os.path.join(os.path.dirname(g), "long_plates_only_if_you_want", os.path.basename(g)); return h if not os.path.exists(g) and os.path.exists(h) else g
KEYS = ("printer_settings_id", "filament_settings_id", "layer_height", "wall_loops", "sparse_infill_density", "brim_type", "brim_width", "enable_support", "curr_bed_type")

def inside(f):
    """the settings that travel in the file"""
    with zipfile.ZipFile(path(f)) as z:
        if "Metadata/project_settings.config" not in z.namelist(): return None
        c = json.loads(z.read("Metadata/project_settings.config")); return {k: c.get(k)[0] if isinstance(c.get(k), list) else c.get(k) for k in KEYS}

def shape(f):
    import manifold3d as m3, trimesh
    out, P = dict(settings=inside(f), parts={}), []
    for n, v, t in R.read(path(f)):
        T = trimesh.Trimesh(v, t, process=True); T.merge_vertices(); lo, hi = T.bounds
        M = m3.Manifold(m3.Mesh(np.asarray(T.vertices, np.float32), np.asarray(T.faces, np.uint32))); r = dict(closed=bool(T.is_watertight), solid=M.status().name, bodies=len(M.decompose()) if M.status().name == "NoError" else -1)
        r.update(size=[round(float(q), 1) for q in hi - lo], z=round(float(lo[2]), 3), cm3=round(float(T.volume) / 1000, 2)); P.append((n, M, lo, hi)); out["parts"][n if n not in out["parts"] else n + "'"] = r
        if r["solid"] != "NoError": continue
        L = 0.2; prev, air, thin, over = None, [], [], (0, 0); z = lo[2] + L / 2
        while z < hi[2]:
            c = M.slice(z)
            if not c.is_empty():
                if prev is None: r["contact_mm2"] = round(c.area(), 1); b = c.bounds(); r["foot"] = [round(b[2] - b[0], 1), round(b[3] - b[1], 1)]; r["feet"] = len(c.decompose()); r["smallest_foot_mm2"] = round(min(q.area() for q in c.decompose()), 1)
                else:
                    o = (c - prev.offset(L * 1.05)).area()
                    if o > over[0]: over = (round(o, 1), round(z - lo[2], 1))
                    for q in c.decompose():
                        if (q ^ prev).area() < 1e-3 and q.area() > .003:
                            up = M.slice(z + 3 * L); near = q.offset(.5)
                            if q.area() > .15 or any(u.area() > .1 and (u ^ near).area() > .01 for u in up.decompose()): air.append((round(z - lo[2], 1), round(q.area(), 2)))
                if int(round((z - lo[2]) / L)) % 3 == 0:                 # places thinner than 0.8 mm: gone when the outline shrinks by 0.4 and grows again
                    for q in (c - c.offset(-.4).offset(.45)).decompose():
                        if q.area() > 1.5:
                            b = q.bounds(); thin.append((round(z - lo[2], 1), round(q.area(), 1), round(max(b[2] - b[0], b[3] - b[1]), 1)))
                prev = c
            z += L
        r.update(starts_in_air=air[:4], steepest_layer=over, thin=dict(layers=len(thin), first=thin[:2], biggest=max(thin, key=lambda q: q[1])) if thin else None, tall=round(float(hi[2] - lo[2]) / max(1, min(r["foot"])), 1))
    lo, hi = np.min([p[2] for p in P], 0), np.max([p[3] for p in P], 0); out["box"] = [[round(float(q), 1) for q in lo], [round(float(q), 1) for q in hi]]
    g = [(round(P[a][1].min_gap(P[b][1], 40.0), 1), P[a][0], P[b][0]) for a in range(len(P)) for b in range(a) if P[a][1].status().name == P[b][1].status().name == "NoError"]; out["nearest"] = min(g) if g else None
    return out

HAND = {}          # file: (plastic, layer, walls, infill, brim, more) as its sheet says, filled below
def hand(f):
    n = os.path.basename(f)
    if n.startswith(("GARDEN", "LONG")): return ("PLA", 0.28, 4, 15, 8 if n[0] == "L" else 5, dict(sparse_infill_pattern="grid"))
    if n.startswith("DRILL"): return ("PLA", 0.28, 4, 100, 5, {})
    if n.startswith("measuring"): return ("PLA", 0.2, 4, 100, 0, {})
    if n.startswith("round11"): return ("TPU" if "TPU" in n else "PLA", 0.2, 4, 100, 3 if "TPU" in n else 0, {})
    if "TPU" in n: return ("TPU", 0.2, 4, 100, 0, {})
    return ("PLA", 0.2, 4, 100, 0, {})

def cut(f):
    s = inside(f); src = R.read(path(f)); r = dict(settings_from="file" if s else "sheet")
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        a = d + "/a.3mf"
        if s: shutil.copy(path(f), a)
        else:
            pl, lh, w, inf, br, more = hand(f); r["used"] = [pl, lh, w, inf, br]
            seen = collections.Counter(); q = []
            for n, v, t in src: seen[n] += 1; q.append((n + (f"_{seen[n]}" if seen[n] > 1 else ""), v, t))
            R.write(a, q, R.Job(f, pl, "plate" if br else None, walls=w, infill=inf, brim_mm=br or 5, more=dict(more, layer_height=str(lh))))
        try: log = R.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, a)
        except RuntimeError as e: r["stopped"] = [x.split("]", 4)[-1].strip() for x in str(e).splitlines() if "[error]" in x or "Bambu" in x][-3:]; return r
        with zipfile.ZipFile(d + "/s.3mf") as z: p = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
        m = {x.get("key"): x.get("value") for x in p.findall("metadata")}; r.update(h=round(int(m["prediction"]) / 3600, 2), g=round(float(m["weight"]), 1), outside=m.get("outside"), warnings=R.messages(log)[0])
        nm = {int(o.get("identify_id")): o.get("name") for o in p.findall("object")}; one = next(iter(nm.values())) if len(nm) == 1 else None
        lab, feat, x, y = None, "", 0., 0.; br = collections.defaultdict(float); ov = collections.defaultdict(float); feats = set(); box = [1e9, 1e9, -1e9, -1e9]; on = False
        for ln in open(d + "/plate_1.gcode", errors="replace"):
            if ln.startswith("; FEATURE: "): feat = ln[11:].strip(); feats.add(feat)
            elif ln.startswith("; Z_HEIGHT"): on = True
            elif "start printing object, unique label id" in ln: lab = int(ln.rsplit(":", 1)[1])
            elif ln.startswith("; MACHINE_END"): on = False
            elif ln[:3] in ("G1 ", "G2 ", "G3 "):
                q = dict(re.findall(r"([XYE])(-?\d*\.?\d+)", ln.split(";")[0])); nx, ny = float(q.get("X", x)), float(q.get("Y", y))
                if on and float(q.get("E", 0)) > 0 and (nx != x or ny != y):
                    l = math.hypot(nx - x, ny - y); k = one or nm.get(lab); box = [min(box[0], nx, x), min(box[1], ny, y), max(box[2], nx, x), max(box[3], ny, y)]
                    if feat == "Bridge": br[k] = max(br[k], l)
                    if feat == "Overhang wall": ov[k] += l
                x, y = nx, ny
        r.update(longest_bridge={k: round(v, 1) for k, v in br.items()}, overhang_wall_mm={k: round(v) for k, v in ov.items() if v > 200}, support=any("Support" in q for q in feats), brim="Brim" in feats, printed_box=[round(q, 1) for q in box])
    return r

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    what, fs = sys.argv[1], [f for f in FILES if len(sys.argv) < 3 or any(w in f for w in sys.argv[2:])]
    fn = f"{H}/{what}.json"; old = json.load(open(fn)) if os.path.exists(fn) else {}
    with ProcessPoolExecutor(4) as ex:
        for f, r in zip(fs, ex.map(dict(shape=shape, slice=cut)[what], fs)): old[os.path.basename(f) if "pack_v37" not in f else "pack_v37 " + os.path.basename(f)] = r
    json.dump(old, open(fn, "w"), indent=1)
