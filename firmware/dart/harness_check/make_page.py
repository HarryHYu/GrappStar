"""HARNESS_CHECK.pdf, two sides: python3 firmware/dart/harness_check/make_page.py   (node with playwright, Liberation Sans)"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "docs" / "build"))
from make_electronics_bench import CSS, METER, USBC, XIAO, LAPTOP, c, fetch, rows, svg, t  # noqa: E402

DECKS = svg(100, 62, '<rect x="14" y="12" width="72" height="12" fill="#ddd"/><rect x="14" y="38" width="72" height="12" fill="#ddd"/><rect x="66" y="7" width="16" height="5" fill="#fff"/><rect x="40" y="7" width="10" height="5" fill="#444"/>'
            '<rect x="24" y="7" width="10" height="5" fill="#444"/><rect x="26" y="33" width="18" height="5" fill="#fff"/><path d="M36 24q-6 7 0 14M52 24q6 7 0 14M70 24q-4 7 0 14"/><path d="M8 6v50M92 6v50" stroke-width="3"/>')
PLUG = svg(100, 62, '<rect x="14" y="20" width="30" height="22" fill="#fff"/><path d="M22 31h6M32 31h6" stroke-width="3"/><rect x="60" y="22" width="22" height="18" fill="#ddd"/><path d="M60 27h-8M60 35h-8" stroke-width="3"/><path d="M40 52L88 8" stroke-width="3"/>')

FRONT = f"""<h1>Ask the wires, before the first battery</h1>
<p class="big">The first small computer died because it was wired with the battery on. This program finds most wrong wires while only the USB cable is in. <b>Nobody has tried it on a real dart yet.</b></p>
{fetch((DECKS, "both trays", "soldered, in the racks (after step D10)"), (XIAO, "XIAO ESP32S3", "a <b>bare</b> one, to learn it"), (LAPTOP, "Arduino IDE 2", "on the Mac"), (USBC, "no name", "USB data cable"), (METER, "beep, ohm", "the meter"), (PLUG, "ON plug", "<b>out,</b> and it stays out"))}
<h2>When</h2>
<p><b>First time: after step D10, before D11.</b> Second time: after D14, at the USB test, before the ON plug goes in for the first time. <b>After a repair</b> not the whole sheet: pull this wire, the four beeps, the check program again with {c("t")}, and on side 2 the rows with the two boards that you soldered on.</p>
<h2>1. Pull and look, before anything else (25 minutes). It finds what no meter finds</h2>
<p>ON plug out, bench battery away, USB out. Wires that are on now: <b>9 to 11, 13 to 19, 23 to 38</b> (20 to 22 only when the camera is wired). Pull each one gently, then look at both ends with the magnifier. <b>It moves or gives a little, the solder is a ball or has a dark ring, a copper thread is cut or stands off: new end, solder again.</b> <b>At the sensor with R100</b> look twice, no meter can: wire 9 on VIN+, 10 on VIN-, bare board between the two holes.</p>
<h2>2. Four beeps, before USB (5 minutes)</h2>
<p>These four can hurt as soon as USB goes in, so the meter must ask them. <b>First the tips together: beep.</b></p>
{rows(["Meter on beep", "Must", "If not"],
      ["XIAO 5V to GND, and 3V3 to GND", "silent, a short chirp is fine", "solder between the pads"], ["XIAO 5V to each of D0 to D10 and to 3V3", "silent", "5 volts would kill that pin"],
      ["second time only: the capacitor's <b>striped</b> leg to XIAO GND", "beep", "wrong way round it can burst: turn it"], ["meter on diode sign, red on the converter's OUT+, black on XIAO 5V", "0.15 to 0.45", "the diode is turned: its stripe belongs to the XIAO"])}
