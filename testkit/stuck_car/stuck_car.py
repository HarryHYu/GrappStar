"""Writes STUCK_CAR.pdf (A4): how to pull a dug-in toy car, its table, and the anchor counts.  python stuck_car.py   (needs chromium; set CHROME if it is not on the path)
Order: back and forward take turns (rows 1 to 20), then wheels blocked (21 to 30). Which of the two depths comes when is mixed once with a fixed seed, 5 of each."""
import os, pathlib, random, shutil, subprocess

HERE = pathlib.Path(__file__).resolve().parent
T = lambda x, y, s, anchor="start", size=15: f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{s}</text>'
L = lambda x1, y1, x2, y2, w=1.6, dash="": f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{w}" stroke-dasharray="{dash}"/>'
C = lambda x, y, r, fill="none", w=2.5: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="#000" stroke-width="{w}"/>'
dots = '<defs><pattern id="s" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#000"/><circle cx="6.5" cy="6.5" r="0.8" fill="#000"/></pattern></defs>'
sand = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" opacity="0.55"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#s)"/>' + L(x, y, x + w, y, 2)
svg = lambda h, body: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 {h}" width="100%" font-family="Liberation Sans">{dots}{body}</svg>'

# ---- digging in: the wheel is 90 units high, radius 45; 0.4 of the radius = 18, to the axle = 45
def wheel(x, level, title, frac):
    top = 135 - level
    return (C(x, 90, 45) + C(x, 90, 5, "#000") + sand(x - 90, top, 180, 160 - top) + L(x + 62, top, x + 62, 135, 2) + L(x + 55, top, x + 69, top, 2) + L(x + 55, 135, x + 69, 135, 2)
            + T(x + 74, 135 - level / 2 + 5, frac) + T(x, 24, title, "middle", 17))
dig = svg(165, wheel(120, 18, "0.4 of the wheel radius", "0.4") + wheel(390, 45, "To the axle (1.0)", "1.0")
          + T(500, 60, "depth = sand top to") + T(500, 79, "bottom of wheel,") + T(500, 98, "divided by the") + T(500, 117, "wheel radius"))
# ---- the pull, from the side
pull = svg(215, sand(0, 150, 700, 40) + '<path d="M60 112 L75 88 L150 85 L165 112 L195 118 L195 140 L55 140 Z" fill="#fff" stroke="#000" stroke-width="2.5"/>'
           + C(85, 140, 30, "#fff") + C(170, 140, 30, "#fff") + sand(30, 150, 200, 40) + '<ellipse cx="112" cy="78" rx="34" ry="14" fill="#fff" stroke="#000" stroke-width="2.5"/>'
           + L(195, 137, 400, 137, 2.5) + '<rect x="400" y="119" width="120" height="30" rx="6" fill="#fff" stroke="#000" stroke-width="2.5"/><rect x="430" y="124" width="50" height="20" fill="none" stroke="#000" stroke-width="1.5"/>' + T(455, 139, "kg", "middle", 14)
           + L(520, 137, 600, 137, 2.5) + C(618, 137, 14, "#fff") + L(632, 137, 690, 137, 2, "6 5") + '<path d="M650 129 L668 137 L650 145" fill="none" stroke="#000" stroke-width="2"/>'
           + T(112, 52, "load, weighed with the car", "middle") + T(195, 108, "knot at axle height") + T(300, 128, "string level", "middle") + T(455, 98, "read the HIGHEST number", "middle") + T(628, 92, "hand at the", "middle") + T(628, 110, "same height", "middle") + T(112, 207, "belly touching? note it", "middle"))
# ---- where you are, from above
above = svg(95, '<rect x="30" y="30" width="90" height="46" fill="#fff" stroke="#000" stroke-width="2.5"/>' + L(120, 53, 470, 53, 2.5) + C(500, 53, 13) + C(478, 20, 13, "#000") + T(498, 25, "you: beside the string") + T(75, 92, "car", "middle") + T(290, 45, "string about 1 m", "middle") + T(520, 62, "helper films the scale"))

