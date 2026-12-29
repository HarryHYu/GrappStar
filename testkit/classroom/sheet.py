"""The pages for paper.   python sheet.py     (needs reportlab, pillow, Liberation Sans; run pictures.py first)
classroom_sheet.pdf, how_it_goes_together.pdf, draw_your_own_card.pdf, teacher_answers.pdf"""
import io, os
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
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
              "2.  Thread: from the drum over the LOW bar to the anchor. A book stands against the front wheels.",
              "3.  Turn the wheel. (Lift the yellow catch: undo.) What happens first: the anchor moves, or the back of the",
              "     rover lifts?  Low line: ______________",
              "4.  The same with the thread over the HIGH bar.  High line: ______________"):
        text(t)
    head("What most people guess wrong (read only now)")
    for t in ("The high line does not pull harder. The winch is the same. It only has a longer lever: by our sums the back",
              "lifts at about 30 g with the high line, and only above 200 g with the low line. So a rover should pull low.",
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
    for t in ("High line: the back lifts first, at about 30 g. Low line: the anchor moves first; the back would need over 200 g.",
              "Why: the rover (about 65 g, its weight 35 mm behind the front axle) turns about the front axle. The high line",
              "passes about 75 mm from that axle, the low line about 1 cm: the same pull turns it seven or more times as much."):
        text(t)
    y[0] -= 3; text("If something is different", 10.5, True, 14)
    for t in ("Damp or packed sand, or rice, gives other numbers; the order should stay. An anchor pushed in crooked counts",
              "for nothing: repeat. Before class, check each part for cracks: a broken-off thin piece could be a small part."):
        text(t)
    assert y[0] > H / 2 - 20, y[0]
    c.showPage(); c.save()

if __name__ == "__main__": table_sheet(); together(); card(); teacher()
