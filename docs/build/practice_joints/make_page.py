"""PRACTICE_JOINTS.pdf, two sides: python3 docs/build/practice_joints/make_page.py   (node with playwright, Liberation Sans)
An evening with scrap wire, the small computer that already died, a paper clip and the meter. All pictures are drawn, nobody has done the evening."""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from make_electronics_bench import CSS, IRON, METER, c, fetch, svg, t  # noqa: E402

SOL, BRD, SKIN = '#c9c9c9', '#8a8a8a', '#fff'


# ---------------------------------------------------------------- pictures, 100 x 50. Solder is light grey, the board dark grey, copper black
def pic(body): return svg(100, 50, body, "j")
def wire_h(x0, x1, y, r=5): return f'<rect x="{x0}" y="{y-r}" width="{x1-x0}" height="{2*r}" fill="{SKIN}"/>'
def strands(x0, x1, y): return "".join(f'<path d="M{x0} {y+d}H{x1}" stroke-width="1"/>' for d in (-2.4, 0, 2.4))


def tin(k):
    b = wire_h(4, 48, 25, 6)
    if k == 0: return pic(b + f'<path d="M48 21H86q4 4 0 8H48z" fill="{SOL}"/><path d="M52 23.6H84M52 26.4H84" stroke-width=".7"/>')
    if k == 1: return pic(b + strands(48, 80, 25) + f'<circle cx="82" cy="25" r="7" fill="{SOL}"/>')
    return pic(b + f'<path d="M48 22q10-14 22-12t18 10q4 10-6 16t-22 2-12-9z" fill="{SOL}"/>')


def splice(k):
    a = wire_h(2, 28, 22, 5) + wire_h(72, 98, 28, 5)
    w = '<path d="M28 22H66M34 28H72" stroke-width="3"/>'
    if k == 0: return pic(a + f'<path d="M30 22q4-5 10-5h20q8 0 10 11-4 5-10 5H40q-8 0-10-11z" fill="{SOL}"/>' + '<path d="M28 22H64M36 28H72" stroke-width="1.6"/>')
    if k == 1: return pic(wire_h(2, 28, 18, 5) + wire_h(72, 98, 33, 5) + '<path d="M28 18H66M34 33H72" stroke-width="3"/>' + f'<circle cx="50" cy="15" r="8" fill="{SOL}"/>')
    return pic(a + w + f'<path d="M30 14q20-14 40 0t0 24q-20 10-40 0t0-24z" fill="{SOL}"/><path d="M60 8l8-7" stroke-width="3"/>')


CLIP = '<path d="M6 38H88q8 0 8-7t-8-7H70" stroke-width="4"/>'


def clip(k):
    if k == 0: return pic(CLIP + f'<path d="M22 36q8-2 11-9h20q3 7 11 9z" fill="{SOL}"/><path d="M44 29L56 8" stroke-width="3"/><path d="M50 18L58 4" stroke-width="9"/><path d="M50 18L58 4" stroke-width="6" stroke="#fff"/>')
    if k == 1: return pic(CLIP + f'<circle cx="42" cy="26" r="9" fill="{SOL}"/><path d="M46 20L56 6" stroke-width="3"/><path d="M52 13L58 4" stroke-width="9"/><path d="M52 13L58 4" stroke-width="6" stroke="#fff"/>')
    return pic(CLIP + f'<path d="M34 34q8-3 12-10l6-2q0 9 8 12z" fill="{SOL}"/><path d="M49 24L53 14" stroke-width="3"/><path d="M52 16L57 4" stroke-width="10"/><path d="M52 16L57 4" stroke-width="7" stroke="#666"/><path d="M42 12q-4-4 0-8M36 14q-4-4 0-8" stroke-width="1"/>')


def board(xs, w=9):
    """a cut through the board; holes at xs, a copper ring round each"""
    b, x0 = "", 2
    for x in xs + [200]:
        x1 = min(98, x - 3)
        b += f'<rect x="{x0}" y="30" width="{x1-x0}" height="10" fill="{BRD}"/>'; x0 = x + 3
        if x < 100: b += f'<rect x="{x-w}" y="27.5" width="{w-3}" height="2.5" fill="#000" stroke="none"/><rect x="{x+3}" y="27.5" width="{w-3}" height="2.5" fill="#000" stroke="none"/>'
    return b


