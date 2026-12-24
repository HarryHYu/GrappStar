"""Print files with every setting inside, for Bambu Studio and the X2D (23 Dec 2026).

Our normal 3MF files hold only the shapes. This makes a finished Bambu Studio project from each: printer, filament type, layers,
infill, walls, brim, supports. Nothing is turned or moved
(only with centre=True all parts go to the middle of the plate as one block). What is made is the TABLE below, nothing else.

    python3 -m tools.ready_to_print make  [words]     write the files, open + slice them with the real program, measure, draw
    python3 -m tools.ready_to_print check [words]     only check the ready files that are there
    python3 -m tools.ready_to_print list              the table
    python3 -m tools.ready_to_print sheet             the one page for the student (numbers of the last check)
    python3 -m tools.ready_to_print settings DIR      read the program's own profiles again (DIR: .../resources/profiles/BBL), after a new version

(run in base/; words: only the files with one of these words in their name)

The real program: set BAMBU_STUDIO to the command that starts it, e.g. "tools/bambu_x2d/bambu_studio.sh run" (that script also fetches it from
Flathub into a folder of your choice, nothing is installed) or /Applications/BambuStudio.app/Contents/MacOS/BambuStudio.
Without it the files are still written, from the program's own profile values kept in tools/bambu_x2d/, and are reported as NOT OPENED.

How the settings are stored: the project names the program's own profiles ("0.20mm Standard @BBL X2D", "Generic PLA @BBL X2D 0.4 nozzle") and lists
only what we changed (different_settings_to_system). The source of 2.9.2.65 (Preset.cpp, load_external_preset) shows what a newer program does with
that: it takes its own newer profile and puts our changes on top.
"""
from __future__ import annotations

import collections
import fnmatch
import json
import math
import os
import re
import shlex
import subprocess
import sys
import tempfile
import uuid
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
HERE = os.path.join(BASE, "tools", "bambu_x2d")
READY = "base/print_sets/ready"


@dataclass
class Job:
    file: str                              # the 3MF with the shapes, from the top of the repository
    plastic: str                           # PLA, TPU, PPA-CF or PETG (the "Generic" profile of the program)
    brim: object = None                    # None, "plate" (every part) or a list of part names ("drill_*" works). Always outer only
    supports: str = ""                     # "", "tree" (grows from the build plate only) or "tree, no bridges" (and "do not support bridges")
    support_only: object = None            # None: supports for every part. A list of part names: only for these
    walls: int = 4
    infill: int = 100                      # percent
    brim_mm: float = 8.0
    more: dict = field(default_factory=dict)      # any other setting of the program by its own name, e.g. {"support_threshold_angle": "40"}
    centre: bool = False                   # True: the whole plate as one block to the middle (for files whose parts sit in the corner of the bed)
    out: str = READY
    only: object = None                    # a list of part names: only these parts of the file, each at the very place it has there
    name: str = ""                         # the name of the ready file when it is not that of the file with the shapes


LONG = READY + "/long_plates_only_if_you_want"
S = "base/print_sets/"
SIX = ["frame", "cover_top", "cover_belly", "righting_leg", "drill_leg_?_auger"]          # the dart's six parts with a brim, named as in the file
TABLE = [
    # file                                                        plastic    brim     supports  (walls 4, infill 100 unless said otherwise)
    Job(S + "0_try_the_keys_first_PLA_with_brim.3mf",             "PLA",     "plate"),
    Job(S + "1_launcher_by_hand_PLA_1_of_7_with_brim.3mf",        "PLA",     "plate", out=LONG),
    Job(S + "1_launcher_by_hand_PLA_2_of_7.3mf",                  "PLA"),
    Job(S + "1_launcher_by_hand_PLA_3_of_7.3mf",                  "PLA"),
    Job(S + "1_launcher_by_hand_PLA_4_of_7.3mf",                  "PLA"),
    Job(S + "1_launcher_by_hand_PLA_5_of_7_with_brim.3mf",        "PLA",     "plate", out=LONG),
    Job(S + "1_launcher_by_hand_PLA_6_of_7_with_brim.3mf",        "PLA",     "plate", out=LONG),
    Job(S + "1_launcher_by_hand_PLA_7_of_7_with_brim.3mf",        "PLA",     "plate", out=LONG),
    Job(S + "2_launcher_soft_parts_TPU.3mf",                      "TPU"),
    Job(S + "3_launcher_motor_side_PLA_1_of_4_with_brim.3mf",     "PLA",     "plate"),
    Job(S + "3_launcher_motor_side_PLA_2_of_4_with_brim.3mf",     "PLA",     "plate"),
    Job(S + "3_launcher_motor_side_PLA_3_of_4_with_brim.3mf",     "PLA",     "plate"),
    Job(S + "3_launcher_motor_side_PLA_4_of_4_with_brim.3mf",     "PLA",     "plate", out=LONG),
    Job(S + "4_launcher_after_motor_photos_PLA.3mf",              "PLA"),
    Job(S + "5_launcher_strong_parts_PPACF_with_brim.3mf",        "PPA-CF",  "plate", out=LONG),
    Job(S + "6_motor_strong_parts_PPACF.3mf",                     "PPA-CF"),
    Job("kedge/pack_v37/3_dart_soft_parts_TPU.3mf",               "TPU",     centre=True),
    # The next round of the dart, when its shapes are there (these lines were tried on the old shapes, in a scratch folder only):
    # Job("kedge/<pack>/3_dart_test_build_PLA.3mf",              "PLA",     SIX, "tree"),
    # Job("kedge/<pack>/4_dart_real_black_parts_PPA-CF.3mf",     "PPA-CF",  ["frame", "righting_leg"], "tree, no bridges"),
    # Job("kedge/<pack>/5_dart_real_covers_PETG.3mf",            "PETG",    ["cover_*"], "tree, no bridges", centre=True),   # they sit in the plate's corner
    # Under a tree support the program leaves the brim out: on the old frame only a quarter of the brim was left (the check says so under "notes").
]
# The long plates cut into smaller prints (24 Dec 2026): a print runs only while somebody is awake, and a stop costs less. No shape and no place on the bed changes.
# {long plate: [(new file, its parts)]} in the order to print them. docs/next_version/faster_print/doctor says why these
_B, _M, _K = "1_launcher_by_hand_PLA_", "3_launcher_motor_side_PLA_", "5_launcher_strong_parts_PPACF_"
CUT = {
    _B + "1_of_7_with_brim": [(_B + "1a_winch_turning_parts", ["winch_shaft", "winch_drum", "winch_collar", "winch_bushing", "bearing_key_1", "bearing_key_2"]), (_B + "1b_winch_frame_and_crank", ["winch_frame", "hand_crank", "launch_drive_gear"])],
    _B + "5_of_7_with_brim": [(_B + "5a_front_rail", ["launch_rail_front"]), (_B + "5b_wide_fork", ["launch_carriage_yoke"]), (_B + "5c_small_deck_tile", ["frame_deck_2"])],
    _B + "6_of_7_with_brim": [(_B + "6a_sled_and_axles", ["launch_carriage", "launch_sleeve", "launch_gear_stub", "crank_extension"]), (_B + "6b_big_gear", ["launch_big_gear"])],
    _B + "7_of_7_with_brim": [(_B + "7a_rear_rail_and_red_bar", ["launch_rail_rear", "safety_bar"]), (_B + "7b_dummy_dart", ["dummy_dart"])],
    _M + "4_of_4_with_brim": [(_M + "4a_gears_and_main_shaft", ["drum_shaft", "winch_gear", "winch_idler_1", "winch_idler_3", "frame_ebay_esp_clamp"]), (_M + "4b_electronics_box", ["frame_ebay"])],
    _K + "with_brim": [(_K + "a_sled_and_small_parts", ["launch_carriage", "launch_gear_stub", "spring_pin_1", "spring_pin_2", "spring_pin_3", "spring_pin_4", "bearing_key_1", "bearing_key_2"]),
                       (_K + "b1_yoke_and_sleeve", ["launch_carriage_yoke", "launch_sleeve"]), (_K + "b2_winch_shaft_and_collar", ["winch_shaft", "winch_collar"]),          # two goes: one 750 g roll can not lose all four at once (faster_print/black_roll)
                       (_K + "c_motor_side", ["drum_shaft", "motor_shaft", "motor_pinion", "winch_gear"])],
}
TABLE += [Job(j.file, j.plastic, j.brim, only=ps, name=n + ".3mf") for j in TABLE for n, ps in CUT.get(os.path.basename(j.file)[:-4], [])]


