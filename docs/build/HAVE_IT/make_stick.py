"""PULL_WITHOUT_A_SCALE.pdf, one side: python3 docs/build/HAVE_IT/make_stick.py   (node with playwright, Liberation Sans). Sums: stick_scale.py"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from make_electronics_bench import CSS, rows, t  # noqa: E402


def big(w, h, b): return f'<svg style="width:100%;display:block" viewBox="0 0 {w} {h}" fill="none" stroke="#000" stroke-width="1.2" stroke-linejoin="round" stroke-linecap="round" font-family="Liberation Sans">{b}</svg>'
def line(x0, y0, x1, y1): return f'<path d="M{x0} {y0}L{x1} {y1}" stroke-width=".6"/>'


# from above: piece at the left, the stick bent toward it, the triangle to the hand at the right
USE = big(360, 128, '<circle cx="22" cy="64" r="7" fill="#999"/><path d="M29 64H140" stroke-width="1.8"/><rect x="62" y="56" width="34" height="16" fill="#eee"/>'
          '<path d="M158 6Q124 64 158 122" stroke-width="8"/><path d="M158 6Q124 64 158 122" stroke-width="5.6" stroke="#ccc"/><path d="M158 10L300 64L158 118" stroke-width="1.8"/><path d="M160 10V118" stroke-width=".8" stroke-dasharray="3 2"/>'
          '<rect x="142" y="59" width="62" height="10" fill="#fff"/>' + "".join(f'<path d="M{148+i*5} 59v{5 if i % 2 else 3}" stroke-width=".7"/>' for i in range(11)) +
          '<path d="M160 55V73" stroke-width="2.2"/><rect x="298" y="50" width="6" height="28" rx="3" fill="#ccc"/>'
          + t(22, 86, "piece", 8) + t(79, 84, "towel", 8) + t(110, 50, "cord", 8) + t(119, 18, "round stick", 8) + line(141, 16, 149, 20) + t(172, 122, "thread, loop to loop", 8, "start") + line(170, 118, 161, 106)
          + t(216, 10, "read here: the thread", 8, "start") + t(216, 19, "over the ruler, on the film", 8, "start") + line(214, 14, 162, 54) + t(212, 68, "ruler", 8, "start") + t(318, 62, "short stick,", 8, "start") + t(318, 71, "your hands", 8, "start") + t(268, 98, "line, a triangle", 8, "start") + line(266, 95, 236, 90))
MARK = big(200, 128, '<path d="M4 58H48v6H14v60M196 58H152v6h34v60" fill="none"/><path d="M40 53Q100 72 160 53" stroke-width="8"/><path d="M40 53Q100 72 160 53" stroke-width="5.6" stroke="#ccc"/><path d="M48 50H152" stroke-width=".8" stroke-dasharray="3 2"/>'
           '<rect x="96" y="14" width="9" height="47" fill="#fff"/>' + "".join(f'<path d="M96 {20+i*5}h{5 if i % 2 else 3}" stroke-width=".7"/>' for i in range(8)) + '<path d="M92 50h17" stroke-width="2.2"/>'
           '<path d="M100 66v18M84 84h32l4 30H80z" fill="#eee"/><path d="M88 88v-6h6v6M104 88v-6h6v6"/><path d="M4 124H196"/>' + t(100, 104, "bottles", 8) + t(126, 30, "ruler", 8, "start") + line(124, 28, 106, 26) + t(20, 48, "table", 8) + t(100, 122, "20 cm over the floor", 7))

PAGE = f"""<h1>No luggage scale? A stick that shows the kilos</h1>
<p class="big">Pull on the middle of a stick and it bends: twice the pull, twice the bend. Water bottles tell you which bend is how many kilos. <b>For all pulls up to 15 kg. Nothing to buy. Calculated, nobody has built it yet.</b></p>
<div style="width:70%;margin:0 auto">{USE}</div>
<p><b>You need:</b> a round wooden stick without a knot in the middle (broom, rake, 20 to 28 mm thick, about 1.2 m), your 1 mm line, thread, a ruler, tape, a phone that films, a strong bag, a kitchen scale, water bottles for 17 kg. Not a metal pipe: it folds without a warning. <b>Time, a guess:</b> 30 minutes to build, 30 to mark.</p>
<h2>Build</h2>
<ol><li><b>Middle:</b> wind strong tape round the middle 30 cm of the stick. It holds splinters. Tie a loop of line there, for the cord to the piece.</li>
<li><b>Triangle:</b> tie the line to the stick near both ends, equally far from the middle (thickness 20 mm: 35 cm, 22 mm: 45 cm, 25 mm: 50 cm, 28 mm: 65 cm). Tape on both sides of each loop, so that it can not slip. Both lines meet 1 m behind the stick at a short stick for your hands.</li>
<li><b>Thread</b> from loop to loop, tight, on the side of your hands. <b>Ruler</b> taped to the middle, it points to your hands. The thread runs 2 to 5 mm over it <b>and touches nothing.</b></li>
<li><b>Nothing may rub on the thread,</b> no paper marker either: it would hold the thread back by many kilos. The film remembers the highest pull.</li></ol>
<div class="two"><div>{MARK}</div><div><h2 style="border:0;margin-top:0">Mark it with bottles</h2>
<ol><li>Two tables, as far apart as the two loops. Stick across, ruler up, bag in the middle. <b>Feet and heads away from under it.</b></li>
<li>Weigh every bottle and the bag: 1 litre is about 1.05 kg with its bottle. Put 5 kg in, slowly. <b>It must bend 7 to 9 mm.</b> Less: loops and tables farther apart. More: closer.</li>
<li>Empty: mark 0 under the thread. Then 2, 4, 6 and so on to 15 kg. At each a pen mark, eye straight above, <b>within 10 seconds,</b> and the kilos beside it. Wood bends on slowly: lift the bag off between two marks.</li>
<li><b>17 kg for one minute.</b> It cracks, or stays bent afterwards: another stick, mark again.</li></ol></div></div>
<h2>Pull</h2>
<ul><li>Stick flat and low, ruler to your hands, thread on 0. <b>The phone films the ruler from straight above.</b> Hold only the hand stick: then the stick turns by itself into the line of the pull. Pull slowly, about 5 seconds, no jerk. <b>Read the highest number on the film.</b></li>
<li>Only the part from 60 to 120 cm counts (scoop, ploughs)? Read the film only from 60 on.</li>
<li>Before you go out: 10 kg in the bag. More than 1 mm beside its mark? Mark it again. Wet wood bends more. Keep the cord level: 10 degrees up lifts the piece with 17 % of the pull.</li></ul>
{rows(["How good", "Thick stick, marked to 15 kg", "Thin stick for small pulls, marked to 3 kg"],
      ["Which", "as above", "10 to 12 mm thick, loops 25 to 35 cm from the middle. 1 kg must bend it 5 to 7 mm. Test it with 3.5 kg"],
      ["One reading is right to about", "<b>1.2 kg at 15 kg, 0.8 kg at 5 kg</b>", "<b>0.3 kg at 3 kg, 0.2 kg at 1 kg</b>"],
      ["For", "sticks, screws, plate, ploughs, cart, scoop", "one drill, small screw, thin stick. Not under 0.3 kg"])}
