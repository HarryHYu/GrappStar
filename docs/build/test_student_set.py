"""Do the student's sheets fit together? python3 -m pytest -q docs/build/test_student_set.py   (needs pypdf; a few seconds)

1. every file, folder, book and card that a sheet names exists, and "page 4 of BOOK_1" is not behind its last page
2. two sheets that give a number for the same thing give the same number, and the number is the one of its source (ready.json, hardware.py)
3. docs/student is not older than the sheets it was made from
"""
import collections
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import time

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import make_student_set as MS  # noqa: E402

import pypdf  # noqa: E402
R = lambda *p: os.path.join(ROOT, *p)
SHEETS = sorted({f[1] for s in MS.SETS for f in s["files"]} | {"docs/build/START_HERE.md", "docs/build/TODAY.md", "docs/build/TODAY_2.md", "testkit/README.md", "kedge/DART_PULLTEST.md",
                 # in no envelope, but he may open them: their numbers must fit all the same
                 "kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf", "kedge/pack_v38/KEDGE_round10_build_in_pictures.pdf", "kedge/pack_v38/KEDGE_round10_run_sheet.pdf", "base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf", "docs/next_version/one_scoop/TEST_SHEET.pdf"})


@functools.lru_cache(None)
def pages(f):
    """Text of every page. A name broken at the end of a line is put together again."""
    if not f.endswith(".pdf"):
        t = open(R(f), encoding="utf-8").read()
        t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S) if f.endswith(".html") else t
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
        return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t).replace("**", "").replace("`", ""))]
    out = []
    for p in pypdf.PdfReader(R(f)).pages:
        t = p.extract_text().replace("\u00a0", " ")
        t = re.sub(r"(?<=[A-Za-z0-9])([/_])[ \t]*\n[ \t]*(?=[A-Za-z0-9_])", r"\1", t)
        out.append(re.sub(r"\s+", " ", t))
    return out


text = lambda f: " ".join(pages(f))


@functools.lru_cache(None)
def tracked():
    """Every file of the project: git's list, and what is on the disk but not yet added."""
    ls = lambda *a: subprocess.run(["git", "-C", ROOT, "ls-files", *a], capture_output=True, text=True).stdout.splitlines()
    files = (set(ls()) - set(ls("--deleted"))) | set(ls("--others", "--exclude-standard"))      # git's list also knows the folders that a small checkout left out
    folders = {d for f in files for d in [os.path.dirname(f)]}
    while True:
        more = {os.path.dirname(d) for d in folders} - folders
        if not more:
            break
        folders |= more
    return files, folders


# ------------------------------------------------------------------------------------------------ 1. names
EXT = r"(?:pdf|md|3mf|html|py|ino|csv|json|stl)"
NAME = re.compile(rf"(?<![\w/.-])((?:[\w.-]+/)*[\w-]+\.{EXT})\b(?!/)")
FOLDER = re.compile(r"(?<![\w/.-])((?:docs|base|kedge|testkit|firmware|jetson)/[\w./-]*[\w])(?!\.\w)")
CAPS = re.compile(r"\b((?:HOW_TO|BOOK|AFTER|TEST_DAY|EMERGENCY|BATTERY|KEDGE|START|TODAY|MOUNTING|WIRING|BENCH)_[A-Za-z0-9_]+)\b(?!\.)")
PRINTS = re.compile(r"\b([1-6]_(?:launcher|motor|dart)_[A-Za-z0-9_]+)\b(?!\.)")
LATER = {"my_pulls.csv", "my_readings.csv", "sand_day.csv", "sand_short.csv", "testkit/results/RESULTS.md", "results/RESULTS.md", "kedge/.venv/bin/python"}      # they come into being when somebody runs a program


def wrong_names(t):
    files, folders = tracked()
    base = collections.defaultdict(list)
    for f in files:
        base[os.path.basename(f)].append(f)
    stems = {os.path.splitext(b)[0] for b in base}
    bad = []
    for n in set(NAME.findall(t)):
        if "/" in n:
            q = re.sub(r"^(?:\.\.?/)+", "", n)
            ok = any(f == q or f.endswith("/" + q) for f in base.get(os.path.basename(n), ()))
        else:
            ok = n in base
        if not ok and n not in LATER:
            bad.append(n)
    for n in set(FOLDER.findall(t)):
        if n not in LATER and n not in folders and n not in files and not any(f.startswith(n) for f in files):
            bad.append(n)
    for n in set(CAPS.findall(t)) | set(PRINTS.findall(t)):
        if not any(s == n or s.startswith(n + "_") for s in stems):
            bad.append(n)
    return sorted(set(bad))


def test_the_check_of_names_finds_mistakes():
    assert wrong_names("Look into base/print_sets/HOW_TO_FLY.pdf, base/nowhere, BOOK_7_wings and 1_launcher_by_foot_PLA") == ["1_launcher_by_foot_PLA", "BOOK_7_wings", "base/nowhere", "base/print_sets/HOW_TO_FLY.pdf"]
    assert wrong_names("base/print_sets/ready, BOOK_1_launcher_by_hand, kedge/pack_v37/KEDGE_v37_build_in_pictures.pdf") == []


@pytest.mark.parametrize("f", SHEETS)
def test_every_name_on_the_sheet_exists(f):
    assert not wrong_names(text(f)), f


