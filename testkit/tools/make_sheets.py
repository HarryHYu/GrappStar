#!/usr/bin/env python3
"""Builds everything that is made from protocols/*.md, schema.json, tools/enter_*.* and the predictions in analyse.py:

    protocols/T0..T9.pdf      front: what to do, back: the table to fill in with a pen
    protocols/ALL_SHEETS.pdf  the same in one file, in the order in which the tests are done
    protocols/sketches/*.svg  the sketches for the Markdown pages
    templates/*.csv           empty tables, one for each test, and COLUMNS.md that explains every column
    enter.html                the page for the phone, one file: columns, predictions, sketches and words inside
    the table at the end of every protocols/*.md (below the mark "table to fill in")

    kedge/.venv/bin/python testkit/tools/make_sheets.py            (needs reportlab)
    python3 testkit/tools/make_sheets.py --no-pdf                  (standard library only)

Edit the words in protocols/*.md, the columns in schema.json, the paper tables below. Never edit the files listed above.
"""
import ast
import csv
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sketches  # noqa: E402

ORDER = ["T0", "T8", "T7", "T9", "T1", "T2", "T3", "T6", "T4", "T5"]      # by need, see README.md
MARK = "<!-- below: made by tools/make_sheets.py, do not edit -->"
YN = "yes / no"


def schema():
    return json.load(open(os.path.join(KIT, "schema.json"), encoding="utf-8"))


# ------------------------------------------------------------------------------------------------ the paper tables
def mixed_positions():
    """30 lines of T3: six positions, five times each, every block of six in its own order. Drawn once by lot (fixed number)."""
    names = ["1 belly", "2 leaning left", "3 left side", "4 right side", "5 back", "6 back, nose down"]
    r, out = random.Random(20261223), []
    for _ in range(5):
        b = names[:]
        r.shuffle(b)
        out += b
    return out


def rows(n, k, first=None, **fixed):
    """n lines with k cells. first: list for the first cell. fixed: {"c3": text printed in cell 3 of every line}."""
    out = []
    for i in range(n):
        line = [""] * k
        line[0] = first[i] if first else str(i + 1)
        for c, t in fixed.items():
            line[int(c[1:])] = t
        out.append(line)
    return out