def down(x, thin=True, n=1):
    r = 3 if thin else 5
    return "".join(f'<rect x="{x+d-r}" y="1" width="{2*r}" height="11" fill="#fff"/><path d="M{x+d} 12L{x+d*.25} 45" stroke-width="{2 if thin else 3.4}"/>' for d in ((0,) if n == 1 else (-4, 4)))


def cone(x, w=9): return f'<path d="M{x-w} 27.5q{w-2}-2 {w-1.6}-12h3.2q1 10 {w-1.6} 12z" fill="{SOL}"/>'
def ball(x): return f'<circle cx="{x}" cy="17" r="7" fill="{SOL}"/>'
def blob(a, b): return f'<path d="M{a-8} 27.5q0-15 {(b-a)/2+8}-13t{(b-a)/2+8} 13z" fill="{SOL}"/>'


def hole(k, thin=True, two=False):
    n = 2 if two else 1
    if two or not thin:
        xs = [18, 50, 82]
        s = {0: cone(50, 11), 1: (f'<path d="M36 27.5q2-9 6-10l6 3v7z" fill="{SOL}"/>' if two else ball(50)), 2: blob(50, 82)}[k]
        return pic(board(xs, 11 if False else 9) + (s if k != 1 or not two else "") + down(50, thin, n) + (s if k == 1 and two else ""))
    return pic(board([32, 68]) + {0: cone(32) + down(32), 1: down(32) + ball(32), 2: blob(32, 68) + down(32)}[k])


def lap(k):
    b = f'<rect x="2" y="34" width="70" height="10" fill="{BRD}"/><rect x="38" y="31.5" width="34" height="2.5" fill="#000" stroke="none"/>'
    w = wire_h(74, 98, 26, 4) + '<path d="M44 26H76" stroke-width="2.6"/>'
    if k == 0: return pic(b + f'<path d="M38 31.5q3-8 8-9h16q6 1 10 9z" fill="{SOL}"/>' + w)
    if k == 1: return pic(b + f'<path d="M44 31.5q10-6 22 0z" fill="{SOL}"/>' + wire_h(74, 98, 19, 4) + '<path d="M44 19H76" stroke-width="2.6"/>' + f'<path d="M46 19q8-9 18 0z" fill="{SOL}"/>')
    return pic(b + f'<path d="M22 33q8-22 28-22t24 20z" fill="{SOL}"/>' + w)


def off(k):
    if k == 0: return pic(board([32, 68]) + '<path d="M32 48V8M28 13l4-6 4 6" stroke-width="1.4"/>')
    if k == 1: return pic(board([32, 68]) + f'<path d="M23 27.5q9-9 18 0z" fill="{SOL}"/><rect x="29" y="27.5" width="6" height="12.5" fill="{SOL}"/>')
    return pic(board([68]).replace('x="2" y="30"', 'x="2" y="30"', 1) + '<path d="M22 27l12-9 8 3" stroke-width="3"/>' + t(30, 12, "ring torn off", 8))


def bridge(k):
    if k == 0: return pic(board([32, 68]) + cone(32) + cone(68) + down(32) + down(68))
    if k == 1: return pic(board([32, 68]) + blob(32, 68) + down(32) + down(68))
    return pic(board([32, 68]) + cone(32) + cone(68) + down(32) + down(68) + '<path d="M36 22Q50 31 62 26" stroke-width="1.2"/>')


def three(k):
    """thin wire in the middle of three"""
    b, w = board([18, 50, 82]), down(18) + down(50) + down(82)
    if k == 0: return pic(b + "".join(map(cone, (18, 50, 82))) + w)
    if k == 1: return pic(b + cone(18) + cone(82) + w + ball(50))
    return pic(b + cone(82) + blob(18, 50) + w)


