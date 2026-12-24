"""One page: slip shown live, with a broomstick, a string and a small cart. SLIP_EVENING.pdf      python3 docs/build/make_slip_evening.py

Guesses: jetson_smart/tools/slip_sim.py (drawn runs), made wider by hand. They stand in docs/report/predictions too: a new guess needs a new line there.
String round the stick: it holds e^(2 pi mu n) times the pull of the hanging spoon, n wraps. With mu 0.3 (a guess) that is 6.6 times for one wrap, 43 for two."""
import pathlib

from make_electronics_bench import c, rows, svg, t
from onepage import build

OUT = pathlib.Path(__file__).resolve().parent / "SLIP_EVENING.pdf"
GO = "python3 ~/GrappStar/jetson_smart/start.py"
B = '<u class="b"></u>'

PIC = svg(480, 120, '<path d="M4 76h372M376 76v40" stroke-width="3"/><rect x="42" y="50" width="62" height="14" fill="#fff"/><circle cx="54" cy="69" r="7" fill="#fff"/><circle cx="92" cy="69" r="7" fill="#fff"/><rect x="50" y="26" width="34" height="24" fill="#fff"/>' + t(67, 42, "books", 8)
          + '<g transform="rotate(20 84 18)"><rect x="60" y="8" width="26" height="15" rx="5" fill="#ddd"/><path d="M86 11h6v8h-6"/></g><path d="M104 58H372" stroke-width="1.6"/>'
          + '<circle cx="384" cy="66" r="11" fill="#ddd"/><path d="M372 58a14 14 0 1 1 25 12v28" stroke-width="1.6"/><ellipse cx="397" cy="103" rx="5" ry="8" fill="#bbb"/>' + t(406, 106, "spoon", 9, "start") + t(402, 50, "broomstick, on the table's edge,", 9, "start").replace('font-size="9"', 'font-size="7.5"') + t(402, 60, "string round it two times", 7.5, "start")
          + '<path d="M377 40a10 10 0 0 1 16 2m0-6v6h-6"/><rect x="232" y="68" width="22" height="8" fill="#bbb"/>' + t(242, 48, "low stop for the wheels, rounds 2 and 3", 8) + '<path d="M114 88h50m-7-4l7 4-7 4" stroke-width="2"/>' + t(170, 91, "the cart comes", 8, "start") + '<path d="M18 26v50M14 26h8M14 76h8"/>' + t(4, 20, "lens 20 cm", 8, "start"), "wide")

