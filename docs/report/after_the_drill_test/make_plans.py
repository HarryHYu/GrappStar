#!/usr/bin/env python3
"""PLAN_YES.md, PLAN_HALF.md, PLAN_NO.md -> one page PDF each.   kedge/.venv/bin/python docs/report/after_the_drill_test/make_plans.py
Checks that no plan has days of its own: the calendar's day counts. Then it draws THREE_DOORS.pdf."""
import os
import re
import sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../testkit/sled/cad"))
import make_pdf as M                                   # noqa: E402
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table     # noqa: E402
from pypdf import PdfReader                            # noqa: E402

def no_days(n, txt):
    """The days stand in the calendar only. A plan names the step of the calendar, not the date."""
    assert "The calendar's day counts." in txt, n
    left = re.findall(r"\b\d+ (?:to \d+ )?(?:Dec|Jan)\w*", txt.replace("**Changed on 24 December:**", "")); assert not left, (n, left)
    rows = re.findall(r"^\| (?!In the calendar|---)([^|]+) \| [^|]+ \|[^|]*\|$", txt[txt.index("| In the calendar |"):], flags=re.M)
    assert rows[:3] == ["The drill again", "Garden, first morning", "Garden, second morning"], (n, rows)


M.fonts(); W = M.A4[0] - 24 * M.mm
for n in ("YES", "HALF", "NO"):
    txt = open(f"{H}/PLAN_{n}.md", encoding="utf-8").read(); assert "\u2014" not in txt; no_days(n, txt); out = f"{H}/PLAN_{n}.pdf"
    for M.FS in (10.8, 10.5, 10.2, 9.9, 9.6, 9.4, 9.2, 9.0, 8.8, 8.6, 8.4, 8.2):            # the largest letters that fit on one page
        head, *body = txt.split("\n")
        st = [Paragraph(M.inline(head[2:]), M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=4))] + M.blocks(body, W)
        for x in st:
            if isinstance(x, Table) and x._cellvalues[0][0].text == "In the calendar": x._argW = x._colWidths = [112, W - 112 - 118, 118]
            elif isinstance(x, Table): x._argW = x._colWidths = [W / 2, W / 2]
        def foot(c, d): c.setFont("Sans", 7.5); c.drawRightString(M.A4[0] - 12 * M.mm, 5 * M.mm, "Calculated and planned, 24 December 2026. Print times are from a slicing program.")
        SimpleDocTemplate(out, pagesize=M.A4, leftMargin=12 * M.mm, rightMargin=12 * M.mm, topMargin=8 * M.mm, bottomMargin=9 * M.mm, title=f"Plan {n}", author="", invariant=1).build(st, onFirstPage=foot, onLaterPages=foot)
        if len(PdfReader(out).pages) == 1: break
    else: sys.exit(f"PLAN_{n} does not fit on one page")
    print(f"PLAN_{n}: one page, letters {M.FS}")


# ---- the overview: one picture, three doors
def three_doors():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen.canvas import Canvas
    from PIL import Image
    R = os.path.abspath(H + "/../../.."); PW, PH = landscape(M.A4); out = H + "/THREE_DOORS.pdf"; m = 28
    c = Canvas(out, pagesize=(PW, PH), invariant=1); c.setTitle("Three doors")

    def pic(fn, x, y, w, h, crop=None):
        im = Image.open(fn).convert("RGB"); im = im.crop(crop) if crop else im; k = min(w / im.width, h / im.height)
        c.drawImage(ImageReader(im), x + (w - im.width * k) / 2, y + (h - im.height * k) / 2, im.width * k, im.height * k)

    def text(t, x, top, w, size, bold=False, gap=3):
        p = Paragraph(M.inline(t), M.style("d", fontName="Sans-Bold" if bold else "Sans", fontSize=size, leading=size * 1.2, spaceAfter=0)); h = p.wrap(w, 999)[1]; p.drawOn(c, x, top - h); return top - h - gap

    text("Three doors: what happens after the drill test", m, PH - 18, PW - 2 * m, 19, True)
    pic(R + "/docs/next_version/drill_bite/img/bite.png", m, PH - 208, 370, 158)
    y = text("Turn one drill into the ground: 150 g, 300 g, 1 kg.", 415, PH - 56, PW - 415 - m, 13, True, 6)
    y = text("Sheet: BITE_TEST. **Yes** = past 2 cm and still going. **No** = under 1 cm after 40 turns.", 415, y, PW - 415 - m, 11.5, gap=6)
    y = text("Three tries are few. So do it again another day, then choose your door. **A no counts only when a bed, dug that day, said no too.** The calendar's day counts.", 415, y, PW - 415 - m, 11.5, gap=6)
    text("**Test not done when you have to choose? Take the middle door, road B,** and do the test in the first dry hour.", 415, y, PW - 415 - m, 11.5)
    gap = 14; w = (PW - 2 * m - 2 * gap) / 3; top, bot = PH - 240, 26
    doors = [("YES", "It goes in at 150 g in ordinary ground, also held flat.", H + "/img/dart.png", None, "the dart's soft parts, 40 min",
              "The two garden mornings. After both hand-ins: one drill with its motor, then the plastic dart with one motor on a cable.", "PLAN_YES"),
             ("HALF", "Only with more push, or only in a bed dug today.", R + "/docs/next_version/drill_bite/tips.png", (150, 60, 1235, 630), "four drill ends, 1.9 h. Road B, with dry sand in reach: first the salt test, 3.4 h",
              "Measure why with the rod. Then try four ends side by side.", "PLAN_HALF"),
             ("NO", "Not even at 1 kg, also not in the bed. Check first: turned the right way?", R + "/docs/next_version/anchor_tests/img/pieces.png", None, "four drill ends, 1.9 h. With dry sand in reach: first the salt test, 3.4 h",
              "Wire nothing. Pull other shapes out of the garden, 58 times.", "PLAN_NO")]
    for i, (name, when, fn, crop, prints, do, page) in enumerate(doors):
        x = m + i * (w + gap); cx = x + w / 2
        c.setLineWidth(1.6); c.setStrokeColor(colors.black); c.line(PW / 2, PH - 214, cx, top + 7)
        c.setFillColor(colors.black); p = c.beginPath(); p.moveTo(cx - 5, top + 9); p.lineTo(cx + 5, top + 9); p.lineTo(cx, top); p.close(); c.drawPath(p, fill=1)
        c.roundRect(x, bot, w, top - bot, 8)
        t = text(name, x + 10, top - 6, w - 20, 21, True, 4); t = text(when, x + 10, t, w - 20, 11.5, gap=4)
        t = min(t, top - 66); pic(fn, x + 8, t - 134, w - 16, 130, crop); t -= 144
        t = text("**Print next:** " + prints + ".", x + 10, t, w - 20, 11.5, gap=5); t = text("**Do:** " + do, x + 10, t, w - 20, 11.5, gap=5)
        t = text("Read: " + page, x + 10, t, w - 20, 11.5, True); assert t > bot, (name, t)
    c.setFont("Sans-Bold", 10.5); c.drawString(m, 11, "Behind every door: garden plate first, no strong black dart parts. Launcher before Conrad is handed in: YES and HALF only the key test and plate 1, NO nothing.")
    c.save(); assert len(PdfReader(out).pages) == 1; print("THREE_DOORS: one page")


three_doors()
