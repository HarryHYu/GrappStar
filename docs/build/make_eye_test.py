"""One page: the webcam as a ruler, the first own measurement. EYE_TEST.pdf

    python3 docs/build/make_eye_test.py        # needs Chromium: node with playwright, and Liberation Sans

The guesses come from drawn pushes (jetson_smart/tools/ruler_sim.py) made wider by hand, and from real videos of another robot, where the camera read 4 to 19 % too much.
They stand in docs/report/predictions too: change nothing here, a new guess needs a new line there."""
import pathlib
import subprocess
import tempfile

from make_electronics_bench import CSS, c, rows, svg, t

OUT = pathlib.Path(__file__).resolve().parent / "EYE_TEST.pdf"
GO = "python3 ~/GrappStar/jetson_smart/start.py"

PIC = svg(470, 112, '<path d="M6 92h455" stroke-width="3"/><rect x="34" y="50" width="52" height="40" fill="#fff"/>' + t(60, 74, "books", 9)
          + '<g transform="rotate(20 84 40)"><rect x="56" y="30" width="30" height="18" rx="6" fill="#ddd"/><path d="M86 34h6v10h-6"/></g><path d="M94 43L354 91" stroke-dasharray="5 4"/>'
          + '<ellipse cx="354" cy="90" rx="9" ry="3" fill="#000"/>' + t(354, 80, "coin", 9) + '<path d="M16 41v49M12 41h8M12 90h8"/>' + t(20, 34, "20 cm", 9)
          + '<path d="M94 101h260M94 97v8M354 97v8"/>' + t(224, 111, "55 cm from under the lens to the coin", 9)
          + '<path d="M86 86v12M186 86v12" stroke-width="3.4"/>' + t(92, 85, "line 1", 8, "start") + t(190, 85, "line 2, 30 cm on", 8, "start") + '<path d="M110 60h50m-7-4l7 4-7 4" stroke-width="2"/>', "wide")

B = "____"
TAB = [["<b>1</b>", "newspaper, lamp on", "5 s", f"1 {B} 2 {B} 3 {B} 4 {B} 5 {B}", "middle 32 cm (27 to 37), highest minus lowest 2.5 cm (0.5 to 6)"],
       ["<b>2</b>", "the same, slower", "10 s", f"1 {B} 2 {B} 3 {B}", "middle 32 cm (26 to 39), thinks STUCK in 0 of 3 (0 to 1)"],
       ["<b>3</b>", "the same, very slow", "20 s", f"1 {B} 2 {B} 3 {B}", "middle 32 cm (22 to 42), thinks STUCK in 3 of 3 (2 to 3)"],
       ["<b>4</b>", "newspaper, dark: only the monitor", "5 s", f"1 {B} 2 {B} 3 {B} light {B}", "as good as round 1 in 0 of 3 (0 to 1)"],
       ["<b>5</b>", "lamp on, hands off, 10 s", "no push", f"1 {B} 2 {B}", "not more than 0.3 cm (0 to 1)"],
       ["<b>6</b>", "plain cloth, one colour", "5 s", f"1 {B} 2 {B} 3 {B}", "as good as round 1 in 3 of 3 (2 to 3)"],
       ["<b>7</b>", "the bare table", "5 s", f"1 {B} 2 {B} 3 {B}", "as good as round 1 in 1 of 3 (0 to 2)"],
       ["<b>8</b>", "carpet or door mat", "5 s", f"1 {B} 2 {B} 3 {B}", "as good as round 1 in 3 of 3 (2 to 3)"]]

