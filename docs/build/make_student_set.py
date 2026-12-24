#!/usr/bin/env python3
"""The student's folder: docs/student, six folders with every sheet in the order of use. It is thrown away and made again from the sheets of the project.

    kedge/.venv/bin/python docs/build/make_student_set.py
    python3 docs/build/make_student_set.py where Battery_card        how a paper names a sheet: "folder 4_LATER_motor_side, file 4_Battery_card" (or its place in the zip)
    python3 docs/build/make_student_set.py words                     puts these names right in every paper written by hand (HAND), after a sheet moved

No paper of the student says "envelope" or a sheet's number alone: they hold a project folder and a zip. Papers made by a program call where(). In the texts of SETS
@(Battery_card) stands for where("Battery_card") and @(4) for the folder.

Change nothing in docs/student by hand. A sheet's words are changed where the sheet is made (see "from" in SETS), then this script runs again.
Needs pypdf, playwright, reportlab. test_student_set.py checks names, pages and numbers of everything that lies in the folder."""
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "docs", "student")

PS, K37, K38, SAFE, TK = "base/print_sets/", "kedge/pack_v37/", "kedge/pack_v38/", "docs/safety/", "testkit/protocols/"
AFTER = "docs/report/after_the_drill_test/"
BOOK_START = ["The launcher by hand: plate by plate", "The same after every plate"]
BOOK_REST = ["How it should feel", "1. The winch", "1. Build and test", "2. The soft parts", "2. Build and test", "3. Big gear", "3. Build and test", "4. The right side plate", "4. Build and test", "5. The left side plate", "5. Build and test", "6. The rear rail", "6. Build and test", "7. Front rail", "7. Build and test", "8. The big deck tile", "8. Build and test"]
# Every sheet has passed one question: who holds it in the hand, when, and what happens if it is missing? No sheet twice. What is left out, and which safety sentence
# stands where: docs/review/attack_beginner/ENVELOPES_CUT.md. Left out sheets stand on the map with their path: docs/next_version/README.md, "In no folder".
SETS = [
    dict(folder="1_NOW_the_first_three_days", title="Folder 1: the first three days", when=["today"], pic="docs/build/today/garden_pieces.png",
         goal="At the end you know if one drill bites, the pieces for the garden test are printed, and the motor has its photos.", paper="Print in black and white, A4, 100 %, on one side: sheet 1b has things in true size. Print two of sheet 5 (one spare form) and of sheet 8 (one to send, one to keep).", not_yet="No battery, no springs, no launcher.",
         files=[("For_a_parent", SAFE + "FOR_A_PARENT.pdf"), ("+Have_it", "docs/build/HAVE_IT/HAVE_IT.pdf"), ("TODAY", "docs/build/TODAY.pdf"), ("Small_tests_card_read_before_you_pull", SAFE + "SMALL_TESTS_CARD.pdf"), ("Sign_this_before_the_drill_test", "docs/next_version/drill_bite/expect/EXPECT.pdf"),
                ("Does_one_drill_bite", "docs/next_version/drill_bite/BITE_TEST.pdf", ["The same test with the printed guide", "With the guide: what changes"], "This page is enough. Pages 2 and 3, a printed guide, are left out here."), ("Pull_it_before_you_take_it_out", "docs/next_version/drill_bite/PULL_IT_THERE.pdf"), ("+No_luggage_scale_a_stick_shows_the_kilos", "docs/build/HAVE_IT/PULL_WITHOUT_A_SCALE.pdf"), ("Photos_of_the_wiper_motor", "base/stages/0_measuring_card/0_measuring_card.pdf", ["The gearbox of your wiper motor has never been measured"], "How to take photos 1 to 4: thin folder, page 10. This page: the fifth photo and the questions."),
                ("For_an_adult_letter_to_the_police", SAFE + "LETTER_FIREARMS_REGISTRY.md"),
                ("Print_this_first", "docs/next_version/faster_print/PRINT_THESE_NEXT.pdf", ["Print these next In this order", "If a print goes wrong"]),
                ("Small_screw_for_a_free_hour", "docs/next_version/set_before/machine/FIRST_HOUR.pdf")],
         more="Today: sheets 3, 5 and 7. Before the drill touches the ground: sign page 3 of Drill_test (First_week.zip, folder sheets). For an adult: sheet 1. Sheet 8, the letter: first ask a lawyer or a free legal line, no hurry. The drill test is done? Open @(2), your plan is in there. It names the step for everything else, also for the garden test."),
    dict(folder="2_AFTER_THE_DRILL_TEST", title="Folder 2: after the drill test", when=["the drill test (@(Does_one_drill_bite)) is done"], pic="docs/next_version/drill_bite/plate/ends.png",
         goal="Page 5 of the thin folder shows three doors. Take the one that fits your result, then read only that plan: sheet 2, 3 or 4. The dates are in your calendar page: https://claude.ai/artifact/KvsHZYmqf85m4P4q1DJeeL . Print it from there, 2 pages, and lay it on top.",
         not_yet="Print no strong black dart parts. Launcher plates only as your plan says. The safety card (@(Small_tests_card_read_before_you_pull)) comes along to every test.",
         files=[("Three_doors", AFTER + "THREE_DOORS.pdf"), ("Plan_YES_it_bites", AFTER + "PLAN_YES.pdf"), ("Plan_HALF_only_sometimes", AFTER + "PLAN_HALF.pdf"), ("Plan_NO_it_does_not", AFTER + "PLAN_NO.pdf"), ("How_hard_is_the_ground", "docs/next_version/soil_hardness/NAIL_TEST.pdf"),
                ("Garden_test", "docs/next_version/anchor_tests/GARDEN_PULL_TEST.pdf", ["7. The prediction", "9. One more hour"]),
                ("Garden_test_form", "docs/next_version/anchor_tests/PULL_FORM.pdf", ["Pull form 2: all other pieces"], "Print it twice: one for each morning. The other six pieces: big zip, folder sheets, file PULL_FORM_page_2."), ("Garden_day_step_by_step", "docs/next_version/test_days/GARDEN_DAY.pdf", [], "Never hammer the screw, turn it clockwise, never back. Wood on the stick, never steel. A steel tent peg: stop at 6 kg."), ("Evening_chart_for_the_garden_test", "docs/next_version/anchor_tests/EVENING_CHART.pdf"),
                ("Four_new_drill_ends", "docs/next_version/drill_bite/plate/DRILL_ENDS_TEST.pdf", [], "Door NO: start with 1 kg, never more. Door HALF: start with 150 g. Round 1 all under 1 cm? Then 300 g."),
                ("Salt_test_before_the_big_scoop", "docs/next_version/table_test/TABLE_TEST_SHEET.pdf"),
                ("First_garden_round_in_pictures", "docs/next_version/anchor_tests/strip/STRIP.pdf", [], "Belongs to sheet 8.")],
         more="HALF or NO, print: the four_drill_ends (sheet 10). Dry sand in reach? First the ten drops (@(Ten_drops_of_the_small_scoop)), then maybe the big scoop.",
         bad_week=[("Rain all week?", "The drill in a bucket of garden soil under a roof (it counts as a dug bed), ten drops in salt, dart by hand (@(The_dart_in_one_evening)). First dry morning: garden test."),
                   ("Only two free hours this week?", "The drill, then the rod, then choose your door. Keep the garden morning whole, about 3 hours, for another day.")]),
    dict(folder="3_NEXT_dart_and_winch", short_numbers=True, title="Folder 3: the dart, the winch, the sand", any=True, when=["your plan says so (about 2 January)", "for the launcher (sheets 5 to 7): the police have said yes in writing"], pic="base/stages/3_winch_by_hand/img/bench.jpg",
         goal="At the end the plastic dart swings by hand, the winch turns with a crank, and you know how hard a stuck cart holds in sand.", not_yet="The launcher and its winch (sheets 5 to 7c) only after a yes from the police. No battery, no springs, no motor. Never a battery cell in the plastic dart: both round cells stay in a plastic box, tape over each button, until @(6). The drill test said NO? Then leave sheets 5 to 7 alone.",
         files=[("The_dart_in_one_evening", "docs/build/dart_one_evening/DART_ONE_EVENING.pdf"), ("Dart_clean_and_try", K37 + "KEDGE_v37_after_the_print.pdf", ["This sheet is for the big plate with all the hard plastic parts", "The body, belly up", "The ends that stood on the bed", "The tail of the body, right way up"], "Too tight or too loose? The table helps. The five measurements in part 6: not needed any more, three photos are enough."), ("Second_evening_ask_the_dart", "docs/build/dart_one_evening/SECOND_EVENING.pdf", ["Only when we ask: five more"]),
                ("Small_dart_plate_only_if_the_printer_is_free", "kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf"),
                ("Start_the_launcher", "docs/build/TODAY_2.pdf"), ("Try_the_keys", PS + "TRY_THE_KEYS_FIRST.pdf"), ("BOOK_1_the_rules", PS + "BOOK_1_launcher_by_hand.pdf", BOOK_REST, "Pages 1 and 2: the rules. Plate 1 is the winch evening, sheet 7c. Pages 3 to 19: @(BOOK_1_plates_1_to_8)."), ("+For_a_parent_the_winch", SAFE + "WINCH_FOR_A_PARENT.pdf", [], "First a yes from the police, then this page, then the winch is printed."), ("+The_winch_evening", "docs/build/winch_evening/WINCH_EVENING.pdf", [], "The winch alone, from the prints to the first pull: this page is enough for that evening. No spring."),
                ("Sand_test_two_mornings", "docs/next_version/which_ground/SAND_DAY.pdf", ["Sand test, morning 1: the cart", "How to turn the wheels by hand"], "Morning 1 stands on pages 11 and 12 of the thin folder. Here: what the answers mean, boxes for the sums, and morning 2."),
                ("Sand_days_step_by_step", "docs/next_version/test_days/SAND_DAY_PLAN.pdf"),
                ("Take_the_supports_off_break_nothing", "docs/next_version/faster_print/supports/TAKE_THE_SUPPORTS_OFF.pdf"),
                ("Ribs_for_the_wheels", "docs/next_version/wheels_first/rib_ring/RIB_RING.pdf"),
                ("Ten_drops_of_the_small_scoop", "docs/next_version/which_way/DOES_IT_DIG_IN.pdf")],
         more="The dart: @(Take_the_supports_off_break_nothing). Then sheet 1, then sheet 3. Only with dry sand in reach: sheets 8 and 9, with the safety card (@(Small_tests_card_read_before_you_pull)). The second sand morning also needs @(Ribs_for_the_wheels). Other names in sheets 8 and 9, in the big zip, folder sheets: SAND_EVENING, BUILD_SHEET is Test_cart, DOES_IT_DIG_IN is Ten_drops. In Later.zip: RIB_RING is Ribs_for_the_wheels. SAND_DAY is sheet 8."),
    dict(folder="4_LATER_motor_side", title="Folder 4: the launcher, then its motor", when=["the police have said yes in writing", "plate 1 of BOOK_1 works in your hand", "your competitions are handed in, both (only Diamond: Diamond)"], pic="base/stages/2_motor/img/test.jpg",
         goal="At the end the launcher works by hand. Then the motor draws and lets go with two rubber bands.",
         not_yet="Sheets 2, 3 and 7 only when every box of BOOK_1 is ticked and the new motor parts are back. Any battery: read sheet 4 first, an adult is at home and awake. Stop after test 3. Tests 4 to 6 need springs: open @(5) first.",
         files=[("BOOK_1_plates_1_to_8", PS + "BOOK_1_launcher_by_hand.pdf", BOOK_START, "The rules on pages 1 and 2 count for every plate: @(BOOK_1_the_rules). No spring, no motor, no battery."), ("+Pieces_of_the_launcher", "docs/next_version/faster_print/launcher_pieces/LAUNCHER_PIECES.pdf", [], "Something broke, or a print stopped."), ("The_four_plates", PS + "AFTER_EACH_PLATE_motor_side.pdf"), ("Build_the_motor_side", PS + "HOW_TO_BUILD_2_motor_side.pdf", ["3_launcher_motor_side_PLA_4_of_4_with_brim"], "Page 2, pictures of the plates, is left out: sheet 2 shows each plate, sheet 1b each piece."),
                ("Battery_card", SAFE + "BATTERY_CARD.pdf"), ("Emergency_card", SAFE + "EMERGENCY_CARD.pdf"),
                ("+The_Jetson_first_ten_minutes", "docs/build/JETSON_FIRST.pdf", [], "Belongs to evening A (sheet 6): do this page first."),
                ("+How_well_does_the_webcam_see", "docs/build/EYE_TEST.pdf", [], "After sheet 5b. Your first own measurement."),
                ("Electronics_evenings_when_it_rains", "docs/build/ELECTRONICS_BENCH.pdf", [], "Evening C: read the battery card (sheet 4) first. An adult is in the room."), ("+Flags_for_the_wires_of_the_evenings", "docs/build/wire_flags/FLAGS_evenings.pdf"), ("+Is_there_enough_wire", "docs/build/wire_flags/ENOUGH_WIRE.pdf"), ("+Evening_D_the_motor_that_stops_by_itself", "firmware/set_before/EVENING_D.pdf", [], "After evening C. Count the parts on its first page before the iron gets hot."), ("Wire_the_launcher", "docs/build/wire_guide_launcher.html"),
                ("+Flags_for_the_launcher_wires", "docs/build/wire_flags/FLAGS_launcher.pdf", [], "Cut out, fold round both ends of a wire, clear tape over it.")],
         more="A sheet that says HOW_TO_BUILD_2_motor_side means sheet 3, AFTER_EACH_PLATE means sheet 2. Sheet 5, the emergency card: an adult fills it in. From now on it lies beside the launcher, also for the springs."),
    dict(folder="5_LATER_springs_and_shots", title="Folder 5: springs and shots", when=["BOOK_1 is finished: every box is ticked", "the police have answered in writing and allow it", "an adult is beside you", "the emergency card (@(Emergency_card)) is filled in and lies beside the launcher"],
         pic="base/stages/4_launcher/img/spring.jpg", goal="At the end the dummy flies, first with one spring.", not_yet="No spring goes on before the strong black parts are in. Sheets 1 and 2 show how to print them. One of the five big rules on the card is not true: no shot today.",
         files=[("Fit_test_before_the_black_parts", "base/stages/1_fit_test/1_fit_test.pdf"), ("First_the_black_plastic", "docs/next_version/faster_print/BLACK_PLASTIC.pdf"), ("BOOK_3_springs_and_shots", PS + "BOOK_3_springs_and_shots.pdf"), ("Test_day_card_by_hand", SAFE + "TEST_DAY_CARD_HAND.pdf"), ("Test_day_card_with_the_motor", SAFE + "TEST_DAY_CARD_MOTOR.pdf"),
                ("Risk_form_for_the_adult", SAFE + "RISK_ASSESSMENT.pdf", ["Risk assessment, page 2: the small tests"], "For the springs. Page 2, the small tests of the garden, is left out here.")]),
    dict(folder="6_LATER_the_real_dart_and_the_rover", title="Folder 6: the real dart, then the rover", when=["the ten answers about the plastic dart (@(Second_evening_ask_the_dart)) are sent", "the drill went in at least 5 of 10 times leaning, and 5 of 10 flat", "round 11 no longer says WAIT: new print files are back. Sheets 3 and 4 need only the plastic dart: after both hand-ins"], pic="docs/media/dart_exploded.jpg",
         goal="At the end the dart has its wires, drills itself in, and you know how hard you can pull. Its building and wiring sheets come with the new print files, sheet 1 names them.",
         not_yet="Do not print the black parts before all boxes are ticked. Never a battery cell in the plastic dart. Any battery: first the battery card (@(Battery_card)), an adult at home. No pull on the rover before the tipping test (sheet 6).", more="Sheets 3 and 5 name T0, T7, T9 and MOTOR_LEAD: they lie in Later.zip, folder sheets.",
         files=[("The_black_dart_evening_by_evening", "docs/build/black_dart_evenings/BLACK_DART_EVENINGS.pdf"), ("+Flags_for_the_dart_wires", "docs/build/wire_flags/FLAGS_dart.pdf"), ("+First_drops_of_the_black_dart", "docs/build/first_drops/FIRST_DROPS.pdf", [], "Evening 7. Never the plastic dart."), ("Before_the_first_battery", "docs/build/BEFORE_THE_FIRST_BATTERY.pdf"), ("One_drill_in_the_soil", TK + "T1_drill_bite.pdf", [], "Part A: one drill with its motor. Part B only with the strong black dart: never a battery cell in the plastic one."),
                ("One_motor_turns_the_plastic_dart", "docs/build/one_motor/ONE_MOTOR.pdf"), ("+First_real_pull_of_the_black_dart", "kedge/round11/first_pull/FIRST_REAL_PULL.pdf", [], "After the drops and after evening 12. It comes before sheet 5."), ("Pull_the_dart_out", TK + "T2_pull_out.pdf"), ("Launcher_on_the_rover", "docs/rover/MOUNTING_SHEET.pdf"), ("+Rover_stuck_a_card_to_take_along", "docs/next_version/which_way/STUCK_CARD.pdf")]),
]

