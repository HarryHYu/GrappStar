"""FIRST_TEN_MINUTES.pdf, one side: python3 firmware/dart/power/make_page.py   (node with playwright, Liberation Sans)
The battery sentences are read from docs/safety/EVERY_BATTERY_MOMENT.md, never typed here."""
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs" / "build"))
from make_electronics_bench import CSS, c, rows  # noqa: E402

MOMENTS = (ROOT / "docs" / "safety" / "EVERY_BATTERY_MOMENT.md").read_text(encoding="utf-8")


def said(row, start):
    """the missing sentence of this row, word for word"""
    line = next(x for x in MOMENTS.splitlines() if x.startswith(f"| {row} |"))
    s = next(re.sub(r"\*\*", "", x).strip() for x in line.split("|") if re.sub(r"\*\*", "", x).strip().startswith(start))
    return s


PAGE = f"""<h1>The first ten minutes with a battery</h1>
<p>For step D15: the black dart, open, its own two cells in it. <b>Not before 8 January. Never in the plastic dart.</b> The numbers are calculated, nobody has seen them yet. Two people, about 10 minutes.</p>
<p class="stop"><b>{said(9, "Hot, hissing")}</b></p>
<p><b>You</b> hold the dart and the <b>ON plug</b>: the small white plug with a loop of wire. Plug in = on, plug out = off. &nbsp; <b>The adult</b> reads each line aloud, looks and smells, and has a phone to call 000. The way to the door is free. &nbsp; <b>Start only when</b> all twelve lines of the card BEFORE_THE_FIRST_BATTERY are ticked, the USB cable is out, both antennas are on, the dart lies on tile or concrete. A wooden stick lies beside it. The meter said: ______ V (7.4 to 8.4).</p>
{rows(["Minute", "Do", "All is right when", "Yours"],
      ["<b>0</b>", "ON plug in. You keep two fingers at the plug all the time, the adult does the rest", "<b>nothing moves,</b> no spark, no smell. Small lamps on or dark: both are fine", ""],
      ["<b>0 to 1</b>", "hand <b>near</b> each board, not on it", "nothing gets warm in 30 seconds", ""],
      ["<b>1</b>", f"your phone: WiFi KEDGE, password {c('grappstar')}. It says no internet: stay. Open {c('http://192.168.4.1')}", "the page looks like this:<pre>IDLE   idle\nrail 8.2 V  0 mA (peak 0) ...\nINA219 ok  BNO085 ok\nbattery ok 8.2 V  upright ...</pre>", ""],
      ["<b>2</b>", "read the number after <b>rail</b>", "0 to 0.2 V lower than the meter said", "____ V"],
      ["<b>3</b>", "tilt the dart slowly", "the numbers after roll and pitch follow", ""],
      ["<b>4, 5</b>", "wait. Hand near everything again", "video sender (the board with the antenna): warm is normal. 5 volt board: a little warm. <b>Cells: cold</b>", ""],
      ["<b>6 to 8</b>", "finger on top of the pods motor. On the page hold <b>pods down</b> for 1 second. Then <b>leg out</b>, 1 second", "one motor shaft turns, and stops when you let go. <b>20 to 30 mA while it turns.</b> <b>Under 15 mA, or it stops by itself: plug out now, no leg out,</b> last line of the next table. Which way it must turn: BENCH_TEST, steps 3 and 5", "___ mA"],
      ["<b>9</b>", "read <b>rail</b> again", "less than 0.2 V lower than in minute 2", "____ V"],
      ["<b>10</b>", "two fingers hold the white socket, the other hand pulls the ON plug", "the page says NO ANSWER. Cells still cold. Done", ""])}
<h2>It looks different</h2>
<p><b>Cells cold? Then always the ON plug out first,</b> and look here. No wire is touched while the plug is in. Wire numbers: see the wiring guide.</p>
{rows(["You see", "It means", "Then"],
      ["<b>something moves by itself</b>", "a motor wire on a wrong pad", "do the wire check again"],
      ["<b>all dark, no KEDGE after 1 minute</b>", "the battery board sleeps, or a contact is open", f"wake it, step D14. <b>{said(30, 'Tape over')}</b>"],
      ["<b>the page goes and comes back</b>", "a contact opens for a moment: spring, strip, plate or ON plug", "press the plug home by hand, the rear cell with the wooden stick. Not cured: do not fly it"],
      ["<b>rail 0.3 V lower, or more</b>", "a weak contact", "meter again, then look at the contacts"],
      ["<b>MISSING</b>", "a sensor wire is loose or off", "wires 25 to 32"],
      ["<b>battery low, critical</b>", "cells empty, nothing is broken", "charge them"],
      ["<b>0 mA, no motor turns</b>", "a motor wire is off, or its board sleeps", "wires 23, 24, 39 to 42"],
      ["<b>the motor turns, but under 15 mA,</b> or it stops by itself, \"draws no current: wire open\"", "not the motor wire: <b>the current sensor is bridged,</b> the dart can not feel a blocked motor", "sensor R100: wire 9 on VIN+, 10 on VIN-, bare board between the two holes (magnifier)"])}
<h2>When to pull the plug</h2>
<ul><li><b>At once:</b> a board, wire or motor gets hot. A motor runs on after STOP. Or you are not sure: pulling it breaks nothing.</li>
<li><b>Not when a cell is hot, swells, hisses, smells or smokes.</b> Then nobody reaches for the plug: everybody out, door closed, 000.</li></ul>
<p><b>A cell got warm:</b> {said(34, "Only warm")} <b>Taking them out:</b> {said(28, "Cells out only")}</p>"""


def build():
    css = CSS + ".page{padding-top:7mm!important}h1{font-size:17pt!important}td:first-child{min-width:15mm}td:last-child{min-width:16mm}td pre{margin:0;font-size:8.6pt;line-height:1.2;border:0;padding:0;background:none}"
    html = ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The first ten minutes with a battery</title><style>' + css + '</style><body>'
            f'<section class="page" style="--f:9.5pt;--g:1.3mm;--p:15mm">{PAGE}<div class="foot"><span>The first ten minutes with a battery</span><span>firmware/dart/power, sums in POWER.md</span></div></section></body></html>')
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "FIRST_TEN_MINUTES.pdf")], check=True)


if __name__ == "__main__":
    build()
