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
<p class="big">For step D15: the black dart, open, its own two cells in it. <b>Not before 8 January. Never in the plastic dart.</b> The numbers are calculated, nobody has seen them yet. Write yours beside them.</p>
<p class="stop"><b>{said(9, "Hot, hissing")}</b></p>
<p><b>Only when</b> all twelve lines of BEFORE_THE_FIRST_BATTERY are ticked. An adult is in the room. USB cable out, both antennas on, the dart on tile or concrete. A wooden stick lies there, and a phone on the WiFi KEDGE. One hand stays near the plug. The meter said before: ______ V (7.4 to 8.4).</p>
{rows(["Minute", "Do", "All is right when", "Mine"],
      ["<b>0</b>", "ON plug in. Hands away", "<b>nothing moves,</b> no spark, no smell. A small lamp may be on or dark, it proves nothing", ""],
      ["<b>0 to 1</b>", "hand <b>near</b> each board, not on it", "nothing gets warm in 30 seconds. KEDGE appears after about 10 seconds", ""],
      ["<b>1</b>", f"open {c('192.168.4.1')}", "IDLE. INA219 ok. BNO085 ok. battery ok", ""],
      ["<b>2</b>", "read <b>rail</b>", "0 to 0.2 V lower than the meter said. Current 0 to 5 mA: it counts only motors", "____ V"],
      ["<b>3</b>", "tilt the dart slowly", "roll or pitch follows your hand", ""],
      ["<b>4 to 5</b>", "wait, look, smell", "video sender warm: normal. 5 V board a little warm. <b>Cells cold</b>", ""],
      ["<b>6 to 8</b>", f"a finger on the pods motor. Key {c('1')} for 1 second, later key {c('2')}", "it turns, and stops when you let go. 20 to 30 mA. Which way: BENCH_TEST, steps 3 and 5", "___ mA"],
      ["<b>9</b>", "read <b>rail</b> again", "less than 0.2 V lower than in minute 2", "____ V"],
      ["<b>10</b>", "hold the white socket, plug out", "page: NO ANSWER. Cells still cold", ""])}
<h2>A wrong picture</h2>
{rows(["You see", "It means", "Do"],
      ["<b>something moves by itself</b>", "a motor order on a wrong pad", "<b>plug out.</b> Wire check again"],
      ["<b>everything dark</b>", "the battery board sleeps, or a contact is open", f"plug out. Wake it as in step D14: <b>{said(30, 'Tape over')}</b>"],
      ["<b>dark, then back, again and again</b>", "a contact opens for a moment: spring, strip, plate or plug", "plug out. Do not fly it"],
      ["<b>rail 0.3 V lower or more</b>", "a weak contact, or the meter was read long ago", "plug out, meter again. Same: look at the contacts"],
      ["<b>INA219 or BNO085 MISSING</b>", "a sensor wire. Both: one that they share. On and off: a loose one", "plug out. Wires 25 to 32"],
      ["<b>battery low or critical</b>", "cells empty, nothing broken", "plug out, charge"],
      ["<b>key pressed, 0 mA, nothing turns</b>", "motor wire open, or its driver sleeps", "plug out. Wires 23, 24, 39 to 42"],
      ["<b>NO ANSWER, but it was good</b>", "the phone left the WiFi, or the dart restarted", "join KEDGE again. Still nothing: plug out"])}
<h2>Pull the plug at once when</h2>
<ul><li>a <b>board, wire or motor</b> gets hot, or a motor turns and STOP does not stop it, or you are not sure. Pulling it breaks nothing.</li>
<li><b>Not when a cell hisses, smells or is hot.</b> Then nobody reaches for the plug: everybody out, 000.</li></ul>
<p><b>A cell got warm:</b> {said(34, "Only warm")} <b>Cells must come out:</b> {said(28, "Cells out only")}</p>"""


def build():
    css = CSS + ".page{padding-top:7mm!important}h1{font-size:17pt!important}td:first-child{min-width:15mm}td:last-child{min-width:17mm}"
    html = ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The first ten minutes with a battery</title><style>' + css + '</style><body>'
            f'<section class="page" style="--f:9.9pt;--g:1.6mm;--p:15mm">{PAGE}<div class="foot"><span>The first ten minutes with a battery</span><span>firmware/dart/power, sums in POWER.md</span></div></section></body></html>')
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