# The diet, 24 December 2026: sheets that stay in the list with their number (other papers and the calendar say "sheet 8") but lie in this folder no more. name: (where it is now, why).
# "zip": the same sheet, whole, lies in Print_these_next.zip, which the student holds. The papers themselves stay where they are made. Table, sheet by sheet: docs/build/DIET.md.
# test_student_set.py looks that no stop number and no "never" of these sheets is lost.
THIN = "the thin folder, page "
GONE = {
    "TODAY": (THIN + "1", "pages 1, 4 and 10 say all of it: what to print, the drill, both photo jobs"),
    "Sign_this_before_the_drill_test": ("First_week.zip, folder sheets, file Drill_test, page 3", "the same sheet"), "Pull_it_before_you_take_it_out": ("First_week.zip, folder sheets, file Drill_test, page 2", "the same sheet"),
    "No_luggage_scale_a_stick_shows_the_kilos": ("zip", "the same sheet"),
    "Print_this_first": ("First_week.zip, file 00_READ_THIS_FIRST", "the page on top of the small zip says what to print first"), "Small_screw_for_a_free_hour": ("zip", "the same sheet"),
    "Three_doors": (THIN + "5", "the same three doors"), "Garden_test": (THIN + "7", "for the two mornings the garden day sheet and pages 7 and 8 say all of it. Its other six pieces are for a third day that nobody has planned"),
    "Evening_chart_for_the_garden_test": ("the phone page Garden pull test", "the page draws the same chart with our guesses"), "Salt_test_before_the_big_scoop": ("not needed", "it decides nothing: the ten drops do"),
    "Small_dart_plate_only_if_the_printer_is_free": ("zip", "the same sheet"),
    "Take_the_supports_off_break_nothing": ("zip", "the same sheet"), "Ribs_for_the_wheels": ("zip", "the same sheet"), "Ten_drops_of_the_small_scoop": ("zip", "the same sheet"),
}

