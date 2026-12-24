#!/usr/bin/env python3
"""Build the GrappStar build guide (Markdown + PDF) from the docs in the repo.

Run from the repo folder:  kedge/.venv/bin/python docs/build/make_guide.py  (or any python3 with reportlab and pypdf)
Needs: reportlab (PDF), pypdf (appendices; both in kedge/requirements.txt), graphviz `dot` (diagram, optional),
Liberation Sans (Linux) or Arial (macOS) for the PDF fonts.
Outputs: docs/build/GrappStar_Build_Guide.md, docs/build/GrappStar_Build_Guide.pdf,
         docs/build/system_electrical.svg / .png.

The section texts live in docs/build/src/NN_*.md. Lines in them that start with '@' are directives:
  @include <repo path> [optional]   insert that file (headings pushed down under the current section)
     ... number 9                    its headings "0.", "7b." become "9.0", "9.7b", also where its text says "section 7"
     ... without A; B                leave out the sections with these headings; one line says so
  @image <repo path> <caption>      insert a picture (PNG or JPG)
  @includeglob <glob> [first]       insert every file (or the first) matching the glob
  @imageglob <glob> <caption>       insert every picture matching the glob
  @exists <repo path>               a 'present' note, or the placeholder
  @ballistics                       range numbers from base/out/ballistics.json
  @csv <repo path> [without a, b]   insert a CSV file as a table, without these columns
  @printlist base | dart            print tables from base/stages/plates.json and kedge/pack_v38
  @bom                              every printed part and screw of the base (base/out/d51/BOM.md) in plain words
  @ranges                           how far it should fly, one table (base/tools/stages.py and the physics)
  @towcap                           how hard the winch may pull while the dart is close (worked out as the program does)
  @stage <folder>                   the sheet of a test stage of the base (base/stages/<folder>), as a section
  @assumed                          numbers still assumed in base/spec/params.py
  @status                           which source files exist right now
  @date                             build date and git commit
A missing file becomes a short placeholder that says where the content comes from, so the guide always builds.
"""
import csv
import datetime
import glob
import json
import math
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(HERE, "src")
OUT_MD = os.path.join(HERE, "GrappStar_Build_Guide.md")
OUT_PDF = os.path.join(HERE, "GrappStar_Build_Guide.pdf")
TITLE = "GrappStar build guide"

# Files the guide pulls in, with the worker that writes them (for the status table and placeholders).
SOURCES = [
    ("base/spec/BASE_SPEC.md", "coordinator"),
    ("base/spec/D51.md", "coordinator (how the base works)"),
    ("base/spec/ASSUMPTIONS.md", "cad (what the base assumes)"),
    ("base/stages/plates.json", "cad (test stages of the base, base/tools/stages.py)"),
    ("base/out/d51/BOM.md", "cad (parts list of the base)"),
    ("base/out/d51/physics/d51_physics.json", "physics (D51)"),
    ("kedge/pack_v38/KEDGE_round10_run_sheet.pdf", "dart v37 pack"),
    ("firmware/base/WIRING.md", "fw-base"),
    ("firmware/base/README.md", "fw-base"),
    ("firmware/base/CALIBRATION.md", "fw-base"),
    ("firmware/base/BENCH_TEST.md", "fw-base"),
    ("firmware/base/PROTOCOL.md", "fw-base"),
    ("firmware/dart/WIRING.md", "fw-dart"),
    ("firmware/dart/README.md", "fw-dart"),
    ("firmware/dart/API.md", "fw-dart"),
    ("firmware/dart/BENCH_TEST.md", "fw-dart"),
    ("jetson/README.md", "jetson"),
]


# ----------------------------------------------------------------------------------------------- text helpers
def clean(text):
    """House rules: no em dashes. En dashes become plain hyphens. Smart quotes become plain."""
    text = text.replace(" \u2014 ", ", ").replace("\u2014", ", ")
    text = text.replace("\u2013", "-").replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    # no names on documents (the GitHub account in a URL is an address, not a name)
    text = text.replace("Harry must measure", "What to measure").replace("Harry must confirm", "To confirm")
    text = re.sub(r"\bHarry's\b", "your", text)
    text = re.sub(r"\bHarry\b(?!HYu)", "you", text)
    return text


def rel(path):
    return os.path.relpath(path, ROOT)


def exists(p):
    if any(ch in p for ch in "*?["):
        return bool(glob.glob(os.path.join(ROOT, p), recursive=True))
    return os.path.exists(os.path.join(ROOT, p))


def placeholder(path, who):
    return (f"\n> NOT IN THE REPO YET: `{path}` (written by {who}). Re-run `python3 docs/build/make_guide.py` "
            f"after it lands and this section fills in.\n")


def who_writes(path):
    for p, w in SOURCES:
        if path.startswith(p):
            return w
    return "another worker"


def demote(md, base_level, src_dir):
    """Push headings down so an included file's '#' sits at base_level; fix relative image paths."""
    out, in_code = [], False
    levels = [len(m.group(1)) for m in re.finditer(r"^(#+)\s", md, re.M)]
    top = min(levels) if levels else 1
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if line.strip() == "---" and not in_code:      # a line across the page in the file: nothing in the guide
            continue
        m = None if in_code else re.match(r"^(#+)\s+(.*)$", line)
        if m:
            lvl = min(6, len(m.group(1)) - top + base_level)
            line = "#" * lvl + " " + m.group(2)
        if not in_code:
            line = re.sub(r"!\[([^\]]*)\]\((?!http)([^)]+)\)",
                          lambda mm: f"![{mm.group(1)}]({rel(os.path.join(src_dir, mm.group(2)))})", line)
            line = re.sub(r"\[([^\]]+)\]\((?!http)[^)\s]*#[^)\s]*\)", r"\1", line)      # a link to a heading means nothing inside the guide: only its words stay
        out.append(line)
    return "\n".join(out)


# ----------------------------------------------------------------------------------------------- directives
def leave_out(md, heads, path):
    """The text without the sections that have these headings (each with everything under it)."""
    out, skip, in_code, left = [], 0, False, set(heads)
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = None if in_code else re.match(r"^(#+)\s+(.*?)\s*$", line)
        if m and skip and len(m.group(1)) <= skip:
            skip = 0
        if m and not skip and m.group(2) in heads:
            skip = len(m.group(1))
            left.discard(m.group(2))
        if not skip:
            out.append(line)
    assert not left, f"{path} has no heading {sorted(left)}: look at the @include line in docs/build/src"
    return "\n".join(out)


def renumber(md, n):
    """A file with its own numbers 0 to 13 inside section n: "## 7b. Lens" becomes "9.7b Lens", and so does every "section 7b" that means
    this file (not one behind the name of another file)."""
    md = re.sub(r"(?m)^(##) (\d+b?)\. ", rf"\1 {n}.\2 ", md)
    return re.sub(r"(?<!\.md` )(?<!\.md )\b(sections?) (\d+b?)\b(?!\.\d)", rf"\1 {n}.\2", md)


