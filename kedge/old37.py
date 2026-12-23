"""Round 9's sheets that speak of wires and battery cells are old: one line on each says which sheet to use instead (nothing else in them changes).
.venv/bin/python old37.py   (twice is harmless: a sheet that has its line is left alone)"""
import io, os
from pypdf import PdfReader, PdfWriter
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
HERE = os.path.dirname(os.path.abspath(__file__)); PK = f"{HERE}/pack_v37"
# sheet -> (the line, words that a page must have to get it (the first page always does), mm from the left, mm from the top)
PDFS = {"KEDGE_v37_run_sheet.pdf": ("OLD. For wires and battery cells use KEDGE_round10_run_sheet.pdf (folder pack_v38).", "", 18, 8),
        "KEDGE_v37_build_in_pictures.pdf": ("OLD for round 3. For wires and battery cells use KEDGE_round10_build_in_pictures.pdf (folder pack_v38).", "Sockets and capacitor (round|Battery cells and their soft", 18, 8),
        "KEDGE_v37_wire_cutting_sheet.pdf": ("OLD. Use KEDGE_round10_wire_cutting_sheet.pdf (folder pack_v38).", "", 118, 13)}
BAR = '<p style="margin:0;padding:10px 16px;background:#ffbf00;color:#000;font-weight:700">This page is old. <a style="color:#000" href="../pack_v38/wire_guide.html">Use the new one.</a></p>'
def stamp(fn, line, only, x, y):
    r = PdfReader(fn)
    if line in " ".join((r.pages[0].extract_text() or "").split()): return "has its line"
    w = PdfWriter(clone_from=r); n = 0
    for i, p in enumerate(w.pages):
        if i and only and not any(t in " ".join(p.extract_text().split()) for t in only.split("|")): continue
        W, H = float(p.mediabox.width), float(p.mediabox.height); b = io.BytesIO(); c = canvas.Canvas(b, pagesize=(W, H), invariant=1); c.setFont("Helvetica-Bold", 10.5); c.drawString(x * mm, H - y * mm, line); c.save(); b.seek(0)
        p.merge_page(PdfReader(b).pages[0]); n += 1
    w.write(fn); return f"line on {n} of {len(r.pages)} pages"
if __name__ == "__main__":
    for f, (line, only, x, y) in PDFS.items(): print(f, stamp(f"{PK}/{f}", line, only, x, y))
    f = f"{PK}/wire_guide.html"; t = open(f, encoding="utf-8").read()
    if BAR not in t: assert t.count("<body>") == 1; open(f, "w", encoding="utf-8").write(t.replace("<body>", "<body>\n" + BAR))
    print("wire_guide.html has its line")