ENDED = "nose up / slid out flat / 120 cm / limit / broke / arms not down / never went in"
STICK_HEAD, TIPPED = ["No.", "Highest number (kg)", "What ended it (circle)", "Film, note"], "tipped over / limit"
SPRING_COLS = [f"Spring {s}: {w}" for s in (1, 2, 3) for w in ("up", "down", "up")]
SAMPLES = ["", "", "", ""]
PAPER = {
    "T0": dict(same=["Date", "Place", "Which scales (maker, largest load)", "Phone"], tables=[
        dict(title="A. The scales", head=["No.", "Scale", "True mass (kg)", "It shows (kg)", "No.", "Scale", "True mass (kg)", "It shows (kg)"],
             w=[9, 28, 27, 27, 9, 28, 27, 27], h=11,
             rows=[[str(i + 1), "kitchen" if i < 4 else "luggage", "", "", str(i + 9), "luggage", "", ""] for i in range(8)]),
        dict(title="B. The clock of the phone", head=["Drop", "Set on the phone (pictures a second)", "Lower edge at the start (cm)", "Mark (cm)", "Pictures from the mark to the floor", "Film"],
             w=[12, 38, 36, 20, 42, 34], h=12, rows=rows(5, 6, c2="100", c3="90")),
        dict(title="C. Mass (g)", head=["What", "1st time", "2nd time", "3rd time", "Note"], w=[52, 28, 28, 28, 46], h=14,
             rows=rows(3, 5, ["dart, ready to fly, no rope", "dummy", "plough to compare"]))]),
    "T1": dict(same=["Date", "Place", "Soil number (T7)", "Which soil", "Weather"], tables=[
        dict(title="A. One drill in your hand. Did it bite? Seconds? How deep in the end?", head=["Drill, push", "1", "2", "3", "4", "5", "What the tip did"],
             w=[30, 24, 24, 24, 24, 24, 32], h=20, lead=17,
             rows=rows(4, 7, ["45 degrees, 20 g", "45 degrees, 150 g", "45 degrees, 300 g", "20 degrees, 150 g"],
                       **{f"c{i}": YN + "\n......... s\n......... mm" for i in range(1, 6)})),
        dict(title="B. The whole dart. Pull in g, 0 = slack. Notes: on the other side, with the number", head=["No.", "Pull (g)", "Went in?", "Time (s)", "Deep (mm)", "Crept (mm)"] * 2,
             w=[9, 15, 20, 15, 16, 16] * 2, h=9, rows=[[str(i + 1), "", YN, "", "", "", str(i + 16), "", YN, "", "", ""] for i in range(15)])]),
    # back: sections that stand above the table, because you need them while you fill it in. wide: the safety rules take the whole width
    "T2": dict(back=("Two numbers from every film", "How many, and why", "Photos and film"), wide=True, same=["Date", "Place", "Soil number (T7)", "Which soil", "Anchor (dart / plough / scoop)", "Leg (on / off)", "Hook above ground (cm)", "Hook to anchor (cm)", "Limit (kg)"], tables=[
        dict(title="One line for each pull. Copy this page for each soil and each anchor.",
             head=["No.", "Drills deep (mm)", "Stick's tip sideways (mm)", "Number 1: highest before 5 cm (kg)", "Number 2: highest up to 120 cm (kg)", "What ended it (circle)", "Moved at the end (mm)", "Dart: came out by itself?", "Film, note"],
             w=[9, 14, 17, 20, 20, 50, 15, 17, 20], h=11.3, rows=rows(10, 9, c5=ENDED, c7=YN))]),
    "T9": dict(same=["Date", "Place", "Soil number (T7)", "Which soil", "Stick, thickness (mm)", "How deep (mm)"], tables=[
        dict(title="One line for each pull", head=STICK_HEAD, w=[9, 34, 44, 95], h=9.6, rows=rows(10, 4, c2=TIPPED)),
        dict(title="Second soil, or later the same day. Soil number: .........  Which soil: ............................", head=STICK_HEAD, w=[9, 34, 44, 95], h=9.6, rows=rows(10, 4, c2=TIPPED))]),
    "T3": dict(same=["Date", "Place", "Soil number (T7)", "Which soil", "Laid down / real shot"], tables=[
        dict(title="The order was drawn by lot. Keep it.", head=["No.", "Start position", "Upright?", "Moves", "Seconds", "Drilled in?", "Seconds", "Battery (V)", "Film, note"],
             w=[9, 36, 19, 14, 18, 19, 18, 18, 31], h=7.9, rows=[[str(i + 1), p, YN, "", "", YN, "", "", ""] for i, p in enumerate(mixed_positions())])]),
    "T4": dict(same=["Date", "Place", "Springs", "Rope on? (yes / no)", "Dummy or dart", "Rail (degrees)", "Middle of dummy above ground (cm)", "Wind"], tables=[
        dict(title="One line for each shot. Count every shot.", head=["Shot", "Distance to the first touch (cm)", "Beside the string (cm) right +, left -", "Nose first?", "Cracked or loose?", "Film, note"],
             w=[11, 36, 38, 22, 24, 51], h=17.6, rows=rows(12, 6, c3=YN, c4=YN))]),
    "T5": dict(same=["Date", "Place", "Springs", "Rope on? (yes / no)", "Dummy or dart", "Rail (degrees)", "Pictures a second"], tables=[
        dict(title="Number of the first picture in which the nose is past the mark", head=["Shot", "0 cm", "10 cm", "20 cm", "30 cm", "40 cm", "50 cm", "Film, note"],
             w=[11, 21, 21, 21, 21, 21, 21, 45], h=17.8, rows=rows(12, 8))]),
    "T6": dict(same=["Date", "Place", "Battery at start (V)", "Battery at end (V)", "Current, loose rope (A)", "Rope on the drum (m)"], tables=[
        dict(title="A. By hand crank: lifted 20 cm without a slip?", head=["Bottle (kg)", "1", "2", "3", "Note"], w=[30, 30, 30, 30, 62], h=7.6,
             rows=rows(4, 5, ["0.5", "1.0", "1.5", "2.0"], c1=YN, c2=YN, c3=YN)),
        dict(title="B. Speed: seconds for 1 m of rope", head=["Load wanted", "The scale shows (kg)", "1 (s)", "2 (s)", "3 (s)", "Rope on the drum (m)", "Note"], w=[34, 28, 21, 21, 21, 27, 30], h=7.6,
             rows=rows(5, 7, ["no box", "empty box", "about 1 kg", "about 2 kg", "about 3 kg"])),
        dict(title="C. Scale against current. In every box from the top: A = current, N = on the screen, kg = on the scale", head=["tow (N)", "", "1", "2", "3", "4", "5"], w=[17, 10, 31, 31, 31, 31, 31], h=7,
             rows=[[k if j == 0 else "", u, "", "", "", "", ""] for k in ("10", "15", "20", "25", "30", "35") for j, u in enumerate(("A", "N", "kg"))])]),
    "T7": dict(same=[], tables=[
        dict(title="One column for each soil and each day", head=["", "Sample 1", "Sample 2", "Sample 3", "Sample 4"], w=[74, 27, 27, 27, 27], h=10.7,
             rows=[[x] + SAMPLES for x in (
                 "Date and place", "Soil number, soil name", "Weather, days since rain",
                 "Jar: height after 1 minute, sand (mm)", "Jar: height after 2 hours, sand and silt (mm)", "Jar: height after 2 days, all (mm)",
                 "Tin: water that fills it (mL)", "Tin: empty (g)", "Tin with the wet soil (g)", "Tin with the dry soil (g)",
                 "Water = (wet - dry) / (dry - empty) x 100 (%)", "Density, wet = (wet - empty) / mL (g/mL)",
                 "Rod: thickness (mm)", "Rod with bottle: mass (g)", "Rod: tip above the ground (cm)",
                 "Rod: depth of drop 1 (mm)", "Rod: depth of drop 2 (mm)", "Rod: depth of drop 3 (mm)", "Rod: depth of drop 4 (mm)", "Rod: depth of drop 5 (mm)",
                 "Ribbon, longest (mm)", "Thumb test, letter")],
             after="Thumb test: **a** a fist goes in several cm. **b** the thumb goes in several cm, easily. **c** the thumb goes in several cm with a push. "
                   "**d** the thumb only makes a dent. **e** only the nail marks it. **f** not even the nail. **g** it runs through the fingers.")]),
    "T8": dict(same=["Date", "Place"], tables=[
        dict(title="Length from the outside of one hook to the outside of the other (mm)", head=["True mass (kg)"] + SPRING_COLS, w=[29] + [17] * 9, h=20,
             rows=[["nothing"] + [""] * 9] + [[""] + [""] * 9 for _ in range(6)] + [["nothing, at the end"] + [""] * 9],
             after="up: from light to heavy. down: from heavy to light, so start that column at the bottom."),
        dict(title="Hooks and wire of each spring, before and after", head=["Spring 1", "Spring 2", "Spring 3"], w=[60.7, 60.7, 60.6], h=48, rows=[["", "", ""]])]),
}
# which columns of schema.json have no place of their own on the paper (they go into the note, or the page fills them)
NOT_ON_PAPER = {"nr", "guess", "film", "note", "left_out", "why_left_out", "spoiled_when", "odd_ok", "row_id", "who", "entered", "asked", "changed"}