# The rule for every print, word for word rule 2 of docs/safety/SAFE_THIS_WEEK.md, and that an adult knows
RULE = "Somebody is at home and awake until it ends. Big prints start at 7 in the morning. Smoke alarm in the room. An adult knows about it."


def prints(plate):
    """The files to print for one plate of print_sets, without .3mf: the plate itself, or the smaller prints it was cut into."""
    return [n for n, _ in CUT.get(plate, [(plate, None)])]


# Remarks of the program that were looked at layer by layer and are harmless: (words of the remark, why). Any other remark makes the check NOT OK.
SEEN = [("launch_carriage has floating cantilever", "Short bridges between the bars of the sled's lattice, all of them held at both ends.")]

PRINTER, PROCESS = "Bambu Lab X2D 0.4 nozzle", "0.20mm Standard @BBL X2D"
FILAMENT = {"PLA": "Generic PLA", "TPU": "Generic TPU", "PPA-CF": "Generic PPA-CF", "PETG": "Generic PETG"}
COLOUR = {"PLA": "#D9D9D9", "TPU": "#8FB4D9", "PPA-CF": "#262626", "PETG": "#4C6E8A"}
PLATE = "Textured PEI Plate"               # the plate the X2D comes with (default_bed_type of the machine profile)
BED = 256.0
CORE = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
PROD = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}"


def outer(job):
    return os.path.join(REPO, job.out, job.name or os.path.basename(job.file))


# ------------------------------------------------------------------------------------------------ settings
def settings(job):
    """The whole project_settings.config: the program's profiles and our changes, which are listed."""
    with open(os.path.join(HERE, "x2d_settings.json"), encoding="utf-8") as fh:
        T = json.load(fh)
    c = dict(T["all"], **T["plastic"][job.plastic])
    # walls and infill for all; brim and supports for all, a list of parts carries its brim itself (see part_settings)
    want = {"wall_loops": str(job.walls), "sparse_infill_density": f"{job.infill:g}%",
            "brim_type": "outer_only" if job.brim == "plate" else "no_brim"}
    if job.brim:
        want["brim_width"] = f"{job.brim_mm:g}"
    if job.infill == 100:
        want["sparse_infill_pattern"] = "zig-zag"             # called "Rectilinear" in the program; "grid" does not go to 100 %
    if job.supports:
        want.update(enable_support="0" if job.support_only else "1", support_type="tree(auto)", support_on_build_plate_only="1")
        if "no bridges" in job.supports:
            want["bridge_no_support"] = "1"
    want.update({k: v if isinstance(v, list) else str(v) for k, v in job.more.items()})
    unknown = [k for k in want if k not in c]
    assert not unknown, f"the program has no setting called {unknown}"
    changed = sorted(k for k, v in want.items() if c[k] != v)
    c.update(want)
    c.update(curr_bed_type=PLATE, filament_colour=[COLOUR[job.plastic]], filament_map_mode="Manual", filament_map=["1"],
             different_settings_to_system=[";".join(changed), "", ""], inherits_group=["", "", ""])
    # two nozzles, both the normal 0.4: said in all the ways the program looks for it (its own command line leaves these empty and then stops)
    c.update(extruder_nozzle_count=["1", "1"], extruder_nozzle_volume_type=["Standard"] * 2, extruder_nozzle_diameter=["0.4"] * 2, extruder_nozzle_slot=["0", "1"],
             extruder_nozzle_stats=["Standard#1"] * 2, extruder_nozzle_stats_new=["Standard#1"] * 2)
    return c, changed


def brimmed(job, name):
    return job.brim == "plate" or (isinstance(job.brim, (list, tuple)) and any(fnmatch.fnmatch(name, p) for p in job.brim))


def supported(job, name):
    return bool(job.supports) and (not job.support_only or any(fnmatch.fnmatch(name, p) for p in job.support_only))