HOW = f"""<h1>The stuck toy car: what pull frees it?</h1>
<p>One afternoon in dry sand, at the beach or in a box (sand at least three wheel radii deep). A toy car or cart on wheels, up to 5 kg with its load. Tie the load on. <b>Weigh car and load together.</b> The same car and the same sand for everything.</p>
<p><b>Safe:</b> an adult is there. Ask the owner or council first; no yes, no digging (use a box of sand). Never in dunes. Never dig deeper than 5 cm: wheels 10 cm high at most. Glasses, closed shoes, gloves. Before 10 or after 4. Stand beside the string, never in line with it. No jerks, never round a hand. <b>Stop</b> at <b>6 kg</b> for a car up to 2 kg, at <b>15 kg</b> for a heavier one (towel over the string above 5 kg); stop if anything bends or cracks. Fill your holes.</p>
<h2>1. Make a track, then dig in</h2>{dig}
<p>Stick a tape mark on one wheel at 0.4 and at 1.0 of its radius. <b>Roll the car forward one car length</b> through smooth sand, so that it has its own track. Then press it in until the sand reaches the mark on <b>all four</b> wheels. Measure how deep the wheel stands <b>and how deep the track right behind it is</b>.</p>
<h2>2. In this order</h2>
<p><b>Back:</b> string on the back, pull the car backwards in its own track, wheels turning slowly backwards (radio car, a little throttle). <b>Forward:</b> the same, string on the front. They take turns in the list. <b>Then blocked:</b> wheels taped so they cannot turn, pull forward.</p>
<p><b>No radio car?</b> Back and forward with turning wheels cannot be done: turning them by hand or pushing is not the same. Do the blocked rows, and say that the others were not done.</p>
<h2>3. Pull</h2>{pull}{above}
<p>Zero the scale lying level. Pull <b>slowly</b> (about 1 cm a second) until the car has moved one wheel height. Film the display: a scale that freezes its first number is no good. <b>Only a kitchen scale:</b> lead the string level to a bottle lying on a bucket of sand, over it, and down to a bag that hangs in the air. Pour water into the bag until the car moves, then <b>weigh the bag: that is the pull</b> (a little high, the bottle takes some).</p>
<p><b>Keep the order of the list.</b> Smooth the sand the same way every time. Write every pull, also the odd ones (and why). <b>Film once:</b> digging in, one pull, the scale.</p>"""

def depths():
    d = ["0.4"] * 5 + ["1.0"] * 5; rng.shuffle(d); return d
rng = random.Random(7); b, f, k = depths(), depths(), depths()
rows = [x for i in range(10) for x in (("back", b[i]), ("forward", f[i]))] + [("blocked", d) for d in k]
car = "".join(f"<tr><td>{i}</td><td>{s}</td><td>{d}</td>" + "<td></td>" * 4 + "</tr>" for i, (s, d) in enumerate(rows, 1))
TABLE = f"""<h1>Car pulls</h1><p>Sand: dry / damp &nbsp;&nbsp; Date: ______ &nbsp;&nbsp; Wheel height: ____ cm &nbsp;&nbsp; Scale: ______________</p>
<table class="car"><tr><th>No.</th><th>pull</th><th>depth aimed (wheel radii)</th><th>measured cm: wheel / track</th><th>weight kg</th><th>highest pull kg</th><th>pull ÷ weight</th></tr>{car}</table>
<p>Afterwards you may say: "A __ kg toy car, dug in to __ of its wheels in dry sand, took about __ times its weight to pull out (middle of __ pulls, back / forward / blocked)." One car and one beach: say so.</p>"""

nums = "".join(f"<th>{i}</th>" for i in range(1, 11))
def grid(title):
    out = f"<h3>{title}</h3><table class='n'><tr><th></th>{nums}</tr>"
    for block in ("1–10", "11–20"):
        for r in ("sits: U / S / B", "dives? y / n", "best kg"): out += f"<tr><td>{block}: {r}</td>" + "<td></td>" * 10 + "</tr>"
    return out + "</table>"
ANCHOR = f"""<h1>Anchor counts: laid and thrown</h1>
<p>The dragged blade: a garden trowel (ask first), point to the pull, <b>nothing flat under it</b>, point 1 × 1 cm at most; a stick tied to its neck and wedged up over it at <b>30°</b>; the string tied to the stick <b>20 to 28 cm</b> from the blade's middle; 50 to 70 g of coins taped near the point. Same safety as page 1. For every try write how it <b>sits when the pull begins</b>: <b>U</b> upright, <b>S</b> on its side, <b>B</b> on its back. Then drag 60 cm, slowly. <b>Dives</b> = the blade goes under. <b>Stop at 3 kg</b> and write "3+". Wedge almost buried: stop.</p>
{grid("Laid: set down upright by hand")}
{grid("Thrown: a gentle underarm toss of about 1 m, on empty sand, nobody in front")}
<p>Count: laid sat upright __ of 20, thrown __ of 20. Dived after sitting U: __ of __, after S: __ of __, after B: __ of __. Middle best pull: under 3 kg is the bad case, 3+ is good.</p>"""

CSS = """@page{size:A4;margin:10mm 12mm} body{font:11pt/1.32 'Liberation Sans',Arial,sans-serif;color:#000;margin:0}
h1{font-size:18pt;margin:0 0 4pt} h2{font-size:12.5pt;margin:6pt 0 2pt} h3{font-size:11.5pt;margin:8pt 0 3pt} p{margin:3pt 0}
section{break-after:page} section:last-child{break-after:auto} svg{display:block;margin:2pt auto;width:86%}
table{border-collapse:collapse;width:100%;table-layout:fixed} td,th{border:1px solid #000;padding:0 3pt;height:19pt;text-align:center;font-size:10.5pt} th{font-weight:bold;padding:2pt}
.car th:first-child{width:8%} .n th:first-child{width:28%} .n td{height:20pt} .n td:first-child{text-align:left}"""
page = HERE / "_car.html"; page.write_text(f"<!doctype html><meta charset=utf-8><title>Stuck car</title><style>{CSS}</style><section>{HOW}</section><section>{TABLE}</section><section>{ANCHOR}</section>", encoding="utf-8")
chrome = os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium"
subprocess.run([chrome, "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'STUCK_CAR.pdf'}", page.as_uri()], check=True, capture_output=True)
page.unlink()