# ------------------------------------------------------------------------------------------------ the words
def read_md(path):
    t = open(path, encoding="utf-8").read().split(MARK)[0].rstrip() + "\n"
    d = dict(title=re.search(r"^# (.+)$", t, re.M).group(1), why=re.search(r"^\*\*Why:\*\* (.+)$", t, re.M).group(1),
             now=re.search(r"^\*\*Now\?\*\* (.+)$", t, re.M).group(1), sections={})
    for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", t, re.M | re.S):
        d["sections"][m.group(1)] = [x.strip() for x in m.group(2).strip().split("\n") if x.strip()]
    return t, d


def md_table(tid):
    p, out = PAPER[tid], ["## Table to fill in", ""]
    if p["same"]:
        out += ["Same for all lines: " + ", ".join(f"{s}: ______" for s in p["same"]) + ".", ""]
    cell = lambda s: s.replace("\n", " ").replace("|", "/")
    for t in p["tables"]:
        out += [f"**{t['title']}**", "", "| " + " | ".join(cell(h) or " " for h in t["head"]) + " |", "|" + "---|" * len(t["head"])]
        out += ["| " + " | ".join(cell(c) or " " for c in r) + " |" for r in t["rows"]] + [""]
        if t.get("after"):
            out += [t["after"], ""]
    out.append(f"Type the numbers into `enter.html`, or into a copy of `templates/{next(x['file'] for x in schema()['tests'] if x['id'] == tid)}.csv`.")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------ the PDF