def part_settings(job, name):
    """What one part has of its own (the program shows it under "Objects")."""
    own = {}
    if job.brim != "plate" and brimmed(job, name):
        own.update(brim_type="outer_only", brim_width=f"{job.brim_mm:g}")
    if job.support_only and supported(job, name):
        own.update(enable_support="1")
    return own


def flatten(folder, kind, name):
    """One profile of the program with everything it inherits. Order as in PresetBundle.cpp: parent, then the 'include' templates, then its own."""
    with open(os.path.join(folder, kind, name + ".json"), encoding="utf-8") as fh:
        j = json.load(fh)
    b = flatten(folder, kind, j["inherits"]) if j.get("inherits") else {}
    for i in j.get("include", []):
        b.update({k: v for k, v in flatten(folder, kind, i).items() if k not in ("name", "type", "from", "instantiation", "setting_id", "inherits")})
    b.update({k: v for k, v in j.items() if k != "include"})
    return b


def read_profiles(folder):
    """The program itself merges printer, process and filament (its command line); we keep the result, once per plastic."""
    got = {}
    with tempfile.TemporaryDirectory(dir=workdir()) as d:
        dump = lambda n, j: json.dump(j, open(os.path.join(d, n), "w"))
        dump("m.json", flatten(folder, "machine", PRINTER))
        dump("p.json", flatten(folder, "process", PROCESS))
        v = [[0, 0, 0], [10, 0, 0], [0, 10, 0], [0, 0, 10]]
        write(os.path.join(d, "in.3mf"), [("x", np.array(v, float) + [100, 100, 0], np.array([[0, 2, 1], [0, 1, 3], [1, 2, 3], [0, 3, 2]]))], None)
        for mat, n in FILAMENT.items():
            dump("f.json", flatten(folder, "filament", n + " @BBL " + PRINTER[10:]))
            studio(d, "--load-settings", f"{d}/m.json;{d}/p.json", "--load-filaments", f"{d}/f.json", "--export-3mf", "o.3mf", "--outputdir", d, f"{d}/in.3mf")
            with zipfile.ZipFile(f"{d}/o.3mf") as z:
                got[mat] = json.loads(z.read("Metadata/project_settings.config"))
    first = next(iter(got.values()))
    same = {k: v for k, v in first.items() if all(g.get(k) == v for g in got.values())}
    T = {"note": "Made by tools/ready_to_print.py settings, from the profiles that come with Bambu Studio " + first["version"] + " (AGPL-3.0). Do not edit.",
         "all": same, "plastic": {m: {k: v for k, v in g.items() if k not in same} for m, g in got.items()}}
    with open(os.path.join(HERE, "x2d_settings.json"), "w", encoding="utf-8") as fh:
        json.dump(T, fh, indent=0, sort_keys=True)
    print("settings of Bambu Studio", first["version"], len(same), "the same for all,", {m: len(g) for m, g in T["plastic"].items()})


# ------------------------------------------------------------------------------------------------ 3MF
def _tf(s):
    m = np.eye(4)
    if s:
        a = [float(x) for x in s.split()]
        m[:3, :3], m[:3, 3] = np.array(a[:9]).reshape(3, 3).T, a[9:]
    return m


def read(fn):
    """[(name, vertices where they stand on the plate, triangles)] of any 3MF, ours or the program's."""
    with zipfile.ZipFile(fn) as z:
        docs = {}

        def objs(p):
            if p not in docs:
                docs[p] = {o.get("id"): o for o in ET.fromstring(z.read(p.lstrip("/"))).iter(CORE + "object")}
            return docs[p]
        main = "/3D/3dmodel.model"
        names = {}
        if "Metadata/model_settings.config" in z.namelist():
            for o in ET.fromstring(z.read("Metadata/model_settings.config")).iter("object"):
                names[o.get("id")] = next((m.get("value") for m in o.findall("metadata") if m.get("key") == "name"), None)

        def mesh(p, i, m):
            o = objs(p)[i]
            vv, tt, n = [], [], 0
            me = o.find(CORE + "mesh")
            if me is not None:
                v = np.array([[float(x.get(c)) for c in "xyz"] for x in me.iter(CORE + "vertex")]).reshape(-1, 3)
                t = np.array([[int(x.get(c)) for c in ("v1", "v2", "v3")] for x in me.iter(CORE + "triangle")]).reshape(-1, 3)
                if len(t):
                    vv.append(v @ m[:3, :3].T + m[:3, 3])
                    tt.append(t)
                    n = len(v)
            for c in o.iter(CORE + "component"):
                v, t = mesh(c.get(PROD + "path") or p, c.get("objectid"), m @ _tf(c.get("transform")))
                vv.append(v)
                tt.append(t + n)
                n += len(v)
            return np.vstack(vv), np.vstack(tt)
        out = []
        for it in ET.fromstring(z.read(main[1:])).iter(CORE + "item"):
            i = it.get("objectid")
            v, t = mesh(main, i, _tf(it.get("transform")))
            out.append((names.get(i) or objs(main)[i].get("name") or it.get("partnumber") or f"part_{i}", v, t))
    return out