# the dead board from above: USB socket at the top, seven pads on each side (the names as printed on it)
def top():
    L, R = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"], ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    use = dict(D0="A", D1="A", D2="A", D4="8", D5="8", D6="4", GND="C", **{"3V3": "B"}, D10="7", D9="5", D8="6", D3="spare", D7="spare")
    b = '<rect x="62" y="12" width="76" height="118" rx="7" fill="#fff"/><rect x="84" y="2" width="32" height="26" rx="4" fill="#ddd"/>' + t(100, 18, "USB", 9)
    for side, names, x in ((-1, L, 66), (1, R, 134)):
        for i, n in enumerate(names):
            y = 38 + i * 14
            b += f'<circle cx="{x}" cy="{y}" r="4.6" fill="#fff"/><circle cx="{x}" cy="{y}" r="1.8" fill="#000"/>' + t(x - side * 8, y + 3, n, 8, "start" if side < 0 else "end")
            if n in use: b += t(x + side * 12, y + 3.4, use[n], 7 if use[n] == "spare" else 11, "end" if side < 0 else "start", True)
    return svg(200, 134, b + '<path d="M91 78l18 26M109 78l-18 26" stroke-width="5"/>' + t(100, 118, "DEAD", 11, bold=True), "map")


def table(rows, first):
    h = "".join(f"<th>{x}</th>" for x in first)
    return f'<table class="jt"><tr>{h}</tr>' + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</table>"


def cap(p, s): return f'{p}<div class="cap">{s}</div>'


HEAD = ["Joint", "Good", "Cold: do it again", "Too much, or a bridge", "Prove it"]
FRONT = f"""<h1>Practise joints on the board that is already dead</h1>
<p><b>One evening, about 2 hours (a guess, nobody has done it).</b> The first small computer died. Tonight it helps: nothing can break any more. Then the dart is not your first time.</p>
{fetch((IRON, "350 °C", "iron, stand, wet sponge. <b>Thin</b> solder, not the thick one for pipes: acid. <b>Braid or pump</b>"), (top(), "the DEAD one", "USB socket up and facing you. The new ones look the same!"), (METER, "on beep", "red lead in V. <b>Tips together: it must beep.</b> Also tape, wire stripper, cutter, tweezers, phone"), (clip(0), "bare metal", "paper clip, not a coloured one"), (tin(0), "scrap wire", "8 cm pieces: 15 thin (28), 5 middle (26), 2 thick (24). <b>Not the dart's own wire</b>"))}
<p class="stop"><b>No battery on the table all evening, and no USB cable.</b> Tell the adult when the iron goes on and when it goes off. Window open, a small fan blows the smoke away from you. Clear safety glasses on (no sunglasses), no food, no drinks. The iron is 350 °C: always back into its stand. <b>Hot? Thin solder melts at once on the tip. Never test it with a finger.</b> Burnt: 20 minutes under cool running water, call the adult. At the end: iron unplugged, wash hands.</p>
<p><b>Every joint:</b> bare 4 mm of wire at <b>both</b> ends, twist. No stripper: an adult rolls the wire under a sharp knife, blade away from the fingers. <b>Tape the board and the wire down:</b> you need both hands, and never hold what you heat. Clean the tip. <b>Iron on both parts</b>, count 1. Solder to the joint, not to the iron, count 2. Solder away, iron away. Not flowed after 5 seconds: iron away, wait 1 minute, try again. <b>Wait 1 minute before you touch, pull or beep.</b></p>
<div class="two"><div>{top()}</div><div><p><b>First, before any solder touches the board:</b></p>
<p>1. The small camera board on top comes off, it is only pushed on. Write a big <b>X</b> on the dead board. The new ones stay in their bag, in another room.</p>
<p>2. Meter on beep, each pair below. A dead board may beep <b>by itself.</b> Write it down now, else you will hunt a bridge that is not there.</p>
<table class="pairs"><tr><td>D0, D1</td><td>D1, D2</td><td>D4, D5</td><td>D8, D9</td><td>D9, D10</td></tr><tr class="e"><td></td><td></td><td></td><td></td><td></td></tr><tr><td>5V, GND</td><td>GND, 3V3</td><td>3V3, D10</td><td>D5, D6</td><td>D7, D8</td></tr><tr class="e"><td></td><td></td><td></td><td></td><td></td></tr></table>
<p>It beeps already? For this pair only your eye counts: you must see <b>bare board between the two pads.</b> Picture: which joint goes where.</p></div></div>
<p><b>Pull:</b> lift a bottle on a string once, feel it. Then hold the board and pull that hard with your hand. <b>Beep:</b> one probe taped to the wire's far end, the other on the <b>metal of the pad at the board's edge,</b> not on the solder. Wiggle the wire: no break in the beep. <b>Silent</b> means: silent, unless this pair beeped before. Pictures 4 to 8 and A to C are cut through the board: <b>dark</b> = board, <b>black</b> = ring of the pad, <b>light grey</b> = solder.</p>
{table([
    ["<b>1. Wire end,</b> middle wire<br>solder flows into it", tin(0), tin(1), tin(2), "<b>No copper thread cut, none stands off</b> (magnifier). Else new end. <b>Three good ends in a row,</b> then joint 2"],
    ["<b>2. Wire to wire,</b> joint 1 and one more middle wire, side by side", splice(0), splice(1), splice(2), "Pull: <b>1 litre.</b> Beep from end to end, wiggle"],
    ["<b>3. Wire to paper clip,</b> middle wire. Like a motor tab. Scratch the clip, count 3", clip(0), clip(1), cap(clip(2), "plastic melted: too long"), "Pull: 1 litre. Beep: wire to clip. Solder will not stick: scratch more"],
    ["<b>4. In a hole,</b> middle wire<br>pad D6, at the corner", hole(0), hole(1), hole(2), "Pull: <b>half a litre.</b> Beep: wire to pad. D6 to D5: silent"],
    ["<b>5. In a hole,</b> thin wire<br>pad D9", hole(0), hole(1), hole(2), "As 4. D9 to D10 and to D8: silent"],
    ["<b>6. Flat on a pad,</b> thin wire, D8. Forget the hole. Solder on the pad first, then lay the wire on", lap(0), lap(1), lap(2), "Pull <b>much softer,</b> along the board, never up: the pad can tear off. Beep: wire to pad"],
    ["<b>7. Off, and on again,</b> thin wire, D10. Solder it in. Heat it, pull it out <b>slowly.</b> Clean the hole. Solder it in again", cap(off(0), "hole free, light shines through"), cap(off(1), "still full: braid or pump"), cap(off(2), "pulled too early"), "The second one: as 5. D10 to D9 and to 3V3: silent"],
    ["<b>8. A bridge on purpose</b><br>thin wires in D4 and D5. Then a drop across both. Take it away", cap(bridge(0), "2nd: taken away, silent"), cap(bridge(1), "1st: the drop, it beeps"), cap(bridge(2), "a hair left: still a bridge"), "To take it away: clean tip, pull it once through between them. Look with the phone, zoomed in"],
], HEAD)}"""

