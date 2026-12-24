"""HAVE_IT.pdf, two sides: python3 docs/build/HAVE_IT/make_page.py   (node with playwright, Liberation Sans)
Only things that no paper of the project calls "in hand". Every drawing is in millimetres, 1 unit = 1 mm: print at 100 %."""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from make_electronics_bench import CSS  # noqa: E402


def mm(w, h, body):
    return f'<svg class="t" style="width:{w}mm;height:{h}mm" viewBox="0 0 {w} {h}" fill="none" stroke="#000" stroke-width=".35" stroke-linejoin="round" stroke-linecap="round" font-family="Liberation Sans">{body}</svg>'


def tx(x, y, s, size=2.6, a="middle"): return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" fill="#000" stroke="none">{s}</text>'
def dim(x0, x1, y, s): return f'<path d="M{x0} {y}H{x1}M{x0} {y-1}v2M{x1} {y-1}v2" stroke-width=".2"/>' + tx((x0 + x1) / 2, y + 3, s)
def brk(x, y0, y1): return f'<path d="M{x} {y0}l1 {(y1-y0)/3}l-2 {(y1-y0)/3}l1 {(y1-y0)/3}" stroke="#fff" stroke-width="1.6"/><path d="M{x-.8} {y0}l1 {(y1-y0)/3}l-2 {(y1-y0)/3}l1 {(y1-y0)/3}M{x+.8} {y0}l1 {(y1-y0)/3}l-2 {(y1-y0)/3}l1 {(y1-y0)/3}"/>'