def d_include(args, level):
    path, rest = args[0], " ".join(args[1:])
    optional = "optional" in args[1:]
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return "" if optional else placeholder(path, who_writes(path))
    with open(full, encoding="utf-8") as f:
        md = f.read()
    without = re.search(r"\bwithout (.+)$", rest)
    note = ""
    if without:
        heads = [h.strip() for h in without.group(1).split(";")]
        md = leave_out(md, heads, path)
        plain = [re.sub(r"^\d+b?\. ", "", h) for h in heads if h != "Contents"]
        note = f"\nLeft out here, you do not need it to build ({path} has it): {'; '.join(plain)}.\n" if plain else ""
    number = re.search(r"\bnumber (\d+)\b", rest)
    if number:
        md = renumber(md, number.group(1))
    return f"\n*From `{path}`:*\n\n" + demote(md, level + 1, os.path.dirname(full)) + "\n" + note


def d_image(args, level):
    path, caption = args[0], " ".join(args[1:])
    if not exists(path):
        return placeholder(path, who_writes(path))
    return f"\n![{caption}]({path})\n"


def _table(rows, header):
    if not rows:
        return ""
    s = "| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(c).replace("|", "/") for c in r) + " |\n"
    return s


DART_FILES = {                             # file of kedge/pack_v39 -> when
    "3_dart_test_build_PLA": "the whole dart in plastic. **Printed already**, the version before this one (`kedge/pack_v37`). Print this one only when you are told to",
    "3_dart_soft_parts_TPU": "yes: the rubbery nose and two battery clamps",
    "1_dart_fit_test_PLA": "only if parts of the plastic dart did not fit: it shows which gaps your printer needs",
    "1_dart_fit_test_socket_piece_only_PLA": "only if the holes for the white plug sockets were wrong",
    "1_dart_fit_test_soft_pieces_TPU": "together with the fit test",
    "round11_soft_parts_TPU": "yes: the soft bridge, collar, rings and dummy, with a new nose and clamps",
    "round11_key_PLA": "yes: the key of the ON plug, two of them",
    "round11_try_today_hard_pieces_PLA": "yes: the small plate, with its own sheet",
    "round11_try_today_soft_pieces_TPU": "yes: together with the small plate",
    "round11_dummy_cell_alone_PLA": "only if the dummy cell of the small plate is missing",
    "round11_drills_PLA_only_for_dry_tries": "**not yet**: only for the new body, dry tries",
    "round11_drills_PPA-CF": "**not yet**: after the drill test in the garden and the three photos. Print it twice: the pair that holds in the bucket goes into the dart, the other is the spare",
    "round11_covers_PETG": "**not yet**: together with the strong black parts",
    "round11_black_1_leg_and_small_pieces_PPA-CF": "**not yet**: the three photos of the plastic dart come first. Then this is the **first** black go",
    "round11_black_2_arms_caps_trays_PPA-CF": "**not yet**: only when go 1 fits",
    "round11_black_3_LAST_the_body_PPA-CF": "**not yet, always the last**: only when go 1 and go 2 fit",
}


def printlist_dart():
    """The dart's files with a word on when, and its parts (kedge/pack_v39: the newest checked version)."""
    pack = "kedge/pack_v39"
    rep = os.path.join(ROOT, pack, "print_report.json")
    if not os.path.exists(rep):
        return placeholder(pack + "/print_report.json", "dart v37 pack")
    d = json.load(open(rep))
    rows = [(n, p.get("material", ""), " x ".join(f"{v:.0f}" for v in p.get("size_mm", [])), p.get("grams", ""),
             ("tree, build plate only" if p.get("plate_reachable_mm2", 0) > 25 else "none") + (f", brim {p['brim_mm']} mm" if p.get("brim_mm") else ""))      # the same rule as supports() in kedge/round37.py
            for n, p in d.get("parts", {}).items()]
    files = {os.path.basename(p)[:-4]: rel(p) for p in [f for d in ("", "print_now/ready/", "WAIT_for_the_five_sizes/ready/", "WAIT_for_the_five_sizes/ready/*/") for f in glob.glob(os.path.join(ROOT, pack, d + "*.3mf"))]}          # the folders called ready: their files have the settings inside
    s = ("**Do not print the strong black dart yet, nor its covers and drills.** They wait for the three photos of the plastic dart "
         "(`docs/build/dart_one_evening/DART_ONE_EVENING.pdf`; a size only when a photo is not enough) and lie in the folder `WAIT_for_the_five_sizes`. **The black parts come in three goes, the body last: the next go only when the one before fits.** \"Start here\" says what is next.\n\n"
         f"The dart's print files (in `{pack}`, round 11 in its folders called `ready`; `KEDGE_round11_what_is_in_each_file.pdf` in that folder shows each one):\n\n")
    s += _table([(f"`{f}.3mf`", DART_FILES.get(f, "ask first")) for f in sorted(files, key=lambda f: list(DART_FILES).index(f) if f in DART_FILES else 99)], ["File", "Print it now?"])
    s += "\nWhat is in them (look up the size or the supports of one part here, nothing to set):\n\n"
    s += _table(rows, ["Dart part", "Material", "Size on bed mm", "g", "Supports"])
    return s


STAGE_NAMES = {"1": "1 fit test", "2": "2 motor", "3": "3 winch by hand", "4": "4 launcher", "5": "5 all together"}
WAIT = {                                   # plates that are not printed at once, and what they wait for
    "1b_fit_test_PPACF": "a few small pieces: the first print in PPA-CF",
    "2c_check_sheet": "after the photos of the motor", "2d_cover_and_disc": "after the photos of the motor",
    "2e_final_set": "when the PLA set of stage 2 fits", "3b_winch_try": "for the first tests of stage 3", "3d_winch_final": "when the PLA set of stage 3 works",
    "4f_moving_try": "for the tests WITHOUT springs. No spring ever goes on these plain plastic parts", "4h_moving_final": "before the FIRST spring",
}