BACK = f"""<h1>Now the three hardest places of the dart</h1>
<p>They come from our own check of the dart's wiring. The pads are <b>the same ones</b> as on the real board, so the real one is your second time. Pull and beep as on side 1.</p>
{table([
    ["<b>A. Thin wire between two others</b><br>thin wires in D0, D1, D2. The middle one last<br><br><b>In the dart:</b> wires 33, 34, 35", three(0), three(1), three(2), "Pull each: half a litre. Beep: each wire to its own pad. D0 to D1 and D1 to D2: silent, <b>also while you wiggle</b>"],
    ["<b>B. Two wires in one hole</b><br>Two thin wires, 3V3. Twist both ends together, tin them as one, then in<br><br><b>In the dart:</b> wires 23 and 25", hole(0, True, True), cap(hole(1, True, True), "holds only one"), hole(2, True, True), "Pull <b>each wire alone:</b> half a litre. Beep: <b>each</b> wire to the 3V3 pad. 3V3 to GND and to D10: silent"],
    ["<b>C. Thick wire on the ground pad</b><br>GND. The thick one and two thin ones, twisted, tinned as one. Too fat for the hole: the thin ones flat on the pad from the other side. The board drinks the heat: count 3 before the solder<br><br><b>In the dart:</b> wires 17, 27 and 48", hole(0, False), hole(1, False), hole(2, False), "Pull: thick 1 litre, thin half a litre. Beep: each wire to the GND pad. GND to 5V and to 3V3: silent. <b>In the dart a bridge here is a short</b>"],
], HEAD).replace('class="jt"', 'class="jt big3"')}
<h2>Good enough, or again?</h2>
<table><tr><th>Ask</th><th>Yes looks like this</th><th>No</th></tr>
<tr><td><b>1. Look</b> (phone camera, zoomed in)</td><td>the solder is <b>thin at its edge</b> and lies flat on both parts, like water on clean glass. You still see the shape of the wire</td><td>a ball, a step or a dark ring at the edge, like water on wax</td></tr>
<tr><td><b>2. Pull</b></td><td>nothing moves. Hold the board, pull with your hand</td><td>it moves, turns or comes out</td></tr>
<tr><td><b>3. Beep, and wiggle</b></td><td>beeps without a break. Neighbours silent</td><td>the beep stutters</td></tr></table>
<ul><li><b>Three times yes: good enough, go on.</b> It need not be pretty. Dull is no fault by itself: solder without lead is always a bit dull. Look at the edge.</li>
<li><b>One no: do it again.</b> Heat it once more with a little fresh solder. Still no: wire out, new end. Pad gone: take a spare pad, D3 or D7.</li>
<li><b>A beep alone proves nothing.</b> A cold joint beeps too, until the dart lands. That is why you pull and wiggle.</li></ul>
<p><b>What fails most:</b> guides for beginners name too little heat (the ball, the dark ring) and too much solder (it runs to the neighbour). We add copper threads cut while the skin came off: no beep finds them. Practise them in joints 4 and 5, 8, and 1. No time for a full evening? Do these four, then A.</p>
<p class="stop"><b>The honest stop.</b> The same joint says no <b>three times</b>, or two hours are over: iron off, that is all for tonight. <b>The second evening ends the same way? Then ask an adult who can solder</b> to do the dart's joints. You read every name aloud, cut the wires, pull, and do all the meter tests. That half saves the boards.</p>
<p class="stop"><b>May I solder the dart now?</b> Yes, if A, B and C each got three times yes, <b>and C needed at most two tries.</b> Else once more: wires out as in joint 7, holes clean, new pieces of wire. Not sure: photo of the joint from the side, and ask.</p>"""


