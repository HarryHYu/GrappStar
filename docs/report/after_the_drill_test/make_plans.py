#!/usr/bin/env python3
"""PLAN_YES.md, PLAN_HALF.md, PLAN_NO.md -> one page PDF each.   kedge/.venv/bin/python docs/report/after_the_drill_test/make_plans.py
Checks the calendars: every day from 24 December to 15 January once, at most 2 hours, nothing on 25 and 26 December."""
import datetime as dt
import os
import re
import sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../testkit/sled/cad"))
import make_pdf as M                                   # noqa: E402
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table     # noqa: E402
from pypdf import PdfReader                            # noqa: E402

MON = dict(Dec=(2026, 12), Jan=(2027, 1))


def calendar(txt):
    day, total = dt.date(2026, 12, 24), 0.0
    for a, b, mon, h in re.findall(r"^\| (\d+)(?: to (\d+))? (Dec|Jan) \|.*?\| ([\d.]+) \|[^|]*\|$", txt, flags=re.M):
        for d in range(int(a), int(b or a) + 1):
            assert dt.date(*MON[mon], d) == day, (day, a, b, mon)
            assert float(h) <= 2 and not (mon == "Dec" and d in (25, 26) and float(h)), (day, h)
            total += float(h); day += dt.timedelta(1)
    assert day == dt.date(2027, 1, 16), day
    return total


M.fonts(); W = M.A4[0] - 24 * M.mm
for n in ("YES", "HALF", "NO"):
    txt = open(f"{H}/PLAN_{n}.md", encoding="utf-8").read(); assert "\u2014" not in txt; hours = calendar(txt); out = f"{H}/PLAN_{n}.pdf"
    for M.FS in (10.8, 10.5, 10.2, 9.9, 9.6, 9.4, 9.2, 9.0, 8.8, 8.6, 8.4, 8.2, 8.0):            # the largest letters that fit on one page
        head, *body = txt.split("\n")
        st = [Paragraph(M.inline(head[2:]), M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=4))] + M.blocks(body, W)
        for x in st:
            if isinstance(x, Table) and x._cellvalues[0][0].text == "Day": x._argW = x._colWidths = [62, W - 62 - 36 - 150, 36, 150]
            elif isinstance(x, Table): x._argW = x._colWidths = [W / 2, W / 2]
        def foot(c, d): c.setFont("Sans", 7.5); c.drawRightString(M.A4[0] - 12 * M.mm, 5 * M.mm, "Calculated and planned, 24 December 2026. Print times are from a slicing program.")
        SimpleDocTemplate(out, pagesize=M.A4, leftMargin=12 * M.mm, rightMargin=12 * M.mm, topMargin=8 * M.mm, bottomMargin=9 * M.mm, title=f"Plan {n}", author="", invariant=1).build(st, onFirstPage=foot, onLaterPages=foot)
        if len(PdfReader(out).pages) == 1: break
    else: sys.exit(f"PLAN_{n} does not fit on one page")
    print(f"PLAN_{n}: one page, letters {M.FS}, {hours:g} hours in all")