CSS = """@page{size:A4;margin:15mm 16mm}body{font:14pt/1.4 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}h1{font-size:28pt;margin:0 0 4mm}h2{font-size:17pt;margin:6mm 0 2mm;border-top:1.5pt solid #000;padding-top:3mm}
p{margin:0 0 2mm}.k{display:inline-block;width:5mm;height:5mm;border:1.4pt solid #000;margin-right:3mm;vertical-align:-.7mm}img{display:block;margin:4mm auto;max-width:100%;max-height:72mm}ol{margin:0;padding-left:8mm}li{margin:0 0 1.2mm}.w{border:2pt solid #000;padding:3mm 4mm}"""


def number(files):
    """[(number, letter, sheet)]. A + before the name: a sheet that came later. It is called 1b behind sheet 1, so that no other number moves: calendar, thin folder and many sheets say "sheet 3"."""
    o, i, k = [], 0, 0                                                                                        # two late sheets behind the same one: 6b, 6c
    for f in files:
        late = f[0].startswith("+")
        i, k = i + (not late), k + 1 if late else 0
        o.append((i, "abcdef"[k] if late else "", (f[0].lstrip("+"), *f[1:])))
    return o


def wide(s):
    """folder 3 keeps its short numbers 1 to 9 (links on the phone pages point to them), also with sheets 10 and 11"""
    n = number(s["files"])[-1][0]
    return min(n, 9) if s.get("short_numbers") else n


