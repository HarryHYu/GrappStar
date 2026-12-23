"""The measuring card for the wiper gearbox (stage 0): a flat U with round holes at known places, 1.2 mm thick.

    ../kedge/.venv/bin/python -m tools.measure_card [--out stages/0_measuring_card]

Writes measuring_card.3mf / .stl and measuring_card_paper.pdf (the same dots to print on A4 paper at 100 percent).
The dot places live in tools/measure_photo.py (pattern()), so the card and the script cannot disagree.
"""
from __future__ import annotations

import argparse
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from cad.lib import prim, tf                       # noqa: E402
from tools import measure_photo as MP              # noqa: E402

COL = dict(card="#e9eaec")


def card_solid():
    P, D = MP.pattern()
    W, H, m, t = (MP.NX - 1) * MP.PITCH, (MP.NY - 1) * MP.PITCH, MP.MARGIN, MP.CARD_T
    s = prim.extrude(prim.rrect_cs(W + 2 * m, H + 2 * m, 9.0), t).translate((W / 2, H / 2, 0))
    # the opening of the U: x 24.5 .. W - 24.5, from y 24.5 out over the far end, inside corners rounded
    a, r = MP.PITCH + m, 6.0
    win = prim.extrude(prim.rrect_cs(W - 2 * a, 2 * H, r), t + 2, z=-1).translate((W / 2, a + H, 0))
    s = s - win
    s = prim.diff(s, [prim.cyl(d / 2, t + 2, x, y, -1, seg=96 if d > 10 else 64) for (x, y), d in zip(P, D)])
    return s


def paper_pdf(fn):
    """The same dots, black on an A4 sheet on its side."""
    from reportlab import rl_config as _rl
    _rl.invariant = 1    # no build time in the PDF: the same text makes the same file, so two branches do not clash
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.pdfgen.canvas import Canvas
    from tools.pack import fonts
    reg, bold, _ = fonts()
    P, D = MP.pattern()
    pw, ph = landscape(A4)
    c = Canvas(fn, pagesize=(pw, ph), initialFontName=reg)
    c.setTitle("Measuring card, paper version")
    c.setAuthor("")
    c.setCreator("")
    c.setProducer("")
    x0, y0 = (pw / mm - (MP.NX - 1) * MP.PITCH) / 2, (ph / mm - (MP.NY - 1) * MP.PITCH) / 2
    for (x, y), d in zip(P, D):
        c.circle((x0 + x) * mm, (y0 + y) * mm, d / 2 * mm, stroke=0, fill=1)
    c.setFont(reg, 9)
    tx = x0 + 30
    for k, s in enumerate(["Print at 100 percent (actual size, not fit to page).",
                           "Check: this line must be 100 mm long. If it is not, use the 3D printed card."]):
        c.drawString(tx * mm, (y0 + 34 - 5 * k) * mm, s)
    c.setLineWidth(0.6)
    yl = y0 + 24.5
    c.line(tx * mm, yl * mm, (tx + 100) * mm, yl * mm)
    for x in (tx, tx + 100):
        c.line(x * mm, (yl - 1.5) * mm, x * mm, (yl + 1.5) * mm)
    c.showPage()
    c.save()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(BASE, "stages", "0_measuring_card"))
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    from tools.pack import write_3mf
    s = card_solid()
    tm = prim.to_trimesh(s)
    assert tm.is_watertight and prim.shells(s) == 1
    lo, hi = prim.bbox(s)
    tm.apply_translation([128 - (lo[0] + hi[0]) / 2, 128 - (lo[1] + hi[1]) / 2, 0])
    tm.export(os.path.join(a.out, "measuring_card.stl"))
    write_3mf(os.path.join(a.out, "measuring_card.3mf"), [("measuring_card", tm)])
    paper_pdf(os.path.join(a.out, "measuring_card_paper.pdf"))
    print("card", [round(h - l, 1) for l, h in zip(lo, hi)], "mm,", round(s.volume() / 1000 * 1.24, 1), "g")


if __name__ == "__main__":
    main()