SCALE = mm(56, 26, '<rect x="16" y="1" width="24" height="13" rx="3" fill="#ddd"/><rect x="20" y="3.5" width="16" height="6" fill="#fff"/>' + tx(28, 8.2, "2.05 kg", 3.6) + '<path d="M28 14v2.5q5 0 5 4.5a5 4.5 0 0 1-10 0" stroke-width="1.4"/>' + tx(48, 20, "hook: true size", 2.2))
NAIL = mm(56, 17, '<path d="M2 5H52v4H2z" fill="#ddd"/><path d="M2 3v8" stroke-width="1.2"/>' + tx(27, 3.6, "4 mm thick, 10 cm long, end filed flat", 2.4) + brk(27, 4.4, 9.6) + '<path d="M2 13H43l4 1.5-4 1.5H2z" fill="#fff"/><path d="M2 12v5" stroke-width="1"/>' + tx(50, 15.5, "3 x 75", 2.2, "start").replace('x="50"', 'x="48"') + brk(27, 12.6, 16.4))
BEAR = mm(48, 48, '<circle cx="24" cy="24" r="23.5" fill="#ddd"/><circle cx="24" cy="24" r="17" fill="#fff"/><circle cx="24" cy="24" r="14.5" fill="#ddd"/><circle cx="24" cy="24" r="10" fill="#fff"/><path d="M22.5 .6v1.6h3V.6M22 14.2v-1.6h4v1.6" fill="#fff"/>' + tx(24, 24, "47 mm wide", 2.6) + tx(24, 27.5, "hole 20 mm", 2.6))
SCREWS = mm(56, 13, "".join(f'<rect x="{x}" y="2.2" width="3" height="5.5" fill="#ddd"/><path d="M{x+3} 3.45h8v3h-8z" fill="#fff"/>' + "".join(f'<path d="M{x+3.6+i} 3.45l.5 3"/>' for i in range(8)) for x in (2, 16)) + tx(15, 11.6, "screw M3 x 8") + "".join(f'<rect x="{x}" y="2.6" width="5" height="4" fill="#bbb"/>' + "".join(f'<path d="M{x+.8+i*.85} 2.6v4"/>' for i in range(5)) for x in (34, 43)) + tx(42, 11.6, "brass insert, 4 x 5"))
FIL = mm(56, 14, '<path d="M3 9C12 -2 20 14 30 6S46 2 53 10" stroke-width="1.75"/><path d="M3 9C12 -2 20 14 30 6S46 2 53 10" stroke-width="1.1" stroke="#ddd"/>' + tx(28, 13.4, "string 1.75 mm: ties into a knot without breaking", 2.3))
WIRES = mm(56, 17, "".join(f'<path d="M2 {y}H38" stroke-width="{o+.3}"/><path d="M2 {y}H38" stroke-width="{o}" stroke="#fff"/><path d="M38 {y}H45" stroke-width="{i}"/>' + tx(47, y + .9, n, 2.5, "start") for y, o, i, n in ((2.4, 1.2, .35, "28"), (6.3, 1.4, .5, "26"), (10.4, 1.6, .6, "24"), (14.8, 1.8, .8, "22"))))
SOLDER = mm(56, 13, '<path d="M4 9q8-10 14-3t12-1 12 2 10-3" stroke-width=".8"/>' + tx(28, 12.6, "0.5 to 0.8 mm thick", 2.4))
BRAID = mm(56, 13, '<rect x="2" y="3" width="36" height="2" fill="#bbb"/>' + "".join(f'<path d="M{2+i} 3l1 2M{3+i} 3l-1 2" stroke-width=".18"/>' for i in range(35)) + tx(20, 9.6, "copper braid, 2 mm wide", 2.4) + tx(48, 5, "or a pump", 2.4))
DIODE = mm(56, 12, '<path d="M4 4.5H40" stroke-width=".7"/><rect x="19.4" y="3.1" width="5.2" height="2.7" fill="#333"/><rect x="23" y="3.1" width=".9" height="2.7" fill="#fff" stroke="none"/>' + tx(22, 10, "1N5817, stripe at one end", 2.4) + '<rect x="46" y="3.2" width="4.3" height="2.6" fill="#333"/><path d="M45 4.5h1M50.3 4.5h1" stroke-width="1.2"/>' + tx(48.4, 10, "SS14", 2.4))
CAPA = mm(56, 17, '<rect x="10" y="4" width="12" height="8" rx=".8" fill="#ddd"/><rect x="11" y="9" width="10.5" height="2" fill="#fff"/><path d="M12 10h1.5M15 10h1.5M18 10h1.5" stroke-width=".5"/><path d="M22 6H33M22 10H30" stroke-width=".6"/>' + tx(37, 7, "long: plus", 2.3, "start") + tx(34, 11, "stripe: minus", 2.3, "start") + tx(16, 15.6, "8 x 12 mm", 2.4))
SOCK = mm(56, 17, '<rect x="4" y="2" width="9.9" height="5.8" fill="#fff"/>' + "".join(f'<rect x="{6.2+i*2.5}" y="4.3" width=".7" height=".7" fill="#000"/><path d="M{6.5+i*2.5} 7.8v3.4" stroke-width=".6"/>' for i in range(3)) + '<rect x="20" y="2" width="7.4" height="5.8" fill="#fff"/>' + "".join(f'<rect x="{22.1+i*2.5}" y="4.3" width=".7" height=".7" fill="#000"/><path d="M{22.4+i*2.5} 7.8v3.4" stroke-width=".6"/>' for i in range(2)) + '<rect x="36" y="2" width="5.7" height="7" fill="#ddd"/><path d="M37.6 9v3q1.3 3 2.6 0V9" stroke-width="1"/>' + tx(9, 15.2, "3 pins", 2.4) + tx(24, 15.2, "2 pins", 2.4) + tx(49, 7, "plug, loop", 2.3))
CONT = mm(56, 17, '<path d="M3 12h9l-7.5-2h6.5l-5.5-2h4.5l-3.5-2h2.5" stroke-width=".7"/><path d="M12 12h4" stroke-width=".7"/><rect x="23" y="3" width="9" height="9" fill="#ddd"/><rect x="40" y="6" width="13" height="3" fill="#ddd"/>' + tx(9, 16, "spring", 2.4) + tx(27.5, 16, "plate, 9 mm", 2.4) + tx(46.5, 13, "strip, 3 mm", 2.4))
BMS = mm(56, 14, '<rect x="6" y="2" width="40.8" height="8" fill="#ddd"/><rect x="7" y="3.5" width="4" height="5" fill="#fff"/><rect x="42" y="3.5" width="4" height="5" fill="#fff"/><rect x="16" y="4" width="4" height="4" fill="#333"/><rect x="23" y="4" width="4" height="4" fill="#333"/><rect x="31" y="4.6" width="2.4" height="2.8" fill="#333"/>' + tx(26.4, 13.4, "40.8 x 8 mm: B-, BM, B+, P+, P-", 2.4))
TAPE = mm(56, 14, '<rect x="2" y="2" width="24" height="8" fill="#ddd"/>' + tx(14, 13.2, "brown, clear tape", 2.4) + '<rect x="32" y="2" width="9" height="1.8" fill="#333"/><rect x="32" y="5.2" width="9" height="2.8" fill="#333"/><rect x="43" y="2" width="9" height="4" fill="#333"/>' + tx(43, 13.2, "shrink tube 1.5 to 8", 2.4))
WOOD = mm(56, 12, '<path d="M4 1.4l3 2v2l-3 2z" fill="#ddd"/><path d="M7 3h14l3 1.4-3 1.4H7z" fill="#fff"/>' + "".join(f'<path d="M{9+i*1.8} 2.8l1 3.2"/>' for i in range(7)) + tx(15, 10.6, "3 x 20 mm", 2.4) + tx(42, 5, "and a board", 2.4) + tx(42, 8.2, "18 mm thick", 2.4))
PULLSP = mm(56, 21, '<path d="M2 9a5 5 0 1 1 6 5" stroke-width="1.6"/>' + "".join(f'<path d="M{11+i*2} 1.8l1.4 15.4" stroke-width="1.5"/>' for i in range(17)) + brk(47, .6, 18.4) + tx(28, 20.6, "16 mm thick, 165 mm long, a loop at each end", 2.4))
RES = mm(56, 12, "".join(f'<path d="M{x-4} 4H{x+10.3}" stroke-width=".6"/><rect x="{x}" y="2.8" width="6.3" height="2.4" rx=".8" fill="#ddd"/>' + "".join(f'<path d="M{x+d} 2.8v2.4" stroke-width=".7"/>' for d in (1.2, 2.5, 3.8, 5.4)) for x in (6, 24)) + '<path d="M44 3a2.6 2 0 0 1 5 0v2h-5zM45 5v4M48 5v4" fill="#ddd" stroke-width=".5"/>' + tx(20, 10.6, "coloured rings", 2.4) + tx(46.5, 11.6, "1 uF", 2.2))
HOLE = mm(56, 17, '<rect x="3" y="1" width="30" height="13" fill="#fff"/>' + "".join(f'<circle cx="{5+i*2.54}" cy="{3+j*2.54}" r=".8"/>' for i in range(11) for j in range(4)) + tx(45, 7, "holes 2.5 mm", 2.4) + tx(45, 10.2, "apart", 2.4))
THICK = mm(56, 13, '<path d="M2 5H36" stroke-width="3.8"/><path d="M2 5H36" stroke-width="3.3" stroke="#ddd"/><path d="M36 5H45" stroke-width="1.8"/>' + tx(26, 11.6, "3.5 mm with its skin, 1.8 mm copper", 2.4))
SPOOL = mm(56, 17, '<ellipse cx="14" cy="8.5" rx="8" ry="8" fill="#ddd"/><ellipse cx="14" cy="8.5" rx="2.6" ry="2.6" fill="#fff"/>' + tx(39, 6, "not true size", 2.2) + tx(39, 10.4, "look at the label", 2.6))

