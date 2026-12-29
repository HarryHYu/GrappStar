"""Writes TIP_SHEET.pdf (one A4 page) and tip_test.html (offline phone page) with the same drawings.  python build.py   (needs chromium; set CHROME if it is not on the path)"""
import os, pathlib, shutil, subprocess

HERE = pathlib.Path(__file__).resolve().parent
T = lambda x, y, s, a="start", z=17: f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}">{s}</text>'
L = lambda x1, y1, x2, y2, w=2.5, d="", c="#111": f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}" fill="none"/>'
R = lambda x, y, w, h, f="#fff": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="#111" stroke-width="2.5"/>'
C = lambda x, y, r, f="#fff": f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="#111" stroke-width="2.5"/>'
svg = lambda body: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180" font-family="Liberation Sans, Arial">{body}</svg>'
dim = lambda x1, y1, x2, y2: L(x1, y1, x2, y2, 1.8, "", "#c00") + L(x1 - 5 * (y1 != y2), y1 - 5 * (x1 != x2), x1 + 5 * (y1 != y2), y1 + 5 * (x1 != x2), 1.8, "", "#c00") + L(x2 - 5 * (y1 != y2), y2 - 5 * (x1 != x2), x2 + 5 * (y1 != y2), y2 + 5 * (x1 != x2), 1.8, "", "#c00")

def car(x, y, mast=True):
    """a toy car, front to the right; y = the table"""
    s = R(x, y - 46, 130, 24, "#cfe0f5") + C(x + 24, y - 17, 17, "#444") + C(x + 106, y - 17, 17, "#444")
    if mast: s += R(x + 100, y - 140, 14, 94, "#e0b77a") + "".join(C(x + 107, y - h, 3.5, "#111") for h in (58, 82, 128))
    return s

D1 = svg(L(10, 160, 350, 160) + car(60, 160) + dim(215, 160, 215, 102) + dim(245, 160, 245, 78) + dim(275, 160, 275, 32) + T(221, 106, "3") + T(251, 82, "6") + T(281, 38, "12 cm") + T(10, 30, "cardboard strip,") + T(10, 50, "taped on, 3 holes"))
D2 = svg(car(60, 142) + C(128, 148, 8, "#ffd84d") + L(10, 157, 350, 157) + dim(128, 166, 166, 166) + L(128, 158, 128, 170, 1.5, "4 4") + L(166, 128, 166, 170, 1.5, "4 4") + T(180, 176, "a", "middle", 19) + T(196, 130, "front axle") + T(20, 176, "pencil") + L(68, 170, 121, 152, 1.2))
D3 = svg(L(10, 150, 350, 150) + car(70, 150) + R(202, 145, 14, 5, "#888") + L(177, 68, 300, 68, 3, "", "#c00") + '<path d="M290 61L304 68L290 75" fill="none" stroke="#c00" stroke-width="3"/>' + T(312, 73, "pull") + dim(232, 145, 232, 68) + T(240, 112, "h") + '<path d="M60 130 q-18 -30 6 -52" fill="none" stroke="#111" stroke-width="2.5"/><path d="M57 82L68 77L66 90" fill="none" stroke="#111" stroke-width="2.5"/>' + T(10, 62, "rear wheels") + T(10, 82, "lift") + T(225, 170, "strip"))
D4 = svg(L(8, 150, 236, 150) + L(236, 150, 236, 178) + car(20, 150) + R(152, 145, 14, 5, "#888") + R(196, 74, 40, 76, "#ddd") + C(228, 71, 6, "#ffd84d") + L(127, 68, 228, 65, 3, "", "#c00") + '<path d="M228 65Q242 66 244 80V104" fill="none" stroke="#c00" stroke-width="3"/>' + R(230, 104, 30, 56, "#bfe0ff") + T(268, 126, "bottle in") + T(268, 146, "the air") + T(178, 24, "pen on a pile of books,") + T(178, 44, "as high as the hole"))
D5 = svg(L(10, 140, 170, 140) + car(20, 140, False) + R(110, 66, 36, 28, "#f4b942") + T(90, 168, "100 g in front", "middle") + L(190, 140, 350, 140) + car(200, 140, False) + R(212, 66, 36, 28, "#f4b942") + T(270, 168, "100 g at the back", "middle") + T(180, 30, "balance again, pull at 6 cm", "middle"))