def page_marks(t):
    """[(page, name)] of phrases such as "page 1 of BOOK_1" and "`BOOK_1` at page 4"."""
    a = [(int(n), m) for n, m in re.findall(r"\bpages? (\d+) of (?:the )?([A-Z][A-Z0-9_]{3,}\w*)", t)]
    return a + [(int(n), m) for m, n in re.findall(r"\b([A-Z][A-Z0-9]+_\w+)(?:\.pdf)?,? (?:at )?page (\d+)", t)]


def test_pages_that_are_named_exist():
    pdf = {os.path.splitext(os.path.basename(f))[0]: f for f in tracked()[0] if f.endswith(".pdf") and f.startswith(("base/print_sets", "docs/build", "docs/safety", "docs/rover", "kedge/pack_v3", "testkit", "docs/next_version/which_ground", "docs/next_version/anchor_tests"))}
    seen, bad = 0, []
    for f in SHEETS:
        for n, m in page_marks(text(f)):
            hit = [q for s, q in pdf.items() if s == m] or [q for s, q in pdf.items() if s.startswith(m + "_")]
            seen += 1
            if not hit or n > len(pages(hit[0])):
                bad.append((f, n, m))
    assert seen >= 1 and not bad, bad


# ------------------------------------------------------------------------------------------------ 2. numbers
def hm(h):
    m = 5 * round(h * 12)
    return f"{m // 60} h {m % 60:02d}" if m >= 60 else f"{m} minutes"


def test_time_and_weight_of_every_plate():
    ready = json.load(open(R("base/print_sets/ready/ready.json"), encoding="utf-8"))
    seen, bad = 0, []
    for f in SHEETS:
        for stem, h, mi, g in re.findall(r"\b([1-6]_launcher_\w+?|6_motor_\w+?|3_dart_soft_parts_TPU)(?:\.3mf)?\.? (?:PLA |TPU |PPA-CF )?(\d+) h (\d\d),? (?:must )?(\d+) g", text(f)):
            r = ready.get(stem + ".3mf")
            seen += 1
            if r is None or abs(int(h) * 60 + int(mi) - r["time_h"] * 60) > 4 or abs(int(g) - r["grams"]) > 1:
                bad.append((f, stem, h, mi, g))
    assert seen >= 25 and not bad, (seen, bad)
    t = text("docs/build/TODAY_2.pdf")
    for p in ("1a_winch_turning_parts", "1b_winch_frame_and_crank"):
        r = ready[f"1_launcher_by_hand_PLA_{p}.3mf"]
        assert hm(r["time_h"]) in t and f"{r['grams']:.0f} g" in t


# (what, pattern with the numbers in brackets, how many sheets must say it). All sheets have to say the same.
SAME = [
    ("screws of the whole launcher", r"(?:launcher needs|whole launcher[^.]{0,40}?:|launcher with its motor side:) (\d\d)(?: screws)?", 2),
    ("inserts of the launcher", r"(?:Inserts: |57 screws, )(\d\d)(?: for the launcher| inserts)", 2),
    ("free zone, length", r"(\d\d) m long(?:,| and) 10 m wide", 4),
    ("weight on the deck for 1, 2, 3 springs", r"(?:at least|[Ww]eight on the deck:) (\d) ?(?:kg for one spring)?, (\d) ?(?:kg for two)?, (\d) kg for (?:three|1, 2, 3)", 2),
    ("wide steel ring", r"(?:rings, |\(|steel rings \()(\d\d) mm wide", 3),
    ("hole of the steel ring", r"(\d\d) mm hole", 2),
    ("a good insert is so wide", r"About (\d) (?:mm )?wide(?:: good| is right)", 2),
    ("a wrong insert is so wide", r"[Aa]bout (\d) (?:mm )?wide[:?] (?:Then |the holes[^.]*\. )?[Mm]elt nothing in", 4),
    ("weight of the dummy", r"(\d{3}) g, (?:give or take )?10 g", 1),
    ("line on the drum", r"(\d+) m (?:of the dart's line|\(not more: it would climb)", 2),
    ("longest time it may stay drawn", r"(?:drawn for more|never longer|drawn longer) than (\d+) minutes", 3),
    ("the brake test", r"(?:launcher, for|Brake test,|The) (\d+)[ -]minutes?(?: brake)?(?: test)?\b", 2),
    ("pull limit of the plastic dart", r"(?:no more than|with|up to|never over|at) (\d) kg(?: at most|\.? \(?(?:on(?! ordinary)|Enough))", 2),
    ("scale for three springs", r"(\d\.\d) kg (?:or more, or the three pieces|on the scale: two)", 2),
    ("stick, how deep", r"(\d{3}) mm deep", 1),
    ("stick, how thick", r"round (?:wooden )?stick,? (?:best )?(\d\d) mm thick", 2),
    ("jog that frees the drum", r"(?:\"ms\":|forward )(\d{3})(?: ms|\})", 2),
    ("supply board for one drill", r"board,? set to (\d\.\d) V", 2),
    ("iron for plain plastic", r"[Ii]ron at (?:about )?(\d{3}) (?:° ?)?C(?: for PLA|, slowly| \(280)", 3),
    ("iron for black plastic", r"(\d{3}) (?:° ?)?C for the black p", 3),
    ("first plate, wood screws", r"(\d\d) wood screws 3 (?:x|mm)", 3),
    ("emergency number", r"[Cc](?:ALL|all) (\d{3})", 2),
]