N = [0]


def cell(pic, name, look, hide, instead, stops, hard=False):
    N[0] += 1
    return (f'<div class="c{" hard" if hard else ""}"><div class="n">{N[0]}</div><div class="d">{pic}</div><b class="nm">{name}</b><p>{look}</p>' + (f'<p><b>Hides in:</b> {hide}</p>' if hide else "") +
            f'<p><b>{"No replacement." if hard else "Instead:"}</b> {instead}</p><p><b>Waits for it:</b> {stops}</p></div>')


def group(title, *cells): return f"<h2>{title}</h2><div class='g'>{''.join(cells)}</div>"


P1 = ("<h1>Have it? Things nobody is sure about</h1><p><b>One box, one photo, nothing to fill in, nothing to buy.</b> Look for these things, 20 minutes. Put what you find into a box lid or on a white sheet. Lay both sides of this page beside it and take <b>one photo from above.</b> Send it. Not found is a good answer too.</p>"
      "<p>Drawings are in <b>true size</b> (print at 100 %): this line is 5 cm <svg class='t' style='width:52mm;height:3mm' viewBox='0 0 52 3'><path d='M1 1.5H51M1 .4v2.2M51 .4v2.2' stroke='#000' stroke-width='.35'/></svg> <b>Thick frame:</b> nothing in the house does its job.</p>"
      + group("This week: garden, photo of the five things",
              cell(SCALE, "Luggage scale, up to 15 kg or more", "A handle with a hook. You hang things on it.", "a travel bag, a fishing box, a neighbour's house. School lab: a force meter, 50 N is 5 kg.", "borrow one for a morning, or build <b>the stick that shows kilos</b>: PULL_WITHOUT_A_SCALE, same folder.", "all pulls: garden, small screw, sand"),
              cell(NAIL, "Big nail or steel rod", "Straight, about 4 mm thick. The small one goes inside the drill.", "a shed, a tent bag, a knitting basket.", "a knitting needle or tent peg, 3 to 8 mm thick. Write down how thick. No small nail: stop that drill at 1.5 kg.", "how hard is the ground"),
              cell(SCREWS, "Small screws and brass inserts", "M3 x 8. <b>25 carry you to 23 January</b> if dart, cart and rib screws come out after their last test. Later, with the motor: 62, and 11 more to fix the launcher on the rover: 73. 40 inserts should be there.", "computer cases, old printers, a box of drone parts.", "take the 5 out of the plastic dart again. No insert: tape, as the dart sheet says.", "launcher plates 3 to 7"),
              cell(BEAR, "Two steel one-way bearings", "Heavy rings. They turn one way only. CSK20 may stand on them.", "a small sealed bag with oil in it.", "Without one, no key test. The winch and the launcher wait, garden and dart go on.", "the key test, only after a yes from the police", True),
              cell(FIL, "Soft roll for the printer: TPU", "The label says TPU. It feels like rubber.", "the box the printer came in, a bag of samples.", "none for the plastic dart: try it without nose and clamps. The launcher's bumpers must be soft.", "launcher bumpers, real dart"),
              cell(SPOOL, "Enough PLA: about 4.3 kg", "Weigh each roll on the kitchen scale, an empty one weighs about 0.2 kg.", "", "Two colours or brands are fine, but not inside one part. Garden and dart need under 0.5 kg.", "the later launcher plates"))
      + group("Practice evening with the dead board",
              cell(WIRES, "Thin wire, four sizes", "The number stands on the skin or the roll.", "an old network cable (8 good wires inside), a USB cable, a flat grey computer cable.", "for practice any of these. For the dart's motors only soft wire with rubbery skin. <b>No wire stripper?</b> Sharp knife: roll the wire under it, almost no force.", "practice evening, dart boards"),
              cell(SOLDER, "Thin solder with flux inside", "Soft grey wire on a small reel, for electronics.", "a school lab, a hobby box.", "Not the thick solder for water pipes: its acid eats the boards.", "every evening with the iron", True),
              cell(BRAID, "Solder braid or pump", "Drinks up solder that is too much.", "the box of the soldering iron.", "bare copper strands from a thick wire, with a little flux. Or leave out practice joint 7.", "nothing")))
