#!/usr/bin/env python3
"""SLED.md -> SLED.pdf (3 pages) and FORM.pdf (3 pages). The Markdown is the text.   python testkit/sled/cad/make_pdf.py   (needs reportlab, pypdf)"""
import os
import re
import sys

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether, PageBreak

rl_config.canvas_basefontname = "Sans"
HERE = os.path.dirname(os.path.abspath(__file__)); SLED = os.path.dirname(HERE); K = colors.black
FS = float(os.environ.get("SLED_FS", 9.3))


def fonts():
    for d, fs in (("/usr/share/fonts/truetype/liberation", ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")), ("/System/Library/Fonts/Supplemental", ("Arial.ttf", "Arial Bold.ttf")), ("/Library/Fonts", ("Arial.ttf", "Arial Bold.ttf"))):
        if all(os.path.exists(os.path.join(d, f)) for f in fs):
            pdfmetrics.registerFont(TTFont("Sans", os.path.join(d, fs[0]))); pdfmetrics.registerFont(TTFont("Sans-Bold", os.path.join(d, fs[1])))
            registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans", boldItalic="Sans-Bold"); return
    sys.exit("Liberation Sans or Arial not found")


def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("`", "")
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def style(n, **k): return ParagraphStyle(n, **{**dict(fontName="Sans", fontSize=FS, leading=FS * 1.2, textColor=K, spaceAfter=FS * .32), **k})


def table(rows, w):
    c, h = style("c", fontSize=FS - .3, leading=(FS - .3) * 1.15, spaceAfter=0), style("ch", fontName="Sans-Bold", fontSize=FS - .3, leading=(FS - .3) * 1.15, spaceAfter=0)
    n = len(rows[0]); ln = [max(8, max(len(r[i]) for r in rows)) ** .75 for i in range(n)]
    t = Table([[Paragraph(inline(x), h if i == 0 else c) for x in r] for i, r in enumerate(rows)], colWidths=[w * a / sum(ln) for a in ln], hAlign="LEFT", splitByRow=0)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, K), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.3), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return t


def blocks(lines, w):
    out, i = [], 0
    b, li = style("b"), style("li", leftIndent=12, bulletIndent=0, bulletFontName="Sans", bulletFontSize=FS, spaceAfter=FS * .16)
    while i < len(lines):
        l = lines[i].rstrip()
        if not l: i += 1; continue
        if l.startswith("|"):
            r = []
            while i < len(lines) and lines[i].startswith("|"): r.append([x.strip() for x in lines[i].strip().strip("|").split("|")]); i += 1
            out += [table([r[0]] + r[2:], w), Spacer(1, FS * .5)]; continue
        m = re.match(r"(-|\d+\.) (.*)", l)
        out.append(Paragraph(inline(m[2]), li, bulletText="\u2022" if m[1] == "-" else m[1]) if m else Paragraph(inline(l), b)); i += 1
    return out


def sled_pdf():
    W = A4[0] - 24 * mm; txt = open(SLED + "/SLED.md", encoding="utf-8").read(); assert "\u2014" not in txt
    head, *secs = re.split(r"^## ", txt, flags=re.M); hl = head.split("\n"); st = []
    st.append(Paragraph(inline(hl[0][2:]), style("h1", fontName="Sans-Bold", fontSize=15, leading=18, spaceAfter=4))); st += blocks(hl[1:], W)
    h2 = style("h2", fontName="Sans-Bold", fontSize=FS + 2.2, leading=(FS + 2.2) * 1.2, spaceBefore=4, spaceAfter=2)
    for s in secs:
        title, *body = s.split("\n"); pic = next((l for l in body if l.startswith("![")), None); st.append(Paragraph(inline(title), h2))
        if not pic:
            q = blocks(body, W); st[-1] = KeepTogether([st[-1], q[0]]); st += q[1:]; continue
        body = [l for l in body if l != pic]; fn = os.path.join(SLED, re.search(r"\((.*?)\)", pic)[1]); iw, ih = ImageReader(fn).getSize(); pw = 88 * mm; ph = pw * ih / iw; tw = W - pw - 4 * mm
        fl = blocks(body, tw); used, k = 0, 0                  # what fits beside the picture stands beside it, the rest below in full width
        while k < len(fl) and not isinstance(fl[k], Table):
            hgt = fl[k].wrap(tw, 9999)[1] + fl[k].getSpaceAfter()
            if used + hgt > ph + 16: break
            used += hgt; k += 1
        side = Table([[Image(fn, pw, ph), fl[:k]]], colWidths=[pw + 4 * mm, tw]); side.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")] + [(p, (0, 0), (-1, -1), 0) for p in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]))
        st[-1] = KeepTogether([st[-1], side])
        st += [Spacer(1, 3)] + blocks(body, W)[k:]             # the same text at full width, from where the side ran out
    def foot(c, d): c.setFont("Sans", 7.5); c.drawRightString(A4[0] - 12 * mm, 6 * mm, f"Test sled, page {d.page}. Calculated and guessed numbers, nothing tested.")
    SimpleDocTemplate(SLED + "/SLED.pdf", pagesize=A4, leftMargin=12 * mm, rightMargin=12 * mm, topMargin=9 * mm, bottomMargin=10 * mm, title="Test sled", author="", invariant=1).build(st, onFirstPage=foot, onLaterPages=foot)