def write(fn, parts, job, pictures=None):
    """A project in the program's own form. job None: only the shapes."""
    esc = lambda s: s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    uid = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_OID, "/".join(map(str, a))))           # the same file again gives the same bytes
    version = "02.09.02.65"
    if job:
        cfg, changed = settings(job)
        version = cfg["version"]
    mo = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
          'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n']
    if job:
        mo.append(f' <metadata name="Application">BambuStudio-{version}</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n')
    mo.append(' <resources>\n')
    items, ms, inst = [], ['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'], []
    sub = {}
    for k, (name, v, t) in enumerate(parts):
        a, b = 2 * k + 1, 2 * k + 2                       # the shape and the object that holds it, numbered as the program does
        c = (v.min(axis=0) + v.max(axis=0)) / 2
        w = v - c
        sub[f"3D/Objects/object_{k + 1}.model"] = "".join(
            ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
             ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n', f'  <object id="{a}" p:UUID="{uid(name, k, "s")}" type="model">\n   <mesh>\n    <vertices>\n']
            + ['     <vertex x="%.9g" y="%.9g" z="%.9g"/>\n' % tuple(p) for p in w] + ["    </vertices>\n    <triangles>\n"]
            + ['     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(q) for q in t] + ["    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n"])
        mo.append(f'  <object id="{b}" p:UUID="{uid(name, k, "o")}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_{k + 1}.model" objectid="{a}" '
                  f'p:UUID="{uid(name, k, "c")}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
        items.append(f'  <item objectid="{b}" p:UUID="{uid(name, k, "i")}" transform="1 0 0 0 1 0 0 0 1 {c[0]:.9g} {c[1]:.9g} {c[2]:.9g}" printable="1"/>\n')
        own = part_settings(job, name) if job else {}
        ms.append(f'  <object id="{b}">\n    <metadata key="name" value="{esc(name)}"/>\n    <metadata key="extruder" value="1"/>\n'
                  + "".join(f'    <metadata key="{x}" value="{y}"/>\n' for x, y in own.items())
                  + f'    <metadata face_count="{len(t)}"/>\n    <part id="{a}" subtype="normal_part">\n      <metadata key="name" value="{esc(name)}"/>\n'
                  f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <mesh_stat face_count="{len(t)}" edges_fixed="0" degenerate_facets="0" '
                  'facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n')
        inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{b}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100 + k}"/>\n    </model_instance>\n')
    mo += [' </resources>\n', f' <build p:UUID="{uid(os.path.basename(fn), "b")}">\n', *items, ' </build>\n</model>\n']
    ms += ['  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
           '    <metadata key="filament_map_mode" value="Manual"/>\n    <metadata key="filament_maps" value="1"/>\n']
    if pictures:
        ms.append('    <metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n')
    ms += [*inst, '  </plate>\n</config>\n']
    rel = lambda rows: ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                        + "".join(f' <Relationship Target="{t}" Id="{i}" Type="{y}"/>\n' for t, i, y in rows) + "</Relationships>\n")
    model = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
    files = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
             ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
             ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
             "_rels/.rels": rel([("/3D/3dmodel.model", "rel-1", model)] + ([("/Metadata/plate_1.png", "rel-2", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"),
                                 ("/Metadata/plate_1.png", "rel-4", "http://schemas.bambulab.com/package/2021/cover-thumbnail-middle"),
                                 ("/Metadata/plate_1_small.png", "rel-5", "http://schemas.bambulab.com/package/2021/cover-thumbnail-small")] if pictures else [])),
             "3D/3dmodel.model": "".join(mo), "3D/_rels/3dmodel.model.rels": rel([("/" + p, f"rel-{i + 1}", model) for i, p in enumerate(sub)]), **sub}
    if job:
        files["Metadata/model_settings.config"] = "".join(ms)
        files["Metadata/project_settings.config"] = json.dumps(cfg, indent=4, sort_keys=True, ensure_ascii=False)
        files.update(pictures or {})
    save(fn, files)
    return changed if job else []


def save(fn, files):
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    with zipfile.ZipFile(fn, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n, c in files.items():
            z.writestr(zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)), c, zipfile.ZIP_DEFLATED, 9)


