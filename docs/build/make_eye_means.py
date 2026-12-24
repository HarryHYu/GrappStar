"""One page behind the ruler result: what does it mean for a rover, and what is the next cheap test? EYE_MEANS.pdf      python3 docs/build/make_eye_means.py

The limits were chosen before any push. The guesses stand in docs/report/predictions too: a new guess needs a new line there."""
import pathlib

from make_electronics_bench import c, rows
from onepage import build

OUT = pathlib.Path(__file__).resolve().parent / "EYE_MEANS.pdf"
GO = "python3 ~/GrappStar/jetson_smart/start.py"
B = '<u class="b"></u>'

PAGE = f"""<h1>What the webcam result means for a rover</h1>
<p>Read this <b>after</b> the page "How well does the webcam see?". You need your five numbers of round 1 and the two of round 5 (hands off). These limits were written down on 24 December, before the first push.</p>
<h2>1. Find your row. Begin at the top, take the first that fits</h2>
{rows(["Your numbers", "What the webcam is good for", "What it is not good for"],
      ["<b>C. Nothing:</b> the middle one is under 20 or over 45, or hands off gave more than 1 cm, or it saw the ground less than 80 % of the time (the last lines of <i>ruler --read</i> say it)", "Nothing on this ground or in this light. That is a result too.", "Try once with more light and the coin again. Still nothing: a rover needs another sense, for example the current of its motors."],
      ["<b>B. Wide apart:</b> highest minus lowest more than 4 cm. Example: 22 to 38", "<b>Moves or does not move.</b> That is the main question when a rover is stuck.", "Percent, and way in centimetres. No number from it goes into a report as a measured way."],
      ["<b>A. Close together:</b> 4 cm or less. Example: 28 to 32. Also 33 to 36: steady but too much is fine",
       f"<b>Slip in percent.</b> The wheels say 30 cm, the camera 15: half is lost. Your factor is 30 divided by your middle number: 30 / {B} = {B}. It repairs height and tilt, and counts only for them.",
       "A long way. Small faults add up: 1 cm in 30 is 3 m in 100 m."])}
<p><b>Why slip is the right question:</b> a stuck rover turns its wheels and does not come. The wheels do not know if the rover comes, the camera does not know if the wheels turn. The two together can tell. <b>NASA learned it the hard way:</b> on Mars the wheels of the rover Opportunity turned as far as 50 metres while it only dug itself into a ripple of sand. After that it made a "slip check" on sand: a step of 20 cm, and the camera measures if it really came. Too little: stop. (Maimone, Cheng, Matthies, "Two Years of Visual Odometry on the Mars Exploration Rovers", robotics.jpl.nasa.gov)</p>
<p><b>What stays true with row A too:</b> on 8 real recordings of a big stuck robot our webcam program alone, without the real wheel way, noticed none in time.</p>
<h2>2. Next, 15 minutes, alone: your hand is the wheel and the sand (rows A and B)</h2>
<p>Books and the two lines stay as they are, coin away. Books at line 1, then:</p>
<pre>{GO} slip --hand</pre>
<p>{c("SPACE")}: 3 seconds, then one click each second (no sound? count the clicks on the screen). Begin at the first click and push evenly, 2 cm a second. <b>At line 2 (15 or 16 clicks) hands off.</b> The clicks go on alone up to 32, as if a wheel turned on in sand. Good: green ROLLS while you push, then orange SLIPS, then red STUCK, 4 to 10 clicks after your stop. Row B: only the colour counts, not the percent. Three runs, the screen counts: good {B} of 3. A run that is not good says why.</p>
<p><b>3 of 3:</b> the evening "Slip, live" (two people, 2 hours, a stick, a string and a cart) is worth it. No cart: a flat toy truck or a skateboard does it. Nothing like that? Write "3 of 3" to the chat, that is enough for now. <b>Less:</b> three more runs. Still less: type <i>start.py result</i> (same beginning) and send a photo of it. This shows only that the eye sees a stop in time: the clicks pretend to be the wheel.</p>
<h2>3. After the evening, another day: a real 2 metres</h2>
<p>Webcam on the small cart, lens 20 cm up, coin and cross as before. 2.7 m of ground, tape measure beside it, somebody carries the cable. Pull slowly by a string, 2 m in about 20 s. Indoors:</p>
<pre>{GO} ruler --way 200</pre>
<p><b>Outside no mains plug, no Jetson, no monitor:</b> webcam into the Mac, film with QuickTime (File, New Movie Recording, choose the webcam). Stand still 3 s, pull, stand still 3 s. One film for each pull. By USB stick into the Jetson's home folder. Choose the ground (key {c("1")}, {c("2")} or {c("3")}), press {c("SPACE")} while it still stands, and again when it stands:</p>
<pre>{GO} ruler --way 200 --camera ~/lawn1.mov</pre>
{rows(["Ground", "The program says, for 200 cm", "Our guess of 24 December, before the test"],
      ["<b>1</b> carpet", f"1 {B} 2 {B} 3 {B}", "middle 208 cm (180 to 240)"],
      ["<b>2</b> lawn, short, no wind", f"1 {B} 2 {B} 3 {B}", "middle 210 cm (160 to 260)"],
      ["<b>3</b> sand, dry or damp", f"1 {B} 2 {B} 3 {B}", "middle 210 cm (170 to 250)"])}
<p><b>Good enough for slip</b> on that ground: the three lie not more than 25 cm apart. Otherwise there it can only say "moves or not". The film must be wide like a TV (16 to 9), else its numbers are wrong: tell the chat.</p>
<p class="stop"><b>What you may say:</b> "I pushed 30 cm five times, the camera said ... to ... cm, so I use it for ... ." Take the words of your row. <b>What you may not say:</b> that it works on sand, before the 2 metres on sand.</p>"""

if __name__ == "__main__":
    build(OUT, "What the webcam result means", PAGE, "docs/build/make_eye_means.py", "9.6pt", "2mm", ".b{display:inline-block;width:15mm;border-bottom:.3mm solid #000;text-decoration:none;margin-right:2mm}td{line-height:1.3}")
