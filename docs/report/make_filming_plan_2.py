#!/usr/bin/env python3
"""FILMING_PLAN_2.md -> FILMING_PLAN_2.pdf, at most 3 pages.   kedge/.venv/bin/python docs/report/make_filming_plan_2.py
Uses the small Markdown reader of testkit/sled/cad/make_pdf.py."""
import os
import re
import sys

sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "../../testkit/sled/cad"))
os.environ.setdefault("SLED_FS", "8.9")
import make_pdf as M                                   # noqa: E402
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Table     # noqa: E402
from pypdf import PdfReader                            # noqa: E402

M.fonts(); W = M.A4[0] - 24 * M.mm; st = []
txt = open(H + "/FILMING_PLAN_2.md", encoding="utf-8").read(); assert "\u2014" not in txt
# the clock of the cuts: no holes, and the words fit at 2.4 a second
end = 0
for a, b, c, d, w in re.findall(r"^\| (\d):(\d\d) to (\d):(\d\d) \|.*\| (.*?) \|$", txt, flags=re.M):
    t0, t1 = int(a) * 60 + int(b), int(c) * 60 + int(d); n = 0 if w.startswith("(") else len(w.split())
    assert t0 in (0, 122) or t0 == end, (t0, end); assert n <= 2.4 * (t1 - t0), (a + ":" + b, n, "words, room for", 2.4 * (t1 - t0)); end = t1
for c, room in ((1, 2.4 * 25 - 16), (2, 2.4 * 12)):     # the two stories: beside the 16 words that are already in Conrad's part
    for l in re.findall(r"^\| [ABC]: .*$", txt, flags=re.M):
        n = len(l.strip("| ").split(" | ")[c].split()); assert n <= room, (n, "words, room for", room, l)
for part in re.split(r"\n(?=## |\*\*\d\. )", txt):     # a heading or a numbered shot starts a block that stays together
    head, *body = part.split("\n")
    if head.startswith("# "): q = [Paragraph(M.inline(head[2:]), M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=4))]
    elif head.startswith("## "): q = [Paragraph(M.inline(head[3:]), M.style("h2", fontName="Sans-Bold", fontSize=M.FS + 2.2, leading=(M.FS + 2.2) * 1.2, spaceBefore=4, spaceAfter=2))]
    else: q = M.blocks([head], W)
    q += M.blocks(body, W)
    for x in q:                                        # the tables of the cuts: time on one line
        if isinstance(x, Table) and x._cellvalues[0][0].text == "Time": x._argW = x._colWidths = [60, 150, W - 210]
    if head.startswith("## Cut A"):                    # long: its first table may run over the page, with its head again
        i = next(i for i, x in enumerate(q) if isinstance(x, Table)); q[i].splitByRow, q[i].repeatRows = 1, 1
        st += [KeepTogether(q[:i])] + q[i:]
    else: st.append(KeepTogether(q))
def foot(c, d): c.setFont("Sans", 7.5); c.drawRightString(M.A4[0] - 12 * M.mm, 6 * M.mm, f"Filming plan 2, page {d.page}")
out = H + "/FILMING_PLAN_2.pdf"
SimpleDocTemplate(out, pagesize=M.A4, leftMargin=12 * M.mm, rightMargin=12 * M.mm, topMargin=9 * M.mm, bottomMargin=10 * M.mm, title="Filming plan 2", author="", invariant=1).build(st, onFirstPage=foot, onLaterPages=foot)
n = len(PdfReader(out).pages); print(n, "pages"); assert n <= 3