def hours(h):
    m = int(-(-h * 60 // 5) * 5)
    return (f"{m} min" if m < 60 else f"{m // 60} h" + (f" {m % 60:02d}" if m % 60 else "")).replace(" ", "\u00a0")


def printlist_base():
    """Every plate of the base's test stages, in print order (base/stages/plates.json, written by base/tools/stages.py)."""
    path = "base/stages/plates.json"
    if not os.path.exists(os.path.join(ROOT, path)):
        return placeholder(path, who_writes(path))
    d = json.load(open(os.path.join(ROOT, path)))
    rows = [("0 measuring card", "`measuring_card.3mf`", "PLA, light colour", "1 h", "", "")]
    tot, lighter = {}, False
    for k, plates in sorted(d.items()):
        for n, q in sorted(plates.items()):
            rows.append((STAGE_NAMES.get(k, k), f"`{n}.3mf`", q["material"] + (", brim 5 mm" if q.get("brim") else ""), hours(q["time_h"]), f"{q['grams']:.0f} g", WAIT.get(n, "")))
            t = tot.setdefault(q["material"], [0.0, 0.0])
            t[0] += q["grams"]
            t[1] += q["time_h"]
            lighter = lighter or bool(q.get("low"))
    s = _table(rows, ["Stage", "File", "Material", "Time", "Weight", "When"])
    s += "\nAll stages together: " + ", ".join(f"{m} {t[0] / 1000:.1f} kg in {t[1]:.0f} h" if t[0] > 950 else f"{m} {t[0]:.0f} g in {t[1]:.0f} h" for m, t in sorted(tot.items())) + ".\n"
    if lighter:
        s += ("\nEvery part stays at 100 % infill. The table with lighter settings on the sheet of stage 4 is an older sum: a newer one (24 December 2026) shows that a light deck "
              "tile without solid blocks is too weak. Too little plastic? Say so in the chat before you start.\n")
    return s


def d_stage(args, level):
    """One test stage of the base: the text and pictures of its sheet (base/tools/stage_kit.py sheet_md), so the guide and
    the printed sheet always say the same."""
    n = args[0]
    path = f"base/stages/{n}/img/{n}.md"
    if not os.path.exists(os.path.join(ROOT, path)):
        return placeholder(path, "cad (base/tools/stages.py)")
    md = demote(open(os.path.join(ROOT, path), encoding="utf-8").read(), level + 1, os.path.join(ROOT, os.path.dirname(path)))
    md = re.sub(r"(?m)^(#+ It is drawn and the motor does not run any more)$", r"@@pagebreak\n\n\1", md)      # the emergency list: the whole of it on one page
    head, _, rest = md.partition("\n")
    return f"\n{head}\n\nFiles: `base/stages/{n}`. The same text to print: `{n}.pdf` in that folder.\n{rest}\n"


def d_includeglob(args, level):
    """Include every file matching a glob (recursive); placeholder if none."""
    hits = sorted(glob.glob(os.path.join(ROOT, args[0]), recursive=True))
    if not hits:
        return placeholder(args[0], who_writes(args[0]))
    if "first" in args[1:]:
        hits = hits[:1]
    return "".join(d_include([rel(h)], level) for h in hits)


def d_imageglob(args, level):
    """Every picture matching a glob, with the caption given (the file name is added)."""
    hits = sorted(glob.glob(os.path.join(ROOT, args[0]), recursive=True))
    caption = " ".join(args[1:])
    return "".join(f"\n![{caption} ({os.path.basename(h)})]({rel(h)})\n" for h in hits)


def d_exists(args, level):
    """A note that a file is present (and where it is), or the placeholder when it is not."""
    path = args[0]
    if exists(path):
        return f"\nPresent: `{path}`" + (" (attached at the end of this guide)." if path.endswith(".pdf") else ".") + "\n"
    return placeholder(path, who_writes(path))


def d_ballistics(args, level):
    """One line of range numbers: the D51 physics (base/out/d51/physics/d51_physics.json, fixed rail) when present,
    else base/out/ballistics.json (contract C3), so the guide never goes stale."""
    p51 = os.path.join(ROOT, "base/out/d51/physics/d51_physics.json")
    if os.path.exists(p51):
        d = json.load(open(p51))
        a = d.get("at_34", {})
        rb = a.get("range_by_pad", a.get("range_by_peel", {}))
        pad = d.get("pad_n")
        drag = f"{pad:g} N of brake on the free drum" if pad is not None else f"{d.get('peel_n', 0.8):g} N of line drag"
        return (f"Range with three springs, worked out from the design (rail at {d.get('pitch_deg', 34):g} degrees, on the rover): about "
                f"{a.get('range_m', 0):.1f} m with {drag}, leaving the rail at about {a.get('v_muzzle', 0):.1f} m/s"
                + (f"; about {rb['1.0']:.1f} m with 1 N" if "1.0" in rb else "")
                + ". Your own springs, motor and drum will change these numbers a little.")
    p = os.path.join(ROOT, "base/out/ballistics.json")
    if not os.path.exists(p):
        return placeholder("base/out/ballistics.json", "physics")
    d = json.load(open(p))
    rows = [(r["pitch_deg"], r["range_m"][0], r.get("v_muzzle")) for r in d.get("table", [])]
    if not rows:
        return "(ballistics table empty)"
    lo, hi = min(rows, key=lambda r: r[1]), max(rows, key=lambda r: r[1])
    brake = d.get("drag_n", [0.5])[0]
    v = f", leaving the rail at about {hi[2]:.1f} m/s" if hi[2] else ""
    return (f"Range today (from `base/out/ballistics.json`, {brake} N payout brake, measured from the ground point under "
            f"the rail pivot): best about {hi[1]:.1f} m at {hi[0]:g} degrees, shortest about {lo[1]:.1f} m at {lo[0]:g} "
            f"degrees{v}. These numbers change after the spring and wiper measurements; rebuild the guide.")


BOM_WORDS = [                              # words of the drawing -> plain words, only in this guide (the file is made by base/tools/bom.py)
    (r" \(D\d+\)", ""),
    (r"Main gear, one print on its big gear: 44T m2\.5 from the motor unit, SW_INDEX cam, 30T m2\.5 to the winch, hex socket",
     "Main gear, one print: 44 teeth towards the motor, six bumps for the contact lever, 30 teeth towards the winch, a six sided hole"),
    (r"the main gear's d26 stub", "the round stub that the main gear turns on"),
    (r"plain bearing d20\.5 for the shaft\. FOLLOWS THE MOTOR: reprint when it is measured", "a plain round hole for the shaft. Print it again when the motor is measured"),
    (r"FOLLOWS THE MOTOR: reprint when it is measured", "Print it again when the motor is measured"),
    (r"Shaft d20 with its flange", "Shaft, 20 mm thick, with its flange"),
    (r"Pinion 16T m2\.5, prints gear down; held by the filament pins", "Small gear on the motor, 16 teeth, prints gear down; held by the two bits of filament"),
    (r"Big gear m2\.5: ", "Big gear: "),
]


def d_bom(args, level):
    """BOM.md of the base with plain words for the words of the drawing."""
    path = "base/out/d51/BOM.md"
    out = d_include([path], level)
    for a, b in BOM_WORDS:
        out = re.sub(a, b, out)
    return out


def read_defines(path):
    """{'P_PHYS_LIP_DROP_M': 0.566, ...}: the numbers the program is built with."""
    txt = open(os.path.join(ROOT, path), encoding="utf-8").read()
    return {k: float(v) for k, v in re.findall(r"(?m)^#define\s+(P_\w+)\s+(-?[\d.]+)f?\s*$", txt)}


def tow_cap(springs, dart_m):
    """Highest pull (N) the base allows while the dart is this far in front (None: it does not know). The same sum as towCapN() in
    firmware/base/grappstar_base/base_logic.h."""
    p = read_defines("firmware/base/grappstar_base/params_gen.h")
    a = math.radians(p["P_D51_RAIL_DEG"]) + math.atan(p["P_PHYS_LIP_DROP_M"] / max(dart_m or 0, 0.01))
    push = p["P_PHYS_TOW_PUSH_MAX_N"] * min(max(springs, 1), p["P_PHYS_SPRINGS"]) / p["P_PHYS_TOW_PUSH_SPRINGS"]
    return min(push / max(p["P_PHYS_LINE_GAIN"] - math.cos(a), 1e-3), p["P_D51_TENSION_TOW_LIMIT_MAX_N"])


def d_towcap(args, level):
    if not exists("firmware/base/grappstar_base/params_gen.h"):
        return placeholder("firmware/base/grappstar_base/params_gen.h", "fw-base")
    rows = [("not known" if m is None else f"{m:g} m", *(f"{tow_cap(n, m):.0f} N" for n in (3, 2, 1))) for m in (None, 0.5, 1, 2, 3, 4, 5)]
    return "\n" + _table(rows, ["The dart lies in front of the launcher", "three springs", "two springs", "one spring"])


def d_ranges(args, level):
    """How far the dummy or the dart should fly, all numbers in one table: on the floor from base/tools/stages.py (RANGE_FLOOR), on the rover
    from the physics (RANGE_NOTE.md)."""
    note = first_table_after("base/out/d51/physics/RANGE_NOTE.md", r"^Dart KEDGE")
    st = os.path.join(ROOT, "base/tools/stages.py")
    m = re.search(r"(?m)^RANGE_FLOOR = (\{.*?\})", open(st, encoding="utf-8").read()) if os.path.exists(st) else None
    if not note or not m:
        return placeholder("base/out/d51/physics/RANGE_NOTE.md", "physics")
    floor = eval(m.group(1), {"__builtins__": {}})
    rover = {int(c[0]): c for c in ([x.strip() for x in l.strip().strip("|").split("|")] for l in note.splitlines()[2:])}
    rows = [(n, f"{floor[n][1]:.1f} m", f"{floor[n][0]:.1f} m", f"{float(rover[n][3]):.1f} m", f"{float(rover[n][2]):.1f}", f"{float(rover[n][5]):.1f} m") for n in sorted(floor)]
    return "\n" + _table(rows, ["Springs", "on the floor, without the line (stage 4)", "on the floor, tied to the line (stage 5)", "on the rover, tied to the line", "speed, m/s", "highest point"])


def d_csv(args, level):
    path = args[0]
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return placeholder(path, who_writes(path))
    rows = [r for r in csv.reader(open(full, encoding="utf-8")) if r]
    drop = {c.strip(" ,") for c in args[2:]} if args[1:2] == ["without"] else set()
    assert drop <= set(rows[0]), (path, drop)
    keep = [i for i, c in enumerate(rows[0]) if c not in drop]
    rows = [[r[i] if i < len(r) else "" for i in keep] for r in rows]
    return f"\n*From `{path}`:*\n\n" + _table(rows[1:], rows[0])


def d_printlist(args, level):
    return printlist_base() if args[0] == "base" else printlist_dart()


def d_assumed(args, level):
    p = os.path.join(ROOT, "base/spec/params.py")
    if not os.path.exists(p):
        return placeholder("base/spec/params.py", "coordinator")
    try:
        g = runpy.run_path(p)
    except Exception as e:  # never let a bad params file stop the guide
        return f"\n(params.py did not load: {e})\n"
    rows = []
    for k, v in g.items():
        if k.isupper() and isinstance(v, dict) and v.get("measured") is False:
            rows.append((k, "assumed, not measured yet", "MEASURE_LIST"))
        if k.isupper() and v is None:
            rows.append((k, "not decided yet (None)", "coordinator"))
    s = f"\nparams.py version: `{g.get('VERSION', '?')}`.\n\n"
    return s + (_table(rows, ["params.py name", "State", "Who fixes it"]) if rows else "Nothing assumed.\n")


def d_status(args, level):
    rows = [(f"`{p}`", w, "yes" if exists(p) else "NOT YET") for p, w in SOURCES]
    return "\n" + _table(rows, ["Source", "Written by", "In the repo"])


def d_date(args, level):
    try:
        commit = subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        commit = "unknown"
    from zoneinfo import ZoneInfo
    now = datetime.datetime.now(ZoneInfo("Australia/Sydney"))
    return f"\nBuilt {now.strftime('%Y-%m-%d %H:%M')} Sydney time from commit `{commit}`.\n"


DIRECTIVES = {"include": d_include, "ballistics": d_ballistics, "exists": d_exists, "includeglob": d_includeglob, "imageglob": d_imageglob, "csv": d_csv, "bom": d_bom, "ranges": d_ranges, "towcap": d_towcap, "image": d_image, "printlist": d_printlist, "stage": d_stage, "assumed": d_assumed,
              "status": d_status, "date": d_date}


def expand(md):
    out, level, in_code = [], 1, False
    for line in md.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = re.match(r"^(#+)\s", line)
        if m and not in_code:
            level = len(m.group(1))
        if line.startswith("@") and not in_code:
            parts = line[1:].split()
            fn = DIRECTIVES.get(parts[0])
            if fn:
                out.append(fn(parts[1:], level))
                continue
        out.append(line)
    return "\n".join(out)


def build_markdown():
    files = sorted(glob.glob(os.path.join(SRC, "[0-9][0-9]_*.md")))
    parts = []
    for f in files:
        parts.append(expand(open(f, encoding="utf-8").read()))
    return clean("\n\n".join(parts)).rstrip() + "\n"


# ----------------------------------------------------------------------------------------------- diagram
PINS_H = os.path.join(ROOT, "firmware/base/grappstar_base/pins.h")


def read_pins():
    """{'PIN_RPWM': 4, ...} from fw-base's pins.h (the GPIO owner)."""
    pins = {}
    if os.path.exists(PINS_H):
        for m in re.finditer(r"^#define\s+(PIN_\w+)\s+(\d+)", open(PINS_H).read(), re.M):
            pins[m.group(1)] = int(m.group(2))
    return pins


def render_diagram():
    dot = shutil.which("dot")
    src = os.path.join(HERE, "system_electrical.dot")
    if not dot or not os.path.exists(src):
        print("note: graphviz 'dot' not found, keeping the existing diagram files")
        return
    pins = read_pins()
    text = open(src, encoding="utf-8").read()
    text = re.sub(r"\{(PIN_\w+)\}", lambda m: str(pins.get(m.group(1), "?")), text)
    filled = os.path.join(HERE, ".system_electrical.filled.dot")
    with open(filled, "w", encoding="utf-8") as f:
        f.write(text)
    subprocess.run([dot, "-Tsvg", filled, "-o", os.path.join(HERE, "system_electrical.svg")], check=True)
    subprocess.run([dot, "-Tpng", "-Gdpi=130", filled, "-o", os.path.join(HERE, "system_electrical.png")], check=True)


# ----------------------------------------------------------------------------------------------- PDF
def build_pdf(md, out=None, doc_title=TITLE):
    from reportlab import rl_config as _rl
    _rl.invariant = 1    # no build time in the PDF: the same text makes the same file, so two branches do not clash
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted, Spacer, Table,
                                    TableStyle)
    from reportlab.platypus.doctemplate import BaseDocTemplate, Frame, PageTemplate
    from reportlab.platypus.tableofcontents import TableOfContents

    # Liberation Sans and Mono on Linux, Arial and Courier New on macOS (the same metrics: plain Arial either way)
    mac = ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf", "Courier New.ttf")
    font_sets = [("/usr/share/fonts/truetype/liberation",
                  ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf",
                   "LiberationSans-BoldItalic.ttf", "LiberationMono-Regular.ttf")),
                 ("/System/Library/Fonts/Supplemental", mac), ("/Library/Fonts", mac)]
    fdir, fns = next((s for s in font_sets if all(os.path.exists(os.path.join(s[0], f)) for f in s[1])), font_sets[0])
    for name, fn in zip(("Sans", "Sans-Bold", "Sans-Italic", "Sans-BoldItalic", "Mono"), fns):
        pdfmetrics.registerFont(TTFont(name, os.path.join(fdir, fn)))
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-BoldItalic")
    from reportlab import rl_config
    rl_config.canvas_basefontname = "Sans"     # no non-embedded Helvetica anywhere in the PDFs

    k = colors.black
    body = ParagraphStyle("body", fontName="Sans", bulletFontName="Sans", fontSize=9.5, leading=12.5, textColor=k, spaceAfter=4,
                          alignment=TA_LEFT)
    small = ParagraphStyle("small", parent=body, fontSize=8, leading=10, spaceAfter=0)
    small_b = ParagraphStyle("small_b", parent=small, fontName="Sans-Bold")
    quote = ParagraphStyle("quote", parent=body, leftIndent=8 * mm, fontName="Sans-Italic")
    title = ParagraphStyle("title", parent=body, fontName="Sans-Bold", fontSize=18, leading=22, spaceAfter=8)
    hs = {1: ParagraphStyle("h1", parent=body, fontName="Sans-Bold", fontSize=15, leading=19, spaceBefore=4,
                            spaceAfter=6),
          2: ParagraphStyle("h2", parent=body, fontName="Sans-Bold", fontSize=12, leading=15, spaceBefore=8,
                            spaceAfter=4),
          3: ParagraphStyle("h3", parent=body, fontName="Sans-Bold", fontSize=10.5, leading=13, spaceBefore=6,
                            spaceAfter=3)}
    for i in (4, 5, 6):
        hs[i] = ParagraphStyle(f"h{i}", parent=body, fontName="Sans-Bold", fontSize=9.5, leading=12,
                               spaceBefore=4, spaceAfter=2)
    for i in range(1, 7):
        hs[i].keepWithNext = 1                 # no heading alone at the foot of a page
    code = ParagraphStyle("code", fontName="Mono", fontSize=7.5, leading=9, textColor=k, leftIndent=4 * mm,
                          spaceAfter=5)
    toc_styles = [ParagraphStyle("toc1", parent=body, fontSize=10, leading=13),
                  ParagraphStyle("toc2", parent=body, fontSize=9, leading=11, leftIndent=6 * mm)]

    def inline(t):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        t = re.sub(r"`([^`]+)`", r'<font name="Mono">\1</font>', t)
        t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", t)
        t = re.sub(r"\[open it\]\((http[^)]+)\)", r'<a href="\1"><u>open it</u></a>', t)      # the start page: tap it, or take the square codes
        t = re.sub(r"\[([^\]]+)\]\((http[^)]+)\)", r'\1 (<a href="\2">\2</a>)', t)
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
        return t

    W = A4[0] - 36 * mm

    class Doc(BaseDocTemplate):
        def __init__(self, fn):
            super().__init__(fn, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                             bottomMargin=16 * mm, title=doc_title, author="", subject="", creator="")
            frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
            self.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=self.footer)])

        def footer(self, c, d):
            c.setFont("Sans", 8)
            c.drawRightString(A4[0] - 18 * mm, 9 * mm, str(d.page))
            c.drawString(18 * mm, 9 * mm, doc_title)

        def afterFlowable(self, f):
            if isinstance(f, Paragraph) and getattr(f, "_toc", 0):
                lvl = f._toc - 1
                key = f"h{id(f)}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(f.getPlainText(), key, level=lvl, closed=lvl > 0)
                if not getattr(f, "_outline_only", False):
                    self.notify("TOCEntry", (lvl, f.getPlainText(), self.page, key))

    FOLD = "\u2028"

    def fold(cmd, n=34):
        """A command without blanks, cut behind its commas into lines of about n characters."""
        out = [""]
        for bit in re.findall(r"[^,]+,?", cmd):
            if out[-1] and len(out[-1]) + len(bit) > n:
                out.append("")
            out[-1] += bit
        return FOLD.join(out)

    def table_flow(rows):
        ncol = max(len(r) for r in rows)
        rows = [r + [""] * (ncol - len(r)) for r in rows]
        def plain(c):
            c = re.sub(r"\[([^\]]+)\]\((?!http)[^)]+\)", r"\1", c)          # a link to a file: only its name is printed (see inline)
            return re.sub(r"[`*]", "", c)
        lens = [max(4, min(60, max(len(plain(r[i])) for r in rows))) for i in range(ncol)]
        # never narrower than the longest word in the column (about 0.55 em per character at 8 pt)
        def wmin(c):
            words = [q for q in plain(c).split(" ") if q] or [""]
            return max(max(len(w) * (5.0 if "`" in c else 4.6), pdfmetrics.stringWidth(w, "Sans-Bold", 8)) for w in words) + 8
        mins = [max(wmin(r[i]) for r in rows) for i in range(ncol)]
        if sum(mins) > W:                          # a long command would push the table off the paper: print it on two or three lines
            rows = [[re.sub(r"`([^` ]{35,})`", lambda m: "`" + fold(m.group(1)) + "`", c) for c in r] for r in rows]
            mins = [max(wmin(r[i].replace(FOLD, " ")) for r in rows) for i in range(ncol)]
        tot = sum(lens)
        widths = [W * l / tot for l in lens]
        for _ in range(5):
            short = [i for i in range(ncol) if widths[i] < mins[i]]
            if not short:
                break
            need = sum(mins[i] - widths[i] for i in short)
            free = [i for i in range(ncol) if i not in short]
            spare = sum(widths[i] - mins[i] for i in free if widths[i] > mins[i])
            if spare <= 0:
                break
            f = min(1.0, need / spare)
            for i in free:
                if widths[i] > mins[i]:
                    widths[i] -= (widths[i] - mins[i]) * f
            for i in short:
                widths[i] = mins[i]
        if sum(widths) > W:
            widths = [w * W / sum(widths) for w in widths]
        rows = [r if any(r) else ["\u00a0" + FOLD + "\u00a0"] + r[1:] for r in rows]      # a row to write in: high enough for a pen
        data = [[Paragraph(inline(c).replace(FOLD, "<br/>"), small_b if ri == 0 else small) for c in r] for ri, r in enumerate(rows)]
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("GRID", (0, 0), (-1, -1), 0.4, k), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                               ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)] + ([("NOSPLIT", (0, 0), (-1, -1))] if len(rows) <= 4 else [])))
        return t

    PIC = re.compile(r'^!\[([^\]]*)\]\((\S+?)(?: "(\d+) mm")?\)$')       # a title such as "96 mm" is the width on paper

    def cell_image(c, width):
        """A picture in a table cell (pictures side by side), or None."""
        m = PIC.match(c)
        if not m or not os.path.exists(os.path.join(ROOT, m.group(2))):
            return None
        from reportlab.lib.utils import ImageReader
        iw, ih = ImageReader(os.path.join(ROOT, m.group(2))).getSize()
        w = min(width - 6, float(m.group(3) or 1000) * mm)
        return Image(os.path.join(ROOT, m.group(2)), width=w, height=w * ih / iw)

    def picture_row(rows):
        """A table whose first row is pictures: no grid, the captions under them."""
        n = len(rows[0])
        ws = [min(W / n, float((PIC.match(c).group(3) if PIC.match(c) else None) or 1000) * mm + 6) for c in rows[0]]
        data = [[cell_image(c, w) or Paragraph(inline(c), small) for c, w in zip(rows[0], ws)]] + [[Paragraph(inline(c), small) for c in r] for r in rows[1:]]
        t = Table(data, colWidths=ws)
        t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                               ("NOSPLIT", (0, 0), (-1, -1))]))
        return t

    def image_flow(path, caption, width_mm=None):
        full = os.path.join(ROOT, path)
        try:
            from reportlab.lib.utils import ImageReader
            iw, ih = ImageReader(full).getSize()
        except Exception:
            return [Paragraph(inline(f"(picture missing: {path})"), body)]
        if width_mm:
            w = min(W, width_mm * mm)
            pic = Image(full, width=w, height=w * ih / iw)
            pic.keepWithNext = 1                   # heading, picture and caption stay together (one flat group: nested ones split again)
            return [pic, Paragraph(inline(caption), small) if caption else Spacer(1, 1), Spacer(1, 4)]
        maxh = 200 * mm
        if re.search(r"electronics/\w+_[a-e]\.png$", path):
            # a part of a wiring diagram (make_electronics.parts, 150 dpi, 14 pt letters): upright, letters never over 10.5 pt, caption kept with it
            s = min(W / iw, 200 * mm / ih, 72 / 150 * 0.75)
            pic = Image(full, width=iw * s, height=ih * s)
            cap = Paragraph("<b>%s</b>" % inline(caption), body)
            cap.keepWithNext = 1
            return [cap, pic, Spacer(1, 8)]
        if iw > 1.6 * ih and iw > 1500:
            # wide diagram: turn it a quarter turn and give it a page of its own
            from PIL import Image as PILImage
            rot = os.path.join(HERE, ".rot_" + os.path.basename(full))
            PILImage.open(full).rotate(90, expand=True).save(rot)
            iw, ih = ih, iw
            s = min(W / iw, 235 * mm / ih)
            return [PageBreak(), Image(rot, width=iw * s, height=ih * s), Paragraph(inline(caption), small),
                    PageBreak()]
        s = min(W / iw, maxh / ih)
        return [Image(full, width=iw * s, height=ih * s), Paragraph(inline(caption), small), Spacer(1, 4)]

    story = []
    toc = TableOfContents()
    toc.levelStyles = toc_styles
    toc.tableStyle = TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)])
    lines = md.splitlines()
    i, para, first_h1 = 0, [], True

    def flush():
        if para:
            story.append(Paragraph(inline(" ".join(para)), body))
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            flush()
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            story.append(Preformatted("\n".join(buf), code, maxLineLength=104, newLineChars="  "))
            i = j + 1
            continue
        m = re.match(r"^(#+)\s+(.*)$", line)
        if m:
            flush()
            lvl = len(m.group(1))
            txt = m.group(2).strip()
            if lvl == 1 and first_h1:
                tp = Paragraph(inline(txt), title)
                tp._toc, tp._outline_only = 1, True
                story.append(tp)
                first_h1 = False
            else:
                if lvl == 1:
                    story.append(PageBreak())
                p = Paragraph(inline(txt), hs[lvl])
                p._head = True
                if lvl <= 2:
                    p._toc = lvl
                story.append(p)
            i += 1
            continue
        if s in ("@@toc", "<!-- contents -->"):          # the second one is not seen on GitHub
            flush()
            story.append(toc)
            i += 1
            continue
        if s == "@@pagebreak":
            flush()
            story.append(PageBreak())
            i += 1
            continue
        mi = PIC.match(s)
        if mi:
            flush()
            story.extend(image_flow(mi.group(2), mi.group(1), float(mi.group(3)) if mi.group(3) else None))
            i += 1
            continue
        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = lines[i].strip()
                if not re.match(r"^\|(?=.*-)[\s:|-]+\|$", r):      # the line under the head of a table (a row of empty cells is a row to write in)
                    rows.append([c.strip() for c in r.strip("|").split("|")])
                i += 1
            if rows:
                story.append(picture_row(rows) if all(PIC.match(c) for c in rows[0]) else table_flow(rows))
                story.append(Spacer(1, 5))
            continue
        ml = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if ml:
            flush()
            indent = len(ml.group(1)) // 2
            bullet = ml.group(2) if ml.group(2)[0].isdigit() else "-"
            txt = ml.group(3)
            j = i + 1
            while j < len(lines) and lines[j].startswith("  ") and lines[j].strip() and \
                    not re.match(r"^\s*([-*]|\d+\.)\s+", lines[j]):
                txt += " " + lines[j].strip()
                j += 1
            st = ParagraphStyle("li", parent=body, leftIndent=(6 + 5 * indent) * mm, bulletIndent=(1 + 5 * indent) * mm,
                                spaceAfter=2)
            story.append(Paragraph(inline(txt), st, bulletText=bullet))
            i = j
            continue
        if s.startswith(">"):
            flush()
            txt = s.lstrip("> ").strip()
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith(">"):
                txt += " " + lines[j].strip().lstrip("> ").strip()
                j += 1
            story.append(Paragraph(inline(txt), quote))
            i = j
            continue
        if not s:
            flush()
            i += 1
            continue
        para.append(s)
        i += 1
    flush()

    # A heading stays with the START of a long table under it: a table that needs more than a page was moved to the next page as a whole, and its
    # heading stood alone over an empty page.
    from reportlab.platypus import CondPageBreak
    room = A4[1] - 32 * mm - 12
    n = len(story) - 1
    while n > 0:
        if isinstance(story[n], Table) and story[n].wrap(W, 10 ** 6)[1] > room:
            j = n
            while j > 0 and isinstance(story[j - 1], Paragraph) and getattr(story[j - 1], "_head", False):
                j -= 1
                story[j].keepWithNext = 0
            if j < n:
                need = sum(p.wrap(W, 10 ** 6)[1] + p.style.spaceBefore + p.style.spaceAfter for p in story[j:n]) + sum(story[n]._rowHeights[:4])
                story.insert(j, CondPageBreak(min(need, room)))
                n = j
        n -= 1

    tmp = out or (OUT_PDF + ".main.pdf")
    doc = Doc(tmp)
    from reportlab.pdfgen.canvas import Canvas

    def sans_canvas(*a, **k):
        k.setdefault("initialFontName", "Sans")   # reportlab starts each page in Helvetica otherwise (not embedded)
        return Canvas(*a, **k)
    doc.multiBuild(story, canvasmaker=sans_canvas)
    return tmp