def names(s):
    """[(name in the folder, sheet)] of one folder, without the sheets that went out (GONE)"""
    return [(name(i, f, wide(s), b), f) for i, b, f in number(s["files"]) if f[0] not in GONE]


def missing(s):
    """[(place, ["4 EXPECT", ..])]: where the numbers are that this folder leaves out"""
    o = {}
    for i, b, f in number(s["files"]):
        if f[0] in GONE:
            w = where(f[0])
            z = re.match(r"(First_week\.zip|Later\.zip|the big zip that comes later), folder sheets, file (.+)", w)
            p, t = (f"In {z[1]}, folder sheets", f"{i}{b} is {z[2]}") if z else ("Elsewhere", f"{i}{b}: {w}".replace(f"folder {s['folder']}, file ", "here, "))
            o.setdefault(p, []).append(t)
    return sorted(o.items(), key=lambda q: ("First" not in q[0], "zip" not in q[0]))          # the small zip first


def name(i, f, n=0, b=""):
    return f"{i:0{2 if n > 9 else 1}d}{b}_{f[0]}" + (".html" if f[1].endswith(".html") else ".pdf")


def first(i, n):
    """The cover: always on top of the list, also when the sheets are 01, 02, 03."""
    return ("00" if n > 9 else "0") + ("_OPEN_THIS_FIRST.pdf" if i == 0 else "_OPEN_THIS_WHEN.pdf")


