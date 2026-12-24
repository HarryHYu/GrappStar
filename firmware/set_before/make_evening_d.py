"""EVENING_D.pdf, front: build, back: test: python3 firmware/set_before/make_evening_d.py   (graphviz, node with playwright, Liberation Sans)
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
CORK = svg(330, 92, '<rect x="4" y="16" width="56" height="34" rx="4" fill="#ddd"/><path d="M60 33h112" stroke-width="5"/><rect x="74" y="15" width="32" height="36" fill="#fff"/><path d="M80 27h20M80 32h20" stroke-width="2.4"/>'
           '<path d="M86 29L82 3M96 29l4-26" stroke-width="2"/><rect x="116" y="22" width="8" height="22" fill="#bbb"/><rect x="124" y="13" width="26" height="40" fill="#fff"/><rect x="150" y="22" width="8" height="22" fill="#bbb"/>'
           + "".join(f'<path d="M{130 + k * 4} 13v40"/>' for k in range(4)) + '<path d="M142 53v16"/><path d="M137 69h10v4l4 4v13h-18v-13l4-4z" fill="#ddd"/><path d="M2 53h112v5H2z" fill="#bbb"/>'
           + t(32, 37, "motor", 9) + t(90, 47, "cork", 8) + t(58, 68, "edge of the table", 8) + t(110, 7, "spring wires 10 and 11 touch lightly", 8, "start") + t(178, 24, "bottle cap between two nuts, with string", 8, "start")
           + t(178, 38, "on the cork: two bare wires lengthwise,", 8, "start") + t(178, 48, "bent double, on opposite sides", 8, "start") + t(160, 82, "water bottle, 0 to 1.2 kg, over a towel on the floor", 8, "start"), "cork")

img = base64.b64encode(subprocess.run(["dot", "-Tpng", "-Gdpi=170", str(HERE / "wiring.dot")], capture_output=True, check=True).stdout).decode()

PAGE = f"""<h1>D. The motor that stops by itself</h1>
<p>After evening C. For <b>any</b> screw that the spare drill motor will turn. Nothing is printed for it. Time: 3 hours (a guess). <b>Nobody has tried this page yet.</b></p>
{fetch((MP, "MP1584, 8.0 V", "with wires E and F from evening C"), (DRV, "DRV8833", "the <b>spare</b> motor driver"), (XIAO, "XIAO ESP32S3", "the <b>spare</b>, from evening B"),
       (STRAIGHT, "often no name", "<b>spare</b> straight drill motor with the long thread"), (COIL, "28 AWG", "3.76 m of thin wire, one piece"), (BATT, "3S, 11.1 V", "battery and lead with 10 A fuse"),
       (USBC, "no name", "USB data cable"), (METER, "V, ohm, beep", "meter, iron, clips"))}
