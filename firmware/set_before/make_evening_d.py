"""EVENING_D.pdf, one page: python3 firmware/set_before/make_evening_d.py   (graphviz, node with playwright, Liberation Sans)
The look and the small drawings come from docs/build/make_electronics_bench.py (evenings A, B, C)."""
import base64
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "docs" / "build"))
from make_electronics_bench import CSS, BATT, CLIPS, IRON, METER, MP, USBC, XIAO, c, fetch, rows, svg, t  # noqa: E402

DRV = svg(100, 62, '<rect x="30" y="8" width="40" height="46" fill="#fff"/><rect x="42" y="22" width="16" height="16" fill="#444"/>'
          + "".join(f'<circle cx="{x}" cy="{12 + i * 5.4}" r="1.7" fill="#fff"/>' for x in (34, 66) for i in range(8)))
COIL = svg(100, 62, "".join(f'<ellipse cx="{30 + i * 6}" cy="30" rx="6" ry="18"/>' for i in range(7)) + '<path d="M24 34L10 54M66 34l22 20"/>')
STRAIGHT = svg(100, 62, '<rect x="6" y="22" width="30" height="18" rx="5" fill="#ddd"/><rect x="36" y="21" width="16" height="20" fill="#fff"/><path d="M52 31h42" stroke-width="5"/><path d="M6 27H2M6 35H2" stroke-width="3"/>' + t(72, 22, "long thread", 7) + t(14, 52, "two tabs", 7))
CORK = svg(300, 74, '<rect x="6" y="20" width="62" height="34" rx="4" fill="#ddd"/><path d="M68 37h20" stroke-width="5"/><rect x="88" y="17" width="56" height="40" fill="#fff"/><path d="M96 29h40M96 34h40" stroke-width="2.4"/>'
           '<path d="M104 32L98 4M126 32l6-28" stroke-width="2"/>' + t(37, 40, "motor", 9) + t(116, 52, "cork", 8)
           + t(150, 11, "two bare spring wires, 10 and 11: they only touch lightly", 8, "start") + '<path d="M138 32L166 28"/>' + t(169, 30, "bare wire along the cork, bent double.", 8, "start") + t(169, 41, "A second one on the opposite side", 8, "start"), "cork")

img = base64.b64encode(subprocess.run(["dot", "-Tpng", "-Gdpi=170", str(HERE / "wiring.dot")], capture_output=True, check=True).stdout).decode()

PAGE = f"""<h1>D. The motor that stops by itself</h1>
<p>After evening C. For <b>any</b> screw that the spare drill motor will turn. Nothing is printed for it. Time: 3 hours (a guess). <b>Nobody has tried this page yet.</b></p>
{fetch((MP, "MP1584, 8.0 V", "with wires E and F from evening C"), (DRV, "DRV8833", "the <b>spare</b> motor driver"), (XIAO, "XIAO ESP32S3", "the <b>spare</b>, from evening B"),
       (STRAIGHT, "often no name", "<b>spare</b> straight drill motor with the long thread"), (COIL, "28 AWG", "3.76 m of thin wire, one piece"), (BATT, "3S, 11.1 V", "battery and lead with 10 A fuse"),
       (USBC, "no name", "USB data cable"), (METER, "V, ohm, beep", "meter, iron, clips"))}
<p>Also: a resistor of 10 k (brown black orange, lent from the launcher's set), a cork, a wooden stick, kitchen scale, glasses. An adult is in the room.</p>
<img class="w" src="data:image/png;base64,{img}">
<h2>1. Program first, then solder (90 minutes, battery in another room)</h2>
<p>As in evening B, but open {c("firmware/set_before/set_before/set_before.ino")}. Cable out. <b>Cut:</b> on the back of the driver, the small copper bridge that joins AISEN to GND. Then the wires of the picture, 1 to 11.
Fold the long wire 8 in the middle and wind it double round a pencil. <b>5V and 3V3 of the XIAO stay empty.</b> That is why here, and only here, USB and battery may be in together.</p>
{CORK}
<h2>2. Meter, all power out (15 minutes)</h2>
{rows(["Beep or ohms", "Good", "Not good"],
      ["driver VIN and GND. XIAO D0, D1, D8, D9, each to its neighbour", "silent, or a short chirp", "a steady beep: solder touches"], ["XIAO 5V to driver VIN", "<b>silent</b>", "beep: stop, find it"],
      ["driver AISEN to GND, in ohms (first hold the tips together and subtract that)", "about 0.8", "0.0: cut forgotten. OL: wire 8 is off"], ["wires 10 and 11 while you turn the cork by hand", "beeps twice a turn", "bend the spring wires"])}
<h2>3. It turns (20 minutes)</h2>
<p>Tape the motor down. Meter at E and F: 8.0 V. Battery out. USB into the Jetson, then {c("python3 ~/GrappStar/firmware/set_before/tools/panel.py")}. Battery in <b>last</b>. Nothing turns by itself. Press <b>table</b>, then <b>hold</b> "right".
<b>Good:</b> it turns only while you hold, clockwise when you look from behind the motor, 20 to 50 mA, and the turns count up. The other way round: battery out, swap wires 6 and 7.</p>
<h2>4. It stops by itself (30 minutes)</h2>
<p>Battery out. Push the stick through the cork, so that one end is 5 cm from the middle. Put the scale where this end presses <b>down</b> on it. Hands and hair away. Battery in, one hand stays on the yellow plug, hold the button. <b>Good:</b> it presses, stops within a second and says "it turned too hard". Write the highest grams. For left, put the scale on the other side.</p>
<table class="fill"><tr><th>What</th><th style="width:12%">Our sum</th><th style="width:11%">You</th><th>What</th><th style="width:13%">Our sum</th><th style="width:11%">You</th></tr>
<tr><td>mA, turning free</td><td>33</td><td></td><td>grams at 5 cm, right</td><td>about 260</td><td></td></tr><tr><td>seconds for 20 turns, free</td><td>18</td><td></td><td>grams at 5 cm, left</td><td>about 260</td><td></td></tr></table>
<p>Grams at 5 cm, divided by 2000, is the turning force in N m. 260 g = 0.13.</p>
<h2>The three most likely faults</h2>
{rows(["It says", "Battery out, then"], ["<b>no current</b>", "battery empty, a clip off, wire 6 or 7 off, or the cut at AISEN is missing"], ["<b>no turn was counted</b>", "spring wires do not touch, or are dirty: rub them bright"],
      ["<b>too hard</b>, although it is free", "wire 8 is too long or has a bad joint. Measure it again"])}
<p class="stop"><b>Battery out at once</b> when it smells, when the motor or the driver gets too hot to touch, or when the motor turns on after you let go. <b>Finished when</b> it has stopped by itself three times to the right and three times to the left. Battery out first, then USB.</p>"""

css = CSS + ".w{display:block;margin:1mm auto;height:46mm}.cork{display:block;width:100%;height:17mm;font-family:'Liberation Sans'}.fill td{height:5.5mm!important}.page{padding-top:7mm!important}h1{font-size:16pt!important}td,th{padding:.3mm 1.2mm!important}"


def build():
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Evening D</title><style>{css}</style><body><section class="page" style="--f:8.8pt;--g:.9mm;--p:12mm">{PAGE}<div class="foot"><span>Evening D: the motor that stops by itself</span><span>firmware/set_before</span></div></section></body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>{const s=document.querySelector('.page');return Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)});
console.log('free mm above the foot:',r);if(r<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "EVENING_D.pdf")], check=True)


if __name__ == "__main__":
    build()