# papers of the student that people write by hand: "words" puts the names in them right
HAND = [AFTER + f"PLAN_{x}.md" for x in ("YES", "HALF", "NO")] + ["docs/next_version/test_days/GARDEN_DAY.md", "docs/build/START_HERE.md", SAFE + "FOR_A_PARENT.md"]
NAMED = r"(folder `?(?:docs/student/)?)([1-6]_\w+)(`?, file `?)(\d+[a-c]?_)([A-Za-z]\w+)"


# Three zips. The small one, First_week.zip, is what he holds from 24 December, 5 pm. The big one, Print_these_next.zip, comes after 28 December and holds what he may print before 15 January. Later.zip: all that waits for 15 January or the police.
# Sheets that he needs before that and that lie only in the big one stay in the folder (the two dart evenings).
SMALL_ZIP, BIG_ZIP = "First_week.zip, folder sheets, file ", "the big zip that comes later, folder sheets, file "
LATER_ZIP = "Later.zip, folder sheets, file "          # the third one: only what waits until after 15 January or for the police


def zip_place(src):
    """in which zip a whole sheet lies, in words. None: in no zip"""
    n = in_zip().get(src)
    return n and (SMALL_ZIP if n in in_small_zip() else LATER_ZIP if n in in_later_zip() else BIG_ZIP) + n