@pytest.mark.parametrize("what,rx,least", SAME, ids=[s[0] for s in SAME])
def test_same_number_on_all_sheets(what, rx, least):
    said = {}
    for f in SHEETS:
        got = {m if isinstance(m, str) else tuple(m) for m in re.findall(rx, text(f))}
        if got:
            said[f] = got
    if what == "first plate, wood screws":                       # START_HERE counts both boards together: 2 for the winch, 11 for the deck
        said["docs/build/START_HERE.md"] = {str(int(q) - 2) for q in said["docs/build/START_HERE.md"]}
    assert len(said) >= least, (what, "found only in", said)
    assert len(set().union(*said.values()) if said else {0}) == 1 or not said, (what, said)


def test_screws_and_inserts_come_from_the_drawing():
    """57 and 19 also stand in the list that the parts themselves are checked against (base/spec/ASSUMPTIONS.md is made from cad/parts/hardware.py)."""
    a = open(R("base/spec/ASSUMPTIONS.md"), encoding="utf-8").read()
    row = re.search(r"\| \**The whole base[^|]*\| \**(\d+)\**[^|]*\| \**(\d+)", a)
    assert row, "the sum in ASSUMPTIONS.md section 3 has another form now"
    t = text("docs/build/START_HERE.md")
    fit = 1                                                      # the small fit test's insert is not counted in START_HERE's 19
    assert f"launcher needs {row[1]}" in t and f"Inserts: {int(row[2]) - fit} for the launcher" in t, row.groups()


def test_two_ways_to_shoot_are_named():
    """BOOK_3 measures from the floor without a rope, the motor sheet with the rope: other numbers, so both must say which one it is."""
    assert re.search(r"1 \(right\).*1\.8 m", text("base/print_sets/BOOK_3_springs_and_shots.pdf"))
    assert re.search(r"dummy on the line.*flies 1\.6 m", text("base/print_sets/HOW_TO_BUILD_2_motor_side.pdf"))


def test_the_jog_is_the_one_of_the_bench_test():
    """800 ms: frees the drum, the sled does not move (run in the simulation of firmware/base/test, 24 Dec 2026: at 900 ms the gear pulls it 3 mm)."""
    assert '"dir":1,"ms":800' in open(R("firmware/base/BENCH_TEST.md"), encoding="utf-8").read()


MOTOR, CARD_M, CARD_E = "base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", "docs/safety/TEST_DAY_CARD_MOTOR.pdf", "docs/safety/EMERGENCY_CARD.pdf"


def test_a_sled_that_hangs_on_the_line():
    """No button helps (simulated, docs/review/attack_launcher/ATTACK_LAUNCHER_2.md, part 1). One adult cuts the line from behind, and only when the dart still lies in it."""
    for f in (MOTOR, CARD_E):
        t = text(f)
        assert "hard like a guitar string" in t and "It shoots at that moment" in t and "do not cut" in t.lower(), f
    for f in (MOTOR, CARD_M):
        assert re.search(r"press no button any more, not `?clear`?, not `?cock`?, not `?fire", text(f)), f
    for f in SHEETS:
        assert not re.search(r"clear`?,? (?:and )?then `?fire", text(f)), f


def test_the_rope_may_be_cut_only_in_one_case():
    t = text(CARD_E)
    assert "Never cut it: the dart is OUT there" in t and "only for box 4 B, when the dart still lies IN the launcher" in t


def test_the_emergency_shot_frees_the_drum_first():
    t = text(MOTOR)
    order = ["bits of filament out of the small gear", "Free the drum.", "without its screw", "Never bring the handle up again"]
    at = [t.index(w, t.index("It is drawn and the motor does not run any more Look") if "any more Look" in t else 0) for w in order]
    assert at == sorted(at), at


def test_nobody_can_load_it_alone():
    for f in ("base/print_sets/BOOK_3_springs_and_shots.pdf", "docs/safety/TEST_DAY_CARD_HAND.pdf", CARD_M):
        assert re.search(r"adult keeps the four spring pins", text(f)), f


@pytest.mark.parametrize("f", ["base/print_sets/BOOK_3_springs_and_shots.pdf", MOTOR, "docs/safety/TEST_DAY_CARD_HAND.pdf", CARD_M, "docs/safety/RISK_ASSESSMENT.pdf", "docs/safety/LETTER_FIREARMS_REGISTRY.md",
                               "docs/build/ELECTRONICS_BUILD.md", "docs/build/src/02_safety.md", "firmware/base/BENCH_TEST.md", "testkit/sled/SLED.md", "base/tools/stages.py", "base/tools/build3d_steps.py"])
def test_the_free_zone_is_the_same_everywhere(f):
    t = text(f)
    assert re.search(r"20 x 10 m|20 by 10|20 m long|20 m free", t), f
    assert not re.search(r"15 x 10|15 by 10|15 m long|15 m free|on a hard floor with three springs", t), f


def test_the_front_rail_goes_in_from_above():
    """Measured in the print meshes: straight from the left it hits the big gear. 1 cm to the left and then down is free only while the gap of the gear looks up."""
    t = " ".join(text("base/print_sets/BOOK_1_launcher_by_hand.pdf").split())
    step = t[t.index("Turn the gap of the big gear up"):][:260]
    assert "1 cm to the left" in step and "from above" in step, step
    assert "more plastic on the roll" in t and "Push it to the front with your hand" in t