<h2>3. Learn it with a bare board (15 minutes, the spare one, or the dart's own in step D2)</h2>
<p>As in evening B, but open {c("firmware/dart/harness_check/harness_check/harness_check.ino")}. Serial Monitor, 115200. Type {c("t")}, Enter. <b>A bare board must say LOOK HERE at exactly two wires, blue 29 and green 31:</b> they are "both off", there are none. Anything else: stop, send the text.</p>
<h2>4. Now the dart (10 minutes)</h2>
<p>Program onto the dart's XIAO, type {c("t")}. One line for each wire that it can reach:</p>
<pre>OK         27 black     XIAO GND to INA219 GND
LOOK HERE  34 grey      XIAO D1 to DRV#1 AIN2: nothing hangs on
                     this wire: solder both ends again
not yet    37 purple    XIAO D8 to DRV#2 AIN1: first black 14, then test again</pre>
<p><b>LOOK HERE:</b> USB out, repair the <b>top</b> one only, test again. <b>not yet:</b> comes by itself after another repair. <b>&gt;&gt;&gt; STOP:</b> USB out at once, read the sentence.
It asks for the meter and for the key {c("g")}? Do that test first, really. It cannot see the motor supply then.</p>
<p class="stop"><b>Good:</b> 17 or 19 lines OK, none LOOK HERE, and at the end ALL THAT I CAN SEE IS GOOD. Then load <b>the dart's own program</b> again, USB out, and the other side of this sheet.</p>
<h2>Why it can not hurt anything</h2>
<ul><li>It never pushes a wire up with force. It leans on it with 0.07 thousandths of an ampere, also when there is a short.</li>
<li>It touches the motor orders only after the current sensor has answered and said: no battery. The driver chips are locked then, no motor turns.</li>
<li>Each touch lasts a few thousandths of a second. It opens no WiFi.</li></ul>"""

BACK = f"""<h1>What it can not see: ask the meter</h1>
<p>USB out, ON plug out. Tick each line. Pads by their <b>printed</b> name. "VIN" of a driver is called VM on some boards and by the program, <b>it is not VMM.</b> With the cells already in the dart: never beep at the battery board or at the 3-pin socket, they are live.</p>
{rows(["", "Fault", "Meter", "Must"],
      ["[&nbsp;]", "<b>two motor orders exchanged</b>, or one on a wrong pad", "beep: D0 to AIN1, D1 to AIN2, D2 to BIN1, D3 to BIN2 (front driver, wires 33 to 36); D8 to AIN1, D9 to AIN2 (rear driver, 37, 38)", "each beeps. Silent: try the pad beside it, exchanged: solder both again"],
      ["[&nbsp;]", "<b>solder hair on the motor side.</b> First time only, no motors on", "beep, <b>both drivers</b>, the row with VIN, each hole to the next one: GND, VIN, BOUT1, BOUT2, AOUT2, AOUT1, AISEN. It beeps: wipe between the two with the hot clean tip, ask again", "12 touches, no steady beep, a chirp is fine"],
      ["[&nbsp;]", "3V3 on the motor supply", "beep: SLP to VIN, both drivers", "silent"],
      ["[&nbsp;]", "a driver not awake (23, 24)", "beep: XIAO 3V3 to SLP, both drivers", "beep"],
      ["[&nbsp;]", "rear driver, bridge to the empty side", "beep: AIN1 to BIN1, AIN2 to BIN2", "silent"],
      ["[&nbsp;]", "motor supply: 9, 10, 11", "beep: converter IN+ to VIN of both drivers", "beep"],
      ["[&nbsp;]", "ground: 13, 14, 17, 19", "beep: converter IN- to GND of both drivers, of the video sender and of the XIAO", "beep"],
      ["[&nbsp;]", "<b>plus and minus joined</b>", "beep: converter IN+ to IN-, OUT+ to OUT-, video sender 5V to GND and to video in", "silent, a chirp is fine"],
      ["[&nbsp;]", "5 volts: 18", "beep: converter OUT+ to video sender 5V", "beep"],
      ["[&nbsp;]", "the camera, only when it is wired: 20, 21, 22", "beep: red to 5V, black to GND, yellow to video in", "beep"],
      ["2nd", "motors: 39 to 46", "ohms between the two wires of each motor. Direction: only the first run shows it", "5 to 60, never 0.0, never OL"],
      ["2nd", "cells, sockets, 1 to 8 and 12", "volts, as in steps D12 and D14", "no minus sign, 7.4 to 8.4"]) }
<p>"2nd": only the second time, when the frame, the cells and the motors are on.</p>
<p class="stop"><b>Last of all, just before the power.</b> First time (step D11): lines 1 to 8 of the card BEFORE_THE_FIRST_BATTERY, <b>today</b> (1 to 5 and 7 are beeps of this sheet: done today, tick them). Line 6, and above all line 8: the two bench clips <b>touch nothing</b>, battery in for a moment, red tip on the red clip: <b>8.0, no minus sign.</b> Battery out. A minus sign: the lead is the wrong way round, it kills every board at once. Exchange the two wires of the clips, line 8 again.
Second time (step D15): lines 11 and 12. Then the page FIRST_TEN_SECONDS.</p>
<h2>The three most likely surprises</h2>
{rows(["You see", "Do this"],
      ["<b>no port appears, or the board gets hot</b>", "USB out at once. That is a short on 5V or 3V3: the four beeps again"],
      ["<b>it says D10 is not empty</b>, but it is", "try the bare board. Says the same: the program does not work on this board. Believe nothing it says, send the text"],
      ["<b>the tilt sensor is silent</b>", "it can not always tell which one: beep 26, 28, 30 and 32 from board to board"])}
<p class="stop"><b>Good</b> means: nothing wrong that it can see. The meter list is the other half. <b>No battery before both halves are ticked.</b> Still not seen: the current sensor turned round or wire 9 on VIN- (the first motor run shows it: 0 mA).</p>"""


def build():
    css = CSS + ".page{padding-top:8mm!important}td:first-child{min-width:9mm}h1{font-size:17pt!important}"
    side = lambda b, n, f, g: f'<section class="page" style="--f:{f};--g:{g};--p:15mm">{b}<div class="foot"><span>Ask the wires, before the first battery</span><span>firmware/dart/harness_check, page {n} of 2</span></div></section>'
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Ask the wires</title><style>{css}</style><body>{side(FRONT, 1, "10.3pt", "1.8mm")}{side(BACK, 2, "10.9pt", "2.4mm")}</body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));if(Math.min(...r)<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "HARNESS_CHECK.pdf")], check=True)


if __name__ == "__main__":
    build()
