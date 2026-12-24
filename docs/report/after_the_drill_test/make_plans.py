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


# ---- one page: the three answers side by side. The rule is the one of testkit/analyse.py (do_s2), docs/build/test_doors.py holds both together
def three_doors():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape
    from reportlab.platypus import TableStyle
    PG = landscape(M.A4); out = H + "/THREE_DOORS.pdf"; m = 26; w = PG[0] - 2 * m
    rows = [("", "YES", "HALF", "NO"),
            ("How you recognise it",
             "150 g, ordinary ground:<br/><b>leaning</b> at least 2 of 3 are a yes,<br/><b>AND flat</b> at least 2 of 3 are a yes,<br/><b>AND</b> leaning, the right way is at least 1 cm deeper than the WRONG way (middle of three, at 40 turns).",
             "<b>Not YES and not NO.</b> For example: only with more push. Only in the dug bed. Leaning yes, flat no. It stops between 1 and 2 cm. The WRONG way goes as deep: your hand did it.",
             "1 kg: <b>all 3</b> tries in ordinary ground <b>AND all 3</b> in the dug bed stay under 1 cm after 40 turns. <b>NO counts only if the drill was also tried in moist or watered ground.</b> Both dry: \"Too dry to say. Water one spot (one can, two evenings before) and try again.\" One of the six gets to 1 cm or more: HALF."),
            ("The ten tries on the other day",
             "10 leaning, 150 g. <b>10 flat, only 50 g</b>, the dart at its best, leg out in front.<br/>Fewer than 5 of 10 on one of the two lines: HALF.",
             "The lowest push with 2 of 3 yes, 10 times. After that it is still HALF.",
             "The other drill, a second place, 1 kg: 5 in ordinary ground, 5 in the bed. One gets to 1 cm or more: HALF."),
            ("The same evening", "Look at your pull numbers. 5 cm deep and under 0.2 kg: it goes in but does not hold. Still YES, but no black dart for this soil.",
             "Write one line: \"It goes in with __ g in __ ground. It does not with __ g in __ ground.\"",
             "Look again: turned the right way (two dents on the thick end: right, one: left)? Point whole? If not: those tries do not count, do them again."),
            ("Print next", "Spares for the garden, 2 h 52. Then the key test, 50 min.", "Spares for the garden, 2 h 52. Then the four drill ends, 1.9 h, and the key test, 50 min.", "Spares for the garden, 2 h 52. Then the four drill ends, 1.9 h."),
            ("Do NOT", "No motor, no battery, no winch, no black parts before both hand-ins.", "The same as YES. And do not call it a yes.", "Print nothing of the launcher, no black parts. Wire nothing."),
            ("What the film says", "\"One drill, turned by hand, went in __ of 10 times.\"<br/>Not: \"The anchor works.\"", "\"It went in here, __ of __ times, and not there, __ of __.\"<br/>Always both.", "\"It did not go in, 0 of __ times. We measured why.\"<br/>Leave out shot C."),
            ("Read now", "Plan YES, sheet 2", "Plan HALF, sheet 3", "Plan NO, sheet 4")]
    for fs in (12, 11.7, 11.4, 11, 10.7, 10.4, 10.1, 9.8, 9.5):
        b, h, d = M.style("b", fontSize=fs, leading=fs * 1.19, spaceAfter=0), M.style("h", fontName="Sans-Bold", fontSize=fs, leading=fs * 1.19, spaceAfter=0), M.style("d", fontName="Sans-Bold", fontSize=20, leading=23, spaceAfter=0)
        t = Table([[Paragraph(x, d if i == 0 else h if j == 0 or i == len(rows) - 1 else b) for j, x in enumerate(r)] for i, r in enumerate(rows)], colWidths=[84] + [(w - 84) / 3] * 3)
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .8, colors.black), ("LINEBEFORE", (1, 0), (-1, -1), 1.8, colors.black), ("BOX", (0, 0), (-1, -1), 1.8, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5), ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
        q = M.style("q", fontSize=fs + .3, leading=(fs + .3) * 1.22, spaceAfter=3.5)
        st = [Paragraph("Three doors: which answer did the drill test give?", M.style("h1", fontName="Sans-Bold", fontSize=18, leading=21, spaceAfter=3)),
              Paragraph("Lay your filled drill sheet beside this page. <b>One try is a yes</b> = past 2 cm and still going (at 40 turns deeper than at 20), or all the way in, about 6 cm. <b>One try is a no</b> = under 1 cm after 40 turns. 1 to 2 cm is neither. 1 cm = 10 mm.", q),
              Paragraph("<b>1. Is it YES?</b> Take that column, and read <b>the ten tries</b>: they can still make it HALF. &nbsp; <b>2. If not: is it NO?</b> &nbsp; <b>3. If not: is a line still empty? Read the next sentence.</b> &nbsp; <b>4. Else it is HALF.</b>", q),
              Paragraph("<b>A line is still empty?</b> For ordinary ground with 150 g you need three lines: leaning, flat and the WRONG way. One of them empty: <b>no door yet</b>, do it first. Not YES, and one try with 1 kg got to 1 cm or more: HALF, you need no more. Not YES, and all tries with 1 kg so far under 1 cm, but not all six done: <b>no door yet</b>, do the rest first and print only the spares. You must choose today, but rain stopped the test? Work with plan HALF until it is done.", q), t,
              Paragraph("Middle of three: of 4, 9 and 30 mm it is 9. Hand-ins: the two competitions. Key test: four small pieces for the steel bearing of the launcher. Behind every door come the two garden mornings, up to 58 pulls. The days are in the calendar.", M.style("z", fontSize=fs, leading=fs * 1.2, spaceBefore=4, spaceAfter=0))]
        SimpleDocTemplate(out, pagesize=PG, leftMargin=m, rightMargin=m, topMargin=16, bottomMargin=12, title="Three doors", author="", invariant=1).build(st)
        if len(PdfReader(out).pages) == 1: break
    else: sys.exit("THREE_DOORS does not fit on one page")
    print(f"THREE_DOORS: one page, letters {fs}")


three_doors()
