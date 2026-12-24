#!/usr/bin/env python3
"""Make the PDFs of docs/safety from the Markdown files beside this script. The Markdown is the text, the PDF is only a print of it.

Run from the repo folder:  kedge/.venv/bin/python docs/safety/make_safety.py  (needs reportlab)
A line that starts with !! is one of the five big rules on a test day card.
A line  <!-- widths 20 30 50 -->  before a table sets the widths of its columns (shares, any numbers).
A line  <!-- new page -->  starts a new page.
These papers (all but the hazard analysis) must come out as ONE page each (the risk assessment two: launcher, small tests); the script stops with an error when one does not.
"""
import os
import re
import sys

from reportlab import rl_config as _rl
_rl.invariant = 1    # no build time in the PDF: the same text makes the same file, so two branches do not clash
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

rl_config.canvas_basefontname = "Sans"     # no font in the PDF that is not embedded
HERE = os.path.dirname(os.path.abspath(__file__))
# file, landscape, text size, table size, True = one page only, a number = so many pages
PAPERS = [("FOR_A_PARENT", False, 10.0, 9.6, True), ("RISK_ASSESSMENT", True, 8.6, 8.1, 2), ("TEST_DAY_CARD_HAND", False, 9.4, 8.9, True), ("TEST_DAY_CARD_MOTOR", False, 8.9, 8.5, True),
          ("EMERGENCY_CARD", False, 9.8, 9.4, True), ("BATTERY_CARD", False, 11.0, 10.4, True),
          ("SMALL_TESTS_CARD", False, 9.5, 9.0, True),
          ("WINCH_FOR_A_PARENT", False, 10.4, 10.0, True),
          ("HAZARD_ANALYSIS", True, 8.3, 7.1, False)]
K = colors.black


def fonts():
    lib = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf")
    mac = ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf")
    for d, fs in (("/usr/share/fonts/truetype/liberation", lib), ("/System/Library/Fonts/Supplemental", mac), ("/Library/Fonts", mac)):
        if all(os.path.exists(os.path.join(d, f)) for f in fs):
            for n, f in zip(("Sans", "Sans-Bold", "Sans-Italic", "Sans-BoldItalic"), fs):
                pdfmetrics.registerFont(TTFont(n, os.path.join(d, f)))
            registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-BoldItalic")
            return
    sys.exit("Liberation Sans or Arial not found")


def inline(t):
    t = t.replace("&", "&amp;").replace("<br>", "\n").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
    t = t.replace("[ ]", "\u25a1").replace("`", "")
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((http[^)]+)\)", r"\1 (\2)", t)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)