def in_later_zip():
    t = open(os.path.join(ROOT, "docs/next_version/faster_print/print_these_next.py"), encoding="utf-8").read()
    return [os.path.splitext(n)[0] for n in re.search(r'(?m)^LATE = "([^"]+)"\.split\(\)', t)[1].split()]


def in_small_zip():
    t = open(os.path.join(ROOT, "docs/next_version/faster_print/print_these_next.py"), encoding="utf-8").read()
    return [os.path.splitext(n)[0] for n in re.search(r'(?m)^SMALL = "([^"]+)"\.split\(\)', t)[1].split()]


def in_zip():
    """{source: name} of the sheets that lie in Print_these_next.zip, folder sheets (from the list in print_these_next.py, nothing is started there)"""
    import ast
    t = open(os.path.join(ROOT, "docs/next_version/faster_print/print_these_next.py"), encoding="utf-8").read()
    node = next(q.value for q in ast.walk(ast.parse(t)) if isinstance(q, ast.Assign) and getattr(q.targets[0], "id", "") == "SHEETS")
    v = eval(compile(ast.Expression(node), "SHEETS", "eval"), {"N": "docs/next_version/"})          # our own file: a list of names
    return {q: os.path.splitext(n)[0] for n, q in v}


def where(w, zip_first=True):
    """Where a sheet lies, in words for the student: folder and file as on the disk. A sheet that is whole in the zip is named by its place there: the student holds the zip already.
    w: the name in SETS without number, or a folder's number. Stops when it is not there."""
    if w in "123456":
        return "folder " + SETS[int(w) - 1]["folder"]
    if w in GONE:
        f = next(f for s in SETS for _, _, f in number(s["files"]) if f[0] == w)
        if GONE[w][0] != "zip":
            return GONE[w][0]
        assert zip_place(f[1]), f"{w} left the zip too: it must come back into the folder"
        return zip_place(f[1])
    for s in SETS:
        for n, f in names(s):
            if f[0] == w:
                z = zip_place(f[1]) if zip_first and not (len(f) > 2 and f[2]) else None
                return z if z and z.startswith(SMALL_ZIP) else f"folder {s['folder']}, file {os.path.splitext(n)[0]}"
    raise KeyError(f"no sheet is called {w}")


def place(w):
    """[words, path] of a sheet, also of one that left the folder: for pages with links (the phone page)"""
    f = next(f for s in SETS for _, _, f in number(s["files"]) if f[0] == w)
    if w not in GONE:
        return [where(w, zip_first=False), next(f"docs/student/{s['folder']}/{n}" for s in SETS for n, q in names(s) if q[0] == w)]
    g = GONE[w][0]
    if g == "zip":
        return [where(w), f"docs/next_version/faster_print/print_these_next/sheets/{in_zip()[f[1]]}.pdf"]
    if g.startswith(THIN):
        return [g, "docs/student/0_THE_THIN_FOLDER.pdf#page=" + g[len(THIN):]]
    m = re.match(r"First_week\.zip, folder sheets, file (\w+), page (\d)", g)
    return [g, f"docs/next_version/faster_print/print_these_next/sheets/{m[1]}.pdf#page={m[2]}"] if m else [g, f[1]]


def fill(t):
    return re.sub(r"@\((\w+)\)", lambda m: where(m[1]), t)


def words(t):
    """the numbers and folders in a text written by hand, as they are today. A name that is not in SETS stops it."""
    def new(m):
        f = re.fullmatch(r"folder (\w+), file (\d+[a-c]?_)(\w+)", where(m[5], zip_first=False))
        assert f and m[5] not in GONE, f"{m[5]} lies in no folder any more. Write: {where(m[5])}"
        return m[1] + f[1] + m[3] + f[2] + f[3]
    return re.sub(NAMED, new, t)


for _s in SETS:
    for _k in ("goal", "not_yet", "more"):
        if _k in _s:
            _s[_k] = fill(_s[_k])
    _s["when"] = [fill(q) for q in _s["when"]]
    _s["bad_week"] = [(a, fill(b)) for a, b in _s.get("bad_week", [])]
    _s["files"] = [(*f[:3], fill(f[3])) if len(f) > 3 else f for f in _s["files"]]


