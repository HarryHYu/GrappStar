"""The same lesson without a 3D printer: a rover from one strip of card. Draws the cutting sheet 1:1 and plays the measurements through.
    python no_printer.py        -> no_printer_sheet.pdf, no_printer_check.txt     (needs reportlab)
cm and grams. x = 0 is the front pencil (the rover tips about it), + is forward; heights from the table."""
import os, math, itertools
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
HERE = os.path.dirname(os.path.abspath(__file__))

WIDTH = 5.0                       # the strip
FRONT = 0.5                       # the base starts this far ahead of the front pencil; the mast stands on its end
BASE, TOP = 9.5, 0.8              # base length; the top of the base over the table (pencil + card)
LOW, HIGH = 1.7, 8.0              # the two holes, heights over the table
MAST = HIGH - TOP + 0.6
FOOT = -4.5                       # where the sloping strut comes down
STRUT = math.hypot(MAST, FRONT - FOOT)
TAB = 1.2
COINS, AT = 6, -7.0               # the cargo: six coins, their middle 7 cm behind the front pencil
REAR = -8.5                       # the loose pencil under the back
STOP, FLAP = -0.45, 0.5           # the flap that catches behind the front pencil: its hinge, its length
CARD = 0.043                      # g per cm2: cereal box with a sheet glued on
PIVOT = 0.4                       # where the front pencil holds the flap back: the pencil's middle

def card_moment(k=1.0):
    """g and g.cm behind the pencil, of the card alone"""
    bits = ((BASE, FRONT - BASE / 2), (MAST, FRONT), (STRUT, (FRONT + FOOT) / 2), (TAB, FOOT - TAB / 2))
    return sum(l * WIDTH * CARD * k for l, _ in bits), sum(l * WIDTH * CARD * k * -x for l, x in bits)

def tip(h, edge=15.0, end=0.0, pivot=PIVOT, coin=5.0, at=AT, card=1.0, friction=1.0):
    """hanging grams that lift the back; the thread runs from the hole to the table edge, `edge` cm ahead of the mast"""
    ux, uz = edge, end - h; n = math.hypot(ux, uz); ux, uz = ux / n, uz / n
    arm = -(FRONT * uz - (h - pivot) * ux)
    m = COINS * coin * -at + card_moment(card)[1]
    return friction * m / arm

def play():
    out = []
    def say(t): out.append(t); print(t)
    mass, mom = card_moment()
    say(f"card {mass:.1f} g, cargo {COINS} coins: weight x distance = {COINS * 5 * -AT + mom:.0f} g cm (5 g coins)")
    hi, lo = tip(HIGH), tip(LOW)
    say(f"as drawn: high {hi:.0f} g, low {lo:.0f} g, {lo / hi:.1f} times")
    holes, edges = (-0.3, 0, 0.3), (10, 20, 30)
    within, high, low = [], [], []
    for coin in (3.9, 5.0, 7.5):
        for end, p, da, card, f in itertools.product((0, 0.5), (0.35, PIVOT, 0.8), (-1.0, 0, 1.0), (0.7, 1.5), (1.0, 1.25)):      # one group: same rover, same cup, same table
            h = [tip(HIGH + d, e, end, p, coin, AT + da, card, f) / coin for d, e in itertools.product(holes, edges)]
            l = [tip(LOW + d, e, end, p, coin, AT + da, card, f) / coin for d, e in itertools.product(holes, edges)]
            within.append(min(l) / max(h)); high += h; low += l
    say(f"sloppy: high {min(high):.0f} to {max(high):.0f} coins, low {min(low):.0f} to {max(low):.0f} coins")
    say(f"inside one group (same rover, same coins), worst case: low is {min(within):.1f} times high")
    say(f"one group's lowest LOW against another group's highest HIGH: {min(low) / max(high):.1f} times ({min(low) - max(high):.0f} coins apart)")
    assert min(within) >= 2.5, min(within)
    say("sloppy means: each hole +-3 mm, table edge 10 to 30 cm away, a pencil on the edge or not, pivot 3.5 to 8 mm, cargo +-1 cm, card 0.7 to 1.5 times, edge friction up to +25 %")
    k = COINS * -AT + card_moment()[1] / 5.0
    say(f"turning point, level thread: h = {PIVOT} + {k:.0f} / A cm, A = what the anchor holds in coins of 5 g; A = 22 gives {PIVOT + k / 22:.1f} cm")
    # the sheet itself
    total = TAB + STRUT + MAST + BASE
    assert total * 10 <= 285 and AT - 1.2 > REAR - 1.0 and AT + 1.2 < FOOT - TAB and LOW > TOP, total
    say(f"one strip: {total * 10:.1f} mm long, {WIDTH * 10:.0f} mm wide; two strips and two anchors on one A4")
    open(os.path.join(HERE, "no_printer_check.txt"), "w").write("\n".join(out) + "\n")