def test_as_many_motor_photos_on_both_sheets():
    for f in ("docs/build/TODAY.pdf", "base/stages/0_measuring_card/0_measuring_card.pdf"):
        t = " ".join(text(f).split())
        assert re.search(r"four (motor )?photos", t) and "lifts out easily, a fifth" in t, f


def test_today_asks_for_the_same_drill_test():
    a, b = (" ".join(text(f).split()) for f in ("docs/build/TODAY.pdf", "docs/next_version/drill_bite/BITE_TEST.pdf"))
    for w in ("40 turns", "ast 2 cm and still going", "150 g", "20 minutes", "ever push harder than 1 kg"):
        assert w in a and w in b, w


def test_the_help_page_still_says_what_the_sheets_say():
    """docs/build/fix_it: every answer names the words of the sheet it stands on. Sheets that are not here (part of the repository only) are left out."""
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext is not here")
    d = os.path.join(ROOT, "docs", "build", "fix_it")
    code = ("import os, sys, build as b, tree_b as t\n"
            "here = {k for k, f in b.F.items() if os.path.exists(os.path.join(b.R, f))}\n"
            "bad = [(i, b.F[k], q) for i, n in t.N.items() for k, q in n.get('src', []) if k in here and not b.find(k, q)]\n"
            "print(len(here)); sys.exit(str(bad) if bad else 0)")
    r = subprocess.run([sys.executable, "-c", code], cwd=d, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-1500:]
    assert int(r.stdout) > 10


def test_sheet_numbers_on_today_and_the_covers():
    files = {s["folder"][0]: {f[0]: i for i, b, f in MS.number(s["files"])} for s in MS.SETS}
    n = lambda e, w: files[e][w]
    t = text("docs/build/TODAY.pdf")
    c = {s["folder"][0]: " ".join([s["goal"], s["not_yet"], s.get("more", ""), *s["when"]]) for s in MS.SETS}
    top = {f[0]: f[3] for s in MS.SETS for f in s["files"] if len(f) > 3}
    card, bat, emer = n("1", "Small_tests_card_read_before_you_pull"), n("4", "Battery_card"), n("4", "Emergency_card")
    says = [(t, [f"First read sheet {card}, the safety card, and sign sheet {n('1', 'Sign_this_before_the_drill_test')}.", f"Sheets {n('1', 'Does_one_drill_bite')} and {n('1', 'Pull_it_before_you_take_it_out')}.", f"(sheet {n('1', 'Print_this_first')})", f"sheet {n('1', 'Small_screw_for_a_free_hour')}, is for a free hour",
                 f"For an adult today: sheet {n('1', 'For_a_parent')}.", "The launcher waits: " + MS.where("3"), "Your plan: " + MS.where("2")]),
            (c["1"], [f"Today: sheets {card}, {n('1', 'Does_one_drill_bite')} and {n('1', 'Photos_of_the_wiper_motor')}.", f"sheet {n('1', 'For_a_parent')}. Sheet {n('1', 'For_an_adult_letter_to_the_police')}, the letter: first ask a lawyer"]),
            (c["2"], [MS.where("Does_one_drill_bite"), "sheet 2, 3 or 4", "Page 5 of the thin folder", f"(sheet {n('2', 'Four_new_drill_ends')})", MS.where("Ten_drops_of_the_small_scoop"), MS.where("Small_tests_card_read_before_you_pull")]),
            (c["3"], [f"for the launcher (sheets {n('3', 'Start_the_launcher')} to {n('3', 'BOOK_1_the_rules')}): the police have said yes in writing", f"sheets {n('3', 'Start_the_launcher')} to {n('3', 'BOOK_1_the_rules')} alone", f"sheets {n('3', 'Sand_test_two_mornings')} and {n('3', 'Sand_days_step_by_step')}, with the safety card ({MS.where('Small_tests_card_read_before_you_pull')})"]),
            (c["4"], [f"Sheets {n('4', 'The_four_plates')}, {n('4', 'Build_the_motor_side')} and {n('4', 'Wire_the_launcher')} only when", f"read sheet {bat} first", f"Sheet {emer}, the emergency card", "open " + MS.where("5")]),
            (c["5"], [f"emergency card ({MS.where('Emergency_card')})"]),
            (c["6"], [f"({MS.where('Second_evening_ask_the_dart')})", f"battery card ({MS.where('Battery_card')})", f"tipping test (sheet {n('6', 'Launcher_on_the_rover')})"]),
            (top["Electronics_evenings_when_it_rains"], [f"battery card (sheet {bat}) first"]), (top["BOOK_1_plates_1_to_8"], [MS.where("BOOK_1_the_rules")])]
    f = lambda w: MS.where(w, zip_first=False)
    short = lambda w: f(w).split("file ")[1]
    for p in ("YES", "HALF", "NO"):          # the plans say in which folder a sheet lies
        w = [f"rod test {short('How_hard_is_the_ground')}", f"{short('Garden_test_form')} and {short('Garden_day_step_by_step')}", f"for all of them: {f('Small_tests_card_read_before_you_pull')}", f"by hand: {f('The_dart_in_one_evening')}", f"{f('Sand_test_two_mornings')} and {short('Sand_days_step_by_step')}"]
        w += [] if p == "YES" else [f"drill ends {short('Four_new_drill_ends')}"]
        w += [] if p == "NO" else [f"ONE_MOTOR: {f('One_drill_in_the_soil')} and {short('One_motor_turns_the_plastic_dart')}", f"battery card ({f('Battery_card')})", "No battery cell ever goes into the plastic dart"]
        says.append((text(f"docs/report/after_the_drill_test/PLAN_{p}.pdf"), w))
    bad = [(x[:40], w) for x, ws in says for w in ws if w not in x]
    assert not bad, bad