PAGE = f"""<h1>How well does the webcam see?</h1>
<p><b>Your first own measurement.</b> You push the camera exactly 30 cm. How many centimetres does the program see? Rounds 1 to 5: about 40 minutes with building. Rounds 6 to 8: later (another day: round 1 again first). You need: Jetson with the webcam, a real ruler, a coin, tape, books, newspaper, a lamp, a phone as a clock. The demo must have worked before (page: the first ten minutes).</p>
<h2>1. Build it (10 minutes)</h2>
{PIC}
<ul><li>Newspaper, one sheet behind the other, <b>1.2 m</b> long, flat, taped down. Books on it, webcam taped on top. <b>The middle of the lens 20 cm above the paper: measure it.</b></li>
<li>Two tape lines on the paper, <b>30.0 cm</b> from front edge to front edge. The front corner of the books starts at line 1 and stops at line 2. A long book, taped down beside them, is the rail. Give the cable slack.</li>
<li>Books at line 1. Coin 55 cm in front of the lens (not of line 1), measured on the paper. Then type:</li></ul>
<pre>{GO} ruler</pre>
<ul><li>A white cross stands in the picture. Tilt the webcam with folded paper until <b>the cross lies on the coin</b>. Then it looks 20 degrees down. Measure the 20 cm once more. Mark the place of the coin, coin away.</li></ul>
<h2>2. Push</h2>
<p>{c("SPACE")} at line 1, push evenly with the other hand, {c("SPACE")} at line 2. Then the screen says the centimetres. Round 5: {c("SPACE")}, wait, {c("SPACE")}. <b>Write every number down, also ugly ones.</b>
Bumped it? Key {c("u")} <b>while you push, before you see the number</b>: it does not count, do it again. Afterwards nothing is crossed out. Another round: key {c("1")} to {c("8")}. Change no height and no tilt after the first push. End: {c("q")}.</p>
{rows(["Round", "On what", "30 cm in", "The program says, cm", "Our guess of 24 December, before the test"], *TAB)}
<p>Rounds 2 and 3: the small line says <b>thought STUCK</b>? Write S behind the number. In the other rounds it does not matter. Rounds 6 to 8: books and lines stand on the new ground too, lens again 20 cm above it.
<b>At the very end:</b> books to line 1, coin on its mark. Is the cross still on it? &nbsp; yes &nbsp;&nbsp; no</p>
<h2>3. What came out</h2>
<pre>{GO} ruler --read</pre>
<p>It reads all pushes of the last day and says it in one sentence. Send that and a photo of this page to the chat. <b>Right</b> in round 1 means 27 to 33 cm. <b>As good as round 1</b> means not more than 3 cm from the middle number of round 1 (the third when you sort the five), and it saw the ground at least 80 % of the time.</p>
{rows(["You see", "Do this"], ["always too much or too little, by the same share", "Height or tilt is a little wrong. We expect about 2 cm too much. That is a result: change nothing."], ["ONCE MORE", "The push was too short, or the camera was away. It is not in the table."], ["0 cm, saw 0 %", "It saw nothing. In the dark that is a result. In round 1: lamp on, the cross on the paper."])}
<p class="stop"><b>What you may say afterwards:</b> "On my table the camera saw 30 cm as ... cm." <b>What you may not say:</b> that it notices a stuck rover. On 8 real recordings of a big robot the webcam alone noticed none in time. Date: ____________ Lens height, measured: ________ cm</p>"""


def build():
    page = (f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>How well does the webcam see?</title><style>{CSS}.wide{{height:29mm!important}}td{{padding:.45mm 1.2mm}}table:first-of-type td:nth-child(3),table:first-of-type th:nth-child(3){{white-space:nowrap}}table:first-of-type td:nth-child(4){{min-width:60mm;line-height:1.55}}</style>'
            f'<body><section class="page" style="--f:9pt;--g:1mm;--p:12mm">{PAGE}<div class="foot"><span>How well does the webcam see?</span><span>docs/build/make_eye_test.py</span></div></section></body></html>')
    assert "\u2014" not in page and "\u2013" not in page
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const o=await p.evaluate(()=>{const s=document.querySelector('.page'),k=[...s.children].filter(e=>e.className!='foot');return Math.round((s.querySelector('.foot').getBoundingClientRect().top-Math.max(...k.map(e=>e.getBoundingClientRect().bottom)))*25.4/96)});
console.log('free mm above the foot:',o);if(o<0)process.exit(3);await p.pdf({path:process.argv[3],preferCSSPageSize:true});await b.close()})()"""
    with tempfile.TemporaryDirectory() as d:
        h, j = pathlib.Path(d, "s.html"), pathlib.Path(d, "s.js")
        h.write_text(page, encoding="utf-8")
        j.write_text(js)
        subprocess.run(["node", str(j), str(h), str(OUT)], check=True)


if __name__ == "__main__":
    build()
