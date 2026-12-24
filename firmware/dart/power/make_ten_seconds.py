"""FIRST_TEN_SECONDS.pdf, one side: python3 firmware/dart/power/make_ten_seconds.py   (node with playwright, Liberation Sans)
Sums: POWER.md part 7. The battery sentences come from docs/safety/EVERY_BATTERY_MOMENT.md, never typed here."""
import subprocess
import tempfile
import pathlib
from make_page import CSS, HERE, rows, said

PAGE = f"""<h1>The first ten seconds with power</h1>
<p>The dart only. <b>First time: the two trays alone on the table (step D11), no cell, no motor, no USB cable.</b> Later the dart with its own cells (step D15): right column. Calculated, nobody has seen it yet. An adult is there, glasses on, tile or concrete, nothing metal on the table.</p>
<p class="stop"><b>Say it aloud before: "The way back is this one plug."</b> One person keeps a hand on it the whole time and does nothing else. The other one looks and says "good" or "out". <b>"Out" is always right. It breaks nothing.</b></p>
<h2>Before: the hands and the eyes have a place</h2>
{rows(["", "Trays on the helper converter, 8.0 V (D11)", "Trays on a bench supply (D11)", "Dart on its own cells (D15)"],
      ["<b>Ready when</b>", "card BEFORE_THE_FIRST_BATTERY, 1 to 8 ticked <b>today</b>. Clips on with the battery OUT: red IN+, black IN-, taped down", "the same, line 8 at its two clips. Knobs: <b>8.0 V, at most 0.5 A</b>. Its output is off", "lines 11 and 12 ticked. USB out"],
      ["<b>Hand on</b>", "the <b>yellow plug</b> of the battery", "its <b>output button</b>", "the <b>ON plug</b>, two fingers of the other hand hold the white socket"],
      ["<b>Eyes on</b>", "the <b>meter</b>, clipped to the same two pads IN+ and IN-, on volts", "its <b>ampere number</b>", "the dart. <b>No metal tool, no meter tip near the cells</b>"])}
<h2>The ten seconds</h2>
{rows(["Second", "Look at", "Good", '"Out!" when'],
      ["<b>0</b>", "the number", "8.0 stays. Bench supply: about 0.1 A, with the video sender about 0.35 A", "<b>under 7.5, or a minus sign.</b> Bench supply: 0.5 A or its red lamp. That is a short. <b>No fuse helps you here</b>"],
      ["<b>1 to 3</b>", "ears and nose", "nothing", "a pop, a hiss, a smell, smoke"],
      ["<b>4 to 6</b>", "the trays", "nothing moves. Small lamps on or dark: both are fine", "D15: a motor turns by itself"],
      ["<b>7 to 10</b>", "the number again. D15: hand near the cells", "the same as at second 0. Cells cold", "it creeps down or up"],
      ["then, to <b>30</b>", "hand <b>near</b> each board, not on it: 5 volt board, front driver, rear driver, small computer, video sender last", "all cool. The video sender gets warm after minutes, that is normal", "one is warm already: remember which one"])}
<p>All good at 30 seconds: go on with ELECTRONICS_BUILD 4.8, part A (D11), or with the page FIRST_TEN_MINUTES (D15). A hand stays at the plug until the end.</p>
<h2>Off, always in this order</h2>
<ol><li><b>The plug</b> (yellow plug, output button, or ON plug). First, always, alone. Nothing else is touched before.</li>
<li>Count to five. The number falls to 0.</li>
<li>D11: <b>red clip off, tape on it, then the black clip.</b> Never a clip while there is power: it slips and touches the pad beside it.</li>
<li>Phone and page last. <b>The USB cable never goes in while clips or the ON plug are in.</b></li></ol>
<h2>It was "out": what now</h2>
{rows(["You saw", "It is probably", "Then"],
      ["the number fell at once", "plus and minus joined on the motor supply or at the converter", "power off: meter on beep, IN+ to IN-, VIN to GND at both drivers. Then the wire check, side 2"],
      ["a pop and a smell", "the clips were the wrong way round (D15: or the capacitor is)", "which board smells? Do not use it again. Photo, ask. No second try tonight"],
      ["one board got warm", "a solder hair at this board", "let it get cold. Magnifier, beep this board's holes to their neighbours"],
      ["nothing at all, 8.0 stays, no KEDGE after a minute", "5 volts do not reach the small computer", "off. Wires 15, 16, 17, the diode's stripe"])}
<p class="stop"><b>Any battery, also the big one: {said(9, "Hot, hissing")}</b> Then nobody reaches for the plug.</p>"""


def build():
    css = CSS + ".page{padding-top:7mm!important}h1{font-size:17pt!important}td:first-child{min-width:18mm}ol{margin:.5mm 0;padding-left:6mm}"
    html = ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>The first ten seconds with power</title><style>' + css + '</style><body>'
            f'<section class="page" style="--f:9.4pt;--g:1.3mm;--p:15mm">{PAGE}<div class="foot"><span>The first ten seconds with power</span><span>firmware/dart/power, sums in POWER.md part 7</span></div></section></body></html>')
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "FIRST_TEN_SECONDS.pdf")], check=True)


if __name__ == "__main__":
    build()