def sheet(c):
    """the cutting sheet, true size; draws one page on the canvas c"""
    H = A4[1]
    def line(x0, y0, x1, y1, dash=None, w=0.8):
        c.setLineWidth(w); c.setDash(*(dash or ([], 0))); c.line(x0 * mm, H - y0 * mm, x1 * mm, H - y1 * mm); c.setDash()
    def word(x, y, t, size=7, centre=True):
        c.setFont("Helvetica", size); (c.drawCentredString if centre else c.drawString)(x * mm, H - y * mm, t)
    def cross(x, y):
        c.circle(x * mm, H - y * mm, 1.2 * mm); line(x - 2.5, y, x + 2.5, y, w=0.4); line(x, y - 2.5, x, y + 2.5, w=0.4)
    top = 8.0; w = WIDTH * 10
    fold = ([3, 2], 0)
    for k, x in enumerate((8.0, 62.0)):
        cx = x + w / 2; y1 = top + TAB * 10; y2 = y1 + STRUT * 10; y3 = y2 + MAST * 10; y4 = y3 + BASE * 10
        for a, b in ((x, x), (x + w, x + w)): line(a, top, b, y4)
        line(x, top, x + w, top); line(x, y4, x + w, y4)
        for y, t in ((y1, "fold: this end is taped on the base"), (y2, "fold: top of the mast"), (y3, "fold up: foot of the mast")):
            line(x, y, x + w, y, fold); word(cx, y - 1.5, t)
        word(cx, top + 7, "TAPE"); word(cx, (y1 + y2) / 2, "SLOPE"); word(cx, y2 + 20, f"ROVER {k + 1}: MAST", 9)
        for h, t in ((HIGH, "HIGH hole"), (LOW, "LOW hole")):
            y = y3 - (h - TOP) * 10; cross(cx, y); word(cx + 14, y + 1, t)
        Y = lambda bx: y3 + (FRONT - bx) * 10                    # a place on the base
        line(x, Y(0), x + w, Y(0), ([1, 2], 0), 0.4); word(x + 9, Y(0) - 0.6, "pencil under", 6)
        fx0, fx1 = cx - 10, cx + 10
        line(fx0, Y(STOP), fx1, Y(STOP), fold)                  # the flap: cut three sides, fold down
        for seg in ((fx0, Y(STOP), fx0, Y(STOP - FLAP)), (fx1, Y(STOP), fx1, Y(STOP - FLAP)), (fx0, Y(STOP - FLAP), fx1, Y(STOP - FLAP))): line(*seg, w=1.6)
        word(cx, Y(STOP - FLAP) + 4, "cut 3 thick sides, fold this flap DOWN")
        line(x, Y(FOOT), x + w, Y(FOOT), ([1, 1], 0), 0.4); word(cx, Y(FOOT) - 1.2, "the slope ends here")
        for dx in (-11.5, 11.5): c.circle((cx + dx) * mm, H - Y(AT) * mm, 11 * mm)
        word(cx, Y(AT) - 13, "3 coins + 3 coins"); line(x, Y(AT), x + w, Y(AT), ([1, 2], 0), 0.4)
        line(x, Y(REAR), x + w, Y(REAR), ([1, 2], 0), 0.4); word(cx, Y(REAR) + 3, "loose pencil under")
    for k, x in enumerate((122.0, 164.0)):                      # two anchors, folded double
        a, aw, head, blade = x, 34.0, 16.0, 75.0; mid = 8 + head + blade
        for sgn in (-1, 1):
            Y = lambda z: mid + sgn * z                          # z down from the folded top, both halves
            line(a, Y(0), a, Y(head + blade - 18)); line(a + aw, Y(0), a + aw, Y(head + blade - 18))
            line(a, Y(head + blade - 18), a + aw / 2 - 3, Y(head + blade)); line(a + aw, Y(head + blade - 18), a + aw / 2 + 3, Y(head + blade)); line(a + aw / 2 - 3, Y(head + blade), a + aw / 2 + 3, Y(head + blade))
            cross(a + aw / 2, Y(head - 4))
            for r in range(1, 7):
                line(a, Y(head + r * 10), a + 5, Y(head + r * 10)); line(a + aw - 5, Y(head + r * 10), a + aw, Y(head + r * 10)); word(a + 9, Y(head + r * 10) + 1, str(r), 6)
        line(a, mid, a + aw, mid, fold); word(a + aw / 2, mid - 1.5, "fold; push here"); word(a + aw / 2, mid + 40, f"ANCHOR {k + 1}", 9); word(a + aw / 2, mid - 40, "glue the halves", 7)
    y = 222.0
    for t in ("CUTTING SHEET, TRUE SIZE", "Print at 100 %, not 'fit to page'.", "Check with a ruler: this line is", "exactly 8 cm.", "",
              "Glue onto a cereal box, then cut.", "Solid = cut.  Dashed = fold.", "Crosses = prick with a drawing pin."):
        word(122, y, t, 9 if t.isupper() else 8, False); y += 5
    line(122, 266, 202, 266, w=1.2); line(122, 263, 122, 269); line(202, 263, 202, 269)
    c.showPage()

if __name__ == "__main__":
    play()
    c = canvas.Canvas(os.path.join(HERE, "no_printer_sheet.pdf"), pagesize=A4); c.setTitle("A rover from card: cutting sheet, true size"); sheet(c); c.save()