def zipped(src):
    return f"docs/next_version/faster_print/print_these_next/sheets/{MS.in_zip()[src]}.pdf"


def held(e):
    """What the student holds from envelope e: (name, text) of every page that is not left out, and the line on top."""
    s = MS.SETS[int(e) - 1]
    o = [("cover", " ".join([s["goal"], s["not_yet"], s.get("more", ""), *s["when"]]))]
    if e in "123":          # what he holds beside the folder: the thin folder, and the sheets that lie in the zip and so left the folder
        o += [("card for every test", t) for t in pages("docs/safety/SMALL_TESTS_CARD.pdf")] + [("thin folder", t) for t in pages("docs/build/thin/THIN_FOLDER.pdf")] + [(f[0], t) for f in s["files"] if MS.GONE.get(f[0].lstrip("+"), [""])[0] == "zip" for t in pages(zipped(f[1]))] + [("Drill_test", t) for t in pages("docs/next_version/faster_print/print_these_next/sheets/Drill_test.pdf")]
    for _, f in MS.names(s):
        pp = [text(f[1])] if not f[1].endswith(".pdf") else [t for t in pages(f[1]) if not any(h in t[:300] for h in (f[2] if len(f) > 2 else []))]
        o += [(f[0], " ".join(t.split())) for t in pp] + ([(f[0], f[3])] if len(f) > 3 else [])
    return o


# envelope, sentence. The list with the reasons: docs/review/attack_beginner/ENVELOPES_CUT.md
SAFETY = [("1", "Never push harder than 1 kg"), ("1", "Stop at 3 kg"), ("1", "An adult knows what lies under the ground, or you do not dig there"), ("1", "Nobody in line with a tight cord"), ("1", "Stop at the kilos in the table"), ("1", "No nylon, no elastic"), ("1", "000"),
          ("2", "Glasses on"), ("2", "No adult: no pulls"), ("2", "An adult is there for pulls over 5 kg"), ("2", "Never wrap the cord round a hand"), ("2", "One pull: at 15 kg"), ("2", "Never a battery cell in the plastic dart"), ("2", "Stop at 4.5 kg"), ("2", "no nylon, no elastic"),
          ("3", "Never a battery cell in the plastic dart"), ("3", "never swing arms or leg by hand, that breaks the gears"), ("3", "never a hammer"), ("3", "about 5 mm wide, melt none"), ("3", "No spring goes on in this book"), ("3", "away from your fingers"), ("3", "Never drop or throw"), ("3", "Stop at 15 kg"), ("3", "Stop at 6 kg"), ("3", "An adult is there"),
          ("4", "an adult is at home and awake"), ("4", "CALL 000"), ("4", "Never USB and battery on the same board"), ("4", "count for every plate"), ("4", "Tests 4 to 6 need springs"),
          ("5", "the police have answered in writing"), ("5", "Nobody in front"), ("5", "20 m long and 10 m wide"), ("5", "The adult keeps the four spring pins"), ("5", "Never let go of the crank"), ("5", "emergency card (folder 4"), ("5", "Risk assessment: spring launcher"),
          ("6", "Never a battery cell in the plastic dart"), ("6", "first the battery card"), ("6", "The two bare ends never touch"), ("6", "No battery cell and no board in the dart"), ("6", "No pull on the rover before the tipping test"), ("6", "All twelve ticked"), ("6", "No gloves, no long hair"), ("6", "Battery out before you touch the drill")]


@pytest.mark.parametrize("e,w", SAFETY)
def test_no_safety_sentence_is_lost(e, w):
    assert any(w in t for _, t in held(e)), (e, w, "stands on no sheet of this envelope any more")


def test_no_sheet_twice_and_not_too_many():
    from pypdf import PdfReader
    seen, count = {}, {}
    for s in MS.SETS:
        e = s["folder"][0]
        for _, f in MS.names(s):
            pp = pages(f[1]) if f[1].endswith(".pdf") else [f[1]]
            keep = [i for i, t in enumerate(pp) if not any(h in t[:300] for h in (f[2] if len(f) > 2 else []))]
            count[e] = count.get(e, 0) + (0 if f[1].endswith(".html") else len(keep))          # without the cover
            for i in keep:
                assert (f[1], i) not in seen, (f[1], "page", i + 1, "lies in envelope", seen[(f[1], i)], "and", e)
                seen[(f[1], i)] = e
    assert count["1"] <= 8 and count["2"] <= 10 and count["3"] <= 15, (count, "the folder is on a diet: docs/build/DIET.md. A new sheet comes in only when another one goes out")


