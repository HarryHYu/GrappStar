"""Writes DRIVE_BACK.pdf (one A4 page) from the text here.  python build.py   (needs chromium; set CHROME if it is not on the path). The phone page is drive_back.html."""
import os, pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent
T = lambda x, y, s, z=16: f'<text x="{x}" y="{y}" font-size="{z}">{s}</text>'
def car(x, down):
    g = 100
    s = f'<rect x="{x}" y="{g - 62 + down}" width="120" height="24" fill="#fff" stroke="#000" stroke-width="2.5"/>'
    for c in (x + 24, x + 96): s += f'<circle cx="{c}" cy="{g - 30 + down}" r="30" fill="#fff" stroke="#000" stroke-width="2.5"/><circle cx="{c}" cy="{g - 30 + down}" r="4"/>'
    return s
sand = '<rect x="{x}" y="100" width="200" height="34" fill="#bbb" opacity="0.6"/><path d="M{x} 100h200" stroke="#000" stroke-width="2"/>'
PIC = ('<svg viewBox="0 0 700 175" width="100%" font-family="Liberation Sans, Arial">' + car(40, 0) + sand.format(x=10) + '<path d="M70 20h90M148 12l14 8-14 8" fill="none" stroke="#000" stroke-width="3"/>'
       + car(270, 6) + sand.format(x=240) + '<path d="M276 62a36 36 0 0 1 20-22M365 62a36 36 0 0 1 20-22" fill="none" stroke="#000" stroke-width="2.5"/>'
       + car(500, 6) + sand.format(x=470) + '<path d="M620 20h-90M542 12l-14 8 14 8" fill="none" stroke="#000" stroke-width="3"/>'
       + T(20, 160, "1. roll forward: a track") + T(245, 160, "2. spin in to the mark") + T(480, 160, "3. slowly backwards: out?") + '</svg>')
rows = "".join(f"<tr><td>{i}</td><td></td><td></td><td></td></tr>" for i in range(1, 11))
BODY = f"""<h1>Does it drive back out?</h1><p><b>Ten tries, no scale, about 15 minutes.</b> A radio-controlled toy car, dry sand (beach, or a box at least 5 cm deep), tape, a pen.</p>
<p><b>Safe:</b> at the beach an adult is there, and the council or owner said yes; never in dunes. Never deeper than 5 cm: wheels 10 cm high at most. The motor hums and the wheels stand still: let go at once. Sand gets into toys: ask whose car it is.</p>
{PIC}
<ol><li>Put a tape mark on each wheel at <b>0.4 of its radius</b> above the lowest point (wheel 5 cm high: 1 cm).</li>
<li>Smooth the sand. <b>Roll the car forward one car length</b>, so that it has its own track.</li>
<li><b>Let it dig itself in:</b> hold it in place and give a little throttle until the sand reaches the marks. It will not dig: press it in, and write "pressed".</li>
<li>Let go. <b>Slowly backwards</b>, about 2 seconds. <b>Out</b> = all four wheels have left their holes.</li>
<li>Write it down. Smooth the sand. Ten times, the same way. No try is left out.</li></ol>
<table><tr><th>try</th><th>out</th><th>not out</th><th>note</th></tr>{rows}</table>
<p><b>Reading it, out of 10:</b> <b>7 or more</b> speaks for our guess (dug-in cars mostly drive back out). <b>3 or fewer</b> speaks for the grain simulation (they mostly do not). <b>4 to 6</b> decides nothing: do ten more.</p>
<p><b>A toy car is much lighter than a 5 kg rover.</b> This says which picture fits this toy in this sand, and no more. It is a hint, not a proof.</p>
<p><b>No radio car?</b> Then this test cannot be done. Pushing or pulling by hand is no answer: it does not show what the car's own wheels can do. A wind-up or pull-back toy is no answer either: you cannot drive it slowly.</p>"""
CSS = "@page{size:A4;margin:11mm 13mm} body{font:11.5pt/1.32 'Liberation Sans',Arial,sans-serif;margin:0;color:#000} h1{font-size:19pt;margin:0 0 3pt} p{margin:4pt 0} ol{margin:4pt 0;padding-left:18pt} li{margin:2pt 0} svg{display:block;margin:4pt 0} table{border-collapse:collapse;width:100%} td,th{border:1px solid #000;height:18pt;text-align:center} td:first-child,th:first-child{width:10%} th:nth-child(2),th:nth-child(3){width:18%}"
t = HERE / "_t.html"; t.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{BODY}", encoding="utf-8")
subprocess.run([os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'DRIVE_BACK.pdf'}", t.as_uri()], check=True, capture_output=True); t.unlink()