<p>Write "stick" beside every number. Two pieces that are closer than this: call it a draw. A real luggage scale is better: ask for one all the same.</p>
<p class="stop"><b>Safe:</b> the rules of the small tests card count, also its stop kilos. An adult is there. Glasses on for everybody. Towel over the cord. Kneel <b>beside</b> the hand stick, never behind it, nobody else within 3 m: when the piece comes out, the stick jumps back. <b>It cracks, or you see a splinter: let go, throw it away.</b> Never hang a bucket over a branch instead: it falls, and rubbing makes the number 17 to 200 % wrong.</p>"""


def build():
    css = CSS + ".page{padding-top:7mm!important}h1{font-size:17pt!important}ol{margin:.4mm 0;padding-left:6mm}li{margin:.3mm 0!important}.two{display:flex;gap:4mm;align-items:center}.two>div:first-child{flex:0 0 66mm}"
    html = ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Pull without a scale</title><style>' + css + '</style><body>'
            f'<section class="page" style="--f:9.3pt;--g:1.1mm;--p:15mm">{PAGE}<div class="foot"><span>Pull without a luggage scale</span><span>docs/build/HAVE_IT, sums: stick_check.py</span></div></section></body></html>')
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "PULL_WITHOUT_A_SCALE.pdf")], check=True)


if __name__ == "__main__":
    build()
