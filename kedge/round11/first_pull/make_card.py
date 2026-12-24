#!/usr/bin/env python3
"""FIRST_REAL_PULL.pdf: the strong black dart in the ground for the first time, one side of A4. Run: python3 make_card.py (needs node with playwright).
Numbers: stop 4 kg and stick 1 cm as in docs/build/test_same_numbers.py; loads in ../socket/SOCKET.md, stick in ../ONE_DRILL_ALONE.md. All calculated or simulated."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/.."); import phone_words as W; B = "&#9744;"
css = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:9.2pt/1.18 'Liberation Sans',Arial,sans-serif;color:#000}
.a{width:210mm;height:296mm;padding:7mm 13mm 6mm;overflow:hidden}h1{font-size:17pt;margin:0 0 1mm}h2{font-size:11.6pt;margin:1.4mm 0 .4mm}p{margin:.8mm 0}
ol,ul{margin:0;padding-left:4mm}li{margin:.55mm 0}ul.t{list-style:none;padding-left:0}.b{border:1.6px solid #000;padding:1.4mm 2.5mm;margin:1.4mm 0}
table{border-collapse:collapse;width:100%;font-size:9.2pt}li b,td b{font-weight:bold}td,th{border:1px solid #000;padding:.9mm 1.4mm;text-align:left;vertical-align:top}th{font-size:9.4pt}.w td{height:6mm}.two{display:flex;gap:5mm}.two>div{flex:1}svg{display:block;margin:1mm auto 0}"""
pic = """<svg width="182mm" height="34mm" viewBox="0 0 728 136" font-family="Liberation Sans,Arial" font-size="12" fill="#000" stroke="none">
<rect x="0" y="33" width="728" height="38" fill="#000" opacity=".1"/><rect x="8" y="30" width="7" height="44"/><text x="0" y="24">stake</text>
<path d="M12 52H270" stroke="#000" stroke-width="1.6"/><rect x="90" y="43" width="46" height="18" fill="#fff" stroke="#000" stroke-width="1.6"/><text x="96" y="56">scale</text>
<path d="M12 52C24 70 34 90 44 108" stroke="#000" stroke-width="1.6" fill="none"/><circle cx="48" cy="118" r="8" fill="#fff" stroke="#000" stroke-width="1.6"/><text x="62" y="122">you, 3 m to the side</text>
<text x="34" y="46">2 m</text><text x="160" y="46">rope, 4 m</text><rect x="106" y="76" width="14" height="8"/><text x="126" y="85">phone 1</text>
<rect x="270" y="41" width="112" height="22" rx="7" fill="#fff" stroke="#000" stroke-width="1.8"/><text x="262" y="28">tail</text><text x="372" y="34">nose</text>
<path d="M352 41l-36 -15M352 63l-36 15" stroke="#000" stroke-width="5"/><text x="306" y="18">drill</text><text x="306" y="93">drill</text>
<path d="M270 52H550" stroke="#000" stroke-width="3.4"/><circle cx="552" cy="78" r="4.5"/><text x="562" y="83">peg, 3 cm beside the tip</text><circle cx="268" cy="86" r="4.5"/><text x="216" y="91">2nd peg</text><text x="410" y="46">thin stick, 40 cm</text>
<path d="M270 52L548 18" stroke="#000" stroke-width="1.4" stroke-dasharray="6 4"/><path d="M552 50V22" stroke="#000" stroke-width="1.3"/><path d="M548 28l4 -8 4 8M548 44l4 8 4 -8" fill="none" stroke="#000" stroke-width="1.3"/><text x="562" y="26">over 1 cm: stop</text>
<rect x="640" y="45" width="8" height="14"/><path d="M640 52l-30 -10M640 52l-30 10" stroke="#000" stroke-width="1" stroke-dasharray="3 2"/><text x="654" y="56">phone 2</text>
<circle cx="300" cy="118" r="8" fill="#fff" stroke="#000" stroke-width="1.6"/><text x="314" y="122">adult, 2 m to the side. Nobody in the grey strip (1 m each side)</text></svg>"""
row = lambda k, look: f"<tr><td><b>{k}</b></td><td>{look}</td><td></td><td></td></tr>"
page = f"""<h1>The strong black dart: its first real pull in the ground</h1>
<p>About 40 minutes, two people, one of them an adult. <b>Never more than 4 kg (40 N).</b> Nothing here was tried before: all numbers are calculated or simulated.</p>
<div class=two><div><h2>Before. One box empty? Then not today</h2><ul class=t>
<li>{B} The cable plans are there, an adult shows the spot</li><li>{B} Black layers: the small piece did not peel apart</li><li>{B} Drills: both held 5 kg in the bucket, all four sides</li><li>{B} Leg held the bottle, rope held 8 kg by hand</li>
<li>{B} It has drilled itself in once, with no pull after it</li><li>{B} The scale's number does not freeze while you pull</li><li>{B} Settled, moist soil. Not dry sand on the first day</li><li>{B} The dart lay in the shade, not warm in your hand</li></ul></div>
<div><h2>Take with you</h2><ul class=t><li>{B} Glasses and gloves for both, small towel, torch</li><li>{B} Luggage scale, 5 m of the rover's rope, 7 m cord</li><li>{B} Strong stake, 50 cm of it above the ground</li><li>{B} Light stick of 40 cm, tape, 2 pegs, ruler, tape measure</li>
<li>{B} Two phones, two boxes to stand them on</li><li>{B} Spare drills, this page, a pen</li></ul></div></div>
{pic}
<h2>1. Drill it in. Glasses on, gloves off</h2><ul>
<li>Dart on its belly, tail to the stake, rope slack. ON plug in, hands away. Phone: WiFi KEDGE, password grappstar, http://192.168.4.1. Press <b>{W.AUTO}</b> once. Wait up to 4 minutes. The tail lifts, the dart creeps back 10 cm: that is right.</li>
<li><b>The phone must say {W.PHASE}, "{W.GOOD}" and "{W.ARMS}", and your eyes must agree.</b> Anything else, also "{W.NOT_SURE}" or "{W.GENTLY}", or a tail that stays up: no pull today at this spot. RELEASE, wait a minute, new spot. "{W.MOTOR}" is a motor button: do not press it.</li></ul>
<h2>2. Set up. ON plug out first, then hands may go to the dart</h2><ul>
<li>Belly flat on the ground, both arms on their stops? Then the drills are about 50 mm deep, all the way. A gap under the tail: no pull.</li>
<li>Tape the stick on its back, beside the leg, one end level with the tail. A peg 3 cm to the side of its tip. The ruler lies across under the tip. A second peg 10 cm beside the tail, outside the drill arm.</li>
<li>Cord round the stake 40 cm above the ground. Pull at the stake by hand: it must not move. Towel over the rope. Phone 1 films the scale. <b>Phone 2 stands in front of the nose and looks along the stick,</b> so that sideways is sideways. Start both films, go to your places.</li></ul>
<h2>3. Pull. Gloves on. Slowly, no jerks, 10 seconds at each step</h2>
<table class=w><tr><th style="width:11%">On the scale</th><th style="width:57%">What to do and look at</th><th style="width:13%">Tip sideways</th><th>Seen</th></tr>
{row("0.5 kg", "Can you read the scale from your place? Tail points to the stake?")}
{row("1.5 kg", "<b>Then rope slack. Watch film 2 together. Tip more than 1 cm to the side: stop, one drill holds alone. Only under 1 cm go on</b>")}
{row("3 kg", "Nose up 1 to 3 cm is normal. Arms still on their stops?")}
{row("4 kg", "The same. <b>Then rope slack: the end, also if it holds</b>")}</table>
<p>You pull and call out the kilos. The adult watches nose, arms and tail, and calls "stop". Nobody kneels at the dart while the rope is tight. Never wrap the cord round your hand.</p>
<div class=b><b>Stop at once, rope slack:</b> the number stands still while you pull harder. Nose up more than 4 cm. It slides more than 5 cm, or a second time (once 3 to 5 cm with a small jerk is normal). A crack, a creak. Somebody in the grey strip.</div>
<h2>4. After</h2><ul><li>Rope slack. Stick, ruler and both pegs away. Gloves off. <b>ON plug in, hands away,</b> phone back on the WiFi KEDGE, <b>RELEASE.</b> The drills stop first, the arms still move. Wait for "released", up to 3 minutes. <b>ON plug out before anybody touches the dart.</b> Are the arms really up?</li>
<li>White lines on the drills, 15 to 30 mm from the open end? On the leg's slots? Then a new part, no second pull. Measure both holes. Photos: hole with ruler, each drill, this page.</li></ul>
<div class=b><b>Something strange while it moves:</b> press STOP and stay away. The phone may say "pull the plug": not while anything turns. It stops by itself after 4 minutes at most. <b>It does not come out:</b> RELEASE once more, then ON plug out and dig it out. Never pull it out with the rope.</div>
<p style="margin-top:1.5mm">Date _________ &nbsp; Ground _________ &nbsp; Holes deep, seen from behind the tail: left ___ mm, right ___ mm &nbsp; Slid back ___ mm</p>
<p style="margin-top:1.5mm">{B} held 4 kg: write "at least 4" &nbsp; or let go at _____ kg: &nbsp;{B} slid {B} nose up {B} one drill {B} broke: ______ &nbsp; Tip moved {B} left {B} right</p>"""
if __name__ == "__main__":
    f = H + "/_t.html"; open(f, "w").write(f"<meta charset=utf-8><style>{css}</style><div class=a>{page}</div>")
    js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');const s=await p.$eval('.a',x=>[x.scrollHeight,x.clientHeight]);console.log(JSON.stringify(s));if(s[0]>s[1])process.exitCode=1;await p.pdf({{path:'{H}/FIRST_REAL_PULL.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    r = subprocess.run(["node", "-e", js], env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f); raise SystemExit("does not fit on one page" if r.returncode else 0)
