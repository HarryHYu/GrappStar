"""EVENING_D.pdf, page 1: count and wires, 2: build, 3: test: python3 firmware/set_before/make_evening_d.py   (graphviz, node with playwright, Liberation Sans)
The look and the small drawings come from docs/build/make_electronics_bench.py (evenings A, B, C)."""
import base64
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "docs" / "build"))
from make_electronics_bench import CSS, BATT, METER, MP, USBC, XIAO, c, fetch, rows, svg, t  # noqa: E402

DRV = svg(100, 62, '<rect x="30" y="8" width="40" height="46" fill="#fff"/><rect x="42" y="22" width="16" height="16" fill="#444"/>'
          + "".join(f'<circle cx="{x}" cy="{12 + i * 5.4}" r="1.7" fill="#fff"/>' for x in (34, 66) for i in range(8)))
COIL = svg(100, 62, "".join(f'<ellipse cx="{30 + i * 6}" cy="30" rx="6" ry="18"/>' for i in range(7)) + '<path d="M24 34L10 54M66 34l22 20"/>')
STRAIGHT = svg(100, 62, '<rect x="6" y="22" width="30" height="18" rx="5" fill="#ddd"/><rect x="36" y="21" width="16" height="20" fill="#fff"/><path d="M52 31h42" stroke-width="5"/><path d="M6 27H2M6 35H2" stroke-width="3"/>' + t(72, 22, "long thread", 7) + t(14, 52, "two tabs", 7))
CORK = svg(330, 92, '<rect x="4" y="16" width="56" height="34" rx="4" fill="#ddd"/><path d="M60 33h112" stroke-width="5"/><rect x="74" y="15" width="32" height="36" fill="#fff"/><path d="M80 27h20M80 32h20" stroke-width="2.4"/>'
           '<path d="M86 29L82 3M96 29l4-26" stroke-width="2"/><rect x="116" y="22" width="8" height="22" fill="#bbb"/><rect x="124" y="13" width="26" height="40" fill="#fff"/><rect x="150" y="22" width="8" height="22" fill="#bbb"/>'
           + "".join(f'<path d="M{130 + k * 4} 13v40"/>' for k in range(4)) + '<path d="M142 53v16"/><path d="M137 69h10v4l4 4v13h-18v-13l4-4z" fill="#ddd"/><path d="M2 53h112v5H2z" fill="#bbb"/>'
           + t(32, 37, "motor", 9) + t(90, 47, "cork", 8) + t(58, 68, "edge of the table", 8) + t(110, 7, "spring wires 10 and 11 touch lightly", 8, "start") + t(178, 24, "bottle cap between two nuts, with string", 8, "start")
           + t(178, 38, "on the cork: two bare wires lengthwise,", 8, "start") + t(178, 48, "bent double, on opposite sides", 8, "start") + t(160, 82, "water bottle, 0 to 1.2 kg, over a towel on the floor", 8, "start"), "cork")

def pads():                                                                                  # order: docs/build/ELECTRONICS_BUILD.md, DRV8833 pad order
    logic, motor = ["GND", "VMM", "BIN1", "BIN2", "AIN2", "AIN1", "SLP", "FLT"], ["GND", "VIN", "BOUT1", "BOUT2", "AOUT2", "AOUT1", "AISEN", "BISEN"]
    use = {"L0": "8", "L4": "4", "L5": "3", "R0": "2 and 5", "R1": "1", "R4": "7", "R5": "6", "R6": "8 and 9"}
    b = '<rect x="48" y="22" width="104" height="170" rx="4" fill="#fff"/>'
    for side, names, x in (("L", logic, 58), ("R", motor, 142)):
        for i, n in enumerate(names):
            y = 34 + i * 21; k = side + str(i); a = "start" if side == "L" else "end"; d = 9 if side == "L" else -9
            b += (f'<rect x="{x - 5}" y="{y - 5}" width="10" height="10" fill="#fff"/>' if i == 0 else f'<circle cx="{x}" cy="{y}" r="5" fill="#fff"/>') + f'<circle cx="{x}" cy="{y}" r="2" fill="#000"/>' + t(x + d, y + 3, n, 8.5, a, k in use)
            b += t(x - d * 1.4, y + 4, use.get(k, "empty"), 12 if k in use else 8, "end" if side == "L" else "start", k in use)
    return svg(200, 212, b + t(100, 9, "end with two SQUARE pads", 9, bold=True) + t(100, 17, "parts side, numbers = wires", 8) + t(100, 207, "row left or right? Go by the names", 8.5), "pads")


