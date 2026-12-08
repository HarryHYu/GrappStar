#!/usr/bin/env python3
"""Build jetson/docs/GrappStar_Jetson_Guide.pdf from JETSON_SETUP.md and CODE_GUIDE.md.

Run from anywhere:  python3 jetson/docs/make_pdf.py      (kedge/.venv/bin/python adds page numbers)
Needs: pandoc (Markdown to HTML), google-chrome or chromium (HTML to PDF), graphviz `dot` (diagrams, optional:
the committed PNGs are used when it is missing), Liberation Sans or Arial. Optional: pypdf and reportlab for the
page numbers (both in kedge/requirements.txt).
Plain black text in Liberation Sans (Arial metrics); code blocks in Liberation Mono.
"""
import datetime
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DOCS = [("setup-", "JETSON_SETUP.md"), ("code-", "CODE_GUIDE.md")]
OUT = os.path.join(HERE, "GrappStar_Jetson_Guide.pdf")
TITLE = "GrappStar Jetson guide"

CSS = """
@page { size: A4; margin: 15mm 15mm 17mm 15mm; }
html { -webkit-print-color-adjust: exact; }
body { font-family: "Liberation Sans", Arial, Helvetica, sans-serif; color: #000; background: #fff;
       font-size: 9.6pt; line-height: 1.36; margin: 0; }
h1, h2, h3, h4 { font-weight: bold; color: #000; page-break-after: avoid; break-after: avoid; }
h1 { font-size: 17pt; margin: 0 0 8pt 0; }
h2 { font-size: 13pt; margin: 14pt 0 5pt 0; border-bottom: 0.6pt solid #000; padding-bottom: 2pt; }
h3 { font-size: 10.8pt; margin: 10pt 0 4pt 0; }
p, li { orphans: 2; widows: 2; }
p { margin: 3pt 0 5pt 0; }
ul, ol { margin: 2pt 0 5pt 0; padding-left: 16pt; }
li { margin: 1pt 0; }
a { color: #000; text-decoration: none; }
code { font-family: "Liberation Mono", "Courier New", monospace; font-size: 8.3pt; }
pre { font-family: "Liberation Mono", "Courier New", monospace; font-size: 7.9pt; line-height: 1.25;
      border: 0.6pt solid #000; padding: 4pt 6pt; margin: 4pt 0 7pt 0; white-space: pre-wrap;
      word-wrap: break-word; page-break-inside: avoid; break-inside: avoid; }
pre code { font-size: inherit; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt 0; font-size: 8.3pt; line-height: 1.25; }
th, td { border: 0.6pt solid #000; padding: 2pt 4pt; vertical-align: top; text-align: left; }
th { font-weight: bold; }
tr { page-break-inside: avoid; break-inside: avoid; }
img { display: block; max-width: 100%; max-height: 238mm; margin: 6pt auto; }
img.rot { height: 246mm; width: auto; max-height: none; page-break-before: always; break-before: page;
          page-break-after: always; break-after: page; }
figure { margin: 6pt 0; page-break-inside: avoid; break-inside: avoid; }
figcaption { font-size: 8.5pt; text-align: center; }
hr { border: 0; border-top: 0.6pt solid #000; margin: 8pt 0; }
strong { font-weight: bold; }
.doc { page-break-before: always; break-before: page; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 26pt; margin-bottom: 10pt; }
.cover p { font-size: 11pt; margin: 3pt 0; }
"""


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def render_diagrams() -> None:
    if not shutil.which("dot"):
        print("dot not found: using the committed PNGs")
        return
    for src in sorted(glob.glob(os.path.join(HERE, "img", "*.dot"))):
        png = src[:-4] + ".png"
        run(["dot", "-Tpng", "-Gdpi=130", "-Gbgcolor=white", src, "-o", png])
        try:                                   # black on white: grey scale keeps the PNG and the PDF small
            from PIL import Image
            with Image.open(png) as im:
                g = im.convert("L")
            g.save(png, optimize=True)
        except ImportError:
            pass
        print("diagram", os.path.relpath(png, ROOT))