def make(name, land, fs, ts, one):
    page = landscape(A4) if land else A4
    mx, my = 12 * mm, 10 * mm
    W = page[0] - 2 * mx
    body = ParagraphStyle("b", fontName="Sans", fontSize=fs, leading=fs * 1.24, textColor=K, spaceAfter=fs * .3)
    cell = ParagraphStyle("c", parent=body, fontSize=ts, leading=ts * 1.2, spaceAfter=0)
    head = ParagraphStyle("h", parent=cell, fontName="Sans-Bold")
    hs = {1: ParagraphStyle("h1", parent=body, fontName="Sans-Bold", fontSize=fs * 1.75, leading=fs * 2.05, spaceAfter=fs * .35),
          2: ParagraphStyle("h2", parent=body, fontName="Sans-Bold", fontSize=fs * 1.22, leading=fs * 1.5, spaceBefore=fs * .5, spaceAfter=fs * .2, keepWithNext=1),
          3: ParagraphStyle("h3", parent=body, fontName="Sans-Bold", spaceBefore=fs * .4, spaceAfter=fs * .15, keepWithNext=1)}
    lines = open(os.path.join(HERE, name + ".md"), encoding="utf-8").read().splitlines()
    story, title, widths, i = [], name, None, 0
    while i < len(lines):
        s = lines[i].strip()
        i += 1
        if not s:
            continue
        m = re.match(r"<!-- widths ([\d. ]+) -->", s)
        if m:
            widths = [float(x) for x in m.group(1).split()]
            continue
        if s == "<!-- new page -->":
            story.append(PageBreak())
            continue
        if s.startswith("<!--"):
            continue
        if s.startswith("!! "):                              # one of the five big rules
            story.append(Paragraph(inline(s[3:]), ParagraphStyle("big", parent=body, fontName="Sans-Bold", fontSize=13.5, leading=16.5, leftIndent=7 * mm, firstLineIndent=-7 * mm, spaceAfter=2)))
            continue
        m = re.match(r"(#+) (.*)", s)
        if m:
            lvl = min(3, len(m.group(1)))
            if lvl == 1 and title == name:                   # the first heading names the paper
                title = m.group(2)
            big = ParagraphStyle("call", parent=hs[1], fontSize=26, leading=27, spaceAfter=2) if m.group(2) == "CALL 000" else hs[lvl]      # the biggest thing on the card
            story.append(Paragraph(inline(m.group(2)), big))
            continue
        m = re.match(r'!\[([^\]]*)\]\(([^ )]+)(?: "(\d+) mm")?\)', s)
        if m:
            p = os.path.join(HERE, m.group(2))
            iw, ih = ImageReader(p).getSize()
            w = min(W, float(m.group(3) or 1000) * mm)
            story += [Image(p, width=w, height=w * ih / iw), Spacer(1, 2)]
            continue
        if s.startswith("|"):
            rows = []
            i -= 1
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = lines[i].strip()
                if not re.match(r"^\|[\s:|-]*-[\s:|-]*\|$", r):
                    rows.append([c.strip() for c in r.strip("|").split("|")])
                i += 1
            nohead = not any(rows[0])                    # an empty first row: a table without a heading
            rows = rows[1:] if nohead else rows
            n = len(rows[0])
            assert all(len(r) == n for r in rows), (name, [r for r in rows if len(r) != n][:1])
            ws = widths or [1] * n
            assert len(ws) == n, (name, rows[0], ws)
            data = [[Paragraph(inline(c), head if ri == 0 and not nohead else cell) for c in r] for ri, r in enumerate(rows)]
            t = Table(data, colWidths=[W * x / sum(ws) for x in ws], repeatRows=0 if nohead else 1)
            t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("GRID", (0, 0), (-1, -1), .5, K), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 3),
                                   ("RIGHTPADDING", (0, 0), (-1, -1), 3), ("TOPPADDING", (0, 0), (-1, -1), 6.5 if nohead and n == 3 else 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5 if nohead and n == 3 else 2)]))
            story += [t, Spacer(1, fs * .5)]
            widths = None
            continue
        m = re.match(r"([-*]|\d+\.) (.*)", s)
        if m:
            st = ParagraphStyle("li", parent=body, leftIndent=5.5 * mm, bulletIndent=.5 * mm, bulletFontName="Sans-Bold", bulletFontSize=fs, spaceAfter=fs * .15)
            story.append(Paragraph(inline(m.group(2)), st, bulletText="-" if m.group(1) in "-*" else m.group(1)))
            continue
        while i < len(lines) and lines[i].strip() and not re.match(r"[|#!<]|[-*] |\d+\. ", lines[i].strip()):
            s += " " + lines[i].strip()
            i += 1
        story.append(Paragraph(inline(s), body))
    out = os.path.join(HERE, name + ".pdf")
    pages = [0]

    def foot(c, d):
        pages[0] = d.page
        c.setFont("Sans", 7)
        c.drawString(mx, 5 * mm, title)
        if one is not True:
            c.drawRightString(page[0] - mx, 5 * mm, str(d.page))

    def canv(*a, **k):
        k.setdefault("initialFontName", "Sans")
        return Canvas(*a, **k)

    d = SimpleDocTemplate(out, pagesize=page, leftMargin=mx - 6, rightMargin=mx - 6, topMargin=my - 6, bottomMargin=my - 2, title=title, author="", subject="", creator="")
    d.build(story, onFirstPage=foot, onLaterPages=foot, canvasmaker=canv)
    print(f"{out}: {pages[0]} page(s)")
    return pages[0] == int(one) or not one


if __name__ == "__main__":
    fonts()
    want = sys.argv[1:]
    if not want or "SMALL_TESTS_CARD" in want:
        import small_tests                                   # its table of stop kilos comes out of the test sheets
        small_tests.write()
    ok = [make(*p) for p in PAPERS if not want or p[0] in want]
    sys.exit(0 if all(ok) else "a paper has too many pages")