APPENDICES = []       # (repo path or glob, bookmark title). Missing files are skipped. The base's stages are section 5 now


def append_pdfs(main):
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("note: pypdf not installed, appendices not attached")
        shutil.move(main, OUT_PDF)
        return []
    w = PdfWriter()
    w.append(PdfReader(main))
    added = []
    for pattern, label in APPENDICES:
        for p in sorted(glob.glob(os.path.join(ROOT, pattern))):
            start = len(w.pages)
            w.append(PdfReader(p))
            w.add_outline_item(f"{label}: {os.path.basename(p)}", start)
            added.append((rel(p), start + 1))
    w.add_metadata({"/Title": TITLE, "/Author": "", "/Creator": "", "/Producer": ""})
    with open(OUT_PDF, "wb") as f:
        w.write(f)
    os.remove(main)
    return added


def first_table_after(path, heading_regex):
    """The first Markdown table after the first heading matching heading_regex (or after a line matching it)."""
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return None
    lines = open(full, encoding="utf-8").read().splitlines()
    start = next((i for i, l in enumerate(lines) if re.search(heading_regex, l)), None)
    if start is None:
        return None
    out = []
    for l in lines[start + 1:]:
        if l.strip().startswith("|"):
            out.append(l)
        elif out:
            break
    return "\n".join(out) if out else None


