"""The pages for paper. Indoors the anchors go into table salt (or rice), never dry sand.   python sheet.py     (needs reportlab, pillow, Liberation Sans; run pictures.py first)
classroom_sheet.pdf, how_it_goes_together.pdf, draw_your_own_card.pdf, teacher_answers.pdf,
lesson_45_minutes.pdf (teacher; page 4 is the card rover's cutting sheet), lesson_student_page.pdf"""
import io, os
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
import no_printer
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__)); F = "/usr/share/fonts/truetype/liberation"
pdfmetrics.registerFont(TTFont("LS", f"{F}/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("LSB", f"{F}/LiberationSans-Bold.ttf"))
W, H = A4; M = 40

def new(name, title, size=A4):
    c = canvas.Canvas(os.path.join(HERE, name), pagesize=size, initialFontName="LS"); c.setTitle(title); return c
def put(c, x, y, t, size=10, bold=False, width=W - 2 * M, centre=False):
    font = "LSB" if bold else "LS"; assert c.stringWidth(t, font, size) <= width + 0.5, t
    c.setFont(font, size); (c.drawCentredString if centre else c.drawString)(x, y, t)
def picture(c, name, x, y, w, h, crop=None):
    im = Image.open(os.path.join(HERE, "pictures", name + ".webp")).convert("RGB")
    if crop: im = im.crop(crop)
    b = io.BytesIO(); im.save(b, "JPEG", quality=90); b.seek(0); c.drawImage(ImageReader(b), x, y, w, h, preserveAspectRatio=True, anchor="c")

def table_sheet():
    c = new("classroom_sheet.pdf", "Which anchor holds most?")
    y = [H - M - 16]
    def text(t, size=10, bold=False, gap=13.4): put(c, M, y[0], t, size, bold); y[0] -= gap
    def head(t): y[0] -= 5; text(t, 12, True, 16)
    text("Which anchor holds most?  3 anchors, 3 tries each", 17, True, 19)
    text("A stuck rover throws an anchor and pulls itself out. Which shape should it throw?")
    text("45 minutes: guess 5, get ready 5, nine tries 20, the class together 10, tidy up 5.", gap=8)
    ph = 105; y[0] -= ph; picture(c, "anchors", M, y[0], W - 2 * M, ph, (0, 100, 1225, 900)); y[0] -= 12
    head("You need")
    text("A box about 10 cm deep with 6 cm of table salt (or rice; no dry sand indoors) · a spoon · a ruler · tape · 1 toothpick")
    text("40 cm of thread · a paper cup · a bottle of water · a kitchen scale · the flat plate, the screw and the round peg.")
    head("Who does what")
    text("Filler: stirs and taps.  Pusher: sets the anchor.  Pourer: pours.  Writer: weighs and writes. (Three: Writer pours too.)")
    head("Before you start: everybody writes a guess")
    text("Which anchor holds most?  ____________________      Why?  ____________________________________")
    head("Once: get ready")
    for t in ("1.  Tape a flag round each anchor: its LOWER edge on the third ring from the knob. (Plate: a strip across.)",
              "2.  Box at the edge of the table. Thread through the hole under the knob, over the rim of the box, down to the cup.",
              "3.  The cup hangs free below the table edge. It must not touch anything."):
        text(t)
    head("Every try, the same way (about 2 minutes)")
    for t in ("A.  SAME FILLING: stir the salt with the spoon, pull the ruler flat over it, tap the box on the table 10 times.",
              "B.  SAME DEPTH: push the anchor straight down until the tape flag just touches the salt. Flat side to the pull.",
              "C.  SAME STOP: stand the toothpick in the salt one finger in front of the knob, on the side of the thread.",
              "D.  SAME SPEED: pour water into the cup as a thin thread of water. Stop when the knob touches the toothpick.",
              "E.  Weigh the cup with its water. Write the grams. Empty the cup."):
        text(t)
    text("Take the anchors in turn: plate, screw, peg, then again. Do not do one anchor three times in a row.", gap=8)
    cols = [M, M + 120, M + 200, M + 280, M + 360, W - M]
    y[0] -= 2
    for row in (("grams it held", "try 1", "try 2", "try 3", "middle one"), ("flat plate", "", "", "", ""), ("screw", "", "", "", ""), ("round peg", "", "", "", "")):
        for x, t in zip(cols, row): put(c, x + 4, y[0] - 13, t, 10, row[0] == "grams it held", 90)
        for x0, x1 in zip(cols, cols[1:]): c.rect(x0, y[0] - 18, x1 - x0, 19, stroke=1, fill=0)
        y[0] -= 19
    y[0] -= 14
    text("Middle one: put your three numbers in order and take the one in the middle. Our group's winner: ______________", gap=13)
    head("The class: how many groups had each winner?")
    text("flat plate ______     screw ______     round peg ______          Was your guess right?  ______")
    head("Why? Which side of each anchor faces the pull, and how wide is it?")
    for _ in range(2): y[0] -= 6; c.line(M, y[0], W - M, y[0]); y[0] -= 10
    assert y[0] > M - 20, y[0]
    c.showPage(); c.save()

def click(c, x0, y0):
    """the click, cut open and drawn 14 times as big: radii and places as in make.py"""
    S = 9.0
    def shape(pts, grey, ox, oy):
        p = c.beginPath(); p.moveTo(ox + pts[0][0] * S, oy + pts[0][1] * S)
        for a, r in pts[1:]: p.lineTo(ox + a * S, oy + r * S)
        p.close(); c.setFillColorRGB(*grey); c.setStrokeColorRGB(0.1, 0.1, 0.1); c.drawPath(p, fill=1, stroke=1)
    wall = [(0, 2.65), (0.9, 2.65), (0.9, 2.95), (2.8, 2.95), (2.8, 2.65), (4.0, 2.65), (4.0, 4.0), (0, 4.0)]
    half = [(-2.6, 0), (-2.6, 3.5), (0, 3.5), (0, 2.6), (1.0, 2.6), (1.8, 2.85), (2.6, 2.6), (3.6, 2.6), (3.6, 0)]
    peg = half + [(a, -r) for a, r in reversed(half)]
    for oy, shift, word, note in ((y0 + 150, -1.25, "1. Squeeze.", ("The ridge is", "wider than", "the hole.")), (y0 + 58, 0.0, "2. CLICK.", ("The ridge sits", "in the groove."))):
        ox = x0 + 96
        for s in (1, -1): shape([(a, s * r) for a, r in wall], (0.45, 0.60, 0.90), ox, oy)
        shape([(a + shift, r) for a, r in peg], (0.98, 0.72, 0.30), ox, oy)
        c.setFillColorRGB(0, 0, 0)
        put(c, x0 + 163, oy + 12, word, 11.5, True, 92)
        for i, t in enumerate(note): put(c, x0 + 163, oy - 3 - 11 * i, t, 8.5, False, 92)
    c.setStrokeColorRGB(0.85, 0.1, 0.1); c.setLineWidth(2); c.line(x0 + 22, y0 + 150, x0 + 46, y0 + 150); c.line(x0 + 40, y0 + 155, x0 + 47, y0 + 150); c.line(x0 + 40, y0 + 145, x0 + 47, y0 + 150); c.setLineWidth(1); c.setStrokeColorRGB(0, 0, 0)
    put(c, x0 + 8, y0 + 8, "Cut open, about 3 times as big as it is. Orange: the bar. Blue: the plate.", 7.5, False, 245)

def together():
    c = new("how_it_goes_together.pdf", "How it goes together")
    put(c, M, H - M - 16, "How it goes together", 20, True)
    put(c, M, H - M - 32, "Nine printed parts, no screws, no glue. Five pictures. Listen for the click.", 10)
    cw, ch = (W - 2 * M - 12) / 2, 228
    cells = [("step_1", "1.  Catch onto its bar. Either way round is right."), ("step_2", "2.  Other side on. Press at both ends until CLICK."), None,
             ("step_3", "3.  Swing the catch forward. Winch in, wheel outside."), ("step_4", "4.  Catch back on the teeth. Wheels up until CLICK."), ("step_5", "5.  Thread through the drum, over a bar. Done.")]
    for i, cell in enumerate(cells):
        x = M + (i % 2) * (cw + 12); top = H - M - 46 - (i // 2) * (ch + 6); y = top - ch
        c.setStrokeColorRGB(0.7, 0.7, 0.7); c.roundRect(x, y, cw, ch, 6); c.setStrokeColorRGB(0, 0, 0)
        if cell is None:
            put(c, x + 8, top - 16, "The click, big", 11, True, cw - 16); click(c, x, y); continue
        put(c, x + 7, top - 16, cell[1], 9.3, True, cw - 10)
        picture(c, cell[0], x + 3, y + 3, cw - 6, ch - 26)
    c.showPage(); c.save()

def card():
    c = new("draw_your_own_card.pdf", "Draw your own anchor", landscape(A4))
    pw = landscape(A4)[0] / 2
    for k in (0, 1):
        x0 = k * pw; cx = x0 + pw / 2; top = landscape(A4)[1] - 30
        put(c, x0 + 28, top, "Draw your own anchor", 18, True, pw - 56)
        put(c, x0 + 28, top - 16, "Name of the anchor: ______________________", 10, False, pw - 56)
        for i, t in enumerate(("Draw it below in real size. The knob and the ring marks are ready.",
                               "Thick enough: nothing thinner than 5 mm. It ends in a point.",
                               "It prints standing on the knob: going down the page, nothing may",
                               "stick out flatter than the slope of a roof (45 degrees).")):
            put(c, x0 + 28, top - 34 - i * 12.5, t, 9.5, False, pw - 56)
        y = top - 100                                            # the knob's push face
        def Y(z): return y - z * mm
        c.setFillColorRGB(0.82, 0.82, 0.82)
        p = c.beginPath(); pts = [(-18, 0), (18, 0), (18, 4), (7, 9), (7, 16), (5, 19), (-5, 19), (-7, 16), (-7, 9), (-18, 4)]
        p.moveTo(cx + pts[0][0] * mm, Y(pts[0][1]))
        for a, z in pts[1:]: p.lineTo(cx + a * mm, Y(z))
        p.close(); c.drawPath(p, fill=1); c.setFillColorRGB(1, 1, 1); c.circle(cx, Y(12), 1.8 * mm, fill=1); c.setFillColorRGB(0, 0, 0)
        c.setStrokeColorRGB(0.8, 0.8, 0.8); c.setLineWidth(0.3)
        for g in range(-35, 36, 5): c.line(cx + g * mm, Y(19), cx + g * mm, Y(91))
        for z in range(21, 92, 5): c.line(cx - 35 * mm, Y(z), cx + 35 * mm, Y(z))
        c.setStrokeColorRGB(0.2, 0.2, 0.2); c.setLineWidth(0.8); c.setDash(4, 3)
        for r in range(1, 7):
            z = 16 + r * 10; c.line(cx - 39 * mm, Y(z), cx + 35 * mm, Y(z)); put(c, cx + 36 * mm, Y(z) - 3, f"ring {r}", 8, False, 40)
        c.line(cx - 39 * mm, Y(91), cx + 39 * mm, Y(91)); c.setDash()
        put(c, cx, Y(91) - 11, "tip: 75 mm below the knob", 8, False, pw - 56, True)
        put(c, x0 + 28, 50, "My guess: it holds ______ coins, because ______________________", 10, False, pw - 56)
        put(c, x0 + 28, 34, "It held ______ coins.   Then type it into draw_your_own.scad (openscad.org).", 10, False, pw - 56)
    c.setDash(2, 4); c.setStrokeColorRGB(0.6, 0.6, 0.6); c.line(pw, 10, pw, landscape(A4)[1] - 10); c.showPage(); c.save()

def teacher():
    c = new("teacher_answers.pdf", "For the teacher")
    y = [H - M - 14]
    def text(t, size=9.5, bold=False, gap=12.2): put(c, M, y[0], t, size, bold); y[0] -= gap
    text("For the teacher: what we expect. Do not hand this page out.", 14, True, 17)
    text("Every number is by our sums. Nothing is tested yet. Real values may well be half or double.", 9.5, False, 15)
    text("Lesson 1, the group sheet: three anchors, pushed to the third ring (45 mm in table salt)", 10.5, True, 14)
    for t in ("Flat plate about 85 g, screw about 40 g, round peg about 25 g (cup and water together). Rice: about two thirds.",
              "All three go equally deep, so here the face that meets the salt decides: the plate wins."):
        text(t)
    y[0] -= 3; text("Lesson 2: HIGH line first, then LOW line (the same order on every page)", 10.5, True, 14)
    for t in ("High first because it needs about 6 coins: a quick success that teaches the paper strip. Low needs more than 30.",
              "Weigh your rover: at 70 g the back lifts at about 33 g on the high line and 205 g on the low line (other weights:",
              "lesson_45, page 2). The anchor (85 g) comes between. Why: the rover's weight, 34 mm behind the front axle, holds it",
              "down; it turns about that axle. The high line passes 72 mm from it, the low line 12 mm: a much shorter lever."):
        text(t)
    y[0] -= 3; text("Lesson 3, the contest", 10.5, True, 14)
    text("Its answers are on contest_teacher.pdf only. Say nothing about shapes or depth before the groups have drawn.")
    y[0] -= 3; text("If something is different", 10.5, True, 14)
    for t in ("Salt packed hard gives more, loose salt less; the order should stay. A crooked anchor counts for nothing: repeat.",
              "Before class, check each printed part for cracks: a broken-off thin piece could be a small part."):
        text(t)
    assert y[0] > H / 2 - 20, y[0]
    c.showPage(); c.save()

def start_here():
    c = new("start_here.pdf", "Start here")
    y = flow(c, H - M - 16, "Start here: three lessons, 45 minutes each, 30 students", 16, True, after=4)
    y = flow(c, y, "Students of 12 and older. No class has tried these and no part has been printed: all numbers are by our sums.", after=8)
    y = boxes(c, y, [("lesson, in this order", "copy for the class", "for you"),
                     ("1. Which anchor holds most?", "classroom_sheet, 8", "teacher_answers"),
                     ("2. Where to pull from?", "lesson_student_page, 8", "lesson_45_minutes"),
                     ("3. The anchor contest", "contest_sheet p.1, 8; p.2 once, big", "contest_teacher")], [170, 195, 150], 9.5, 20)
    y = flow(c, y - 14, "Groups", 12, True, after=3)
    y = flow(c, y, "30 students = 8 groups: six of four and two of three. In a group of three the Writer takes a second job.", after=6)
    y = flow(c, y, "Buy or collect (for 8 groups)", 12, True, after=3)
    for t in ("About 15 kg of table salt (or rice) and 8 boxes about 20 x 12 cm and 10 cm deep, each filled 6 cm. 1 spare box. 8 trays.",
              "8 spoons, 8 rulers, 8 paper cups and 8 spare, 8 bottles of water, tape, toothpicks, 8 threads of 1 m cut beforehand.",
              "At least 2 kitchen scales: one for four groups. Lesson 2 also: 250 coins or washers of one kind, 16 matchboxes.",
              "Lesson 3: cereal card, 8 glue sticks, scissors. In the cupboard in case a printer fails: 8 flat cereal boxes, 16 pencils."):
        y = flow(c, y, "-  " + t, after=3)
    y = flow(c, y - 4, "A week before", 12, True, after=3)
    for t in ("Print 8 sets: plate_draft_all.3mf takes about 3 h 26 a set: 27 printer hours for 8, 103 for 30 (slicer estimate). No printer: lesson_45 page 3.",
              "The evening before lesson 1 or 2: put the rovers together (how_it_goes_together), about 40 minutes for eight.",
              "draw_your_own_card is an extra for those who want to print their own anchor. It is not the contest."):
        y = flow(c, y, "-  " + t, after=3)
    y = flow(c, y - 4, "In every lesson", 12, True, after=3)
    y = flow(c, y, "Water and salt stay apart: the cup hangs below the table edge over a bowl. Wet salt clumps: swap in the spare box.", after=3)
    assert y > M, y; c.showPage()
    y = flow(c, H - M - 16, "The morning two printers are dead", 16, True, after=4)
    y = flow(c, y, "Played through on paper, not in a class. Count the complete printed sets (rover and three anchors).", after=8)
    y = flow(c, y, "Lesson 1 (needs printed anchors)", 12, True, after=3)
    for t in ("6 or 7 sets: groups share a set and take turns, each with its own salt box. A sharing group does 2 tries, not 3.",
              "5 sets or fewer: teach lesson 3, the contest, today. It is all card. Keep lesson 1 for another day."):
        y = flow(c, y, "-  " + t, after=3)
    y = flow(c, y - 4, "Lesson 2 (needs rovers)", 12, True, after=3)
    for t in ("Groups with a printed rover use it. The others build the card rover: lesson_45 page 3; copy page 4, one sheet for two groups.",
              "Each building group: a cereal box, glue stick, scissors, 2 pencils, drawing pin, tape.",
              "0 - 5 guess.   5 - 25 card groups build, printed groups measure their anchor.   25 - 37 everybody: HIGH, then LOW, 2 tries.",
              "37 - 45 class table, why, tidy. A card group copies the anchor number from a printed group.",
              "Card and printed rovers lift at different numbers of coins. Compare high with low inside one rover, never across."):
        y = flow(c, y, "-  " + t, after=3)
    assert y > M, y; c.showPage(); c.save()

def flow(c, y, t, size=10, bold=False, x=M, width=W - 2 * M, lead=1.28, after=2):
    """wrapped text; returns the next y"""
    font = "LSB" if bold else "LS"
    for line in simpleSplit(t, font, size, width): c.setFont(font, size); c.drawString(x, y, line); y -= size * lead
    return y - after

def boxes(c, y, rows, widths, size=10, h=19, bold_first=True):
    for k, row in enumerate(rows):
        x = M
        for t, w in zip(row, widths):
            c.rect(x, y - h + 4, w, h, stroke=1, fill=0); put(c, x + 4, y - h + 10, t, size, bold_first and k == 0, w - 6); x += w
        y -= h
    return y - 4

PLAN = [
    ("0 - 5", "Guess first", "Show the rover: thread over the HIGH bar, then over the LOW bar. Ask: with which one do the back wheels lift with FEWER coins? Hands up: high, low, no difference. Write the three counts on the board. Say nothing about the answer."),
    ("5 - 8", "Set up", "8 groups of 3 or 4: Setter (rover and thread), Coins, Watcher (paper strip under one back wheel), Writer. Everybody writes a guess. Rover on the table about 15 cm from the edge, a matchbox taped against each front wheel."),
    ("8 - 16", "High hole", "Loop the thread round the middle of the HIGH bar, over the table edge, cup hanging free. One coin at a time, gently. Stop when the paper strip comes free. Three tries."),
    ("16 - 24", "Low hole", "The same over the LOW bar, the thread between the matchboxes. Stop at 30 coins and write 'more than 30'. Three tries."),
    ("24 - 31", "The anchor", "Flat plate, pushed to the third ring, flat side to the pull. Thread from its hole over the edge of the box to the cup. A toothpick one finger in front of the knob; coins until the knob touches it. Two tries, stirred, levelled, tapped 10 times before each."),
    ("31 - 36", "Class table", "Each Writer puts three numbers in grams on the board: high, low, anchor. Circle the middle one of each column. Compare with the hands-up count."),
    ("36 - 40", "Why", "The same thread, the same cup: only the height changed. The high line passes 7 cm from the front axle, the low line 1 cm. A longer lever turns the rover with less pull. A stuck rover needs: anchor, winch and its own weight all stronger than the drag. The weakest one decides."),
    ("40 - 43", "For the clever ones", "Where is the turning point? Your anchor holds A grams. How high may the thread leave the rover before the back lifts first?"),
    ("43 - 45", "Tidy up", "Lids on the salt boxes, thread rolled up, coins counted back into the cup, rover and plate into the bag. Look at each part for cracks."),
]

def lesson():
    c = new("lesson_45_minutes.pdf", "45 minutes: where to pull")
    y = flow(c, H - M - 16, "45 minutes: where should a stuck rover pull from?", 17, True, after=4)
    y = flow(c, y, "For students of 12 and older. No class has tried it and nothing is printed yet: every number is by our sums.", after=4)
    y = flow(c, y, "No 3D printer: page 3. A rover from card in 20 minutes; the same lesson and the same table.", 10, True, after=8)
    for when, what, how in PLAN:
        flow(c, y, when, 10, True, M, 50); flow(c, y, what, 10, True, M + 52, 88)
        y = flow(c, y, how, 10, False, M + 142, W - 2 * M - 142, after=9)
    assert y > M, y; c.showPage()
    y = flow(c, H - M - 16, "Before the lesson, about an hour", 14, True, after=4)
    for t in ("Put each rover together (how_it_goes_together.pdf). Lift its back with a finger: it must rock freely on the wheels and fall back. If it sticks, the low line will lift it far too early.",
              "Kitchen scale: weigh 10 coins (we count with 5 g each) and one paper cup (about 6 g). Washers or nuts do as well. Each group needs 30.",
              "Weigh your rover (it depends on the printer), then expect this many coins: see the table below.",
              "Per group: rover, flat plate anchor, 1 m thread cut in two, cup, 30 coins, 2 matchboxes, tape, a strip of paper, a box with 6 cm of table salt or rice (no dry sand indoors).",
              "Do the three measurements once yourself. Anchor: about 16 coins."):
        y = flow(c, y, "-  " + t, after=4)
    y = boxes(c, y - 2, [("your rover weighs", "55 g", "65 g", "70 g", "75 g", "85 g"), ("HIGH line lifts it at", "4 coins", "5 coins", "6 coins", "6 coins", "7 coins"),
                         ("LOW line lifts it at", "31 coins", "more than 30", "more than 30", "more than 30", "more than 30")], [130, 77, 77, 77, 77, 77], 9, 15)
    y = flow(c, y - 2, "Coins of 5 g, cup of 6 g. Other coins: grams = rover weight x 0.47 (high) or x 2.9 (low); coins = (grams - cup) / one coin.", 9, after=6)
    y = flow(c, y - 6, "The two mistakes every group will make", 14, True, after=4)
    for t in ("The rover rolls instead of tipping: the matchboxes do not touch the front wheels, or slide. Tape them down. Ask: 'what stops your wheels?'",
              "The anchor number jumps: the salt was not stirred, levelled and tapped, or the plate is not at the third ring. Ask: 'what did you keep the same?'"):
        y = flow(c, y, "-  " + t, after=4)
    y = flow(c, y - 6, "Why, with numbers", 14, True, after=4)
    for t in ("Turning effect = pull x distance of the thread from the front axle. The rover's weight holds its back down: for a 70 g rover 70 x 3.4 cm = 238.",
              "High line: 238 / 7.2 cm = about 33 g. Low line: 238 / 1.16 cm = about 205 g. The anchor holds about 85 g: more than 33, less than 205. So with the high line the back lifts first, and with the low line the anchor gives way first.",
              "Our paper on self-rescue says the same for a 5 to 10 kg rover: the rope should leave no higher than about a third of the distance between the axles. Here that is 2.8 cm, and the low bar is at 2.7 cm. The paper is calculated, not measured."):
        y = flow(c, y, t, after=5)
    y = flow(c, y - 6, "The clever question, answered", 14, True, after=4)
    y = flow(c, y, "For a level thread both happen at once when A x (h - 1.8 cm) = W x 3.4 cm; W is the rover's weight, 1.8 cm the height of the axle. So h = 1.8 + 3.4 x W / A. For W = 70 g and A = 85 g: h = 4.5 cm. A stronger anchor needs a LOWER thread. Students check with their own A; 'it depends on the anchor' is already a good answer.", after=5)
    y = flow(c, y - 6, "If the class numbers are different", 14, True, after=4)
    y = flow(c, y, "By our sums a sloppy group with a 70 g rover still reads 25 to 55 g high and 125 g or more low: at least twice as much. The anchor may well be half or double. If an anchor holds less than 50 g, push it one ring deeper.", after=5)
    y = flow(c, y - 6, "Where it sits in the NSW Science 7-10 Syllabus (2023), taught from 2026", 14, True, after=4)
    for t in ("Stage 5 outcomes it touches: SC5-WS-04 'follows a planned procedure to undertake safe, ethical, valid and reliable investigations'; SC5-WS-06 'analyses data from investigations to identify trends, patterns and relationships, and draws conclusions'.",
              "The levers are in STAGE 4, not Stage 5: SC4-FOR-01 'describes the effects of forces in everyday contexts', and the content 'Investigate how simple machines, such as levers and pulleys, are used to change the magnitude of force needed when performing a task'.",
              "We did not find 'moment', 'torque' or 'fair test' on the pages we opened: in a Stage 5 class say lever and valid investigation. We did not check which school years each stage covers, nor the other focus areas.",
              "curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023  (pages: outcomes, and content of Stage 4 Forces), read 29 December 2026."):
        y = flow(c, y, t, after=4)
    assert y > M, y; c.showPage()
    y = flow(c, H - M - 16, "No printer: a rover from card, 20 minutes, a group of three", 15, True, after=6)
    y = flow(c, y, "Costs nothing: a cereal box, the sheet on page 4 printed on paper at 100 %, 2 pencils, sewing thread, a drawing pin, tape, glue, scissors, a paper cup, about 40 coins of ONE kind. For the anchor, a box of table salt or rice. The times are our guess.", after=8)
    for when, t in (("0 - 3", "Glue the sheet onto the flat of a cereal box. One sheet makes two rovers and two anchors."),
                    ("3 - 11", "Cut out one strip and one anchor (solid lines). On the strip cut three sides of the small flap."),
                    ("11 - 16", "Fold on the dashed lines: mast up, slope back and down, tape the end onto the base. Fold the small flap DOWN. Fold the anchor double and glue it."),
                    ("16 - 20", "Prick the holes with the pin (never towards a hand). Tape 6 coins on the two circles, in two piles of 3. Tape one pencil to the table at both ends; set the rover on it with the flap just behind it. Lay the loose pencil under the back.")):
        flow(c, y, when, 10, True, M, 50); y = flow(c, y, t, 10, False, M + 52, W - 2 * M - 52, after=7)
    y = flow(c, y - 4, "Then the lesson as on page 1, with these changes", 12, True, after=4)
    for t in ("Thread from the HIGH hole, then the LOW hole, over the table edge, 10 to 30 cm ahead. No matchboxes: the flap holds the rover. It has lifted when the loose pencil moves freely. Three people: the Watcher also writes.",
              "Expect about: high 5 coins with the cup, low about 30 (write 'more than 30'). The cargo is coins too, so these counts hardly depend on which coin you use.",
              "By our sums, sloppy building still gives: high 5 to 11 coins, low 22 or more. In one group the low line needs at least 3.6 times the high one. Across the whole class, the lowest LOW is still 1.9 times the highest HIGH.",
              "Turning point (question 5): h = 0.4 cm + 45 / A, where A is what your anchor holds, counted in coins. A = 17 gives 3.0 cm. Use this instead of the numbers on the students' page.",
              "The two mistakes here: the front pencil is not taped, so the rover drags it along; or the flap is not behind the pencil, so the rover slides off."):
        y = flow(c, y, "-  " + t, after=5)
    assert y > M, y; c.showPage()
    no_printer.sheet(c); c.save()

def student():
    c = new("lesson_student_page.pdf", "Where should a stuck rover pull from?")
    y = flow(c, H - M - 16, "Where should a stuck rover pull from?", 18, True, after=6)
    y = flow(c, y, "Names: ______________________________        Group: ______", 11, after=12)
    y = flow(c, y, "1.  Guess before you touch anything", 12, True, after=5)
    y = flow(c, y, "The back wheels lift with fewer coins when the thread is   HIGH  /  LOW  /  no difference,", 11)
    y = flow(c, y, "because ______________________________________________________________", 11, after=10)
    y = flow(c, y, "2.  Measure.  One coin = ______ g      The cup = ______ g", 12, True, after=6)
    y = boxes(c, y, [("coins in the cup", "try 1", "try 2", "try 3", "middle one", "in grams with cup"),
                     ("HIGH line: back lifts", "", "", "", "", ""), ("LOW line: back lifts", "", "", "", "", ""), ("flat plate: leans", "", "", "", "", "")],
              [133, 58, 58, 58, 80, 128], 10, 24)
    y = flow(c, y - 6, "grams = coins x grams of one coin + the cup", 10, after=10)
    y = flow(c, y, "3.  What moves first? (compare your grams)", 12, True, after=6)
    for t in ("With the HIGH line the  back lifts  /  anchor moves  first.", "With the LOW line the  back lifts  /  anchor moves  first."):
        y = flow(c, y, t, 11, after=6)
    y = flow(c, y - 4, "4.  Why? Use the word lever.", 12, True, after=14)
    for _ in range(3): c.line(M, y, W - M, y); y -= 22
    y = flow(c, y - 4, "5.  For the clever ones: where is the turning point?", 12, True, after=5)
    y = flow(c, y, "How high may the thread leave the rover so that the back lifts just when your anchor gives way? Rover: ______ g (weigh it), its weight 3.4 cm behind the front axle, the axle 1.8 cm over the table. Thread level.", 11, after=14)
    for _ in range(3): c.line(M, y, W - M, y); y -= 22
    assert y > M - 22, y; c.showPage(); c.save()

def template(c, x, y_top, filled=None, label=""):
    """one anchor blank, true size: the handle over the salt, under it 14 x 9 squares of 5 mm"""
    q = 5 * mm; gx = x; gy = y_top - 46 * mm
    c.setLineWidth(1.2); c.rect(gx + 27.5 * mm, gy, 15 * mm, 46 * mm)
    hy = y_top - 12 * mm; c.circle(gx + 35 * mm, hy, 1.3 * mm); c.line(gx + 32 * mm, hy, gx + 38 * mm, hy); c.line(gx + 35 * mm, hy - 3 * mm, gx + 35 * mm, hy + 3 * mm)
    if filled:
        w, h = filled; c.setFillColorRGB(0.82, 0.82, 0.82); c.rect(gx + (14 - w) / 2 * q, gy - h * q, w * q, h * q, stroke=0, fill=1); c.setFillColorRGB(0, 0, 0)
    c.setLineWidth(0.3); c.setStrokeColorRGB(0.6, 0.6, 0.6)
    for i in range(15): c.line(gx + i * q, gy, gx + i * q, gy - 9 * q)
    for j in range(10): c.line(gx, gy - j * q, gx + 14 * q, gy - j * q)
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(1.6); c.line(gx - 4 * mm, gy, gx + 74 * mm, gy); c.setLineWidth(1)
    put(c, gx, gy + 1.5 * mm, "SALT LINE", 7, True, 60); put(c, gx + 35 * mm, gy - 45 * mm - 11, label, 10, True, 80 * mm, True)

def contest():
    c = new("contest_sheet.pdf", "The anchor contest")
    y = [H - M - 14]
    def text(t, size=10, bold=False, gap=13): put(c, M, y[0], t, size, bold); y[0] -= gap
    def head(t): y[0] -= 4; text(t, 12, True, 15)
    text("The anchor contest: same card for everyone, who holds most?", 16, True, 17)
    head("Rules")
    for t in ("1.  Shade AT MOST 48 squares under the salt line. That is all the anchor you get.",
              "2.  One piece, hanging on the handle. Each row of squares is one unbroken run: no holes, no slots.",
              "3.  Shape, width and depth are yours. First everyone draws alone, then the group picks ONE and says why."):
        text(t)
    head("Make two anchors: yours and the PLAIN one  (print this page at 100 %)")
    text("Glue the page on cereal card, cut both out, glue two more layers behind, tape a toothpick down each handle.", gap=8)
    top = y[0]; template(c, M + 12, top, None, "OURS: ______________"); template(c, M + 12 + 90 * mm, top, (6, 8), "PLAIN (48 squares, do not change)")
    y[0] = top - 91 * mm - 30
    head("Test, the same way every time")
    for t in ("A.  Stir the salt, level it with a ruler, tap the box 10 times.   B.  Push in until the SALT LINE is at the salt.",
              "C.  Toothpick one finger in front of the handle.   D.  Pour water slowly into the cup until they touch.",
              "E.  Weigh cup and water. Do ours, plain, ours, plain, ours, plain: 3 tries each."):
        text(t)
    cols = [M, M + 130, M + 205, M + 280, M + 355, W - M]; y[0] -= 2
    for row in (("grams", "try 1", "try 2", "try 3", "middle one"), ("ours", "", "", "", ""), ("plain", "", "", "", "")):
        for x, t in zip(cols, row): put(c, x + 4, y[0] - 12, t, 10, row[0] == "grams", 80)
        for x0, x1 in zip(cols, cols[1:]): c.rect(x0, y[0] - 17, x1 - x0, 18, stroke=1, fill=0)
        y[0] -= 18
    y[0] -= 20; text("Our SCORE = middle of ours : middle of plain = __________     (over 1 means: better than plain)", 11, True)
    assert y[0] > M - 24, y[0]; c.showPage()
    y[0] = H - M - 30
    put(c, M, y[0], "THE ANCHOR CONTEST", 30, True); y[0] -= 26
    put(c, M, y[0], "Same salt, same 48 squares. Score = ours : plain. Scores closer than 0.2 are a DRAW.", 13); y[0] -= 34
    cols = [M, M + 62, M + 232, M + 300, M + 368, M + 436, W - M]
    rows = [("group", "name of the anchor", "ours", "plain", "score", "final")] + [(str(i), "", "", "", "", "") for i in range(1, 9)]
    for k, row in enumerate(rows):
        h = 26 if k == 0 else 52
        for x0, x1, t in zip(cols, cols[1:], row):
            c.rect(x0, y[0] - h, x1 - x0, h); put(c, x0 + 6, y[0] - h / 2 - 5, t, 15 if k else 12, True, x1 - x0 - 8)
        y[0] -= h
    y[0] -= 30
    put(c, M, y[0], "Final: the two best scores make three more tries each. Middle of all six tries counts.", 12); y[0] -= 34
    put(c, M, y[0], "Winner: ______________________     Why did it win? ________________________________", 12)
    c.showPage(); c.save()

def contest_teacher():
    c = new("contest_teacher.pdf", "The contest: for the teacher")
    y = flow(c, H - M - 14, "The anchor contest: for the teacher", 14, True, after=4)
    y = flow(c, y, "45 minutes: draw 10, cut and glue 12, test 14, the final 6, wall and talk 3. All by our sums and simulated hands; not tried.", 9.5, after=6)
    y = flow(c, y, "What they discover", 11, True, after=3)
    y = flow(c, y, "With the same amount of card, the widest anchor does not win. Width counts most in the MIDDLE of the buried part, and an anchor still has to reach deep. By our sum a narrow neck, a wide band half way down and a tail holds 1.5 times the plain one. A wide flat plate near the top is among the worst.", 9.5, after=6)
    y = flow(c, y, "The word for it: TRADE-OFF", 11, True, after=3)
    y = flow(c, y, "More width in one place means less somewhere else. Choosing where is optimisation: the best you can do with what you have.", 9.5, after=6)
    y = flow(c, y, "One question that opens the talk about rovers", 11, True, after=3)
    y = flow(c, y, "'A rover can carry only 100 g of anchor. Where would you put the metal, and what would you want to know about the ground first?'", 9.5, after=6)
    y = flow(c, y, "Be honest with them", 11, True, after=3)
    y = flow(c, y, "Hands move a score by about 0.2. In our simulation the truly best of six wins only about half of the contests, and the winner is within a tenth of the best in about three of four. So a close result is a draw, and 'how sure are we?' is part of the lesson.", 9.5, after=6)
    y = flow(c, y, "The class table on a phone", 11, True, after=3)
    y = flow(c, y, "After the pulls, each group opens results.html, types its group number, anchor, weight and ten pulls, and copies the text to you. Paste the texts into the second box for the class table and a chart to print; it needs no internet.", 9.5, after=10)
    c.rect(M, y - 52, 330, 56); put(c, M + 8, y - 12, "OUR CLASS TABLE (cut out, one a group)", 10, True, 310)
    put(c, M + 8, y - 27, "Open the file the teacher sent: results.html", 10, False, 310)
    put(c, M + 8, y - 42, "In the project: testkit/classroom/results.html", 10, False, 310)
    assert y - 52 > 40, y; c.showPage(); c.save()

if __name__ == "__main__": table_sheet(); together(); card(); teacher(); lesson(); student(); contest(); contest_teacher(); start_here()
