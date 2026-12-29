"""The pages for paper.   python sheet.py     (needs reportlab, pillow, Liberation Sans; run pictures.py first)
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
    c = new("classroom_sheet.pdf", "20 minutes, 4 people")
    y = [H - M - 16]
    def text(t, size=10, bold=False, gap=13.2): put(c, M, y[0], t, size, bold); y[0] -= gap
    def head(t): y[0] -= 4; text(t, 12, True, 15)
    text("20 minutes, 4 people: what holds, and where to pull", 17, True, 19)
    text("A small rover pulls itself towards an anchor in sand. No spring, no motor: your hand is the motor.", gap=8)
    ph = 128; y[0] -= ph; picture(c, "rover_high", M, y[0], W - 2 * M, ph, (100, 40, 1500, 1040)); y[0] -= 12
    head("You need")
    text("A lunch box with at least 6 cm of dry sand (or rice) · books · 1 m of sewing thread · a paper cup · coins, all the same")
    text("kind · tape. From the printer: the rover and the anchors: round peg, screw, flat plate (and one you drew).")
    head("Who does what")
    text("Pusher: sets the anchors.  Turner: turns the wheel.  Watcher: says what moves first.  Writer: writes."); text("Change places after step 1.")
    head("Before you start: everybody writes a guess")
    text("Which anchor holds most?  ______________      Which line, high or low, tips the rover first?  ______________")
    head("Step 1: which anchor holds?  (10 minutes)")
    for t in ("1.  Push one anchor straight down to the third ring from the knob. The plate shows its flat side to the pull.",
              "2.  Tie the thread to the hole under the knob. Lead it over the edge of the box, down. Tape the cup on.",
              "3.  Put coins into the cup one by one, slowly, until the anchor leans more than one ring's width. Count the coins.",
              "4.  Smooth the sand. Same for the next anchor, in a fresh place. Each anchor three times."):
        text(t)
    y[0] -= 2; cols = [M, M + 190, M + 280, M + 370, M + 460]
    for row in (("coins it held", "try 1", "try 2", "try 3"), ("round peg", "", "", ""), ("screw", "", "", ""), ("flat plate", "", "", ""), ("my own", "", "", "")):
        for x, t in zip(cols, row): c.setFont("LSB" if row[0] == "coins it held" else "LS", 10); c.drawString(x + 4, y[0] - 11, t)
        for x0, x1 in zip(cols, cols[1:]): c.rect(x0, y[0] - 15, x1 - x0, 16, stroke=1, fill=0)
        y[0] -= 16
    y[0] -= 13
    head("Step 2: high line or low line?  (7 minutes)")
    for t in ("1.  Best anchor in the sand. Rover on books beside the box, as high as the sand.",
              "2.  Thread: from the drum over the LOW bar to the anchor. A matchbox against each front wheel, thread between.",
              "3.  Turn the wheel. (Lift the yellow catch: undo.) What happens first: the anchor moves, or the back of the",
              "     rover lifts?  Low line: ______________",
              "4.  The same with the thread over the HIGH bar.  High line: ______________"):
        text(t)
    head("What most people guess wrong (read only now)")
    for t in ("The high line does not pull harder. The winch is the same. It only has a longer lever: by our sums the back",
              "lifts at about 30 g with the high line, and only at about 190 g with the low line. So a rover should pull low.",
              "A screw does not hold best just because it is a screw. Pulled sideways, the width that faces the pull counts most:",
              "we expect the flat plate, then the screw, then the peg. These are sums and guesses, not tested. Your coins decide."):
        text(t)
    head("Why it matters")
    text("A stuck rover can throw an anchor ahead and pull itself out, if the anchor holds and the line is low.")
    assert y[0] > M - 12, y[0]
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
    text("For the teacher: what we expect, and why", 14, True, 17)
    text("Every number is by our sums. Nothing is tested yet. Real values may well be half or double.", 9.5, False, 15)
    text("Step 1: anchors, pushed to the third ring (45 mm in dry sand)", 10.5, True, 14)
    for t in ("Flat plate (34 mm wide): about 110 g, some 20 coins of 5 g.    Screw (16 mm): about 55 g, 11 coins.",
              "Round peg (10 mm): about 35 g, 7 coins.    Their own anchor: compare its widest side with these three.",
              "Why: the sand in front of the anchor has to be pushed up and away. A wider face pushes more sand, so the force",
              "grows about with the width. Depth counts even more: one ring deeper gives nearly twice as much.",
              "The screw's thread helps against pulling it OUT; here it is pulled sideways. The thread only makes it wider."):
        text(t)
    y[0] -= 3; text("Step 2: high line or low line", 10.5, True, 14)
    for t in ("High line: the back lifts first, at about 30 g. Low line: the anchor moves first; the back would need about 190 g.",
              "Why: the rover (about 65 g, its weight 35 mm behind the front axle) turns about the front axle. The high line",
              "passes about 75 mm from that axle, the low line about 1 cm: the same pull turns it seven or more times as much."):
        text(t)
    y[0] -= 3; text("If something is different", 10.5, True, 14)
    for t in ("Damp or packed sand, or rice, gives other numbers; the order should stay. An anchor pushed in crooked counts",
              "for nothing: repeat. Before class, check each part for cracks: a broken-off thin piece could be a small part."):
        text(t)
    assert y[0] > H / 2 - 20, y[0]
    c.showPage(); c.save()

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
    ("0 - 5", "Guess first", "Show the rover: thread over the LOW bar, then over the HIGH bar. Ask: with which one do the back wheels lift with FEWER coins? Hands up: high, low, no difference. Write the three counts on the board. Say nothing about the answer."),
    ("5 - 8", "Set up", "Groups of 4: Setter (rover and thread), Coins, Watcher (paper strip under one back wheel), Writer. Everybody writes a guess. Rover on the table about 15 cm from the edge, a matchbox taped against each front wheel."),
    ("8 - 16", "High hole", "Loop the thread round the middle of the HIGH bar, over the table edge, cup hanging free. One coin at a time, gently. Stop when the paper strip comes free. Three tries."),
    ("16 - 24", "Low hole", "The same over the LOW bar, the thread between the matchboxes. Stop at 30 coins and write 'more than 30'. Three tries."),
    ("24 - 31", "The anchor", "Flat plate, pushed to the third ring, flat side to the pull. Thread from its hole over the edge of the box to the cup. Coins until it leans one ring's width. Two tries, each in smoothed sand."),
    ("31 - 36", "Class table", "Each Writer puts three numbers in grams on the board: high, low, anchor. Circle the middle one of each column. Compare with the hands-up count."),
    ("36 - 40", "Why", "The same thread, the same cup: only the height changed. The high line passes 7 cm from the front axle, the low line 1 cm. A longer lever turns the rover with less pull. A stuck rover needs: anchor, winch and its own weight all stronger than the drag. The weakest one decides."),
    ("40 - 43", "For the clever ones", "Where is the turning point? Your anchor holds A grams. How high may the thread leave the rover before the back lifts first?"),
    ("43 - 45", "Tidy up", "Lids on the sand boxes, thread rolled up, coins counted back into the cup, rover and plate into the bag. Look at each part for cracks."),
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
    y = flow(c, H - M - 16, "Monday, 30 minutes, before the lesson", 14, True, after=4)
    for t in ("Put each rover together (how_it_goes_together.pdf). Lift its back with a finger: it must rock freely on the wheels and fall back. If it sticks, the low line will lift it far too early.",
              "Kitchen scale: weigh 10 coins (we count with 5 g each) and one paper cup (about 6 g). Washers or nuts do as well. Each group needs 30. Weigh one rover: about 65 g.",
              "Per group: rover, flat plate anchor, 1 m thread cut in two, cup, 30 coins, 2 matchboxes, tape, a strip of paper, a lunch box with 6 cm of dry sand.",
              "Do the three measurements once yourself. Expect about: high 5 coins, low more than 30, anchor 20."):
        y = flow(c, y, "-  " + t, after=4)
    y = flow(c, y - 6, "The two mistakes every group will make", 14, True, after=4)
    for t in ("The rover rolls instead of tipping: the matchboxes do not touch the front wheels, or slide. Tape them down. Ask: 'what stops your wheels?'",
              "The anchor number jumps: the sand was not smoothed, or the plate is not at the third ring. Ask: 'what did you keep the same?'"):
        y = flow(c, y, "-  " + t, after=4)
    y = flow(c, y - 6, "Why, with numbers", 14, True, after=4)
    for t in ("Turning effect = pull x distance of the thread from the front axle. The rover's weight holds its back down: 65 g x 3.4 cm = 221.",
              "High line: 221 / 7.2 cm = about 30 g. Low line: 221 / 1.2 cm = about 190 g. The anchor holds about 110 g: more than 30, less than 190. So with the high line the back lifts first, and with the low line the anchor gives way first.",
              "Our paper on self-rescue says the same for a 5 to 10 kg rover: the rope should leave no higher than about a third of the distance between the axles. Here that is 2.8 cm, and the low bar is at 2.7 cm. The paper is calculated, not measured."):
        y = flow(c, y, t, after=5)
    y = flow(c, y - 6, "The clever question, answered", 14, True, after=4)
    y = flow(c, y, "For a level thread both happen at once when A x (h - 1.8 cm) = 65 g x 3.4 cm; 1.8 cm is the height of the axle. So h = 1.8 + 221 / A. For A = 110 g: h = 3.8 cm. A stronger anchor needs a LOWER thread. Students check with their own A; 'it depends on the anchor' is already a good answer.", after=5)
    y = flow(c, y - 6, "If the class numbers are different", 14, True, after=4)
    y = flow(c, y, "By our sums a sloppy group still reads 20 to 50 g high and 115 g or more low: at least twice as much. The anchor may well be half or double. If an anchor holds less than 50 g, push it one ring deeper.", after=5)
    y = flow(c, y - 6, "Where it sits in the NSW Science 7-10 Syllabus (2023), taught from 2026", 14, True, after=4)
    for t in ("Stage 5 outcomes it touches: SC5-WS-04 'follows a planned procedure to undertake safe, ethical, valid and reliable investigations'; SC5-WS-06 'analyses data from investigations to identify trends, patterns and relationships, and draws conclusions'.",
              "The levers are in STAGE 4, not Stage 5: SC4-FOR-01 'describes the effects of forces in everyday contexts', and the content 'Investigate how simple machines, such as levers and pulleys, are used to change the magnitude of force needed when performing a task'.",
              "We did not find 'moment', 'torque' or 'fair test' on the pages we opened: in a Stage 5 class say lever and valid investigation. We did not check which school years each stage covers, nor the other focus areas.",
              "curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023  (pages: outcomes, and content of Stage 4 Forces), read 29 December 2026."):
        y = flow(c, y, t, after=4)
    assert y > M, y; c.showPage()
    y = flow(c, H - M - 16, "No printer: a rover from card, 20 minutes, a group of three", 15, True, after=6)
    y = flow(c, y, "Costs nothing: a cereal box, the sheet on page 4 printed on paper at 100 %, 2 pencils, sewing thread, a drawing pin, tape, glue, scissors, a paper cup, about 40 coins of ONE kind. For the anchor, a lunch box of dry sand or rice. The times are our guess.", after=8)
    for when, t in (("0 - 3", "Glue the sheet onto the flat of a cereal box. One sheet makes two rovers and two anchors."),
                    ("3 - 11", "Cut out one strip and one anchor (solid lines). On the strip cut three sides of the small flap."),
                    ("11 - 16", "Fold on the dashed lines: mast up, slope back and down, tape the end onto the base. Fold the small flap DOWN. Fold the anchor double and glue it."),
                    ("16 - 20", "Prick the holes with the pin (never towards a hand). Tape 6 coins on the two circles, in two piles of 3. Tape one pencil to the table at both ends; set the rover on it with the flap just behind it. Lay the loose pencil under the back.")):
        flow(c, y, when, 10, True, M, 50); y = flow(c, y, t, 10, False, M + 52, W - 2 * M - 52, after=7)
    y = flow(c, y - 4, "Then the lesson as on page 1, with these changes", 12, True, after=4)
    for t in ("Thread from the HIGH hole, then the LOW hole, over the table edge, 10 to 30 cm ahead. No matchboxes: the flap holds the rover. It has lifted when the loose pencil moves freely. Three people: the Watcher also writes.",
              "Expect about: high 5 coins with the cup, low about 30 (write 'more than 30'). The cargo is coins too, so these counts hardly depend on which coin you use.",
              "By our sums, sloppy building still gives: high 5 to 11 coins, low 22 or more. In one group the low line needs at least 3.6 times the high one. Across the whole class, the lowest LOW is still 1.9 times the highest HIGH.",
              "Turning point (question 5): h = 0.4 cm + 45 / A, where A is what your anchor holds, counted in coins. A = 22 gives 2.4 cm. Use this instead of the numbers on the students' page.",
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
    y = flow(c, y, "How high may the thread leave the rover so that the back lifts just when your anchor gives way? Rover: 65 g, its weight 3.4 cm behind the front axle, the axle 1.8 cm over the table. Thread level.", 11, after=14)
    for _ in range(3): c.line(M, y, W - M, y); y -= 22
    assert y > M - 22, y; c.showPage(); c.save()

if __name__ == "__main__": table_sheet(); together(); card(); teacher(); lesson(); student()