PAGE = f"""<h1>Slip, live: the wheel turns, does the cart come?</h1>
<p><b>The idea in one sentence:</b> a rover is stuck when its wheels turn and it does not come. Here the broomstick is the wheel, and when the cart is held, it slips under its string like a wheel in sand. You turn the stick; the webcam on the cart looks how far the cart really comes; the screen shows the difference in percent. <b>Two people, about 2 hours.</b> No battery, nothing to solder. NASA's Mars rovers did a "slip check" with the same idea, after one of them had turned its wheels for 50 metres in one ripple of sand.</p>
<h2>1. Build it (20 minutes)</h2>
{PIC}
<p><b>Fetch:</b> Jetson and webcam, small cart that rolls easily (flat toy truck, skateboard, the printed test cart with free wheels), table 1.5 m or longer, newspaper, broomstick, 2 cardboard tubes of toilet rolls, thin string, a big spoon, tape, ruler, coin, thin book.</p>
<ul><li>Newspaper to the table's edge, taped. Webcam on the cart, lens 20 cm up, coin and cross as on the page "How well does the webcam see?". Mark where the front wheels start.</li>
<li>Tape the two tubes flat onto the table's edge, 40 cm apart. <b>The broomstick lies in them and turns easily.</b> A strip of tape along the stick shows the turns.</li>
<li>String on the front of the cart, low down. Two times round the stick between the tubes, <b>turns side by side, never one over the other.</b> Tape the spoon to the free end so that it hangs <b>10 cm under the stick</b> when the cart is at its start. It sinks 60 cm in a run.</li>
<li><b>One turn of the stick:</b> wind string ten times round it, unwind, measure, divide by ten: {B} cm. Often about 7.5.</li>
<li><b>The stop,</b> rounds 2 and 3: a thin book, <b>at most 2 cm high</b>, taped down, a gap for the string. Nothing higher: the camera must see the ground.</li>
<li><b>Try it without the program.</b> You turn: the cart comes. Cart at the stop: the stick turns on <b>under the string</b>, the cart does not climb. It does not come: one time more round the stick. It climbs or the stick sticks: one time less.</li></ul>
<p>Put in your turn, and your factor from the page "What the webcam result means" (no factor yet: leave it out):</p>
<pre>{GO} slip --turn 7.5 --factor 0.94</pre>
<h2>2. Turn</h2>
<p>One turns, the other has the keys and holds the cable up. {c("1")} to {c("4")} choose the round, {c("SPACE")} starts: 3 seconds, then it clicks. <b>A quarter turn for each click, the high click is a full turn.</b> No sound? A yellow dot blinks at each full turn. After eight turns it stops by itself and says RULER FIRST: measure how far the cart came, write it down, then {c("SPACE")} shows its own number. Turned wrong? {c("u")} while it runs. Next run: cart back, string neat, {c("SPACE")}. End: {c("q")}. Practise the clicks once.</p>
{rows(["Round", "How", "Ruler, cm", "Screen: cart came, cm", "STUCK? How many turns after the bump", "Our guess of 24 December, before the test"],
      ["<b>1</b>", "free way", f"{B}<br>{B}<br>{B}", f"{B}<br>{B}<br>{B}", "yes no<br>yes no<br>yes no", "middle slip 0 % (-12 to 12), that is 53 to 67 cm of 60"],
      ["<b>2</b>", "wheels touch the stop at the start", f"{B}<br>{B}<br>{B}", f"{B}<br>{B}<br>{B}", "yes no<br>yes no<br>yes no", "says STUCK in 3 of 3 (2 to 3)"],
      ["<b>3</b>", "stop 30 cm in front of the wheels", f"{B}<br>{B}<br>{B}", f"{B}<br>{B}<br>{B}", f"yes no {B}<br>yes no {B}<br>yes no {B}", "STUCK 1.5 turns after the bump (1 to 2.5). Rounds 1 and 3: camera and ruler differ by at most 3 cm (1 to 6)"])}
<p><b>The words, fixed before the test:</b> under 30 % slip ROLLS, from 70 % STUCK, between them SLIPS. It always looks at the <b>last two turns</b>, so it can say 100 % although the cart came 30 cm before.</p>
<h2>3. Film it (round 4: like round 3, all numbers open)</h2>
<p>Phone level, 40 seconds. <b>In one picture:</b> your hands with the turning stick, the cart, and the monitor. The cart rolls, bumps, stands; the stick turns on; the screen turns from green to red. Say: "The stick is the wheel. Now it slips, like a wheel in sand. The camera sees that we do not come."</p>
<p>At the end, send the chat what this says, and a photo of the page:</p>
<pre>{GO} slip --read</pre>
<p class="stop"><b>What you may say:</b> "On my table the wheel turned and the cart was held, 6 times. The program noticed it ... times." <b>What you may not say:</b> that it saves a rover, or that it works on sand. Here it <b>knows</b> how far the wheel turned, the table is flat and the light is good. Before tonight it was tried with drawn pictures only. Date: ____________</p>"""

if __name__ == "__main__":
    build(OUT, "Slip, live", PAGE, "docs/build/make_slip_evening.py", "9.2pt", "1.1mm", "  .wide{height:31mm!important}.b{display:inline-block;width:13mm;border-bottom:.3mm solid #000;text-decoration:none;margin:0 1mm}table td:nth-child(5){white-space:nowrap;word-spacing:1.2mm}td{line-height:1.4}")