def wires():                                                                                 # straight from WIRING.md
    w = [[x.strip() for x in ln.strip("| \n").split("|")] for ln in (HERE / "WIRING.md").read_text(encoding="utf-8").splitlines() if ln[:3] == "| 1" or ln[:2] == "| " and ln[2:3].isdigit() and ln[3:4] == " "]
    w = [x for x in w if x[0].isdigit() and len(x) == 6][:11]
    assert [x[0] for x in w] == [str(i) for i in range(1, 12)]
    long = lambda s: s.replace("**", "").replace(". End E of evening C", ", E").replace(". End F of evening C", ", F").replace(", in one piece. Any colour", ", one piece")
    return rows(["done", "Wire", "From", "To", "Colour", "Thickness, length"], *[["", x[0], x[1], x[2], x[3], x[4].replace(" AWG", "") + ", " + long(x[5])] for x in w])


PADS, WIRES = pads(), wires()
img = base64.b64encode(subprocess.run(["dot", "-Tpng", "-Gdpi=170", str(HERE / "wiring.dot")], capture_output=True, check=True).stdout).decode()

PAGE = f"""<h1>D. The motor that stops by itself</h1>
<p class="big">After evening C. For <b>any</b> screw that the spare drill motor will turn. Nothing is printed for it. Time: 3 hours (a guess). <b>Nobody has tried this page yet.</b></p>
{fetch((MP, "MP1584, 8.0 V", "with its wires from evening C"), (DRV, "DRV8833", "the <b>third</b> motor driver. Two are the dart's"), (XIAO, "XIAO ESP32S3", "the <b>spare</b>, from evening B"),
       (STRAIGHT, "often no name", "<b>spare</b> straight motor, long thread. Never turn it by hand"), (COIL, "28 AWG", "3.76 m of thin wire, one piece. <b>Measure it now</b>"), (BATT, "3S, 11.1 V", "battery and lead. <b>Read the fuse: 10.</b> Never 20"),
       (USBC, "no name", "USB data cable"), (METER, "V, ohm, beep", "meter, iron, clips"))}
<p>Also: a resistor of 10 k (brown black orange, lent from the launcher's set), a slice of cork (1.5 cm), a plastic bottle cap, 2 nuts M3, string, a 1.5 litre bottle, kitchen scale, two pliers, clear glasses. An adult is in the room. <b>Only after both hand-ins.</b></p>
<h2>Count first, before the iron gets hot</h2>
{rows(["", "Look or measure", "Not there"],
      ["<b>Drivers</b>", "three small boards, two rows of 8 holes, the same names. A fourth one with <b>R100</b> on it is a sensor, no driver", "only two: <b>stop,</b> they are the dart's"],
      ["<b>Thin wire, 28</b>", "along a tape measure: 3.76 m for wire 8, and 1 m for the others", "wire 8 may be shorter, down to 2 m. Write its length down: ____ m (page 3 needs it). Under 2 m: <b>another evening</b>"],
      ["<b>Wire 26</b>, red and black", "20 cm each, for 6 and 7. 24 or 22 is fine too. No number on the roll: 10 turns on a nail, side by side. 26 is 5 mm long, 28 is 4 mm", "<b>another evening</b>"],
      ["<b>Resistor 10 k</b>", "meter on ohms, 20 k: about 10", "it says 1.0 or 100: the wrong one, next"],
      ["<b>Cork</b>", "a slice of 1.5 cm", "goes on without: no wires 10 and 11, no spring wires. Button <b>table, no counter</b> on page 3"])}
<h2>Which wire goes where</h2>
<div class="map2"><img class="w" src="data:image/png;base64,{img}">{PADS}</div>
<p><b>The boxes on the left show who belongs to whom, not where the holes are.</b> The real order of the holes is on the right. A name on your board is different? The board is right.</p>
<h2>1. Program, converter, cut, then solder (90 minutes)</h2>
<p><b>Program:</b> as in evening B (page 5, click by click), same board setting, change nothing else. Open {c("firmware/set_before/set_before/set_before.ino")}. Learn the window without any parts: {c("python3 ~/GrappStar/firmware/set_before/tools/panel.py --pretend")}. Cable out.<br>
<b>Converter alone:</b> meter at E and F with <b>nothing else on them: 8.0 V, today, also when the tape says so.</b> (No hole board in evening C: C is E, D is F.) More than 10.8 V can kill the driver. Battery out, into another room. Only then wires 1 and 2.<br>
<b>Cut:</b> on the back of the driver, the small copper bridge that joins <b>AISEN</b> to GND, not the one of BISEN. <b>Find it from the front:</b> toothpick through the hole AISEN, turn the board over, pen dot beside it. The same for BISEN with an X. Not sure which line? Photo of the back, wait for the answer. Clamp the board, knife away from the fingers. Before: AISEN to GND beeps. After: silent, and <b>BISEN to GND still beeps.</b> Test it now, later wire 8 beeps too.<br>
<b>Solder</b> wires 1 to 11, <b>one by one: read the name at the hole aloud, solder, tick it on the picture. USB cable and battery out all the time.</b> <b>Right after 1 and 2: VIN to E beeps, GND to F beeps, VIN to F is silent.</b> Else they are swapped, and the battery would kill the driver. <b>Right before 6 and 7:</b> AIN1 to AIN2 and AOUT1 to AOUT2 are silent. Two wires in one hole: twist the ends together, tin them as one, then in. Order and lengths: the list below. Fold the long wire 8 in the middle and wind it double round a pencil. <b>5V and 3V3 of the XIAO stay empty.</b> Only so may USB and battery be in together here.</p>
{WIRES}
<p><b>On the shaft:</b> cork, nut, cap, nut, <b>all still loose.</b> An adult makes the hole in the cap (3 mm, in the middle).</p>
{CORK}
<h2>2. Meter, all power out (15 minutes)</h2>
{rows(["Beep or ohms", "Good", "Not good"],
      ["driver VIN and GND. XIAO D0, D1, D8, D9, each to its neighbour", "silent, or a short chirp", "a steady beep: solder touches"], ["XIAO 5V to driver VIN", "<b>silent</b>", "beep: stop, find it"],
      ["driver VIN to E, driver GND to F, and <b>VIN to F</b>", "beep, beep, <b>silent</b>", "VIN to F beeps, or E is silent: 1 and 2 are swapped. <b>Battery in would kill the driver</b>"],
      ["driver AISEN to GND, in ohms (first hold the tips together and subtract that)", "about 0.8 (shorter wire: metres times 0.213)", "0.0: cut forgotten. OL: wire 8 is off"], ["wires 10 and 11 while you turn the loose cork <b>on</b> the shaft. The shaft stands still", "beeps twice a turn", "bend the spring wires"])}
<p><b>Contact good? Now the nuts:</b> two pliers, one on each nut, turn them against each other, the cap between them. <b>Never hold the motor, never turn its shaft by hand:</b> the force would go through the small gears. A pen line across nuts and cap shows later if something slipped.</p>
<h2>3. It turns (20 minutes)</h2>
<p>Tape the motor down, no string yet. USB into the Mac or the Jetson, then {c("python3 ~/GrappStar/firmware/set_before/tools/panel.py")}. Battery in <b>last</b>. (Pressed before the battery is in, it says "no current": that is right.) Nothing turns by itself. <b>Wire 8 is shorter?</b> Its metres times 0.213 is its ohm: type it in the line at the bottom of the window, {c("set ohm 0.60")} for 2.8 m, Enter. Again each time the USB was out. Press <b>table</b> (no cork: <b>table, no counter</b>), then <b>hold</b> "right".
<b>Good:</b> it turns only while you hold, clockwise when you look from behind the motor, 20 to 50 mA, and the turns count up. The other way round: battery out, swap wires 6 and 7. More than 50 mA: does something rub? Else write it down and ask before part 4.</p>
<h2>4. It stops by itself: how much can it lift? (30 minutes)</h2>
<p>Battery out. Motor at the edge of the table, shaft over the edge, held by a clamp with wood between, or by much tape and a pile of books. String taped to the cap and wound on it once, the other end at the bottle's neck, the bottle stands on a towel on the floor. Weigh the bottle with its water. Feet and hands away.
Battery in, hold the button. <b>It goes up 20 cm: let go. It may come down fast.</b> Start with 500 g, then 100 g more each time. <b>Good:</b> at some weight it stops by itself and says "it turned too hard". <b>Other words? Then it stopped for another reason:</b> photo of the window, and look below. For left, wind the string the other way. Pen line broken: tighten the nuts with two pliers, try again.</p>
<table class="fill"><tr><th>What</th><th style="width:11%">Our sum</th><th style="width:10%">You</th><th>What</th><th style="width:20%">Our sum</th><th style="width:10%">You</th></tr>
<tr><td>mA, turning free</td><td>33</td><td></td><td>heaviest bottle that goes up, right, g</td><td>800 (600 to 1000)</td><td></td></tr><tr><td>seconds for 20 turns, free</td><td>18</td><td></td><td>the same, left, g</td><td>800 (600 to 1000)</td><td></td></tr></table>
<p>For a cap 3 cm wide: grams divided by 6600 is the turning force in N m. 860 g = 0.13. Over 1200 g and still no stop: battery out, something is wrong with wire 8.</p>
<h2>The three most likely faults</h2>
{rows(["It says", "Battery out, then"], ["<b>no current</b>", "battery empty, a clip off, wire 6 or 7 off, or the cut at AISEN is missing"], ["<b>no turn was counted</b>", "spring wires do not touch, or are dirty: rub them bright"],
      ["<b>too hard</b>, although it is free", "wire 8 is too long or has a bad joint. Measure it again"])}
<p class="stop"><b>Battery out at once</b> when it smells, when the motor or the driver gets too hot to touch, or when the motor turns on after you let go. <b>Finished when</b> it has stopped by itself three times to the right and three times to the left. Battery out first, then USB.</p>"""

css = CSS + ".map2{display:flex;align-items:center;justify-content:space-between;margin:1mm 0}.w{width:110mm}.pads{width:76mm;font-family:'Liberation Sans'}.cork{display:block;width:100%;height:47mm;font-family:'Liberation Sans'}.fill td{height:9mm!important}.page{padding-top:7mm!important}h1{font-size:16pt!important}td,th{padding:.3mm 1.2mm!important}"


def build():
    a, b = PAGE.split("<h2>2. Meter"); z, a = a.split("<h2>1. Program")
    side = lambda body, n, f, g: f'<section class="page" style="--f:{f};--g:{g};--p:15mm">{body}<div class="foot"><span>Evening D: the motor that stops by itself</span><span>firmware/set_before, page {n} of 3</span></div></section>'
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Evening D</title><style>{css}</style><body>{side(z, 1, "11.4pt", "2.6mm")}{side("<h1>D. Build it</h1><h2>1. Program" + a, 2, "11.6pt", "3mm")}{side("<h1>D. Test it</h1><h2>2. Meter" + b, 3, "10.8pt", "1.9mm")}</body></html>'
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