P2 = (group("The dart's boards",
            cell(DIODE, "Schottky diode", "Tiny, black, one stripe. Reads 1N5817 to 1N5819, SS14 or SS34.", "a small bag with the converters.", "one from a dead 12 volt gadget, if the number fits. 1N4007 looks the same and is wrong.", "dart boards, step D8"),
            cell(CAPA, "Capacitor, 470 to 1000 uF", "A small can. It must say 6.3 V or more. The dart's cup takes 8 x 12 mm.", "a dead router or battery toy.", "220 uF is better than none. Without it the dart works, but restarts more easily.", "nothing, but tell us"),
            cell(SOCK, "White sockets, 3 and 2 pins, and a plug", "Pins 2.5 mm apart. The small plug with a wire loop is the ON switch.", "leads of model batteries, light strips.", "The charge socket and the ON switch are drawn for exactly these. Send a photo, we look for a way.", "cells in the dart, steps D6 and D12", True),
            cell(CONT, "Spring, plate and strip for the cells", "Bare shiny metal.", "a dead torch or remote control.", "for the open try-out box any torch spring, with the printed dummy, never a battery cell. For the real dart ask first.", "cells in the dart"),
            cell(BMS, "Battery board for two cells", "Long, thin, 2S and 8 A. It was ordered on 24 October. Did it come?", "a letter that nobody opened.", "Never put cells into the dart without it: it is what switches off a short.", "every battery evening of the dart", True),
            cell(TAPE, "Brown heat proof tape, shrink tube", "Kapton: thin, clear brown.", "3D printer box, phone repair kit.", "black electrical tape: one layer round a cell's button, or round a joint. Never clear tape or paper on a cell.", "nothing"))
      + group("The launcher by hand",
              cell(WOOD, "Wood screws and a board", "13 screws. A board 20 cm wide for the winch, 60 x 40 cm for the launcher.", "furniture leftovers, an old shelf.", "strong string through the holes and round the board, for the winch only.", "launcher on its board"),
              cell(PULLSP, "Pull springs, 2 or 3", "All the same. Count them, do not hang them up yet.", "", "Never another spring: all sums are for this one. Two are enough.", "the first shot, after a yes from the police", True),
              cell(SPOOL, "Black roll: PPA-CF", "The label says PPA-CF or PA-CF. Keep it dry in its bag.", "", "No spring goes on parts of plain PLA. Until then all turns by hand.", "the first spring, the black dart", True))
      + group("The motor side",
              cell(RES, "Six resistors, one tiny capacitor", "2 x 10 k, 1 k, 680, 100 k, 22 k and 1 uF. The meter on ohms tells you which.", "a school lab, an electronics kit.", "10 k: any from 4.7 to 47 k. 680: any from 470. The others: a table in the wiring guide.", "motor driver of the launcher"),
              cell(HOLE, "Piece of hole board, 55 x 31 mm", "Brown or green, full of holes.", "an electronics kit.", "ask before you build: a photo of what you have is enough.", "resistors of the launcher"),
              cell(THICK, "Thick soft wire, red and black", "14 AWG, 1 m each. Many fine strands.", "leads of model batteries, loudspeaker cable.", "loudspeaker cable with 2.5 mm² written on it.", "motor driver of the launcher"))
      + "<p class='stop'><b>Looking inside old things:</b> only toys, torches and gadgets that run on batteries or a small 12 volt plug, battery out, unplugged. <b>Never open anything that has a mains plug,</b> a charger, a microwave, a television: it can kill, also when it is unplugged. Nothing that still works, nothing that is not yours: ask first.</p>"
      "<p>For the rover, much later: round plug 5.5 x 2.5 mm, small fuse 1 A with holder, video receiver, video stick, yellow video cable. Already certain, so not here: motors, small boards, meter, batteries with chargers, line, the two wires with yellow plugs.</p>")


def build():
    css = CSS + """.page{padding:7mm 10mm 9mm!important}h1{font-size:16pt!important;margin:0 0 1mm!important}.t{vertical-align:middle;overflow:visible}.g{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1.4mm}
.c{border:.25mm solid #000;padding:1mm 1.6mm;position:relative}.hard{border-width:1mm}.c p{margin:.2mm 0;line-height:1.16}.d{text-align:center;margin-bottom:.4mm}.nm{font-size:1.12em;line-height:1.1}.n{position:absolute;right:1.2mm;top:.8mm;font-weight:bold;font-size:1.25em}"""
    side = lambda b, n, f, g: f'<section class="page" style="--f:{f};--g:{g};--p:15mm">{b}<div class="foot"><span>Have it? Nobody has counted these things yet</span><span>docs/build/HAVE_IT, page {n} of 2</span></div></section>'
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Have it?</title><style>{css}</style><body>{side(P1, 1, "9.1pt", "1.5mm")}{side(P2, 2, "8.7pt", "1.4mm")}</body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "HAVE_IT.pdf")], check=True)


if __name__ == "__main__":
    build()
