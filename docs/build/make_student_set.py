#!/usr/bin/env python3
"""The student's folder: docs/student, six envelopes with every sheet in the order of use. It is thrown away and made again from the sheets of the project.

    kedge/.venv/bin/python docs/build/make_student_set.py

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

# The launcher's sheets lie in envelope 1. False: they wait in a folder of their own (used until the repaired files of 24 Dec 2026 were there).
LAUNCHER_FILES_READY = True
WAIT = "WAIT_until_the_new_launcher_files_are_there"

PS, K37, K38, SAFE, TK = "base/print_sets/", "kedge/pack_v37/", "kedge/pack_v38/", "docs/safety/", "testkit/protocols/"
WAITING = [("Start_the_launcher", "docs/build/TODAY_2.pdf"), ("Try_the_keys", PS + "TRY_THE_KEYS_FIRST.pdf"), ("How_to_open_a_print_file", PS + "ready/HOW_TO_OPEN_AND_PRINT.pdf"), ("BOOK_1_launcher_by_hand", PS + "BOOK_1_launcher_by_hand.pdf")]
AFTER_COVER = "The drill did not bite? Then open envelope 6. Going to a beach these holidays? Take sheet 8 of envelope 6 along, and print its scoop before you go."
GARDEN = ("Garden_test", "docs/next_version/anchor_tests/GARDEN_PULL_TEST.pdf", ["9. One more hour"])
FORM = ("Garden_test_form", "docs/next_version/anchor_tests/PULL_FORM.pdf")
AFTER = "docs/report/after_the_drill_test/"
SETS = [
    dict(folder="1_NOW_first_builds", title="Envelope 1: now", when=["today"], pic="docs/build/today/garden_pieces.png",
         goal="At the end the plastic dart swings by hand" + (", the launcher works with a hand crank," if LAUNCHER_FILES_READY else "") + " and you have the first numbers from the garden." + ("" if LAUNCHER_FILES_READY else " The launcher comes next."),
         not_yet="No battery, no springs, no motor.",
         files=[("For_a_parent", SAFE + "FOR_A_PARENT.pdf"), ("TODAY", "docs/build/TODAY.pdf"), ("Small_tests_card_read_before_you_pull", SAFE + "SMALL_TESTS_CARD.pdf"), ("Does_one_drill_bite", "docs/next_version/drill_bite/BITE_TEST.pdf"), ("Photos_of_the_wiper_motor", "base/stages/0_measuring_card/0_measuring_card.pdf"), GARDEN, FORM, ("Small_dart_plate_only_if_the_printer_is_free", "kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", [], "NOW: only pieces 3 and 4 (1 and 2 need a battery cell: later, with an adult). Files: kedge/pack_v39/print_now"),
                ("Dart_clean_and_try", K37 + "KEDGE_v37_after_the_print.pdf"), ("Dart_build_the_first_time", K37 + "KEDGE_v37_build_in_pictures.pdf", ["1 Battery contacts", "5 Sockets and capacitor"]),
                ("For_an_adult_letter_to_the_police", SAFE + "LETTER_FIREARMS_REGISTRY.md")]),
    dict(folder="2_LATER_motor_side", title="Envelope 2: the motor", when=["BOOK_1 is finished: every box is ticked", "the photos of the motor are sent, and the new motor parts are back"], pic="base/stages/2_motor/img/test.jpg",
         goal="At the end the motor draws and lets go with two rubber bands.", not_yet="Stop after test 3. Tests 4 to 6 need springs: open envelope 3 first.",
         files=[("The_four_plates", PS + "AFTER_EACH_PLATE_motor_side.pdf"), ("Build_the_motor_side", PS + "HOW_TO_BUILD_2_motor_side.pdf"), ("Battery_card", SAFE + "BATTERY_CARD.pdf"), ("Emergency_card", SAFE + "EMERGENCY_CARD.pdf"),
                ("Wire_the_launcher", "docs/build/wire_guide_launcher.html")]),
    dict(folder="3_LATER_springs_and_shots", title="Envelope 3: springs and shots", when=["BOOK_1 is finished: every box is ticked", "the police have answered in writing and allow it", "an adult is beside you"],
         pic="base/stages/4_launcher/img/spring.jpg", goal="At the end the dummy flies, first with one spring.", not_yet="No spring goes on before the strong black parts are in. Sheets 1 and 2 show how to print them. One of the five big rules on the card is not true: no shot today.",
         files=[("Fit_test_before_the_black_parts", "base/stages/1_fit_test/1_fit_test.pdf"), ("First_the_black_plastic", "docs/next_version/faster_print/BLACK_PLASTIC.pdf"), ("BOOK_3_springs_and_shots", PS + "BOOK_3_springs_and_shots.pdf"), ("Test_day_card_by_hand", SAFE + "TEST_DAY_CARD_HAND.pdf"), ("Test_day_card_with_the_motor", SAFE + "TEST_DAY_CARD_MOTOR.pdf"), ("Emergency_card", SAFE + "EMERGENCY_CARD.pdf"), ("Risk_form_for_the_adult", SAFE + "RISK_ASSESSMENT.pdf")]),
    dict(folder="4_LATER_the_real_dart", title="Envelope 4: the real dart", when=["the five sizes of the plastic dart are sent", "new print files for the black dart are back"], pic="docs/media/dart_exploded.jpg",
         goal="At the end the dart has its wires and passes its test on the table.", not_yet="Do not print the black parts before both boxes are ticked.",
         files=[("Build_the_dart", K38 + "KEDGE_round10_build_in_pictures.pdf"), ("The_same_steps_with_all_details", K38 + "KEDGE_round10_run_sheet.pdf"), ("Battery_card", SAFE + "BATTERY_CARD.pdf"), ("One_drill_in_the_soil", TK + "T1_drill_bite.pdf")]),
    dict(folder="5_LATER_garden_and_rover", title="Envelope 5: garden and rover", when=["the dart drills itself in", "the winch pulls with the motor (envelope 2 is finished)"], pic="docs/media/launcher.jpg",
         goal="At the end you know how hard you can pull, and the launcher sits on the rover.", not_yet="No pull on the rover before the tipping test.",
         files=[("Pull_the_dart_out", TK + "T2_pull_out.pdf"), ("Launcher_on_the_rover", "docs/rover/MOUNTING_SHEET.pdf"), ("Emergency_card", SAFE + "EMERGENCY_CARD.pdf")]),
    dict(folder="6_IF_THE_DRILL_DID_NOT_BITE", title="Envelope 6: the drill did not bite", any=True, when=["it went in only sometimes: only with 300 g or 1 kg, or only in the dug bed. Read sheet 2", "it did not go in, not even with 1 kg, not even in the dug bed. Read sheet 3"],
         pic="docs/next_version/drill_bite/plate/ends.png", goal="Good to know before the big prints. At the end you know which drill end bites best, or which other shape holds.",
         not_yet="Print no strong black dart parts. Launcher plates only as your plan says.",
         files=[("Three_doors", AFTER + "THREE_DOORS.pdf"), ("Plan_if_it_went_in_only_sometimes", AFTER + "PLAN_HALF.pdf"), ("Plan_if_it_did_not_go_in", AFTER + "PLAN_NO.pdf"), ("Four_new_drill_ends", "docs/next_version/drill_bite/plate/DRILL_ENDS_TEST.pdf"), GARDEN, FORM, ("One_scoop_for_dry_sand", "docs/next_version/one_scoop/TEST_SHEET.pdf"), ("If_you_can_get_to_dry_sand", "docs/next_version/which_ground/SAND_DAY.pdf", ["Second day: one morning on sand"])],
         more="To print: DRILL_ENDS_1_with_knob_PLA (sheet 4). A plan says three drill ends? Print these four instead. Only for dry sand (sheets 7 and 8): middle_scoop_PLA, 119 g, 4.4 hours. The small quick_scoop_PLA, 27 g, is for the ten drops only."),
]

CSS = """@page{size:A4;margin:15mm 16mm}body{font:14pt/1.4 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}h1{font-size:28pt;margin:0 0 4mm}h2{font-size:17pt;margin:6mm 0 2mm;border-top:1.5pt solid #000;padding-top:3mm}
p{margin:0 0 2mm}.k{display:inline-block;width:5mm;height:5mm;border:1.4pt solid #000;margin-right:3mm;vertical-align:-.7mm}img{display:block;margin:4mm auto;max-width:100%;max-height:72mm}ol{margin:0;padding-left:8mm}li{margin:0 0 1.2mm}.w{border:2pt solid #000;padding:3mm 4mm}"""


def name(i, f, n=0):
    return f"{i:0{2 if n > 9 else 1}d}_{f[0]}" + (".html" if f[1].endswith(".html") else ".pdf")


def first(i, n):
    """The cover: always on top of the list, also when the sheets are 01, 02, 03."""
    return ("00" if n > 9 else "0") + ("_OPEN_THIS_FIRST.pdf" if i == 0 else "_OPEN_THIS_WHEN.pdf")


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
    t = words.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    new = DecodedStreamObject()
    new.set_data(b"q\n" + page.get_contents().get_data() + f"\nQ\nq 0 g BT /LineOnTop 9.6 Tf 39 {y:.2f} Td ({t}) Tj ET Q\n".encode("latin-1"))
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
    h += "".join(f"<li>{x(n)}, {p}</li>" for n, p in rows) + "</ol>" + (f"<p style='margin-top:3mm'>{x(s['more'])}</p>" if s.get("more") else "")
    tmp = os.path.join(HERE, ".cover.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(h)
    from pypdf import PdfReader
    q = b.new_page()
    q.goto("file://" + tmp)
    for mm in (72, 60, 50, 40):                              # a long list: the picture gets smaller until all is on one page
        q.add_style_tag(content=f"img{{max-height:{mm}mm!important}}")
        q.pdf(path=dst, prefer_css_page_size=True, print_background=True)
        if len(PdfReader(dst).pages) == 1:
            break
    q.close()
    os.remove(tmp)
    assert len(PdfReader(dst).pages) == 1, (dst, "the cover must be one page")
    no_time(dst)


def main():
    sys.path.insert(0, HERE)
    from playwright.sync_api import sync_playwright
    for f in [q for s in SETS for q in s["files"]] + WAITING:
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
            if i == 0 and LAUNCHER_FILES_READY:
                k = len(s["files"])
                s["files"] += WAITING
                s["more"] = f"Sheets 1 to {k} first. The launcher starts with sheet {k + 1}. " + AFTER_COVER
            elif i == 0:
                s["more"] = "The folder that starts with WAIT holds the launcher. Open it when somebody writes in the chat: the new files are there. " + AFTER_COVER
                os.makedirs(os.path.join(d, WAIT))
                for j, f in enumerate(WAITING, 1):
                    copy(f, os.path.join(d, WAIT, name(j, f)))
            rows = []
            for j, f in enumerate(s["files"], 1):
                n = copy(f, os.path.join(d, name(j, f, len(s["files"]))))
                rows.append((f[0].replace("_", " "), say(n)))
                total[s["folder"]] = total.get(s["folder"], 0) + n
            cover(b, s, rows, os.path.join(d, first(i, len(s["files"]))))
        b.close()
    lines = ["# The student's folder", "", "**Open folder 1. Leave the others closed until their first page says so.**", ""]
    lines += [f"- `{s['folder']}`: " + ("open it today" if i == 0 else "open it when " + (". Or when " if s.get("any") else ", and ").join(s["when"])) for i, s in enumerate(SETS)]
    lines += ["", "Made by `docs/build/make_student_set.py`. Change nothing here by hand.", ""]
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("written", os.path.relpath(OUT, ROOT), total)


if __name__ == "__main__":
    main()
