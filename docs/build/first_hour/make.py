#!/usr/bin/env python3
"""THE FIRST HOUR AT HOME: FIRST_HOUR_A4.pdf (one page) and FIRST_HOUR_PHONE.pdf (the same, as phone pages).   python docs/build/first_hour/make.py
Needs playwright with chromium. It stops when a named file is missing or a step has more than 12 words. Pictures: the ones the project has already."""
import base64, os, re
from playwright.sync_api import sync_playwright

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../..")
FILES = {"Print_these_next.zip": "docs/next_version/faster_print/Print_these_next.zip", "0_OUR_GUESSES_sign_before_the_first_test.pdf": "docs/student/0_OUR_GUESSES_sign_before_the_first_test.pdf",
         "03_Small_tests_card_read_before_you_pull.pdf": "docs/student/1_NOW_the_first_three_days/03_Small_tests_card_read_before_you_pull.pdf",
         "05_Does_one_drill_bite.pdf": "docs/student/1_NOW_the_first_three_days/05_Does_one_drill_bite.pdf"}
PIC = {"dart": "docs/build/dart_one_evening/img/f_table.png", "five": "docs/build/today/five_things.svg", "print": "docs/build/first_hour/img/print_after_one_hour.png", "done": "docs/build/first_hour/img/print_at_the_end.png", "sign": "docs/build/first_hour/img/guesses_sheet.png", "bite": "docs/build/today/bite.png"}
# title, picture, steps (at most 12 words each; {name} is a file of FILES), folder line
PARTS = [
    ("1. Put on the table", "dart", ["The plastic dart pieces, with its two drills.", "Computer with Bambu Studio, printer, roll of PLA.", "Phone, kitchen scale, ruler, cardboard, white paper, pen.",
        "Glasses and one garden glove.", "Ring bearing, two screws, two brass inserts.", "Small computer board and motor driver.", "Something missing? Buy nothing. Write which."], ""),
    ("2. Start the print (10 minutes)", "done", ["Unzip {Print_these_next.zip}.", "Open 01a_garden_first_three.3mf as a project.", "PLA. Change nothing. Slice, then print.",
        "It takes 2 h 52. Somebody stays home, awake.", "After 7 in the evening? Print 02_small_screw_and_key.3mf instead."], "Zip: docs/next_version/faster_print. The picture: the finished print."),
    ("3a. While it prints: sign", "sign", ["Open {0_OUR_GUESSES_sign_before_the_first_test.pdf}.", "Sign it before any test. Three minutes."], "Folder: docs/student."),
    ("3b. While it prints: one photo", "five", ["Lay the five things and ruler on white paper.", "Phone straight above, 40 cm. One photo."], ""),
    ("3c. While it prints: one drill", "bite", ["First read {03_Small_tests_card_read_before_you_pull.pdf}.", "Then open {05_Does_one_drill_bite.pdf}. 20 minutes.", "An adult shows the spot, or use a bucket.",
        "Glasses on. Glove on the other hand.", "Two dents: turn right. One dent: turn left.", "Push gently, never over 1 kg. Stop at 5 cm.", "Film it. No adult, rain or 35 degrees? Tomorrow."], "Folder: docs/student/1_NOW_the_first_three_days."),
    ("4. True after one hour", "print", ["\u2610 The printer runs. Three pieces stand, none fell.", "\u2610 Guesses signed.", "\u2610 Photo sent in the chat.", "\u2610 Drill filmed, or you wrote why not.", "\u2610 An adult asked for cable plans at byda.com.au.", "\u2610 No battery, spring or soldering today."], "The picture: the print after one hour."),
]


def data(k):
    f = os.path.join(R, PIC[k]); t = "svg+xml" if f.endswith(".svg") else "png"
    return f"data:image/{t};base64," + base64.b64encode(open(f, "rb").read()).decode()


def check():
    for f in FILES.values(): assert os.path.exists(os.path.join(R, f)), f
    import zipfile
    names = [n.split("/")[-1] for n in zipfile.ZipFile(os.path.join(R, FILES["Print_these_next.zip"])).namelist()]
    for _, _, steps, _ in PARTS:
        for s in steps:
            assert len(s.replace("\u2610 ", "").split()) <= 12, s
            for n in re.findall(r"\S+\.3mf", s): assert n in names, n
            for n in re.findall(r"\{(.+?)\}", s): assert n in FILES, n


def part(p, phone):
    title, pic, steps, small = p
    li = "".join(f"<li>{re.sub(r'[{](.+?)[}]', lambda m: '<b class=f>' + m[1] + '</b>', re.sub(r'(\S+\.3mf)', r'<b class=f>\1</b>', s))}</li>" for s in steps)
    im = f"<img class='{pic}' src='{data(pic)}'>" if pic else ""
    return f"<section><h2>{title}</h2>{im}<ul>{li}</ul>{f'<p>{small}</p>' if small else ''}</section>"


def html(phone):
    css = "*{box-sizing:border-box}body{margin:0;font-family:'Liberation Sans',Arial,sans-serif;color:#000}h1{margin:0 0 2mm}h2{margin:0 0 1.5mm}ul{list-style:none;margin:0;padding:0}li{margin:0 0 1mm}p{margin:1mm 0 0;color:#444}.f{overflow-wrap:anywhere}img{display:block;margin:0 auto 1.5mm;max-width:100%;object-fit:contain}"
    if phone:
        css += "@page{size:100mm 190mm;margin:5mm}body{font-size:14.5pt;line-height:1.25}h1{font-size:20pt}h2{font-size:17pt;border-bottom:2pt solid #000}li{margin-bottom:2.4mm}p{font-size:11pt}section{break-after:page}section:last-child{break-after:auto}img{max-height:62mm}img.bite{max-height:40mm}img.sign{max-height:90mm;border:.8pt solid #000}section:nth-child(5){font-size:13pt}section:nth-child(5) li{margin-bottom:1.4mm}"
        body = "".join(part(p, True) if i else part(p, True).replace("<section>", "<section><h1>The first hour at home</h1>", 1) for i, p in enumerate(PARTS))
    else:
        css += "@page{size:A4;margin:8mm 9mm}body{font-size:9.6pt;line-height:1.22}h1{font-size:19pt}h2{font-size:11.5pt;border-bottom:1.2pt solid #000}p{font-size:8pt}.g{display:grid;grid-template-columns:1fr 1fr;gap:3mm 7mm}img{height:36mm}img.dart{height:30mm}img.done{height:40mm}img.sign{height:46mm;border:.5pt solid #000}img.print{height:32mm}img.five{height:42mm}img.bite{height:42mm}"
        body = "<h1>The first hour at home</h1><div class=g>" + "".join(part(PARTS[i], False) for i in (0, 1, 2, 3, 4, 5)) + "</div>"
    return f"<!doctype html><meta charset=utf-8><style>{css}</style>{body}"


if __name__ == "__main__":
    check()
    with sync_playwright() as pw:
        b = pw.chromium.launch(); p = b.new_page()
        for phone, name in ((False, "FIRST_HOUR_A4.pdf"), (True, "FIRST_HOUR_PHONE.pdf")):
            p.set_content(html(phone), wait_until="load"); p.pdf(path=f"{H}/{name}", prefer_css_page_size=True, print_background=True)
        b.close()
    print("made")