# ---- the diet (docs/build/DIET.md): what a sheet that left the folder said about stopping, and in which words he holds it now. (sentence of the old sheet, words now)
MOVED = [("Without a nail stop at 1.5 kg", "drill without a nail 1.5 kg"), ("Stop thin stick and drill both at 5 kg", "Garden, thin stick and dart's drill 5 kg"), ("stop at 6 kg, more can bend it", "A steel tent peg: stop at 6 kg"),
         ("Soft wood, never steel", "Wood on the stick, never steel"), ("Never jerk", "never jerk"), ("Never wrap the cord round your hand", "Never wrap the cord round a hand"), ("beside the board, never behind it", "beside the board, never behind it"),
         ("Only the screw, never hammer it", "Never hammer the screw, turn it clockwise, never back"), ("adult calls STOP at 15 kg", "One pull: at 15 kg"), ("STOP at 15 kg, a crack", "One pull: at 15 kg"), ("lift it by the screwdriver, never twist", "never twist"),
         ("never at the top: the drills stand on a wall", "Never lever against the wall")]
# says "never", but is no rule for the hands
NO_RULE = ["has never been measured", "never digs in, write S", "write “not decided”, never “the same”", "Never mix the two in one test"]
STOPS = re.compile(r"\bnever\b|\bstop\b[^.]{0,45}?\d(?:\.\d)? ?kg\b", re.I)


def left_pages():
    """(name, text) of every page that went out of folders 1 to 3 on the diet and is not whole in the zip"""
    o = []
    for s in MS.SETS[:3]:
        for f in s["files"]:
            if f[0].lstrip("+") in MS.GONE and MS.GONE[f[0].lstrip("+")][0] not in ("zip", "First_week.zip, file 00_READ_THIS_FIRST"):
                o += [(f[0], t) for t in pages(f[1]) if not any(h in t[:300] for h in (f[2] if len(f) > 2 else []))]
            elif f[0] in ("Photos_of_the_wiper_motor", "Dart_clean_and_try"):
                o += [(f[0], t) for t in pages(f[1]) if any(h in t[:300] for h in f[2])]
    return o


def test_the_diet_loses_no_stop_number_and_no_never():
    now = " ".join(" ".join(t.split()) for e in "123" for _, t in held(e))
    seen, bad = 0, []
    for w, t in left_pages():
        for q in re.split(r"(?<=[.!?:]) +(?=[A-Z0-9])", " ".join(t.split())):
            if STOPS.search(q) and not any(a in q for a in NO_RULE):
                seen += 1
                new = [b for a, b in MOVED if a in q]
                if not (q in now or new and all(b in now for b in new)):
                    bad.append((w, q[:160], new or "write into MOVED in which words he holds this now"))
    assert seen >= 11 and not bad, (seen, bad)


def test_what_left_for_the_zip_is_whole_in_the_zip():
    import zipfile
    inside = {}
    for q in ("Print_these_next", "Later"):
        z = zipfile.ZipFile(R(f"docs/next_version/faster_print/{q}.zip"))
        inside.update({os.path.basename(n): z.read(n) for n in z.namelist()})
    for s in MS.SETS:
        for f in s["files"]:
            if MS.GONE.get(f[0].lstrip("+"), [""])[0] == "zip":
                n = os.path.basename(zipped(f[1]))
                assert n in inside and inside[n] == open(R(zipped(f[1])), "rb").read(), (f[0], n)
                keep = [t for t in pages(f[1]) if not any(h in t[:300] for h in (f[2] if len(f) > 2 else []))]
                have = pages(zipped(f[1]))
                assert len(have) >= len(keep) and all(a[:400] in " ".join(have) for a in keep), (f[0], "the sheet in the zip is another one: run print_these_next.py page")
    small = {os.path.basename(n) for n in zipfile.ZipFile(R("docs/next_version/faster_print/First_week.zip")).namelist()}
    assert {n + ".pdf" for n in MS.in_small_zip()} <= small
    drill = pages("docs/next_version/faster_print/print_these_next/sheets/Drill_test.pdf")
    assert len(drill) == 3 and "Pull it there" in drill[1][:60] and "Stop at 3 kg" in drill[1] and "What we expect in your garden before you try" in drill[2][:80] and "What proves us wrong" in drill[2], "the covers and the plans send him to pages 2 and 3 of Drill_test"
    assert set(MS.GONE) <= {f[0].lstrip("+") for s in MS.SETS for f in s["files"]}
    for w in MS.GONE:
        assert MS.where(w) in ("not needed", "the phone page Garden pull test") or re.match(r"First_week.zip, |Later.zip, |the big zip |the thin folder, page ", MS.where(w)), w
        assert os.path.exists(R(MS.place(w)[1].split("#")[0])), w


def test_envelope_1_is_the_first_three_days_and_nothing_else():
    from pypdf import PdfReader
    for f in ("docs/safety/FOR_A_PARENT.pdf", "docs/safety/SMALL_TESTS_CARD.pdf", "docs/build/TODAY.pdf", "docs/next_version/soil_hardness/NAIL_TEST.pdf"):
        assert len(PdfReader(R(f)).pages) == 1, (f, "must stay one page")
    assert "Never push harder than 1 kg" in PdfReader(R("docs/next_version/drill_bite/BITE_TEST.pdf")).pages[0].extract_text().replace("\n", " "), "the safety line of the drill sheet belongs on page 1"
    assert len(MS.SETS) == 6 and len(MS.SETS[0]["files"]) <= 12
    days = " ".join(text(f"docs/report/after_the_drill_test/PLAN_{n}.pdf") for n in ("YES", "HALF", "NO"))
    assert days.count("05_How_hard_is_the_ground") >= 3 and any("NAIL_TEST" in f[1] for f in MS.SETS[1]["files"])