def picture(parts, colour, size=512):
    """The plate from the front, a little from above: shown by the Mac's Finder and in the program's list of files."""
    from PIL import Image
    import io
    ss = size * 2
    img, zb = np.full((ss * ss, 3), 255.0), np.full(ss * ss, -1e9)
    a, e = math.radians(-30), math.radians(38)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a) * math.sin(e), math.cos(a) * math.sin(e), math.cos(e)], [-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]])
    rgb = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], float)
    rgb = np.maximum(rgb, 70)
    k = ss / (BED * 1.42)
    bed = (np.array([[0, 0, -.3], [BED, 0, -.3], [BED, BED, -.3], [0, BED, -.3]]), np.array([[0, 1, 2], [0, 2, 3]]), np.array([226., 230, 228]))
    for v, t, col in [bed] + [(v, t, rgb) for _, v, t in parts]:
        p = (v - [BED / 2, BED / 2, 20]) @ R.T
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        ar = np.linalg.norm(n, axis=1)
        n = n / np.maximum(ar, 1e-12)[:, None]
        lit = 0.45 + 0.55 * np.clip(n @ np.array([-0.35, -0.55, 0.76]), 0, 1)
        m = np.maximum(1, np.ceil(ar / 2 * k * k * 1.6)).astype(int)
        for lo in range(0, len(t), 4000):
            q = np.repeat(np.arange(lo, min(lo + 4000, len(t))), m[lo:lo + 4000])
            j = np.arange(len(q))
            u, w = (j * 0.7548776662) % 1, (j * 0.5698402910) % 1           # evenly spread points on every triangle
            f = u + w > 1
            u[f], w[f] = 1 - u[f], 1 - w[f]
            s = p[t[q, 0]] * (1 - u - w)[:, None] + p[t[q, 1]] * u[:, None] + p[t[q, 2]] * w[:, None]
            x, y = (s[:, 0] * k + ss / 2).astype(int), (ss / 2 - s[:, 1] * k).astype(int)
            ok = (x >= 0) & (x < ss) & (y >= 0) & (y < ss)
            i, z = y[ok] * ss + x[ok], s[ok, 2]
            o = np.argsort(z)
            i, z, q = i[o], z[o], q[ok][o]
            top = z > zb[i]
            i, z, q = i[top], z[top], q[top]
            zb[i], img[i] = z, col * lit[q, None]
    im = Image.fromarray(img.reshape(ss, ss, 3).clip(0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)
    out = {}
    for n, s in (("Metadata/plate_1.png", size), ("Metadata/plate_1_small.png", 128)):
        b = io.BytesIO()
        im.resize((s, s), Image.LANCZOS).save(b, "PNG", optimize=True)
        out[n] = b.getvalue()
    return out


# ------------------------------------------------------------------------------------------------ the real program
def workdir():
    d = os.environ.get("BAMBU_WORK") or tempfile.gettempdir()
    os.makedirs(d, exist_ok=True)
    return d


def studio(d, *args):
    """Runs the real program. Returns everything it said; raises when it says no.
    Level 4 is needed: result.json keeps one warning per plate only, the log at this level has the warning of every part."""
    r = subprocess.run([*shlex.split(os.environ["BAMBU_STUDIO"]), "--debug", "4", *args], capture_output=True, text=True, timeout=3600, cwd=d, errors="replace")
    if r.returncode:
        raise RuntimeError(f"Bambu Studio stopped with {r.returncode}: " + "\n".join(x for x in (r.stdout + r.stderr).splitlines() if "[info]" not in x)[-1500:])
    return r.stdout + r.stderr


def messages(log):
    """(what the program would show as a warning, other lines it logs as warning or error)."""
    show = {m.group(1).strip() for m in re.finditer(r"warning_step=(?!-1)\d+, message=(.*?)(?:, message_type|$)", log, re.M)} - {""}
    # about the command line itself; T65279 and T65535 are in the program's own G-code for this printer; the last one is said without supports too
    skip = ("cli mode, Current", "building nozzle list", "can not find system preset file", "no filament colors", "glfw", "GLFW", "Invalid T command (T65", "tree support default to organic", "slicing warnings: ")
    rest = {x.split("]", 4)[-1].strip() for x in log.splitlines() if ("[warning]" in x or "[error]" in x) and not any(s in x for s in skip)}
    return sorted(show), sorted(rest)


# ------------------------------------------------------------------------------------------------ reading the G-code
def gcode(fn, first_h=0.21):
    """{label: {"e": mm of filament by feature}}, the lines of the first layer [(label, feature, width, points)], the settings printed in the file."""
    lab, feat, w, x, y, z = None, "", 0.45, 0.0, 0.0, 0.0
    use = collections.defaultdict(lambda: collections.defaultdict(float))
    lines, cur, cfg = [], None, {}
    box = collections.defaultdict(lambda: [1e9, 1e9, -1e9, -1e9])
    on = False
    height, lh = 0.0, 0.2
    num = re.compile(r"([XYZE])(-?\d*\.?\d+)")
    inside = False
    with open(fn, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            if ln[0] == ";":
                if ln.startswith("; FEATURE: "):
                    feat, cur = ln[11:].strip(), None
                elif ln.startswith("; LINE_WIDTH: "):
                    w, cur = float(ln[14:]), None
                elif ln.startswith("; Z_HEIGHT: "):
                    height, on, cur = float(ln[12:]), True, None
                elif ln.startswith("; start printing object, unique label id: "):
                    lab, cur = int(ln.rsplit(":", 1)[1]), None
                elif ln.startswith("; stop printing object"):
                    lab, cur = None, None
                elif ln.startswith("; CONFIG_BLOCK_START"):
                    inside = True
                elif ln.startswith("; CONFIG_BLOCK_END"):
                    inside = False
                elif inside and " = " in ln:
                    k, v = ln[2:].rstrip("\n").split(" = ", 1)
                    cfg[k] = v
                elif ln.startswith("; MACHINE_END_GCODE_START"):
                    on = False
                continue
            if ln[:3] not in ("G1 ", "G2 ", "G3 ", "G0 "):
                continue
            a = dict(num.findall(ln.split(";")[0]))
            nx, ny = float(a.get("X", x)), float(a.get("Y", y))
            e = float(a.get("E", 0))
            if on and e > 0 and (nx != x or ny != y):
                use[lab][feat] += e
                b = box[lab]
                b[0], b[1], b[2], b[3] = min(b[0], nx, x), min(b[1], ny, y), max(b[2], nx, x), max(b[3], ny, y)
                if height < first_h:
                    if cur is None:
                        cur = [(x, y)]
                        lines.append((lab, feat, w, cur))
                    cur.append((nx, ny))
            else:
                cur = None
            x, y = nx, ny
    return use, lines, cfg, box


def volume(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    return abs(float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6)


COL = {"Brim": (240, 140, 20), "Outer wall": (20, 40, 110), "Inner wall": (70, 120, 210), "Bottom surface": (165, 190, 225), "Support": (40, 170, 90),
       "Support interface": (20, 130, 70), "Support transition": (20, 130, 70)}


def first_layer(lines, names, brim_mm=8.0, px=10):
    """Looks at the first layer as printed: {part: how wide its brim is, how much of the ring around it is there, how near it comes to another part};
    the plastic every part has on the plate in mm2; and a picture."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import binary_fill_holes, distance_transform_edt
    n = int(BED * px)
    labs = sorted({l for l, *_ in lines if l is not None})
    body, brim = {}, {}
    pic = Image.new("RGB", (n, n), "white")
    dp = ImageDraw.Draw(pic)
    P = lambda pts: [(p[0] * px, (BED - p[1]) * px) for p in pts]
    masks = {}
    for l, f, w, pts in lines:
        kind = "brim" if f == "Brim" else "sup" if f.startswith("Support") else "body"
        if (l, kind) not in masks:
            im = Image.new("1", (n, n), 0)
            masks[l, kind] = (im, ImageDraw.Draw(im))
        q = P(pts)
        masks[l, kind][1].line(q, fill=1, width=max(1, round(w * px)), joint="curve")
        dp.line(q, fill=COL.get(f, (150, 150, 150)), width=max(1, round(w * px) - 1), joint="curve")
    M = {k: np.asarray(im) for k, (im, _) in masks.items()}
    res = {}
    for l in labs:
        b = M.get((l, "brim"))
        if b is None or not b.any() or (l, "body") not in M:
            continue
        ys, xs = np.where(b)
        pad = 12 * px
        s = np.s_[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]
        d = distance_transform_edt(~M[l, "body"][s]) / px
        r = {"wide": float(np.percentile(d[b[s]], 99.9))}
        oth = np.zeros_like(b[s])
        obr = np.zeros_like(b[s])
        for m in labs:
            if m != l:
                if (m, "body") in M:
                    oth |= M[m, "body"][s]
                if (m, "brim") in M:
                    obr |= M[m, "brim"][s]
        r["to_other_part"] = float((distance_transform_edt(~oth) / px)[b[s]].min()) if oth.any() else 99.0
        r["two_brims_on_top_of_each_other_mm2"] = float((b[s] & obr).sum()) / px ** 2
        do = distance_transform_edt(~binary_fill_holes(M[l, "body"][s])) / px
        ring = (do > 0.4) & (do < brim_mm - 0.6) & ~oth
        r["ring_there"] = float((ring & (distance_transform_edt(~(b[s] | obr)) / px < 0.35)).sum() / max(1, ring.sum()))
        res[names.get(l, str(l))] = r
    feet = {names[l]: float(M[l, "body"].sum()) / px ** 2 for l in labs if l in names and (l, "body") in M}
    for l in labs:                                         # names on the picture
        pts = np.array([p for a, f, w, q in lines if a == l and f != "Brim" for p in q])
        if len(pts):
            c = (pts.min(axis=0) + pts.max(axis=0)) / 2
            t = names.get(l, str(l))
            x, y = c[0] * px, (BED - c[1]) * px
            from PIL import ImageFont
            fo = ImageFont.load_default(44)
            bb = dp.textbbox((x, y), t, font=fo, anchor="mm")
            big = (pts.max(axis=0) - pts.min(axis=0)) * px
            if big[0] < 1.3 * (bb[2] - bb[0]) or big[1] < 3 * (bb[3] - bb[1]):          # a small part: its name goes below it, not on top of it
                y += big[1] / 2 + (bb[3] - bb[1]) / 2 + 24
                x = min(max(x, (bb[2] - bb[0]) / 2 + 20), n - (bb[2] - bb[0]) / 2 - 20)
                y = min(y, n - 40)
                bb = dp.textbbox((x, y), t, font=fo, anchor="mm")
            dp.rectangle([bb[0] - 8, bb[1] - 6, bb[2] + 8, bb[3] + 6], fill="white")
            dp.text((x, y), t, fill="black", font=fo, anchor="mm")
    dp.rectangle([0, 0, n - 1, n - 1], outline=(200, 30, 30), width=6)
    return res, feet, pic.resize((n // 2, n // 2), Image.LANCZOS)


# ------------------------------------------------------------------------------------------------ make and check
def same_place(a, b, tol=0.002):
    """Largest difference of the boxes of all parts, mm. a: the file with the shapes, b: the ready one."""
    A = {n: (v.min(axis=0), v.max(axis=0), volume(v, t)) for n, v, t in a}
    B = {n: (v.min(axis=0), v.max(axis=0), volume(v, t)) for n, v, t in b}
    if sorted(A) != sorted(B) or len(a) != len(b):
        return 1e9
    return max(max(np.abs(A[n][0] - B[n][0]).max(), np.abs(A[n][1] - B[n][1]).max()) for n in A)


def shapes(job):
    parts = read(os.path.join(REPO, job.file))
    if job.only is not None:
        whole = {n for n, _, _ in parts}
        cuts = [q for _, ps in CUT[os.path.basename(job.file)[:-4]] for q in ps]
        assert sorted(cuts) == sorted(whole), f"{job.file}: its cuts lose or double a part: {sorted(set(cuts) ^ whole)}"
        parts = [p for p in parts if p[0] in job.only]
    if job.centre:
        lo, hi = np.min([v.min(axis=0) for _, v, _ in parts], axis=0), np.max([v.max(axis=0) for _, v, _ in parts], axis=0)
        mv = np.round((BED - lo - hi) / 2) * [1, 1, 0]
        parts = [(n, v + mv, t) for n, v, t in parts]
    return parts


def make(job):
    parts = shapes(job)
    low = min(v[:, 2].min() for _, v, _ in parts)
    assert abs(low) < 0.01, f"{job.file}: the lowest point is at z {low}"
    fn = outer(job)
    with tempfile.TemporaryDirectory(dir=workdir()) as d:
        pics = picture(parts, COLOUR[job.plastic])
        ours = os.path.join(d, "in.3mf")
        changed = write(ours, parts, job, pics)
        if os.environ.get("BAMBU_STUDIO"):
            studio(d, "--arrange", "0", "--orient", "0", "--export-3mf", "out.3mf", "--outputdir", d, ours)
            with zipfile.ZipFile(os.path.join(d, "out.3mf")) as z:
                files = {n: z.read(n) for n in z.namelist()}
            for n, b in pics.items():                       # its command line cannot draw them here: ours stay in
                files.setdefault(n, b)
            save(fn, files)
        else:
            os.makedirs(os.path.dirname(fn), exist_ok=True)
            os.replace(ours, fn)
    return changed


def check(job, pictures=None):
    """Opens the ready file with the real program as it is, no setting given, slices it and measures the result."""
    fn, bad = outer(job), []
    src, got = shapes(job), read(fn)
    r = {"file": os.path.basename(fn), "folder": os.path.relpath(os.path.dirname(fn), os.path.join(REPO, READY)), "cut_from": os.path.basename(job.file) if job.only else "", "plastic": job.plastic, "parts": len(got), "moved_mm": round(float(same_place(src, got)), 4)}
    if r["moved_mm"] > 0.002:
        bad.append(f"a part is not where it was: {r['moved_mm']} mm")
    with zipfile.ZipFile(fn) as z:
        c = json.loads(z.read("Metadata/project_settings.config"))
        own = {o.find("metadata[@key='name']").get("value"): {m.get("key"): m.get("value") for m in o.findall("metadata") if m.get("key") not in (None, "name", "extruder")}
               for o in ET.fromstring(z.read("Metadata/model_settings.config")).iter("object")}
    want, changed = settings(job)
    r["changed"] = changed
    diff = sorted(k for k in want if k in c and c[k] != want[k] and k not in ("filament_map_mode",))
    if diff:
        bad.append(f"settings not as wanted: { {k: (c[k], want[k]) for k in diff} }")
    lost = [n for n, _, _ in src if own.get(n) != part_settings(job, n)]
    if lost:
        bad.append(f"the parts' own settings are not as wanted: {lost}")
    if not os.environ.get("BAMBU_STUDIO"):
        r["bad"] = bad + ["NOT OPENED by the real program (BAMBU_STUDIO is not set)"]
        return r
    with tempfile.TemporaryDirectory(dir=workdir()) as d:
        import shutil
        shutil.copy(fn, os.path.join(d, "ready.3mf"))
        log = studio(d, "--slice", "0", "--export-3mf", "sliced.3mf", "--outputdir", d, os.path.join(d, "ready.3mf"))
        r["program"] = re.search(r"Current BambuStudio Version (\S+)", log).group(1)
        r["warnings"], r["log"] = messages(log)
        w = json.load(open(os.path.join(d, "result.json")))["sliced_plates"][0].get("warning_message")
        if w and w not in r["warnings"]:
            r["warnings"].append(w)
        bad += [f"the program warns: {w}" for w in r["warnings"] if not any(k in w for k, _ in SEEN)]
        after = os.path.join(d, "sliced.3mf")
        r["moved_in_program_mm"] = round(float(same_place(src, read(after))), 4)
        if r["moved_in_program_mm"] > 0.002:
            bad.append(f"the program moved a part: {r['moved_in_program_mm']} mm")
        with zipfile.ZipFile(after) as z:
            pl = ET.fromstring(z.read("Metadata/slice_info.config")).find("plate")
        m = {x.get("key"): x.get("value") for x in pl.findall("metadata")}
        r["time_h"], r["grams"] = round(int(m["prediction"]) / 3600, 2), float(m["weight"])
        use, lines, gc, box = gcode(os.path.join(d, "plate_1.gcode"))
        gc_model = gc.get("printer_model")
        fi = pl.find("filament")
        r["filament"], r["printer"], r["nozzle"] = fi.get("type"), gc_model, m.get("filament_maps")
        if m.get("outside") != "false":
            bad.append("something is outside the plate")
        names = {int(o.get("identify_id")): o.get("name") for o in pl.findall("object")}
        if len(src) == 1:                                  # one part alone gets no label in the G-code
            k = next(iter(names), 0)
            names, lines = {k: src[0][0]}, [(k, *x[1:]) for x in lines]
            use, box = {k: use.get(k) or use[None]}, {k: box[k] if k in box else box[None]}
    # settings as the program printed them into the G-code
    r["gcode_says"] = {k: gc.get(k) for k in ("printer_model", "printer_settings_id", "print_settings_id", "filament_settings_id", "filament_type", "nozzle_diameter", "layer_height",
                                              "sparse_infill_density", "wall_loops", "brim_type", "brim_width", "enable_support", "curr_bed_type")}
    if gc.get("printer_settings_id") != PRINTER or gc.get("filament_type") != job.plastic or fi.get("type") != job.plastic:
        bad.append(f"printer or filament wrong: {r['gcode_says']}")
    # plastic laid down in every part against the volume of its shape
    area = math.pi * 1.75 ** 2 / 4
    vol = {n: volume(v, t) for n, v, t in src}
    full = {}
    for l, f in use.items():
        if l in names:
            full[names[l]] = sum(e for k, e in f.items() if k != "Brim" and not k.startswith("Support")) * area * float(gc["filament_flow_ratio"].split(",")[0]) ** -1 / vol[names[l]]
    r["filled"] = {n: round(x, 3) for n, x in sorted(full.items())}
    if job.infill == 100 and (sorted(full) != sorted(vol) or min(full.values()) < 0.93 or max(full.values()) > 1.07):
        bad.append(f"not solid, or a part is missing: { {n: x for n, x in r['filled'].items() if not 0.93 <= x <= 1.07} } {sorted(set(vol) - set(full))}")
    r["supports"] = {names[l]: round(sum(e for k, e in f.items() if k.startswith("Support")) * area / 1000 * float(gc["filament_density"].split(",")[0]), 1)
                     for l, f in use.items() if l in names and any(k.startswith("Support") for k in f)}                 # grams
    wrong = [n for n in r["supports"] if not supported(job, n)]
    if wrong or (job.supports and not r["supports"]):
        bad.append(f"supports: wanted {job.supports or 'none'}, found {r['supports'] or 'none'}")
    br, feet, pic = first_layer(lines, names, job.brim_mm)
    r["on_the_plate_mm2"] = {n: round(x, 1) for n, x in sorted(feet.items())}
    if [n for n in vol if feet.get(n, 0) < 0.5]:
        bad.append(f"nothing on the plate in the first layer: {[n for n in vol if feet.get(n, 0) < 0.5]}")
    r["brim"] = {n: {k: round(x, 2) for k, x in b.items()} for n, b in sorted(br.items())}
    miss = [n for n in vol if brimmed(job, n) and n not in br] + [n for n in br if not brimmed(job, n)]
    if miss:
        bad.append(f"brim missing or not wanted: {miss}")
    r["notes"] = []
    for n, b in br.items():
        if abs(b["wide"] - job.brim_mm) > 0.7 or b["ring_there"] < 0.85:
            t = f"brim of {n} is {b['wide']:.1f} mm wide and {100 * b['ring_there']:.0f} % of its ring is there"
            if n in r["supports"]:
                r["notes"].append(t + ": the supports stand in its place")          # the program leaves the brim out under a support
            else:
                bad.append(t)
        if b["to_other_part"] < 0.3:
            bad.append(f"brim of {n} touches another part")
    x0, y0 = min(b[0] for l, b in box.items() if l is not None), min(b[1] for l, b in box.items() if l is not None)
    x1, y1 = max(b[2] for l, b in box.items() if l is not None), max(b[3] for l, b in box.items() if l is not None)
    r["printed_box"] = [round(v, 1) for v in (x0, y0, x1, y1)]
    if min(x0, y0) < 0.5 or max(x1, y1) > BED - 0.5:
        bad.append(f"too near to the edge of the plate {r['printed_box']}")
    if pictures:
        os.makedirs(pictures, exist_ok=True)
        pic.save(os.path.join(pictures, r["file"].replace(".3mf", ".png")))
    r["bad"] = bad
    return r


def order(D):
    """{file: its place in the best order}, the same as on page 1 of BOOK_1: it is written down only there."""
    from tools import after_each_plate as A
    nr = {n + ".3mf": str(i + 1) for i, n in enumerate(n for _, f in A.ORDER for n in prints(f))}
    assert set(nr) <= set(D), set(nr) - set(D)
    return {n: nr.get(n, "first" if n.startswith("0_") else "any" if n.startswith("3_dart") else "last" if n.startswith("6_motor") else "later") for n in D}


def sheet():
    """Two sides for the student: four steps and what the program must say for every file. Numbers from ready.json, the last check."""
    from tools import stage_kit as K
    import shutil
    D = json.load(open(os.path.join(REPO, READY, "ready.json")))
    h = lambda x: f"{int(x)} h {int(round((x % 1) * 60 / 5) * 5):02d}" if round((x % 1) * 60 / 5) * 5 < 60 else f"{int(x) + 1} h 00"
    rows = [["Order", "File", "Plastic", "Time", "Weight"]]
    wait, nr = [], order(D)
    for n, r in sorted(D.items(), key=lambda q: (0, int(nr[q[0]])) if nr[q[0]].isdigit() else (1, "any later last".split().index(nr[q[0]]) if nr[q[0]] != "first" else 0)):          # in the order to print
        if n.startswith("0_") or r.get("folder", ".") != ".":          # has its own sheet and stands above the table's order; the long plates are not in it
            continue
        w = [x for x in r.get("warnings", []) if not any(k in x for k, _ in SEEN)]
        rows.append([nr[n], n.replace(".3mf", "") + (" **(wait)**" if w else ""), r["plastic"], h(r["time_h"]), f"{r['grams']:.0f} g"])
        wait += [n] if w else []
    b = [("p", "Files in the folder **ready**: every setting is inside. You choose the roll and press print.")]
    if wait:
        b.append(("box", "Do not print the files marked **(wait)** yet: a small piece of one part starts in the air. Wait for the new file."))
    b.append(("box", f"**{RULE}**"))
    b += [("n", ["**Open.** Drag the file onto the window of Bambu Studio. If it asks what to do, choose **Open as project**. Never \"Import geometry only\": that throws the settings away.",
                 "**Look, change nothing.** On the left: printer **Bambu Lab X2D 0.4 nozzle**, one filament of the type in the table. Do not press Arrange or Auto orient, do not sync the filaments. "
                 "Plate: **Textured PEI Plate**, or yours. **The PLA roll says Bambu PLA Basic?** Choose that instead of Generic PLA: up to a third less time, the same weight.",
                 "**Slice.** Press **Slice plate**. Time and weight must be close to the table. If not: close without saving, open the file again.",
                 "**Print.** Press **Print plate**, choose the printer, click the filament and pick the slot or spool with the right plastic. It must feed the **main nozzle**. Send."]),
          ("t", rows, [16, 98, 19, 20, 19], 8.5),
          ("p", "**Print in the order of the first column.** Before all: **0_try_the_keys_first** (50 min). **BOOK_1_launcher_by_hand** shows what to do after every plate."),
          ("pb",),
          ("p", "**A yellow note that is fine:** \"launch_carriage has floating cantilever\". Any other note about a part that floats: do not print, send a photo of the screen."),
          ("b", ["**Soft TPU:** not through the AMS, it is too soft: spool outside, main nozzle. The roll must be dry. (AMS: the box that feeds the rolls.)",
                 "**Black PPA-CF:** only with a **hardened** nozzle, it grinds soft ones away. Not through the AMS, it breaks in the tube: spool outside, main nozzle. Dry the roll first, keep door and lid closed. "
                 "**Dry: 12 h on the heatbed at 110 to 120 °C**, not the kitchen oven. Thin coat of **glue stick** on the plate. First print the small piece of the page docs/next_version/faster_print/BLACK_PLASTIC.pdf. "
                 "The program shows a note that this plastic is brittle: that is normal.",
                 "**A big S on every strong black piece,** with a light pen, as soon as it is clean. The plain one has the same shape and fits as well, but it can break under a spring. S = strong. No S: never with springs.",
                 "**New dart files made with your five sizes** have the same names as the old ones. They come in a folder **with the date in its name**. No date: old, do not print.",
                 "**The program says the file is from a newer version:** update Bambu Studio first. "
                 f"(Checked: {next(iter(D.values())).get('program', '')}.) Nothing is printed yet."])]
    with tempfile.TemporaryDirectory() as d:
        K.sheet(os.path.join(d, "s.pdf"), "How to open and print the ready files", b)
        shutil.copy(os.path.join(d, "s.pdf"), os.path.join(REPO, READY, "HOW_TO_OPEN_AND_PRINT.pdf"))
    print("written", os.path.join(READY, "HOW_TO_OPEN_AND_PRINT.pdf"))


def main(a):
    if a[:1] == ["settings"]:
        return read_profiles(a[1])
    if a[:1] == ["sheet"]:
        return sheet()
    jobs = [j for j in TABLE if len(a) < 2 or any(w in j.file or w in j.name for w in a[1:])]
    if a[:1] == ["list"] or a[:1] not in (["make"], ["check"]):
        for j in jobs:
            print(f"{os.path.basename(outer(j)):58s} {j.plastic:7s} brim {j.brim or 'none'!s:8} supports {j.supports or 'none':18} walls {j.walls} infill {j.infill} %")
        return 0
    old = {}
    out = os.environ.get("READY_PICTURES") or os.path.join(workdir(), "ready_pictures")
    ref = {}
    p = os.path.join(BASE, "print_sets", "sets.json")
    if os.path.exists(p):
        ref = {x["file"]: x for s in json.load(open(p)).values() for x in s}
    rows = os.path.join(REPO, READY, "ready.json")
    if os.path.exists(rows):
        old = json.load(open(rows))
    ok = True
    for j in jobs:
        if a[0] == "make":
            make(j)
        r = check(j, out)
        q = ref.get(r["file"], {})
        r["prusaslicer"] = {k: q[k] for k in ("time_h", "grams") if k in q}
        ok &= not r["bad"]
        old[r["file"]] = r
        f = r.get("filled") or {"": 0}
        print(f"{r['file']:54s} {r.get('time_h', 0):6.2f} h {r.get('grams', 0):7.1f} g   (PrusaSlicer {q.get('time_h', '-')} h {q.get('grams', '-')} g)  solid {min(f.values()):.2f} to {max(f.values()):.2f}  "
              f"moved {r['moved_mm']} mm  brims {len(r.get('brim', {}))}  {'OK' if not r['bad'] else 'NOT OK'}  {r['bad'] or ''} {r.get('warnings') or ''} {r.get('log') or ''}", flush=True)
        if j.out in (READY, LONG):
            json.dump({k: old[k] for k in sorted(old)}, open(rows, "w"), indent=1)
    print("pictures of the first layers:", out)
    print("READY FILES", "OK" if ok else "NOT OK")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