def letter(src, dst):
    import make_guide as MG
    MG.build_pdf(MG.clean(open(src, encoding="utf-8").read()), dst, "Letter to the police registry (draft)")


def line_on_top(w, words):
    """A line above the text of the first page. Written by hand: merge_page of pypdf gives its fonts a random name, so the file would differ every time."""
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    page = w.pages[0]
    font = w._add_object(DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica-Bold")}))
    res = page["/Resources"].get_object()
    if "/Font" not in res:
        res[NameObject("/Font")] = DictionaryObject()
    res["/Font"].get_object()[NameObject("/LineOnTop")] = font
    y = float(page.mediabox.height) - 14
    from reportlab.pdfbase.pdfmetrics import stringWidth
    size = min(9.6, 9.6 * 520 / stringWidth(words, "Helvetica-Bold", 9.6))          # a long line gets smaller letters, it must not run off the paper
    assert size > 6.9, (words, "too long for one line")
    t = words.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    new = DecodedStreamObject()
    new.set_data(b"q\n" + page.get_contents().get_data() + f"\nQ\nq 0 g BT /LineOnTop {round(size, 2):g} Tf 39 {y:.2f} Td ({t}) Tj ET Q\n".encode("latin-1"))
    page[NameObject("/Contents")] = w._add_object(new.flate_encode())


def copy(f, dst):
    """One sheet into the folder. f[2]: headings of pages that are left out. f[3]: a line on top of its first page. Gives the number of pages (0: a page for the phone)."""
    from pypdf import PdfReader, PdfWriter
    src = os.path.join(ROOT, f[1])
    if src.endswith(".html"):
        shutil.copy(src, dst)
        return 0
    if src.endswith(".md"):
        letter(src, dst)
    elif len(f) > 2:
        r, w, gone = PdfReader(src), PdfWriter(), []
        for p in r.pages:
            t = re.sub(r"\s+", " ", p.extract_text())[:300]
            if any(h in t for h in f[2]):
                gone.append(t[:30])
            else:
                w.add_page(p)
        if len(f) > 3:
            line_on_top(w, f[3])
        assert len(gone) == len(f[2]), (f[1], "pages to leave out not found", gone)
        w.write(dst)
    else:
        shutil.copy(src, dst)
    return len(PdfReader(dst).pages)


def no_time(f):
    """Take the build time out of a PDF from the browser: the same text then makes the same file, and two branches do not clash. Same length, so nothing moves."""
    with open(f, "rb") as h:
        t = h.read()
    with open(f, "wb") as h:
        h.write(re.sub(rb"(/(?:CreationDate|ModDate) \(D:)\d{14}", rb"\g<1>20260101000000", t))


def cover(b, s, rows, dst):
    x = html.escape
    h = f"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>{x(s['title'])}</title><style>{CSS}</style><h1>{x(s['title'])}</h1>"
    h += "<p><b>Open it today.</b></p>" if s["when"] == ["today"] else f"<p><b>Open this when{' one of these is true' * bool(s.get('any'))}:</b></p>" + "".join(f"<p><i class=k></i>{x(w)}</p>" for w in s["when"])
    h += f"<img src='file://{os.path.join(ROOT, s['pic'])}'><p>{x(s['goal'])}</p><p class=w><b>{x(s['not_yet'])}</b></p><h2>Inside, in this order</h2><ol>"
    h += "".join(f"<li value={k}>{x(n)}, {p}</li>" if k.isdigit() else f"<div><b>{k}.</b> {x(n)}, {p}</div>" for n, p, k in rows) + "</ol>" + (f"<p style='margin-top:3mm'>{x(s['more'])}</p>" if s.get("more") else "") + "".join(f"<p><b>{x(a)}</b> {x(b)}</p>" for a, b in s.get("bad_week", []))
    if s.get("paper"):
        h += f"<p style='margin-top:3mm'><b>{x(s['paper'])}</b></p>"
    if missing(s):
        h += "<p style='margin-top:3mm'><b>A number is not here?</b> " + " ".join(f"<b>{x(p)}:</b> {x('; '.join(t))}." for p, t in missing(s)) + "</p>"
    tmp = os.path.join(HERE, ".cover.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(h)
    from pypdf import PdfReader
    q = b.new_page()
    q.goto("file://" + tmp)
    for mm in (72, 60, 50, 40, 30):                              # a long list: the picture gets smaller until all is on one page
        q.add_style_tag(content=f"img{{max-height:{mm}mm!important}}")
        q.pdf(path=dst, prefer_css_page_size=True, print_background=True)
        if len(PdfReader(dst).pages) == 1:
            break
        if mm == 30:                                          # still too long: smaller letters
            q.add_style_tag(content="body{font-size:12.4pt!important}h2{margin:3mm 0 1mm!important}img{max-height:26mm!important}")
            q.pdf(path=dst, prefer_css_page_size=True, print_background=True)
            if len(PdfReader(dst).pages) > 1:                 # long names of files
                q.add_style_tag(content="body{font-size:11.6pt!important;line-height:1.3!important}h1{font-size:24pt!important}")
                q.pdf(path=dst, prefer_css_page_size=True, print_background=True)
    q.close()
    os.remove(tmp)
    assert len(PdfReader(dst).pages) == 1, (dst, "the cover must be one page")
    no_time(dst)


def main():
    sys.path.insert(0, HERE)
    from playwright.sync_api import sync_playwright
    for f in [q for s in SETS for q in s["files"]]:
        assert os.path.exists(os.path.join(ROOT, f[1])), f[1]
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    exe, total = "/opt/pw-browsers/chromium", {}
    say = lambda n: "on the phone" if n == 0 else f"{n} page{'s' * (n != 1)}"
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": exe} if os.path.exists(exe) else {}))
        for i, s in enumerate(SETS):
            s = dict(s, files=list(s["files"]))
            d = os.path.join(OUT, s["folder"])
            os.makedirs(d)
            rows = []
            for w, f in names(s):
                n = copy(f, os.path.join(d, w))
                rows.append((f[0].replace("_", " "), say(n), w.split("_")[0].lstrip("0")))
                total[s["folder"]] = total.get(s["folder"], 0) + n
            cover(b, s, rows, os.path.join(d, first(i, wide(s))))
        b.close()
    shutil.copy(os.path.join(HERE, "thin", "THIN_FOLDER.pdf"), os.path.join(OUT, "0_THE_THIN_FOLDER.pdf")); shutil.copy(os.path.join(HERE, "thin", "ONLY_DIAMOND.pdf"), os.path.join(OUT, "0_ONLY_DIAMOND_one_more_page.pdf")); shutil.copy(os.path.join(HERE, "started_late", "STARTED_LATE.pdf"), os.path.join(OUT, "0_YOU_BEGIN_LATER_one_page.pdf")); shutil.copy(os.path.join(ROOT, "docs/next_version/anchor_tests/ONE_HOUR.pdf"), os.path.join(OUT, "0_ONE_HOUR_in_the_garden.pdf")); shutil.copy(os.path.join(ROOT, "docs/next_version/faster_print/which_piece/WHICH_PIECE.pdf"), os.path.join(OUT, "0_WHICH_PIECE_IS_THIS.pdf")); shutil.copy(os.path.join(ROOT, "docs/report/predictions/PREDICTIONS.pdf"), os.path.join(OUT, "0_OUR_GUESSES_sign_before_the_first_test.pdf"))          # made by docs/build/thin/make.py
    lines = ["# The student's folder", "", "**Print `0_THE_THIN_FOLDER.pdf`: 12 pages, all you need until 15 January.** Only Diamond, not Conrad? One more sheet, two sides: `0_ONLY_DIAMOND_one_more_page.pdf`. You begin on 27 December or later, or have little time? `0_YOU_BEGIN_LATER_one_page.pdf`. Before the first test, 3 minutes: `0_OUR_GUESSES_sign_before_the_first_test.pdf`. Only one free hour in the garden: `0_ONE_HOUR_in_the_garden.pdf`. A printed piece in your hand and you do not know its name: `0_WHICH_PIECE_IS_THIS.pdf`, print it at 100 %, lay the piece on the picture. The six folders are for whoever wants to know more. Open folder `1_NOW_the_first_three_days` first, leave the others closed until their first page says so.", ""]
    lines += [f"- `{s['folder']}`: " + ("open it today" if i == 0 else "open it when " + (". Or when " if s.get("any") else ", and ").join(s["when"])) for i, s in enumerate(SETS)]
    lines += ["", "Made by `docs/build/make_student_set.py`. Change nothing here by hand.", ""]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("written", os.path.relpath(OUT, ROOT), total)


if __name__ == "__main__":
    if sys.argv[1:2] == ["where"]:
        print(where(sys.argv[2]))
    elif sys.argv[1:2] == ["words"]:
        for q in HAND:
            q = os.path.join(ROOT, q)
            a = open(q, encoding="utf-8").read()
            if words(a) != a:
                open(q, "w", encoding="utf-8").write(words(a))
                print("names put right, make its page again:", os.path.relpath(q, ROOT))
    else:
        main()