def test_the_page_for_a_parent_says_what_the_papers_say():
    t, risk, zone = text("docs/safety/FOR_A_PARENT.pdf"), text("docs/safety/RISK_ASSESSMENT.md"), text("docs/safety/HAZARD_ANALYSIS.md")
    for w in ("up to 8.5 joules", "over 100 times", "20 m long and 10 m wide", "Nothing has been fired", "No battery is in the dart", "call 000"):
        assert w in t, w
    assert "Up to 8.5 J: over 100 times" in risk and "20 m long and 10 m wide" in zone
    ready = json.load(open(R("base/print_sets/ready/ready.json"), encoding="utf-8"))
    h = sum(q["time_h"] for f, q in ready.items() if f.startswith(("1_launcher_by_hand", "2_launcher_soft")) and q.get("folder", ".") == ".")          # the long plates hold the same parts once more
    assert f"{h:.0f} hours of printing" in t, h


def test_the_launcher_starts_with_the_small_print():
    """The key test, then by hand 1 of 7: file, time and weight from the slicer's lists, the two small keys are explained, and the rules before the first spring stand."""
    t, b1, b3 = text("docs/build/TODAY_2.pdf"), text("base/print_sets/BOOK_1_launcher_by_hand.pdf"), text("base/print_sets/BOOK_3_springs_and_shots.pdf")
    f = json.load(open(R("base/print_sets/ready/ready.json"), encoding="utf-8"))["0_try_the_keys_first_PLA_with_brim.3mf"]
    for n in (t, text("docs/build/START_HERE.md"), b1, text("base/print_sets/TRY_THE_KEYS_FIRST.pdf")):
        assert f"{10 * round(f['time_h'] * 6)} minutes" in n and f"{f['grams']:.0f} g" in n and "0_try_the_keys_first" in n
    assert t.index("0_try_the_keys_first") < t.index("1_launcher_by_hand_PLA_1a_winch_turning_parts") and "two small keys" in t and "two small keys" in b1
    for w in ("the two small keys", "20 good shots", "Never let go of the crank", "5 kg before you use one spring, 10 kg before two, 15 kg before three", "the police have answered in writing"):
        assert w in b3, w
    hand = text("docs/safety/TEST_DAY_CARD_HAND.pdf")
    assert "20 good shots" in hand and "Never let go of the crank" in hand and "5, 10, 15 kg" in hand


def test_no_picture_is_missing():
    """The PDF maker writes "(picture missing: name)" when it does not find a file."""
    stages = [f for f in tracked()[0] if re.fullmatch(r"base/stages/[^/]+/[^/]+\.pdf", f)]
    assert len(stages) > 4
    bad = [f for f in list(SHEETS) + stages + ["docs/build/START_HERE.pdf"] if os.path.exists(R(f)) and "picture missing" in text(f)]
    assert not bad, bad


def test_the_map_of_papers_is_complete():
    """docs/next_version/README.md names every paper of that folder, and a paper in its table "Older papers" says so itself at the top."""
    d = "docs/next_version/"
    m = open(R(d + "README.md"), encoding="utf-8").read()
    papers = [f[len(d):] for f in tracked()[0] if f.startswith(d) and f.endswith(".md") and not re.search(r"/src/|\.tpl\.md$|/sums/|README\.md$|ABSTRACT_POSTER", f)]
    assert len(papers) > 30
    missing = [f for f in papers if f"]({f})" not in m]
    assert not missing, f"TO DO, one minute: open docs/next_version/README.md and add one table line (question, link to your paper, state, what the student does) for {missing}. Nothing else is wrong with your work."
    for f in ("anchor_c/ANCHOR_C.md", "anchor_a/ANCHOR_A.md", "anchor_a/LIGHT_SET.md", "tests/WEEKEND_TEST.md"):
        if os.path.exists(R(d + f)):
            assert re.search("replaced", open(R(d + f), encoding="utf-8").read()[:900], re.I), f


def test_no_old_words():
    for f in SHEETS:
        t = text(f)
        assert not re.search("\u2014", t), (f, "long dash")
        assert not re.search(r"(?<!pack_v39/)print_now|HOW_TO_BUILD_1|AFTER_EACH_PLATE(?!_motor)|TEST_DAY_CARD(?!_HAND|_MOTOR)", t), f          # print_now of round 11 (soft parts, key) is the right folder, the older one is not