def check_text(path: str) -> None:
    """House rules: no em or en dashes."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    bad = [c for c in ("\u2014", "\u2013") if c in text]
    if bad:
        sys.exit(f"{path}: contains a dash character {bad!r}; use a plain hyphen or reword")


def git_commit() -> str:
    try:
        return run(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"]).stdout.strip()
    except Exception:
        return "unknown"


def md_to_html(prefix: str, name: str) -> str:
    return run(["pandoc", "-f", "gfm", "-t", "html5", "--id-prefix=" + prefix, os.path.join(HERE, name)]).stdout


def place_images(html: str, td: str) -> str:
    """Point every img/ picture at an absolute path. A picture much wider than tall gets its own page, turned a
    quarter turn anticlockwise (top of the diagram at the left edge), so its text prints at a readable size.
    Needs Pillow for the turn; without it the picture stays upright."""
    try:
        from PIL import Image
    except ImportError:
        Image = None

    def repl(m):
        rel = m.group(1)
        src = os.path.join(HERE, rel)
        if Image is not None and os.path.exists(src):
            with Image.open(src) as im:
                if im.width > 1.6 * im.height:
                    dst = os.path.join(td, "rot_" + os.path.basename(rel))
                    im.rotate(90, expand=True).save(dst)
                    return f'<img class="rot" src="file://{dst}"'
        return f'<img src="file://{src}"'
    return re.sub(r'<img src="(img/[^"]+)"', repl, html)


def chrome() -> str:
    for c in ("google-chrome", "chromium", "chromium-browser", "google-chrome-stable"):
        if shutil.which(c):
            return c
    sys.exit("no google-chrome or chromium found")


def add_page_numbers(pdf: str) -> None:
    try:
        from pypdf import PdfReader, PdfWriter
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.pdfgen import canvas
    except ImportError:
        print("pypdf or reportlab missing: no page numbers")
        return
    font = "Helvetica"
    for p in ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
              "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        if os.path.exists(p):
            pdfmetrics.registerFont(TTFont("Sans", p))
            font = "Sans"
            break
    writer = PdfWriter(clone_from=pdf)
    n = len(writer.pages)
    with tempfile.TemporaryDirectory() as td:
        ov = os.path.join(td, "numbers.pdf")            # one overlay file: the font is embedded once
        w, h = float(writer.pages[0].mediabox.width), float(writer.pages[0].mediabox.height)
        c = canvas.Canvas(ov, pagesize=(w, h))
        for i in range(n):
            if i > 0:                          # no number on the cover
                c.setFont(font, 8)
                c.setFillColorRGB(0, 0, 0)
                c.drawString(42.5, 24, TITLE)
                c.drawRightString(w - 42.5, 24, f"page {i + 1} of {n}")
            c.showPage()
        c.save()
        numbers = PdfReader(ov)
        for i, page in enumerate(writer.pages):
            if i > 0:
                page.merge_page(numbers.pages[i])
            page.compress_content_streams()    # merge_page leaves the text uncompressed
        try:                                   # pypdf 5+: drop duplicate objects (keeps the file small)
            writer.compress_identical_objects()
        except Exception:
            pass
        writer.add_metadata({"/Title": TITLE, "/Author": "", "/Creator": "jetson/docs/make_pdf.py"})
        tmp = pdf + ".tmp"
        with open(tmp, "wb") as f:
            writer.write(f)
        os.replace(tmp, pdf)


def main() -> int:
    for _, name in DOCS:
        check_text(os.path.join(HERE, name))
    render_diagrams()
    today = datetime.date.today().isoformat()
    parts = [f"""<section class="cover"><h1>{TITLE}</h1>
<p>Setup of the Jetson Orin Nano Developer Kit and a map of the rover software in jetson/</p>
<p>1. Setup guide (JETSON_SETUP.md)</p><p>2. Code guide (CODE_GUIDE.md)</p>
<p>Built {today} from commit {git_commit()} (branch dart-v1)</p></section>"""]
    for prefix, name in DOCS:
        parts.append(f'<section class="doc">{md_to_html(prefix, name)}</section>')
    html = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>" + TITLE +
            "</title><style>" + CSS + "</style></head><body>" + "\n".join(parts) + "</body></html>")
    with tempfile.TemporaryDirectory() as td:
        html = place_images(html, td)
        tmp_html = os.path.join(td, "guide.html")
        with open(tmp_html, "w", encoding="utf-8") as f:
            f.write(html)
        prof = os.path.join(td, "profile")
        run([chrome(), "--headless", "--no-sandbox", "--disable-gpu", "--user-data-dir=" + prof,
             "--no-pdf-header-footer", "--print-to-pdf=" + OUT, "file://" + tmp_html], timeout=180)
    add_page_numbers(OUT)
    print("wrote", os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