def pdf_styles():
    from reportlab import rl_config as _rl
    _rl.invariant = 1    # no build time in the PDF: the same text makes the same file, so two branches do not clash
    from reportlab import rl_config
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    sets = [("/usr/share/fonts/truetype/liberation", ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")),
            ("/System/Library/Fonts/Supplemental", ("Arial.ttf", "Arial Bold.ttf")), ("/Library/Fonts", ("Arial.ttf", "Arial Bold.ttf")),
            ("C:/Windows/Fonts", ("arial.ttf", "arialbd.ttf"))]
    d, f = next(s for s in sets if all(os.path.exists(os.path.join(s[0], x)) for x in s[1]))
    for n, x in zip(("Sans", "Sans-Bold"), f):
        pdfmetrics.registerFont(TTFont(n, os.path.join(d, x)))
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold")
    rl_config.canvas_basefontname = "Sans"            # before reportlab.lib.styles and the tables are loaded: they copy it
    from reportlab.lib.styles import ParagraphStyle
    body = ParagraphStyle("body", fontName="Sans", bulletFontName="Sans", bulletFontSize=11, fontSize=11, leading=14.1, textColor=colors.black, spaceAfter=2.4)
    return dict(body=body, title=ParagraphStyle("t", parent=body, fontName="Sans-Bold", fontSize=18, leading=22, spaceAfter=4),
                h=ParagraphStyle("h", parent=body, fontName="Sans-Bold", fontSize=12, leading=15, spaceBefore=7, spaceAfter=2.5),
                item=ParagraphStyle("i", parent=body, leftIndent=11, firstLineIndent=0, bulletIndent=0),
                num=ParagraphStyle("n", parent=body, leftIndent=15, firstLineIndent=0, bulletIndent=0, spaceAfter=2.2),
                cell=ParagraphStyle("c", parent=body, fontSize=9, leading=10.8, spaceAfter=0),
                head=ParagraphStyle("hd", parent=body, fontName="Sans-Bold", fontSize=8.6, leading=10, spaceAfter=0))


def inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(\d) (?=(cm|m|mm|kg|g|N|A|V|s|mL|%|°C)\b|%)", "\\1\u00a0", s)      # no line break between a number and its unit
    return s.replace("`", "")


def section(d, name, st):
    from reportlab.platypus import Paragraph
    out = [Paragraph(name, st["h"])]
    for x in d["sections"][name]:
        m = re.match(r"(\d+)\. (.*)", x)
        out.append(Paragraph(inline(m.group(2)), st["num"], bulletText=m.group(1) + ".") if m else Paragraph(inline(x.lstrip("- ")), st["item"], bulletText="\u2022"))
    return out


def front(d, tid, st):
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
    sect = lambda name: section(d, name, st)
    flat = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]
    s = [Paragraph(inline(d["title"]), st["title"]), Paragraph("<b>Why:</b> " + inline(d["why"]), st["body"]), Spacer(1, 1.5 * mm)]
    now = Table([[Paragraph("<b>Can you do it now?</b> " + inline(d["now"]), st["body"])]], colWidths=[182 * mm])
    now.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, colors.black), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    p = PAPER[tid]
    top = Table([[sect("You need") + ([] if "wide" in p else sect("Safety")), sketches.flowable(tid)]], colWidths=[93 * mm, 89 * mm])
    top.setStyle(TableStyle(flat + [("LEFTPADDING", (1, 0), (1, 0), 3 * mm), ("TOPPADDING", (1, 0), (1, 0), 4 * mm)]))
    low = Table([[sect("What spoils it"), sect("Stop when")] if "back" in p else [sect("How many, and why") + sect("Photos and film"), sect("What spoils it") + sect("Stop when")]], colWidths=[93 * mm, 89 * mm], hAlign="LEFT")
    low.setStyle(TableStyle(flat + [("RIGHTPADDING", (0, 0), (0, 0), 5 * mm), ("TOPPADDING", (0, 0), (-1, -1), 7)]))
    return s + [now, Spacer(1, 1.5 * mm), top] + (sect("Safety") if "wide" in p else []) + sect("Do it") + [low]


