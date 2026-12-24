"""LESS.md -> LESS.pdf, two pages at most, black on white.   python make_less.py"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../testkit/sled/cad")); sys.dont_write_bytecode = True
import make_pdf as M
from reportlab.platypus import Paragraph, PageBreak, SimpleDocTemplate, Table
from pypdf import PdfReader
if __name__ == "__main__":
    M.fonts(); W = M.A4[0] - 26 * M.mm; t = open(H + "/LESS.md", encoding="utf-8").read(); out = H + "/LESS.pdf"
    for M.FS in (10.4, 10.1, 9.8, 9.5, 9.2, 9, 8.8, 8.6):
        head, *body = t.split("\n## ")[0].split("\n"); st = [Paragraph(M.inline(head[2:]), M.style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=4))] + M.blocks(body, W)
        for part in t.split("\n## ")[1:]: h, *body = part.split("\n"); st += [PageBreak()] * h.startswith("3.") + [Paragraph(M.inline(h), M.style("h2", fontName="Sans-Bold", fontSize=12.5, leading=15, spaceBefore=8, spaceAfter=3))] + M.blocks(body, W)
        for x in st:
            if isinstance(x, Table) and len(x._cellvalues[0]) == 2: x._argW = x._colWidths = [W * .54, W * .46]
        def foot(c, d): c.setFont("Sans", 7.5); c.drawRightString(M.A4[0] - 13 * M.mm, 5 * M.mm, "Calculated, 24 December 2026. Nothing has been tested yet.")
        SimpleDocTemplate(out, pagesize=M.A4, leftMargin=13 * M.mm, rightMargin=13 * M.mm, topMargin=9 * M.mm, bottomMargin=10 * M.mm, title="Plan LESS", author="", invariant=1).build(st, onFirstPage=foot, onLaterPages=foot)
        if len(PdfReader(out).pages) <= 2: print("LESS: two pages, letters", M.FS); break
    else: sys.exit("LESS does not fit on two pages")
