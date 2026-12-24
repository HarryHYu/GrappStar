"""Slices every black print file with the real Bambu Studio, as it lies here today, and keeps what the program says: sliced/<file>.xml (its own slice_info, the plate) and sliced/list.json
(grams of parts, supports, rim and start line, counted in the G-code; print of the file: sha256).   python slice_all.py          needs BAMBU_STUDIO and BAMBU_WORK, about 5 minutes
Run it again when test_black_roll.py says that a file has changed. plan.py makes the table from it."""
import hashlib, json, math, os, re, sys, tempfile, zipfile; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../.."); sys.path.insert(0, R + "/base")
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
D, L = "kedge/pack_v39/WAIT_for_the_five_sizes/ready/", "base/print_sets/ready/"
FILES = dict(piece="docs/next_version/faster_print/black/FIRST_BLACK_PIECE_PPACF_with_brim.3mf", go1=D + "round11_black_1_leg_and_small_pieces_PPA-CF.3mf", go2=D + "round11_black_2_arms_caps_trays_PPA-CF.3mf", body=D + "LAST_only_when_1_and_2_fit/round11_black_3_LAST_the_body_PPA-CF.3mf",
             drills=D + "round11_drills_PPA-CF.3mf", fit="base/stages/1_fit_test/1b_fit_test_PPACF.3mf", sled=L + "5_launcher_strong_parts_PPACF_a_sled_and_small_parts.3mf", tall=L + "5_launcher_strong_parts_PPACF_b_tall_parts.3mf", motor=L + "5_launcher_strong_parts_PPACF_c_motor_side.3mf", wiper=L + "6_motor_strong_parts_PPACF.3mf")
# pieces of the tall plate alone, the rest of its file deleted, same places (base/tools/print_only.py): if it is printed in two goes, and what is missing when it stops near the end
ONLY = dict(tall_yoke_sleeve=["launch_carriage_yoke", "launch_sleeve"], tall_shaft_collar=["winch_shaft", "winch_collar"], tall_again=["launch_carriage_yoke", "winch_shaft"])
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def split(g):
    """grams by kind of line in the G-code. start_and_end is 0: the machine's own cleaning at each start is no plastic in the G-code, plan.py adds a guess for it. E is relative (M83); what is drawn back and pushed again cancels out"""
    d = float(re.search(r"filament_density: ([\d.]+)", g)[1]); w = float(re.search(r"filament_diameter: ([\d.]+)", g)[1]); k, o = "start and end", {}
    for z in g.splitlines():
        if z.startswith("; FEATURE:"): k = z[10:].strip()
        elif z.startswith("; MACHINE_END_GCODE_START"): k = "start and end"
        elif z.startswith("G1 ") or z.startswith("G2 ") or z.startswith("G3 "):
            m = re.search(r" E(-?[\d.]+)", z)
            if m: o[k] = o.get(k, 0) + float(m[1])
    q = lambda *n: round(sum(v for a, v in o.items() if any(b in a.lower() for b in n)) * math.pi * w * w / 4 * d / 1000, 1)
    s, b, p = q("support"), q("brim", "skirt"), q("start and end", "prime", "flush", "custom"); return dict(parts=round(sum(o.values()) * math.pi * w * w / 4 * d / 1000 - s - b - p, 1), supports=s, rim=b, start_and_end=p)
def one(q):
    from tools import ready_to_print as T
    import shutil
    n, f = q
    with tempfile.TemporaryDirectory(dir=T.workdir()) as d:
        if n in ONLY:
            from tools import print_only as O
            O.make(ONLY[n], d + "/a.3mf", True)
        else: shutil.copy(R + "/" + f, d + "/a.3mf")
        T.studio(d, "--slice", "0", "--export-3mf", "s.3mf", "--outputdir", d, d + "/a.3mf")
        with zipfile.ZipFile(d + "/s.3mf") as z: pl = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
        g = open(d + "/plate_1.gcode", encoding="utf-8", errors="replace").read()
    open(f"{H}/sliced/{n}.xml", "w").write(ET.tostring(pl, encoding="unicode")); m = {x.get("key"): x.get("value") for x in pl.findall("metadata")}
    full = re.search(r"; sparse_infill_density = (\S+)", g)[1]; assert full == "100%" and m.get("outside") == "false", (n, full, m)
    return n, dict(file=f, sha256=sha(R + "/" + f), program=re.search(r"BambuStudio (\S+)", g)[1], infill=full, **split(g))
if __name__ == "__main__":
    os.makedirs(H + "/sliced", exist_ok=True)
    with ProcessPoolExecutor(3) as ex: o = dict(ex.map(one, [*FILES.items(), *((n, FILES["tall"]) for n in ONLY)]))
    json.dump(o, open(H + "/sliced/list.json", "w"), indent=1)
    for n, q in o.items(): print(n, re.findall(r'key="weight" value="([\d.]+)"', open(f"{H}/sliced/{n}.xml").read()), {k: v for k, v in q.items() if k not in ("file", "sha256")})