STEPS = [
    ("1. Make the car", "A toy car of about 300 g. Tape a cardboard strip upright over the front wheels and poke holes <b>3, 6 and 12 cm</b> above the table. Weigh the car with it.", D1),
    ("2. Find the balance", "Roll a pencil under the car until it just balances. <b>a</b> = from the front axle back to the pencil, in cm.", D2),
    ("3. Guess first", "Tape a thin strip (2 mm) in front of the front wheels. <b>h</b> = the hole above the top of the strip. Guess: <b>pull in grams = car grams × a ÷ h</b>. Write it before you pull.", D3),
    ("4. Pull level", "String through a hole, level, over a pen at the table edge, down to a bottle. Add water (1 ml = 1 g) until a slip of paper comes free under a rear wheel. Weigh bottle and water. 3 times for each hole. A towel under the bottle.", D4),
    ("5. Move the weight", "Tie 100 g (a bag of coins) on the front, then on the rear. Balance again, guess again, pull 3 times at 6 cm.", D5),
]
blank = "<td></td>" * 5
rows = "".join(f"<tr><td>{n}</td>{blank}</tr>" for n in ("3 cm", "6 cm", "12 cm", "6 cm, 100 g front", "6 cm, 100 g rear"))
CSS = """@page{size:A4;margin:9mm 10mm} body{font:11.5pt/1.3 'Liberation Sans',Arial,sans-serif;margin:0;color:#000} h1{font-size:19pt;margin:0 0 3pt} h2{font-size:13pt;margin:0 0 2pt} p{margin:0}
.g{display:grid;grid-template-columns:1fr 1fr;gap:3mm 6mm;margin:3mm 0} .g svg{width:100%;height:38mm;display:block} table{border-collapse:collapse;width:100%;table-layout:fixed} td,th{border:1px solid #000;height:20pt;padding:0 3pt;text-align:center;font-size:10.5pt} th:first-child{width:26%}"""
cells = "".join(f"<div><h2>{t}</h2><p>{p}</p>{d}</div>" for t, p, d in STEPS)
SHEET = f"""<h1>Tow test: how high may the rope be?</h1><p>On the kitchen table, about 15 minutes. When does a pulled car tip up its back?</p>
<div class="g">{cells}<div><h2>Then</h2><p>Type the numbers into <b>tip_test.html</b> on the phone.</p><p style="margin-top:3mm">The water has to beat the friction at the pen too, so your numbers may come out a little high.</p></div></div>
<p style="margin:0 0 2mm">Car: ______ g &nbsp; a: ______ cm &nbsp; with 100 g front: a ______ cm &nbsp; with 100 g rear: a ______ cm</p>
<table><tr><th>pull at</th><th>car g</th><th>my guess g</th><th>1st g</th><th>2nd g</th><th>3rd g</th></tr>{rows}</table>"""

page = (HERE / "page.html").read_text(encoding="utf-8")
steps_html = "".join(f"<details><summary>{t}</summary><p>{p}</p>{d}</details>" for t, p, d in STEPS)
(HERE / "tip_test.html").write_text(page.replace("<!--STEPS-->", steps_html), encoding="utf-8")
chrome = os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium"
tmp = HERE / "_t.html"; tmp.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{SHEET}", encoding="utf-8")
subprocess.run([chrome, "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'TIP_SHEET.pdf'}", tmp.as_uri()], check=True, capture_output=True); tmp.unlink()