def form_pdf():
    P = landscape(A4); W = P[0] - 20 * mm; b = style("b", fontSize=8.6, leading=10.8, spaceAfter=3); c = style("c", fontSize=8.2, leading=9.4, spaceAfter=0); h = style("ch", fontName="Sans-Bold", fontSize=8, leading=9.2, spaceAfter=0)
    st = [Paragraph("Test sled: form for one day and one ground", style("h1", fontName="Sans-Bold", fontSize=14, leading=17, spaceAfter=3)),
          Paragraph("Date: ____________ &nbsp; Place: ______________________ &nbsp; Ground (grass, bed, damp sand, dry sand): ________________ &nbsp; Rained in the last 2 days: yes / no &nbsp; Who: ________________", b),
          Paragraph("Weighed: launcher ______ kg, board ______ kg, one bottle or brick ______ kg. &nbsp; Scale check: 1 kg shows ______ kg. &nbsp; Springs fitted: ____ (none before step 7). &nbsp; Program knows it: \u25a1", b),
          Paragraph("Before each pull: \u25a1 plug out while hands are near &nbsp; \u25a1 glasses &nbsp; \u25a1 everybody behind the machine and 3 m beside the rope &nbsp; \u25a1 cords and wedges tight &nbsp; \u25a1 film runs &nbsp; \u25a1 arms of the dart fully down", b)]
    head = ["test", "kg_total<br/>(all on the board)", "slope_deg", "scale_kg", "metres", "seconds", "result (circle one)", "note, film number", "left_out?<br/>(why)"]
    pages = [("Page 1: step 2, how hard is it to move", [("needs", 18, "")]), ("Page 2: steps 3 and 4, tipping and winch", [("tips", 3, ""), ("winch", 12, "")]), ("Page 3: steps 5 and 6, anchor, all together", [("anchor", 5, "slipped / held"), ("free", 10, "free / slipped / tipped / stuck")])]
    top, st = st, []
    for no, (name, rows) in enumerate(pages):
        d = [[Paragraph(x, h) for x in head]]; cross = []; i = 1
        for t, n, r in rows:
            for _ in range(n): d.append([Paragraph(f"<b>{t}</b>", c), "", "", "", "", "", Paragraph(r, c), "", ""])
            for col in dict(needs=(4, 5, 6), tips=(4, 5, 6), winch=(1, 2, 6), anchor=(1, 2, 4, 5), free=(4, 5))[t]: cross.append(("BACKGROUND", (col, i), (col, i + n - 1), colors.HexColor("#dddddd")))      # grey: not needed for this test
            cross.append(("LINEABOVE", (0, i), (-1, i), 1.4, K)); i += n
        wd = [16, 27, 19, 20, 17, 18, 56, 74, 30]; t = Table(d, colWidths=[W * x / sum(wd) for x in wd], rowHeights=[9 * mm] + [8 * mm] * (len(d) - 1))
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .5, K), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 1), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 2)] + cross))
        st += ([PageBreak()] if no else top) + [Paragraph(f"<b>{name}</b>" + ("" if not no else " &nbsp; Date: ____________ &nbsp; Ground: ______________________ &nbsp; Before each pull: the boxes on page 1"), b), t, Spacer(1, 3)]
    st += [Paragraph("scale_kg: <b>needs</b> and <b>winch</b> the steady number while it moves, <b>tips</b> when the rear just lifts, <b>anchor</b> and <b>free</b> the highest number. Held = you stopped before it moved 5 cm. Grey: leave empty. The names are the columns of template.csv.", style("s", fontSize=8, leading=9.6, spaceAfter=0))]
    SimpleDocTemplate(SLED + "/FORM.pdf", pagesize=P, leftMargin=10 * mm, rightMargin=10 * mm, topMargin=8 * mm, bottomMargin=6 * mm, title="Test sled form", author="", invariant=1).build(st)


if __name__ == "__main__":
    from pypdf import PdfReader
    fonts(); sled_pdf(); form_pdf()
    n, m = (len(PdfReader(SLED + f).pages) for f in ("/SLED.pdf", "/FORM.pdf")); print("SLED.pdf", n, "pages, FORM.pdf", m)
    assert n == 3 and m == 3