def build():
    css = CSS + """.page{padding-top:7mm!important}h1{font-size:17pt!important}.jt td{vertical-align:middle;padding:.4mm 1.2mm}.jt td:nth-child(1){width:46mm}.jt td:nth-child(5){width:46mm}.jt td:nth-child(n+2):nth-child(-n+4){width:33mm;text-align:center}
.j{width:100%;height:var(--j);font-family:'Liberation Sans';display:block}.cap{font-size:.84em;line-height:1.05;text-align:center}.fetch .j,.fetch .map{height:15mm;width:100%}.map{width:100%;height:38mm;font-family:'Liberation Sans'}.big3 td{padding:.8mm 1.2mm}
.two{display:flex;gap:4mm}.two>div{flex:2.1}.two>div:first-child{flex:1}.pairs td{text-align:center}.pairs .e td{height:5.5mm}.jt.big3 td:nth-child(1),.jt.big3 td:nth-child(5){width:38mm}.jt.big3 td:nth-child(n+2):nth-child(-n+4){width:36mm}.big3 .j{height:17mm}"""
    side = lambda b, n, f, g, j: f'<section class="page" style="--f:{f};--g:{g};--p:15mm;--j:{j}">{b}<div class="foot"><span>Practise joints. All pictures are drawn. The pulls are guesses: 1 litre = 1 kg</span><span>docs/build/practice_joints, page {n} of 2</span></div></section>'
    html = f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Practise joints</title><style>{css}</style><body>{side(FRONT, 1, "8.6pt", ".9mm", "10.8mm")}{side(BACK, 2, "9.6pt", "1.6mm", "18mm")}</body></html>'
    assert "\u2014" not in html and "\u2013" not in html
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('.page')].map(s=>Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...[...s.children].filter(e=>e.className!='foot').map(e=>e.getBoundingClientRect().bottom)))*25.4/96)));
console.log('free mm above the foot:',r.join(', '));await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close();if(Math.min(...r)<0)process.exit(3)})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(html, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(HERE / "PRACTICE_JOINTS.pdf")], check=True)


if __name__ == "__main__":
    build()
