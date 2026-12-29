"""The fair's papers, plain black:  python make_papers.py     (needs reportlab, numpy, Liberation Sans)"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
import design
HERE = os.path.dirname(os.path.abspath(__file__)); F = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("LS", f"{F}/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("LSB", f"{F}/LiberationSans-Bold.ttf"))
W, H = A4; M = 42

class Page:
    def __init__(s, name, title, heading):
        s.c = canvas.Canvas(os.path.join(HERE, name), pagesize=A4, initialFontName="LS"); s.c.setTitle(title); s.y = H - M - 14; s.flow(heading, 16, True, after=6)
    def flow(s, t, size=10, bold=False, x=M, width=W - 2 * M, after=4):
        font = "LSB" if bold else "LS"
        for l in simpleSplit(t, font, size, width): s.c.setFont(font, size); s.c.drawString(x, s.y, l); s.y -= size * 1.3
        s.y -= after
    def one(s, t, size=11, after=6):
        s.c.setFont("LSB", size); s.c.drawString(M, s.y, t); s.y -= size * 1.3 + after
    def lines(s, n, gap=23):
        for _ in range(n): s.y -= gap; s.c.line(M, s.y + 6, W - M, s.y + 6)
        s.y -= 8
    def table(s, rows, widths, h=19, size=9.5):
        for k, row in enumerate(rows):
            x = M
            for t, w in zip(row, widths):
                s.c.rect(x, s.y - h, w, h); font = "LSB" if k == 0 else "LS"; assert s.c.stringWidth(t, font, size) <= w - 4, t; s.c.setFont(font, size); s.c.drawString(x + 3, s.y - h / 2 - size / 3, t); x += w
            s.y -= h
        s.y -= 12
    def next(s): assert s.y > 20, s.y; s.c.showPage(); s.y = H - M - 14
    def save(s): assert s.y > 20, s.y; s.c.showPage(); s.c.save()

def forecast():
    p = Page("1_question_and_forecast.pdf", "Question and forecast", "My question and my forecast  (write this BEFORE the first pull)")
    p.flow("Name: ____________________________      Date: ______________", 11, after=10)
    p.flow("Five anchors of card. Four have the SAME AREA under the salt (48 squares of 5 mm): A wide (60 x 20 mm), B middle (40 x 30), C deep (30 x 40), D waist (narrow, a wide band half way, narrow, 45 deep). H is the handle alone.", after=10)
    p.flow("My question, in my own words:", 11, True); p.lines(2)
    p.one("I think this anchor holds most (ring one):          A          B          C          D", after=12)
    p.one("For the same area, I think this counts more (ring one):          DEPTH          WIDTH", after=12)
    p.flow("Why I think so:", 11, True); p.lines(4)
    p.flow("When I will say my guess was WRONG (decided now, not later):", 11, True)
    for t in ("My anchor is wrong if another anchor's pull is larger than mine in 80 of 100 pairs or more.",
              "My depth-or-width guess is wrong if the other one wins between C and A in 80 of 100 pairs or more.",
              "In between, the answer is OPEN. Open is a real result and I will report it."): p.flow("-  " + t)
    p.y -= 4; p.flow("In my own words, what would surprise me:", 11, True); p.lines(2)
    p.flow("Signed: ______________________      An adult who saw this before the first pull: ______________________", 10)
    p.save()

def logbook():
    p = Page("2_logbook.pdf", "Logbook", "Logbook, evening 1   (one pull, one row, in pen)")
    for evening in (1, 2):
        if evening == 2: p.next(); p.flow("Logbook, evening 2   (one pull, one row, in pen)", 16, True, after=6)
        p.flow("Date: ____________   Box: salt ______ cm deep.   Each round: slips A B C D in a cup, draw one by one, do not put back.", after=8)
        rows = [("pull", "evening", "anchor", "grams (cup + water)", "note: anything odd")]
        n = (evening - 1) * 27
        for r in range(1, 7):
            for _ in range(4): n += 1; rows.append((str(n), str(evening), "", "", ""))
            if r % 2 == 0: n += 1; rows.append((str(n), str(evening), "H", "", "the handle alone"))
        p.table(rows, [38, 48, 52, 118, W - 2 * M - 256], h=23, size=10)
        p.flow("Never rub out. A bad pull stays in the book: cross it once, say why in the note, do it again underneath, with the same pull number. Read the scale after the pouring has stopped and the number stands still.", 9)
    p.save()

def risk():
    p = Page("3_risk_sheet.pdf", "Risk sheet", "Risk sheet: what could go wrong, and what I do")
    p.table([("what", "harm", "what I do"),
             ("table salt", "stings in eyes and cuts", "no blowing or throwing; cover a cut; wash hands"),
             ("salt on the floor", "slipping", "tray under the box; sweep it up at once"),
             ("used salt", "dirty food", "keep it in a labelled bag, never back to the kitchen"),
             ("scissors", "cut fingers", "cut away from my other hand; sit down"),
             ("drawing pin", "pricked finger", "push into scrap card, never towards my hand"),
             ("water", "wet floor, electricity", "towel and bowl under the cup; no plugs below"),
             ("kitchen scale", "water gets in", "dry the cup's outside before weighing"),
             ("glue", "skin, smell", "glue stick, window open")], [120, 130, W - 2 * M - 250], h=26)
    p.flow("No dry sand: its dust is bad to breathe. No heat, no chemicals, no animals, no other people as subjects.", after=14)
    p.flow("Anything more that my home or my school needs:", 11, True); p.lines(3)
    p.flow("Checked by an adult: ______________________      Date: ______________", 11)
    p.save()

def table():
    p = Page("4_table.pdf", "Table of results", "My results")
    p.flow("Your pulls are the measurement. Our calculated numbers are on page 7: open it last.", after=8)
    rows = [("anchor", "width", "depth", "my middle", "lowest", "highest")]
    for n, r in design.ANCHORS.items(): rows.append((n, f"{max(r) * 5} mm", f"{len(r) * 5} mm", "", "", ""))
    p.table(rows, [130, 70, 70, 90, 80, W - 2 * M - 440], h=22)
    p.y -= 8; p.flow("Counting pairs by hand", 12, True)
    p.flow("To compare anchor X with anchor Y: for each of X's 12 numbers count how many of Y's 12 numbers are smaller (an equal one counts half). Add the 12 counts. There are 144 pairs.")
    p.one("MORE THAN 115: X holds more.    LESS THAN 29: Y holds more.    In between: OPEN.", after=10)
    for t in ("my anchor against ____", "my anchor against ____", "my anchor against ____", "C against A"):
        p.flow(f"{t} :  counts ___ ___ ___ ___ ___ ___ ___ ___ ___ ___ ___ ___   sum ______", 10, after=8)
    p.one("My guess about the anchor:          HOLDS  /  WRONG  /  OPEN", after=8)
    p.one("My guess about depth or width:          HOLDS  /  WRONG  /  OPEN", after=8)
    p.save()

def cut():
    p = Page("5_anchors_to_cut.pdf", "Anchors, true size", "Cut these out   (print at 100 %: the handle is exactly 15 mm wide)")
    p.flow("Make TWO sets: the second set is for evening 2 (wet card goes soft). Glue on cereal card, cut, glue two more layers behind, tape one toothpick down each handle to 1 cm below the salt line. Prick the hole with a drawing pin.", after=4)
    c = p.c
    def anchor(x, top, name, rows):
        """x = the middle, top = the handle's top, mm from the page's bottom left"""
        salt = top - 46; pts = [(-7.5, 46), (7.5, 46), (7.5, 0)]
        right = [(n * 2.5, -5 * k) for k, n in enumerate(rows)]
        for hw, z in right: pts += [(hw, z), (hw, z - 5)]
        for hw, z in reversed(right): pts += [(-hw, z - 5), (-hw, z)]
        pts += [(-7.5, 0)]
        path = c.beginPath(); path.moveTo((x + pts[0][0]) * mm, (salt + pts[0][1]) * mm)
        for a, b in pts[1:]: path.lineTo((x + a) * mm, (salt + b) * mm)
        path.close(); c.setLineWidth(1); c.drawPath(path)
        c.circle(x * mm, (top - 12) * mm, 1.2 * mm); c.setDash(3, 2); c.line((x - 7.5) * mm, salt * mm, (x + 7.5) * mm, salt * mm); c.setDash()
        c.setFont("LSB", 9); c.drawCentredString(x * mm, (salt + 6) * mm, name.split()[0]); c.setFont("LS", 7); c.drawCentredString(x * mm, (salt + 1.5) * mm, "salt line")
    a = design.ANCHORS
    anchor(48, 250, "A wide", a["A wide"]); anchor(108, 250, "B middle", a["B middle"]); anchor(160, 250, "C deep", a["C deep"])
    anchor(60, 140, "D waist", a["D waist"]); anchor(125, 140, "H handle", a["H handle"])
    p.y = 50; p.flow("Check with a ruler before you cut: from the handle's top to its salt line is 46 mm.", 10, True); p.save()

def calculated():
    p = Page("7_calculated_open_after_the_forecast.pdf", "Calculated numbers", "STOP. Open only after your forecast is written and signed.")
    p.y -= 420
    p.flow("Our sum (Broms' sum for a short pile, table salt). Not a measurement and not the right answer.", after=8)
    rows = [("anchor", "width", "depth", "calculated")]
    for n, r in design.ANCHORS.items(): rows.append((n, f"{max(r) * 5} mm", f"{len(r) * 5} mm", f"{design.grams(r):.0f} g"))
    p.table(rows, [180, 100, 100, W - 2 * M - 380], h=22)
    p.flow(f"By the sum, depth counts more than width: C holds {design.grams(design.ANCHORS['C deep']) / design.grams(design.ANCHORS['A wide']):.1f} times as much as A, with the same area. D holds most. Your pulls may say otherwise: then report what you got.")
    p.save()

def own_words():
    p = Page("6_in_your_own_words.pdf", "In your own words", "What must be in YOUR words (and your handwriting or typing)")
    for t in ("Why this question matters to you.", "Your forecast and the reason for it, written before the first pull.", "What you did, as if telling a friend: not copied from these papers.",
              "Everything that went wrong or surprised you, with the pull numbers.", "What your two verdicts mean, and how sure you are. Say what 'open' means if you got it.",
              "Why your numbers differ from the calculated ones. Guessing is fine if you call it guessing.", "What you would change next time, and one new question."): p.flow("-  " + t, 11, after=8)
    p.y -= 8; p.flow("Say openly what you did not do yourself", 13, True)
    p.flow("The plan of this experiment, the calculated numbers, the two programs and these pages were prepared with an AI tool. Name it in your report as your fair asks, and name any adult who helped. Read your fair's rules about AI and adult help BEFORE you start: some fairs require a form, some limit what may be used.", 11, after=8)
    p.flow("You should be able to explain every step without this paper: why lots are drawn, why the handle is pulled alone, why the salt is stirred and tapped, what a middle value is, and how you counted the pairs.", 11)
    p.save()

if __name__ == "__main__": forecast(); logbook(); risk(); table(); cut(); calculated(); own_words()
