"""docs/build/BEFORE_THE_FIRST_BATTERY.pdf: one page, 12 measurements, a picture of where to touch. Pad places from kedge/wires37.py.   python card.py"""
import os, re, numpy as np
from reportlab.pdfgen import canvas; from reportlab.lib.units import mm; from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont; from reportlab.lib.utils import simpleSplit
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../../..")
src = open(ROOT + "/kedge/wires37.py").read(); ns = dict(np=np, P={}, X={}); exec(re.search(r"^def _row.*?(?=^# wire number)", src, re.M | re.S)[0], ns); PAD = ns["PAD"]
F = next(p for p in ("/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/liberation2") if os.path.exists(p))
pdfmetrics.registerFont(TTFont("A", F + "/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("B", F + "/LiberationSans-Bold.ttf"))
c = canvas.Canvas(ROOT + "/docs/build/BEFORE_THE_FIRST_BATTERY.pdf", pagesize=(210 * mm, 297 * mm), invariant=1); c.setTitle("Before the first battery")
def t(x, y, s, size=9, font="A", al="l"): c.setFont(font, size); (c.drawString if al == "l" else c.drawCentredString if al == "c" else c.drawRightString)(x * mm, y * mm, s)
def para(x, y, s, w, size=9, font="A", lead=3.9):
    for q in simpleSplit(s, font, size, w * mm): t(x, y, q, size, font); y -= lead
    return y
t(14, 283, "Before the first battery: 12 measurements", 15, "B")
y = para(14, 277.5, "Meter: red lead in the socket marked V. Heat shrink on the probe tips, 2 mm of metal free. A short chirp is fine, \"no beep\" means no steady beep. One wrong line: stop, repair, "
         "begin that part again. Touch the pad whose PRINTED name is in the list, not the place in the picture.", 182)
# ---- picture: upper deck from above, nose to the left
S, ox, oy = 1.62, 14 - 58.4 * 1.62 + 4, 236.0; X = lambda k: ox + PAD[k][0] * S; Y = lambda k: oy + PAD[k][1] * S
c.setLineWidth(.6); c.setFillGray(.96); c.rect((ox + 58.4 * S) * mm, (oy - 10.85 * S) * mm, 96 * S * mm, 21.7 * S * mm, fill=1)
for a, b, h, n in ((59.6, 82.0, 8.4, "5 volt board"), (84.4, 104.7, 6.35, "motor board 1"), (105.9, 126.2, 6.35, "motor board 2"), (131.5, 153.0, 8.9, "small computer")):
    c.setFillGray(.86); c.rect((ox + a * S) * mm, (oy - h * S) * mm, (b - a) * S * mm, 2 * h * S * mm, fill=1); c.setFillGray(0); t(ox + (a + b) / 2 * S, oy - 1.2, n, 8.5, "A", "c")
c.setFillGray(.6); c.rect((ox + 153 * S) * mm, (oy - 4.5 * S) * mm, 1.4 * S * mm, 9 * S * mm, fill=1); c.setFillGray(0)
def dot(k, lab, dx=0, dy=0, col=(0, 0, 0)):
    c.setFillColorRGB(*col); c.circle(X(k) * mm, Y(k) * mm, 1.0 * mm, stroke=0, fill=1); c.setFillGray(0)
    up = PAD[k][1] > 0; yy = oy + (21.5 if up else -23.5) + dy; c.setLineWidth(.4); c.line(X(k) * mm, (Y(k) + (1 if up else -1)) * mm, (X(k) + dx) * mm, (yy + (-.8 if up else 3)) * mm); t(X(k) + dx, yy, lab, 8.5, "B", "c")
RED, BLU, ORG = (.8, .1, .1), (.1, .25, .7), (.85, .5, 0)
dot("mp_inm", "IN-", 1, 0, BLU); dot("mp_inp", "IN+", 1, 0, RED); dot("mp_outp", "OUT+", 0, 0, ORG); dot("drv1_vm", "VIN (1)", 0, 0, RED); dot("drv2_vm", "VIN (2)", 0, 0, RED)
dot("drv2_gnd", "square pad GND (2)", 0, 0, BLU); dot("x_5v", "5V", 2.5, 0, ORG); dot("x_3v3", "3V3", -2.5, 0, ORG)
t(14, oy - 28.5, "Upper deck from above. Nose to the left, USB socket to the right. The 5 volt board's plus and minus side can be the other way round: read the print.", 8)
# ---- sockets from behind
def sock(cx, cy, n, lab):
    w, h = 5.75 * 1.9, (4.9 + 2.5 * (n - 1)) * 1.9; c.setFillGray(.95); c.setLineWidth(.6); c.rect((cx - w / 2) * mm, cy * mm, w * mm, h * mm, fill=1); c.setFillGray(0)
    for i in range(n): c.circle(cx * mm, (cy + (2.45 + 2.5 * i) * 1.9) * mm, .9 * mm, fill=1); t(cx + 7, cy + (2.45 + 2.5 * i) * 1.9 - 1.1, lab[i], 8)
bx0, by0 = 14, 176.5; c.setLineWidth(.4); c.rect(bx0 * mm, (by0 - 3) * mm, 182 * mm, 27.5 * mm)
sock(24, by0 - .5, 3, ("1  black, minus", "2  white, between the cells", "3  red, plus")); sock(82, by0 - .5, 2, ("1  from the battery board", "2  to the 5 volt board"))
t(17, by0 + 20.6, "WIDE socket (charging)", 8.5, "B"); t(75, by0 + 20.6, "NARROW socket (ON)", 8.5, "B")
c.setLineWidth(.6); px, py = 139, by0 + 6.8
c.setFillGray(.93); c.rect(px * mm, (py - 5) * mm, 17 * mm, 10 * mm, fill=1); c.rect((px + 17) * mm, (py - 1.7) * mm, 1.2 * mm, 3.4 * mm, fill=1); c.rect((px + 21) * mm, (py - 5) * mm, 17 * mm, 10 * mm, fill=1); c.rect((px + 38) * mm, (py - 1.7) * mm, 1.2 * mm, 3.4 * mm, fill=1); c.setFillGray(0)
t(px + 8.5, py - 1, "cell 1", 8, "A", "c"); t(px + 29.5, py - 1, "cell 2", 8, "A", "c"); t(134.5, by0 + 20.6, "The two cells, buttons to the TAIL", 8.5, "B"); t(px - 3, py + 7.5, "nose", 8, "A", "c"); t(px + 43, py + 7.5, "tail", 8, "A", "c"); t(px - 1.4, py - 1, "-", 11, "B", "r"); t(px + 41, py - 1, "+", 11, "B")
t(14, by0 - 6.6, "Hold both real sockets side by side, slots facing you: write down where pin 1 is on each (D6). Go by that mark, not height.", 8)
# ---- the list
ROWS = [
 ("A", "Upper and lower deck on the table, all wires on, nothing else connected. BEFORE the big battery feeds them (step D11). Only 8 needs it: take 8 in 4.8 part A.", None),
 (1, "beep", "IN+", "VIN (1), then VIN (2)", "BEEP, both", "board turned round; wire 9, 10 or 11"),
 (2, "beep", "IN+", "IN-", "no beep", "plus and minus joined"),
 (3, "beep", "IN-", "square pad GND (2)", "BEEP", "a ground wire is missing"),
 (4, "beep", "5V", "IN-", "no beep", "hair of solder, diode or video sender"),
 (5, "beep", "3V3", "IN-", "no beep", "hair of solder at the small computer or a sensor"),
 (6, "ohms", "VIN (1)", "3V3", "over 1 000", "3V3 on a battery pad kills the computer"),
 (7, "diode", "OUT+", "5V", "0.15 to 0.45", "diode turned round or missing"),
 (8, "volts", "red clip", "black clip", "8.0, no minus", "clips touch nothing yet; then battery out"),
 ("B", "The frame, NO cell in it, ON plug out. BEFORE the cells go in (step D12). Only the NEW body (slot in the tail cover): the plastic test body never gets cells.", None),
 (9, "beep", "wide 1, 2, 3", "spring, strip, plate", "each its own", "1 spring, 2 strip, 3 plate. Other pairs: no beep"),
 (10, "volts", "cell's button", "cell's flat end", "3.7 to 4.2", "same within 0.05; tape ring first, on wood"),
 ("C", "Cells in, last joints done, ON plug still out. BEFORE the ON plug goes in (step D15). Volts only, one probe after the other.", None),
 (11, "volts", "wide 2; then wide 3", "wide 1; then wide 2", "3.7 to 4.2 each", "minus or 0: that cell is the wrong way round"),
 (12, "volts", "narrow 1; then 2", "IN-", "7.4 to 8.4; then 0", "first 0: board asleep. Second not 0: stop"),
]
y = by0 - 13; col = (14, 22, 33, 66, 97, 123); c.setFillGray(.88); c.rect(14 * mm, (y - 1.4) * mm, 182 * mm, 5 * mm, stroke=0, fill=1); c.setFillGray(0)
for x, s in zip(col, ("No.", "Meter", "Red probe", "Black probe", "Must be", "If not, or: look for")): t(x + 1, y, s, 8.5, "B")
y -= 6
for r in ROWS:
    if r[2] is None: y -= .6; t(15, y, r[0] + ".", 9.5, "B"); y = para(21, y, r[1], 170, 9, "B", 4) - 1.6; continue
    t(15, y, str(r[0]), 10, "B")
    for x, s, f in zip(col[1:], r[1:], ("A", "A", "A", "B", "A")): t(x + 1, y, s, 8.6, f)
    c.setLineWidth(.6); c.rect(191 * mm, (y - .9) * mm, 3.8 * mm, 3.8 * mm); c.setLineWidth(.2); c.line(14 * mm, (y - 2) * mm, 196 * mm, (y - 2) * mm); y -= 6.7
y -= .5
y = para(14, y, "All twelve ticked? Then the ON plug, in its key, into the NARROW socket. Nothing moves, nothing gets warm in 30 seconds. Otherwise pull it.", 182, 9.5, "B", 4.4)
y = para(14, y - .8, "The meter can not find: a motor that turns the wrong way (the key test does), a current sensor put in backwards (the web page says MISSING), a capacitor put in backwards (look: "
         "its striped leg has the BLACK wire, before it goes into its cup). Cells stay cold: touch them 5 minutes after they went in.", 182, 8.8)
t(14, max(y - 1.5, 9), "Calculated from the wiring plan, nothing measured on a real dart yet. Number 6 is a guess on the safe side: near 0 is the dangerous value.", 7.8); print("lowest line at", round(y, 1), "mm"); c.save()