# ------------------------------------------------------------------------------------------------ 3. the folder
def test_the_folder_is_the_same_when_it_is_made_twice(tmp_path, monkeypatch):
    """A file with the build time in it differs every time, and then two branches clash in it."""
    api = pytest.importorskip("playwright.sync_api", reason="the covers are made with playwright")
    with api.sync_playwright() as pw:
        if not (os.path.exists("/opt/pw-browsers/chromium") or os.path.exists(pw.chromium.executable_path)):
            pytest.skip("no browser here")
    made = []
    for n in ("a", "b"):
        monkeypatch.setattr(MS, "OUT", str(tmp_path / n))
        t = time.time()
        MS.main()
        time.sleep(max(0, 1.1 - (time.time() - t)))              # a build time has whole seconds
        made.append({os.path.relpath(os.path.join(d, q), MS.OUT): open(os.path.join(d, q), "rb").read() for d, _, c in os.walk(MS.OUT) for q in c})
    assert made[0].keys() == made[1].keys() and len(made[0]) > 40
    assert not [f for f in made[0] if made[0][f] != made[1][f]], "these files differ when they are made again"


def test_no_build_time_in_what_the_browser_prints():
    """The same without a browser: the covers and the TODAY pages in the repository carry the fixed date."""
    for f in [os.path.relpath(os.path.join(d, q), ROOT) for d, _, c in os.walk(MS.OUT) for q in c if "_OPEN_THIS_" in q] + ["docs/build/TODAY.pdf", "docs/build/TODAY_2.pdf"]:
        days = re.findall(rb"/(?:CreationDate|ModDate) \(D:(\d{14})", open(R(f), "rb").read())
        assert days and set(days) == {b"20260101000000"}, (f, days)


def test_the_folder_is_up_to_date():
    say = "run docs/build/make_student_set.py again: "
    for i, s in enumerate(MS.SETS):
        d = os.path.join(MS.OUT, s["folder"])
        files = s["files"]
        want = [("", None)] + MS.names(s)
        have = {os.path.relpath(os.path.join(a, q), d) for a, _, c in os.walk(d) for q in c}
        assert have == {MS.first(i, MS.wide(s))} | {w for w, f in want if f}, say + s["folder"]
        for w, f in want:
            if not f or f[1].endswith(".md"):
                continue
            if len(f) > 2 and f[2]:
                a = [t for t in pages(f[1]) if not any(h in t[:300] for h in f[2])]
                b = pages(os.path.relpath(os.path.join(d, w), ROOT))
                if len(f) > 3:          # a line of ours stands on top of the first page
                    assert f[3] in b[0] and a[0][:200] in b[0] and len(a) == len(b), say + w
                    a, b = a[1:], b[1:]
                assert a == b, say + w
            elif len(f) > 3:
                t = pages(os.path.relpath(os.path.join(d, w), ROOT))[0]
                assert f[3] in t and pages(f[1])[0][:200] in t, say + w
            else:
                assert open(os.path.join(d, w), "rb").read() == open(R(f[1]), "rb").read(), say + w


# ---- sheets are called by folder and file (or by their place in the zip), never "envelope 4". Papers that still say it, with who repairs them. The list may only get shorter
STILL = {}          # paper: who repairs it
READS = sorted({f[1] for s in MS.SETS for f in s["files"]} | set(STILL) | {"docs/build/thin/THIN_FOLDER.pdf", "docs/build/thin/ONLY_DIAMOND.pdf", "docs/build/fix_it/fix_it.html", "docs/build/START_HERE.pdf", "docs/build/GrappStar_Build_Guide.pdf", "docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf"})


@pytest.mark.parametrize("f", [f for f in READS if os.path.exists(R(f))])
def test_no_paper_says_envelope(f):
    said = re.findall(r".{0,40}\benvelopes?\b.{0,30}", " ".join(text(f).split()), re.I)
    said = [q for q in said if not re.search(r"stamp|post|letter in an envelope", q, re.I)]
    assert bool(said) == (f in STILL), (f, said[:3]) if said else (f, "is repaired: take it out of STILL")


def test_the_covers_do_not_say_envelope():
    t = " ".join(" ".join([s["title"], s["goal"], s["not_yet"], s.get("more", ""), *s["when"], *(b for _, b in s["bad_week"]), *(f[3] for f in s["files"] if len(f) > 3)]) for s in MS.SETS)
    assert "nvelope" not in t and "@(" not in t


def test_every_folder_and_file_that_a_paper_names_is_there():
    """in the papers written by hand, and in all that is made from where()"""
    have = {s["folder"]: {os.path.splitext(n)[0] for n, _ in MS.names(s)} for s in MS.SETS}
    n = 0
    for f in [f for f in READS if os.path.exists(R(f))] + MS.HAND:
        for m in re.finditer(MS.NAMED, " ".join(text(f).split())):
            assert m[4] + m[5] in have[m[2]], (f, m[0], "run: make_student_set.py words")
            n += 1
    assert n
    z = os.path.dirname(R("docs/next_version/faster_print/print_these_next/sheets/x"))
    for src, name in MS.in_zip().items():
        assert os.path.exists(os.path.join(z, name + ".pdf")), name
    with pytest.raises(KeyError):
        MS.where("No_such_sheet")


def test_the_evenings_page_stays_four_pages_and_names_the_two_dart_papers_like_the_folder():
    import os, subprocess
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "black_dart_evenings", "BLACK_DART_EVENINGS.pdf")
    assert "Pages:           4\n" in subprocess.run(["pdfinfo", p], capture_output=True, text=True, check=True).stdout
    t = " ".join(subprocess.run(["pdftotext", p, "-"], capture_output=True, text=True, check=True).stdout.split())
    for w in ("sheet 1c, First drops of the black dart", "sheet 4b, First real pull of the black dart"):
        assert w in t, w