def back(d, tid, st):
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
    p = PAPER[tid]
    out = [Paragraph(inline(d["title"]), st["title"])]
    if p["same"]:
        n = 3 if len(p["same"]) > 5 else len(p["same"])
        cells = p["same"] + [""] * (-len(p["same"]) % n)
        t = Table([[Paragraph(c, st["cell"]) for c in cells[i:i + n]] for i in range(0, len(cells), n)], colWidths=[182 * mm / n] * n,
                  rowHeights=[10.5 * mm] * (len(cells) // n))
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("LEFTPADDING", (0, 0), (-1, -1), 3)]))
        out += [t, Spacer(1, 1 * mm)]
    for name in p.get("back", ()):
        out += section(d, name, st)
    for t in p["tables"]:
        cell = st["cell"].clone("lead", leading=t["lead"]) if "lead" in t else st["cell"]             # lines to write on stand further apart
        br = lambda c: Paragraph(inline(c).replace("\n", "<br/>"), cell if "\n" in c else st["cell"])
        data = [[Paragraph(inline(h), st["head"]) for h in t["head"]]] + [[br(c) for c in r] for r in t["rows"]]
        tab = Table(data, colWidths=[w * mm for w in t["w"]], rowHeights=[None] + [t["h"] * mm] * len(t["rows"]), repeatRows=1)
        tab.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]))
        out += [Paragraph(inline(t["title"]), st["h"]), tab]
        if t.get("after"):
            out += [Spacer(1, 1.5 * mm), Paragraph(inline(t["after"]), st["cell"])]
    return out


def build_pdf(docs, path, title, st):
    """docs: list of (tid, parsed). Every test gets exactly two pages, or this stops."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import Frame
    from reportlab.pdfgen.canvas import Canvas
    c = Canvas(path, pagesize=A4, invariant=1, initialFontName="Sans")
    c.setTitle(title)
    c.setAuthor("")
    c.setSubject("")
    for tid, d in docs:
        for side, story in (("front: what to do", front(d, tid, st)), ("back: the table", back(d, tid, st))):
            low, high = (10, 280) if tid in ("T1", "T9") else (12, 275)          # these two carry the most words
            f = Frame(14 * mm, low * mm, 182 * mm, high * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
            f.addFromList(story, c)
            if story:
                raise SystemExit(f"{tid} {side}: does not fit on one page, {len(story)} blocks left. Shorten the words or lower a row height.")
            c.setFont("Sans", 7.6)
            c.drawString(14 * mm, 7 * mm, f"{tid}, {side}" + (". What \u201cthe model says\u201d is worked out, not measured." if side[0] == "f" else ". Write every try, also the bad ones."))
            c.drawRightString(196 * mm, 7 * mm, f"free on this page: {f._y / mm - low:.0f} mm" if os.environ.get("SHOW_FREE") else "GrappStar test kit")
            c.showPage()
    c.save()


# ------------------------------------------------------------------------------------------------ templates and page
def templates(sc):
    d = os.path.join(KIT, "templates")
    os.makedirs(d, exist_ok=True)
    doc = ["# What the columns mean", "", "Made from `schema.json`. One line for each try. Point or comma both work. Leave a cell empty when you do not know it.",
           "Words like `slid` have to be typed as they stand here.", ""]
    for t in sc["tests"]:
        names = [c["name"] for c in t["columns"]]
        if t["parts"]:
            names = ["part"] + names
        with open(os.path.join(d, t["file"] + ".csv"), "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerow(names)
        doc += [f"## {t['id']} {t['title']}: `{t['file']}.csv`", "", "| Column | What | Unit | Allowed |", "|---|---|---|---|"]
        if t["parts"]:
            doc.append("| `part` | Which part of the test | | " + ", ".join(f"`{a}` {b.lower() if not b.startswith('A ') else b}" for a, b in t["parts"]) + " |")
        for c in t["columns"]:
            if c["type"] == "hidden":
                what, ok = ((c["label"] + ", the page writes this by itself") if c["label"] else "the page writes this by itself", "leave empty")
            else:
                what = c["label"] + (f" (only for {', '.join(c['parts'])})" if c.get("parts") else "")
                ok = ", ".join(f"`{a}`" + (f" {b}" if a != b else "") for a, b in c["choices"]) if c["type"] == "pick" else \
                    "2026-12-28" if c["type"] == "date" else f"{c['min']:g} to {c['max']:g}" if "min" in c else "words"
            doc.append(f"| `{c['name']}`{' *' if c.get('required') else ''} | {what} | {c['unit']} | {ok} |")
        doc.append("")
    doc.append("A star means: this cell has to be filled.")
    open(os.path.join(d, "COLUMNS.md"), "w", encoding="utf-8").write("\n".join(doc) + "\n")


def predictions():
    """What the models say, read out of analyse.py without running it, so that phone and laptop can never promise different things."""
    want = {"G", "MODEL", "R_CORE", "R_FULL", "LINE_MM2", "SOIL", "WRONG", "STICK_WRONG", "BITE", "FIRST_MM", "CLEAR", "SMALL"}
    out, tree = {}, ast.parse(open(os.path.join(KIT, "analyse.py"), encoding="utf-8").read())
    for a in (n for n in tree.body if isinstance(n, ast.Assign)):
        names = [x.id for x in (a.targets[0].elts if isinstance(a.targets[0], ast.Tuple) else a.targets)]
        if want & set(names):
            v = eval(compile(ast.Expression(a.value), "analyse.py", "eval"), {"__builtins__": {}, "dict": dict})
            out.update({k: x for k, x in zip(names, v if len(names) > 1 else [v]) if k in want})
    assert set(out) == want, want - set(out)
    out["BITE"] = {f"{a}|{b}": v for (a, b), v in out["BITE"].items()}
    out["T3_ORDER"] = [p[0] for p in mixed_positions()]
    return out


def enter_html(sc):
    """enter.html: one file without any request to the outside. The frame and the look stand in enter_page.html, the sums in enter_sums.js,
    the steps and questions in enter_words.js, the screens in enter_app.js. The list of columns, the predictions, the sketches and the words of
    the sheets come from schema.json, analyse.py, sketches.py and protocols/*.md."""
    js = lambda v: json.dumps(v, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")
    src = lambda n: open(os.path.join(HERE, n), encoding="utf-8").read().rstrip("\n")
    page = src("enter_page.html") + "\n"
    big = [t for t in sc["tests"] if "sheet" not in t]                               # the small tests (S1, S2, ...) have their paper elsewhere
    words = {t["id"]: read_md(os.path.join(KIT, "protocols", t["file"] + ".md"))[0] for t in big}
    for mark, text in (("/*SCHEMA*/null", js(sc)), ("/*PREDICTIONS*/null", js(predictions())), ("/*SKETCHES*/null", js({t["id"]: sketches.svg(t["id"]) for t in big})),
                       ("/*WORDS*/null", js(words)), ("/*SUMS*/", src("enter_sums.js")), ("/*GUIDE*/", src("enter_words.js")), ("/*APP*/", src("enter_app.js"))):
        assert page.count(mark) == 1, mark
        page = page.replace(mark, text)
    assert page.count("<!--COPY NOTE-->") == 1
    return page.replace("<!--COPY NOTE-->", copy_note())