def square_code(url):
    """A square code (QR) for a web address as a picture, drawn with what reportlab brings along."""
    import hashlib
    from PIL import Image
    from reportlab.graphics.barcode.qr import QrCodeWidget
    w = QrCodeWidget(url, barLevel="M")
    w.qr.make()
    n = w.qr.getModuleCount()
    im = Image.new("L", (n + 8, n + 8), 255)
    for y in range(n):
        for x in range(n):
            if w.qr.isDark(y, x):
                im.putpixel((x + 4, y + 4), 0)
    fn = os.path.join(tempfile.gettempdir(), "square_" + hashlib.md5(url.encode()).hexdigest()[:12] + ".png")
    im.resize((im.width * 12, im.height * 12), 0).save(fn)
    return fn


def build_cheatsheets():
    """One printable page per board: the pin table from the owner's WIRING.md plus the power and safety lines."""
    sheets = []
    base_pins = first_table_after("firmware/base/WIRING.md", r"^## 1\. Pin table")
    base_md = f"""# Base ESP32-S3 wiring cheat sheet

**Battery unplugged before any wire moves.** ESP32-S3 DevKitC-1, powered only by USB (socket marked USB) from the
Jetson or the Mac. Pins from `firmware/base/WIRING.md` (that file wins if this page is older).

{base_pins or placeholder("firmware/base/WIRING.md", "fw-base")}

Power: 3S LiPo, XT60 lead #2 (20 A fuse), BTS7960 B+ / B- (14 AWG). Motor on M+ (red) / M- (black), 14 AWG.
The plug of lead #2 is the emergency switch. Contacts: one wire to the pin, the other to GND, no resistors.

Resistors: 10 k R_EN to GND, 10 k L_EN to GND, IS: R_IS + L_IS tied, 1 k to GPIO1, 680 R and 1 uF GPIO1 to GND. Battery:
100 k at the B+ screw to GPIO2, 22 k GPIO2 to GND. Common ground: ESP32 GND, BTS7960 GND.

Never: the motor's green wire connected; a plug pulled with the battery in (only lead #2 may be).
"""
    dart_pins = first_table_after("firmware/dart/WIRING.md", r"^Pin map")
    dart_md = f"""# Dart XIAO ESP32S3 wiring cheat sheet

**Power loop plug out before any wire moves or USB goes in.** Dart v37, firmware v5.0. Full wire list with lengths:
`kedge/pack_v38/wire_cut_list.csv`. LEFT = your left when the nose points at you.

{dart_pins or placeholder("firmware/dart/WIRING.md", "fw-dart")}

Power: 2 x 18350 in series (**7.4 to 8.4 V before use, under 7.4 V charge first**; all numbers: `docs/build/ELECTRONICS_BUILD.pdf` 4.1, charging 4.10), OTOTEC BMS, JST-XH loop plug = ON switch, then MP1584 IN+ and from that pad
on to INA219 VIN+; INA219 VIN- is the motor rail to DRV#1 VIN and DRV#2 VIN (no buck for the motors). MP1584 at 5.04 V:
OUT+ through a Schottky diode (stripe toward the XIAO) to XIAO 5V, and to the VTX and camera. Capacitor from XIAO 5V
(long leg) to XIAO GND (striped leg). Ground: BMS P- to MP1584 IN-; from MP1584 OUT- to both drivers, the XIAO and the VTX
(meter first: IN- beeps to OUT-). Thick wire (22 AWG) only on 1, 3, 7, 8, 12; the motor rail and its grounds are 26 AWG.

DRV8833 pads, parts side up, counted from the end with the two SQUARE pads. Logic row: GND, VMM, BIN1, BIN2, AIN2, AIN1,
SLP, FLT. Motor row: GND, VIN, BOUT1, BOUT2, AOUT2, AOUT1, AISEN, BISEN. VIN is the motor supply; 3V3 goes only to SLP
(or leave SLP empty). DRV#2 channel A drives both drills, the LEFT drill's leads swapped; channel B stays empty.

Directions: key 1, deploy shaft ANTICLOCKWISE seen from the left; key 2, leg shaft CLOCKWISE seen from the left; key 3, from the
motor's back end: left drill ANTICLOCKWISE, right drill CLOCKWISE. Wrong: swap that motor's two leads. VTX antenna on
before any power. The loop plug never goes into the 3-pin charge socket: that one is the bare cells and wears a cap.
"""
    cmd_md = """# Commands cheat sheet

On the Jetson, in `~/GrappStar/jetson`. One program on the base port at a time. Full lists: `firmware/base/PROTOCOL.md`, `firmware/dart/API.md`,
`jetson/README.md`. If a command here and those files disagree, those files win.

**Stop:** 1. `stop` or `estop` (or STOP on the operator page). 2. Pull lead #2's XT60 (motor off). 3. Main battery.
Cutting power does NOT release a drawn launcher or a tight line, and there is no way to let it down: a drawn launcher is emptied by
firing it. **Before walking up:** `stop`, lead #2 out, `phase` REST and `H` closed (the contact at the front of the rail is pressed), line loose, dart IDLE or its loop
plug out. Never fire without the dart and the tether. Stand beside, never in line with, a towing line. **Red safety bar:** `stop`, lead #2 out, then the bar in
before anyone goes near a drawn launcher (into the free window just in front of the sled, the part that slides and carries the dart; none is free: nobody goes near), out before `fire`; it stops the sled, not the dart, so nobody in front.

## Jetson

| Command | What it does |
|---|---|
| `python3 -m grappstar serve` | operator page at http://<jetson>:8080 (`--sim` for no hardware) |
| `python3 -m grappstar base ping` / `status` / `monitor` | talk to the base; `monitor` shows live telemetry (Ctrl+C stops) |
| `python3 -m grappstar base console` | live telemetry and events; type commands (JSON, `reel duty=0.3 until=stop`, `stop`); `quit` |
| `python3 -m grappstar base cmd '<json>'` | send one base command (below) |
| `python3 -m grappstar base cock` / `base fire` | draw (about a minute); fire asks you to type FIRE, the shot comes 10 to 20 s later |
| `python3 -m grappstar base tow --max-n 40` / `base retrieve` | tow to the limit and hold; reel in and seat the dart |
| `python3 -m grappstar dart status` | one dart status reading |
| `python3 -m grappstar dart key 2 --hold 1.0` | hold a dart key for 1 s (quote `'!'`, `'#'`, `'$'`) |
| `python3 -m grappstar dart auto` / `release` / `flightlog` | anchor, release, download the flight log |
| `sudo shutdown now` | before unplugging the battery |

## Base commands (JSON, for `base cmd`; all of them: firmware/base/PROTOCOL.md)

| Command | What it does |
|---|---|
| `{"cmd":"stop"}` / `{"cmd":"estop"}` | motor off at once. Always safe to send |
| `{"cmd":"clear"}` | clear a fault once its cause is gone |
| `{"cmd":"set","key":"springs","val":3}` | how many springs are fitted: 0 (rubber bands), 1, 2, 3. **Set it before the first draw**; it stays |
| `{"cmd":"cock"}` | draw in small steps (COCKED, READY). From now on the launcher is loaded |
| `{"cmd":"tow","max_n":40}` | wind to the tension limit and hold (the worm holds the line) |
| `{"cmd":"creep","slack_m":0.5}` | the gentle wind-in while the dart drills (by hand it ends after 1.5 s) |
| `{"cmd":"reel","duty":0.5,"until":"stop"}` | wind in (`until`: stop, tension, seated) |
| `{"cmd":"retrieve","duty":0.3}` | reel in, then the slow approach until the dart seats (SW_SEATED) |
| `{"cmd":"jog","dir":-1,"ms":300}` | short move; `dir` 1 forward (draws), -1 backward (winds), up to 1500 ms |
| `{"cmd":"cal","what":"free"}` / `"current"` / `"seated"` | teach it: free running current, zero current, the dart is in (firmware/base/CALIBRATION.md) |
| `{"cmd":"cal","what":"rest"}` | "the sled is really at the front", after a wrong count |
| `{"cmd":"set","key":"limit_n","val":40}` | set a stored value (here the tow limit); `get` reads it |

## Dart keys (WiFi KEDGE, password grappstar, http://192.168.4.1, or Serial 115200)

| Key | Motor |
|---|---|
| 1 / ! | deploy pods down / up |
| 2 / @ | righting leg out / back |
| 3 / # | drills in / out |
| space | STOP everything |
| a / A | auto anchor now / arm auto-anchor on landing |
| i / b / z | current / attitude / I2C scan |
"""
    start_md = open(os.path.join(HERE, "START_HERE.md"), encoding="utf-8").read()
    start_md = re.sub(r"\[(`[^`]+`)\]\((?!http)[^)]*\)", r"\1", start_md)          # links to files of the project: only the name on paper
    codes = [(re.split(r"[:,]", t)[0], u) for t, u in re.findall(r"(?m)^\| \**([^|*]+?)\**(?:,[^|]*)? \| \[open it\]\((https?://[^)]+)\)", start_md)]
    assert len(codes) == start_md.count("| [open it](") >= 9, codes          # on paper nothing opens: every such row has its square
    for i, (_, u) in enumerate(codes, 1):
        start_md = start_md.replace(f"| [open it]({u})", f"| [open it]({u}), square {i}")
    start_md += "\n**Point the phone's camera at a square, it opens the page:**\n"
    for k in range(0, len(codes), 5):
        row = codes[k:k + 5]
        start_md += "\n| " + " | ".join(f"![]({square_code(u)} \"24 mm\")" for _, u in row) + " |\n|" + "---|" * len(row) + "\n| " + " | ".join(f"{k + i}. {t}" for i, (t, _) in enumerate(row, 1)) + " |\n"
    for name, md, title in (("START_HERE.pdf", start_md, "GrappStar: start here"),
                            ("Wiring_Cheat_Sheet_Base.pdf", base_md, "Base ESP32-S3 wiring"),
                            ("Wiring_Cheat_Sheet_Dart.pdf", dart_md, "Dart XIAO wiring"),
                            ("Commands_Cheat_Sheet.pdf", cmd_md, "Commands")):
        out = os.path.join(HERE, name)
        build_pdf(clean(md), out=out, doc_title=title)
        sheets.append(rel(out))
    return sheets