<p>Also: a resistor of 10 k (brown black orange, lent from the launcher's set), a slice of cork (1.5 cm), a plastic bottle cap, 2 nuts M3, string, a 1.5 litre bottle, kitchen scale, two pliers, glasses. An adult is in the room.</p>
<img class="w" src="data:image/png;base64,{img}">
<h2>1. Program, converter, cut, then solder (90 minutes)</h2>
<p><b>Program:</b> as in evening B (its page 3), same board setting, change nothing else. Open {c("firmware/set_before/set_before/set_before.ino")}. Learn the window without any parts: {c("python3 ~/GrappStar/firmware/set_before/tools/panel.py --pretend")}. Cable out.<br>
<b>Converter alone:</b> meter at E and F with <b>nothing else on them: 8.0 V.</b> More than 10.8 V can kill the driver. Battery out, into another room. Only then wires 1 and 2.<br>
<b>Cut:</b> on the back of the driver, the small copper bridge that joins <b>AISEN</b> to GND, not the one of BISEN. Clamp the board, knife away from the fingers. Before: AISEN to GND beeps. After: silent. Test it now, later wire 8 beeps too.<br>
<b>Solder</b> wires 1 to 11. Fold the long wire 8 in the middle and wind it double round a pencil. <b>5V and 3V3 of the XIAO stay empty.</b> Only so may USB and battery be in together here.</p>
<p><b>On the shaft:</b> cork, nut, cap, nut, <b>all still loose.</b> An adult makes the hole in the cap (3 mm, in the middle).</p>
{CORK}
<h2>2. Meter, all power out (15 minutes)</h2>
{rows(["Beep or ohms", "Good", "Not good"],
      ["driver VIN and GND. XIAO D0, D1, D8, D9, each to its neighbour", "silent, or a short chirp", "a steady beep: solder touches"], ["XIAO 5V to driver VIN", "<b>silent</b>", "beep: stop, find it"],
      ["driver AISEN to GND, in ohms (first hold the tips together and subtract that)", "about 0.8", "0.0: cut forgotten. OL: wire 8 is off"], ["wires 10 and 11 while you turn the loose cork <b>on</b> the shaft. The shaft stands still", "beeps twice a turn", "bend the spring wires"])}
<p><b>Contact good? Now the nuts:</b> two pliers, one on each nut, turn them against each other, the cap between them. <b>Never hold the motor, never turn its shaft by hand:</b> the force would go through the small gears. A pen line across nuts and cap shows later if something slipped.</p>
<h2>3. It turns (20 minutes)</h2>
<p>Tape the motor down, no string yet. USB into the Jetson, then {c("python3 ~/GrappStar/firmware/set_before/tools/panel.py")}. Battery in <b>last</b>. Nothing turns by itself. Press <b>table</b>, then <b>hold</b> "right".
<b>Good:</b> it turns only while you hold, clockwise when you look from behind the motor, 20 to 50 mA, and the turns count up. The other way round: battery out, swap wires 6 and 7.</p>
<h2>4. It stops by itself: how much can it lift? (30 minutes)</h2>
<p>Battery out. Motor at the edge of the table, shaft over the edge, held by a clamp with wood between, or by much tape and a pile of books. String taped to the cap and wound on it once, the other end at the bottle's neck, the bottle stands on a towel on the floor. Weigh the bottle with its water. Feet and hands away.
Battery in, hold the button. <b>It goes up 20 cm: let go. It may come down fast.</b> Start with 500 g, then 100 g more each time. <b>Good:</b> at some weight it stops by itself and says "it turned too hard". For left, wind the string the other way. Pen line broken: tighten the nuts with two pliers, try again.</p>
<table class="fill"><tr><th>What</th><th style="width:11%">Our sum</th><th style="width:10%">You</th><th>What</th><th style="width:20%">Our sum</th><th style="width:10%">You</th></tr>
<tr><td>mA, turning free</td><td>33</td><td></td><td>heaviest bottle that goes up, right, g</td><td>800 (600 to 1000)</td><td></td></tr><tr><td>seconds for 20 turns, free</td><td>18</td><td></td><td>the same, left, g</td><td>800 (600 to 1000)</td><td></td></tr></table>
<p>For a cap 3 cm wide: grams divided by 6600 is the turning force in N m. 860 g = 0.13. Over 1200 g and still no stop: battery out, something is wrong with wire 8.</p>
<h2>The three most likely faults</h2>
{rows(["It says", "Battery out, then"], ["<b>no current</b>", "battery empty, a clip off, wire 6 or 7 off, or the cut at AISEN is missing"], ["<b>no turn was counted</b>", "spring wires do not touch, or are dirty: rub them bright"],
      ["<b>too hard</b>, although it is free", "wire 8 is too long or has a bad joint. Measure it again"])}
<p class="stop"><b>Battery out at once</b> when it smells, when the motor or the driver gets too hot to touch, or when the motor turns on after you let go. <b>Finished when</b> it has stopped by itself three times to the right and three times to the left. Battery out first, then USB.</p>"""

css = CSS + ".w{display:block;margin:1mm auto;height:80mm}.cork{display:block;width:100%;height:47mm;font-family:'Liberation Sans'}.fill td{height:9mm!important}.page{padding-top:7mm!important}h1{font-size:16pt!important}td,th{padding:.3mm 1.2mm!important}"


def build():
    a, b = PAGE.split("<h2>2. Meter")
    side = lambda body, n, f, g: f'<section class="page" style="--f:{f};--g:{g};--p:15mm">{body}<div class="foot"><span>Evening D: the motor that stops by itself</span><span>firmware/set_before, page {n} of 2</span></div></section>'
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Evening D</title><style>{css}</style><body>{side(a, 1, "11.4pt", "2.6mm")}{side("<h1>D. Test it</h1><h2>2. Meter" + b, 2, "11.7pt", "3mm")}</body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));if(Math.min(...r)<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "EVENING_D.pdf")], check=True)


if __name__ == "__main__":
    build()