def copy_note():
    """the sentence for a copy that shows up but does not work (file preview of a phone). One text for all pages: scripts/copy_note.html"""
    f = os.path.join(KIT, "..", "scripts", "copy_note.html")
    if os.path.isfile(f):
        return open(f, encoding="utf-8").read().strip()
    m = re.search(r'<p id="copy_note".*?</script>', open(os.path.join(KIT, "enter.html"), encoding="utf-8").read(), re.S)   # only the test kit is here
    assert m, "no scripts/copy_note.html and none in enter.html"
    return m.group(0)


def enter_page(sc):
    open(os.path.join(KIT, "enter.html"), "w", encoding="utf-8").write(enter_html(sc))


def main():
    sc = schema()
    prot = os.path.join(KIT, "protocols")
    os.makedirs(os.path.join(prot, "sketches"), exist_ok=True)
    docs, big = {}, [t for t in sc["tests"] if "sheet" not in t]
    for t in big:
        path = os.path.join(prot, t["file"] + ".md")
        words, d = read_md(path)
        open(path, "w", encoding="utf-8").write(words + "\n" + MARK + "\n\n" + md_table(t["id"]))
        open(os.path.join(prot, "sketches", t["id"] + ".svg"), "w", encoding="utf-8").write(sketches.svg(t["id"]))
        docs[t["id"]] = d
    templates(sc)
    enter_page(sc)
    if "--no-pdf" not in sys.argv:
        st = pdf_styles()
        for t in big:
            build_pdf([(t["id"], docs[t["id"]])], os.path.join(prot, t["file"] + ".pdf"), docs[t["id"]]["title"], st)
        build_pdf([(i, docs[i]) for i in ORDER], os.path.join(prot, "ALL_SHEETS.pdf"), "GrappStar test kit, all sheets", st)
    print("done")


if __name__ == "__main__":
    main()