def build_results_sheet():
    """MEASURE_RESULTS.md / .pdf: every MEASURE_LIST item with an empty Result column, to print and fill in."""
    src = os.path.join(HERE, "MEASURE_LIST.md")
    out_md = os.path.join(HERE, "MEASURE_RESULTS.md")
    lines = ["# Measure results (fill in)", "",
             "Write each number with its unit. Photo: the file name of the caliper photo in "
             "`originals/measure_2026-11/`. Items are explained in MEASURE_LIST.md.", ""]
    for l in open(src, encoding="utf-8").read().splitlines():
        if l.startswith("## ") and l[3:4] in "ABCDEFGH":
            lines += ["", l, "", "| Item | Result (with unit) .................... | Photo file or note ................ |", "|---|---|---|"]
        m = re.match(r"^\| ([A-H]\d+ [^|]*)\|", l)
        if m:
            item = m.group(1).strip()
            item = item if len(item) < 70 else item[:67].rsplit(" ", 1)[0] + " ..."
            lines.append(f"| {item} |  |  |")
    md = "\n".join(lines) + "\n"
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(md)
    build_pdf(clean(md), out=os.path.join(HERE, "MEASURE_RESULTS.pdf"), doc_title="Measure results")
    return rel(out_md)


def lint(md):
    bad = [n for n, line in enumerate(md.splitlines(), 1) if "\u2014" in line]
    if bad:
        print(f"ERROR: em dash on guide lines {bad[:10]}")
        return False
    return True


def main():
    render_diagram()
    print(f"wrote {build_results_sheet()}")
    md = build_markdown()
    ok = lint(md)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        # image paths in the Markdown file are relative to docs/build so they show on GitHub
        md_out = re.sub(r"!\[([^\]]*)\]\((?!http)([^)]+)\)",
                        lambda m: f"![{m.group(1)}]({os.path.relpath(os.path.join(ROOT, m.group(2)), HERE)})", md)
        f.write(md_out.replace("@@toc\n", "").replace("@@pagebreak\n", ""))
    main_pdf = build_pdf(md)
    added = append_pdfs(main_pdf)
    for sh in build_cheatsheets():
        print(f"wrote {sh}")
    for p, page in added:
        print(f"appended {p} at page {page}")
    missing = [p for p, _ in SOURCES if not exists(p)]
    print(f"wrote {rel(OUT_MD)} and {rel(OUT_PDF)}")
    if missing:
        print("placeholders for: " + ", ".join(missing))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
