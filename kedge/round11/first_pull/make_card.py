#!/usr/bin/env python3
"""FIRST_REAL_PULL.pdf: the strong black dart in the ground for the first time, one side of A4. Run: python3 make_card.py (needs node with playwright).
Numbers: stop 4 kg and stick 1 cm as in docs/build/test_same_numbers.py; loads in ../checks/SLEEVE_OWN.md, stick in ../ONE_DRILL_ALONE.md. All calculated or simulated."""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); B = "&#9744;"
css = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:9.7pt/1.22 'Liberation Sans',Arial,sans-serif;color:#000}
.a{width:210mm;height:296mm;padding:7mm 13mm 6mm;overflow:hidden}h1{font-size:17pt;margin:0 0 1mm}h2{font-size:11.6pt;margin:1.8mm 0 .6mm}p{margin:.8mm 0}
ol,ul{margin:0;padding-left:5.5mm}li{margin:.55mm 0}ul.t{list-style:none;padding-left:0}.b{border:1.6px solid #000;padding:1.4mm 2.5mm;margin:1.4mm 0}
table{border-collapse:collapse;width:100%;font-size:9.7pt}li b,td b{font-weight:bold}td,th{border:1px solid #000;padding:.9mm 1.4mm;text-align:left;vertical-align:top}th{font-size:9.4pt}.w td{height:6.6mm}.two{display:flex;gap:5mm}.two>div{flex:1}svg{display:block;margin:1mm auto 0}"""
pic = """<svg width="182mm" height="33mm" viewBox="0 0 728 133" font-family="Liberation Sans,Arial" font-size="12" fill="#000" stroke="none">
<rect x="8" y="30" width="7" height="44"/><text x="0" y="24">stake</text>
<path d="M12 52H300" stroke="#000" stroke-width="1.6"/><rect x="100" y="43" width="46" height="18" fill="#fff" stroke="#000" stroke-width="1.6"/><text x="106" y="56">scale</text>
<path d="M12 52C30 70 40 90 58 112" stroke="#000" stroke-width="1.6" fill="none"/><circle cx="62" cy="122" r="8" fill="#fff" stroke="#000" stroke-width="1.6"/><text x="78" y="126">you, 3 m to the side, and everybody else on this side. Nobody in the grey strip</text>
<rect x="0" y="33" width="728" height="38" fill="#000" opacity=".1"/>
<text x="172" y="46">rope, 4 m</text><text x="26" y="46">2 m</text>
<rect x="300" y="41" width="112" height="22" rx="7" fill="#fff" stroke="#000" stroke-width="1.8"/><text x="304" y="34">tail</text><text x="388" y="34">nose</text>
<path d="M382 41l-36 -15M382 63l-36 15" stroke="#000" stroke-width="5"/><text x="336" y="18">drill</text><text x="336" y="93">drill</text>
<path d="M300 52H580" stroke="#000" stroke-width="3.4"/><circle cx="582" cy="78" r="4.5"/><text x="592" y="83">peg, 3 cm beside the tip</text><circle cx="298" cy="78" r="4.5"/><text x="246" y="83">2nd peg</text><text x="440" y="46">thin stick, 40 cm</text>
<path d="M300 52L578 18" stroke="#000" stroke-width="1.4" stroke-dasharray="6 4"/><path d="M582 50V22" stroke="#000" stroke-width="1.3"/><path d="M578 28l4 -8 4 8M578 44l4 8 4 -8" fill="none" stroke="#000" stroke-width="1.3"/><text x="592" y="30">over 1 cm: one drill</text><text x="592" y="45">holds alone. Stop</text>
<text x="620" y="126" font-size="11">seen from above</text></svg>"""
row = lambda k, look: f"<tr><td><b>{k}</b></td><td>{look}</td><td></td><td></td></tr>"
page = f"""<h1>The strong black dart: its first real pull in the ground</h1>
<p>About 40 minutes, two people, one of them an adult. <b>Never more than 4 kg.</b> Nothing here was tried before: all numbers are calculated or simulated.</p>
<div class=two><div><h2>Before. One box empty? Then not today</h2><ul class=t>
<li>{B} Black layers: the small piece did not peel apart</li><li>{B} Drills: both held 3 kg in the bucket, all four sides</li><li>{B} Leg held the bottle, rope held 8 kg by hand</li>
<li>{B} It has drilled itself in once, with no pull after it</li><li>{B} Spare drills are printed</li><li>{B} Settled, moist soil. Not dry sand on the first day</li></ul></div>
<div><h2>Take with you</h2><ul class=t><li>{B} Glasses for everybody, gloves, small towel, torch</li><li>{B} Luggage scale, 5 m of the rover's rope, stake, 7 m cord</li><li>{B} Light stick of 40 cm, tape, 2 pegs, ruler, tape measure</li>
<li>{B} Two phones, one of them runs the dart's page</li><li>{B} This page and a pen</li></ul></div></div>
{pic}
<h2>Drill it in</h2><ol>
<li>Dart on its belly, tail to the stake, rope slack. ON plug in, hands away. Open the dart's page, press <b>AUTO anchor</b> once. Wait up to 4 minutes. The tail lifts and the dart creeps back about 10 cm: that is right.</li>
<li><b>The page must say ANCHORED and "arms on their stops", and your eyes must agree.</b> "NOT on their stops", or a warning, or the tail stays up? No pull. Press RELEASE, new spot. The button "pods down" is a motor button: do not press it.</li></ol>
<h2>Set up, with the ON plug out</h2><ol>
<li><b>ON plug out.</b> Now hands may go to the dart. Look from the side: belly flat on the ground and both arms on their stops? Then the drills are about 46 mm deep, that is all the way. A gap under the tail: no pull.</li>
<li>Tape the stick on its back, beside the leg, one end level with the tail. A peg 3 cm to the side of its tip, the ruler between them. A second peg beside the tail.</li>
<li>Scale about 40 cm above the ground, towel over the rope. One phone films the scale, one films the ruler.</li></ol>
<h2>Pull. Slowly, no jerks. Hold 10 seconds at each step</h2>
<p>You pull and call out the kilos. The adult stands 2 m beside the tip, watches it, and calls "stop". Nobody kneels at the dart while the rope is tight. Fill in the millimetres afterwards, from the film. Never wrap the cord round your hand.</p>
<table class=w><tr><th style="width:12%">On the scale</th><th style="width:44%">What to look at</th><th style="width:19%">Tip sideways, mm (film)</th><th>Seen</th></tr>
{row("0.5 kg", "tail points to the stake, nobody in line")}
{row("1.5 kg", "<b>tip more than 1 cm to the side: stop</b>")}
{row("3 kg", "nose up 1 to 3 cm is normal. Arms on their stops?")}
{row("4 kg", "the same. <b>Then slack: the end, also if it holds</b>")}</table>
<div class=b><b>Stop at once, rope slack:</b> tip more than 1 cm to the side. Nose up more than 4 cm. It slides more than 5 cm, or a second time (once 3 to 5 cm with a small jerk is normal). A crack, a creak. Somebody in the line. The scale shows nothing.</div>
<h2>After</h2><ol><li>Rope slack, stick off. <b>ON plug in, hands away, RELEASE.</b> The drills stop first, then the arms still move. Wait for "released", up to 3 minutes. <b>ON plug out before anybody touches the dart.</b> Look whether the arms are really up.</li>
<li>White lines on the drills, 17 mm from the open end? On the leg's slots? Then a new part, no second pull. Measure how deep both holes are. Photos: hole with ruler, each drill, this page.</li></ol>
<div class=b><b>Something strange while it moves:</b> press STOP. No answer: ON plug out only when nothing turns. <b>It does not come out:</b> STOP, RELEASE once more, then ON plug out and dig it out. Never pull it out with the rope.</div>
<p style="margin-top:2mm">Date ___________ &nbsp; Ground ________________ &nbsp; Holes deep: left _____ mm, right _____ mm &nbsp; Slid back _____ mm</p>
<p style="margin-top:2mm">{B} held 4 kg: write "at least 4" &nbsp; or let go at _____ kg: &nbsp;{B} slid {B} nose up {B} one drill {B} broke: ______________</p>
<p style="margin-top:2mm">Tip moved: {B} left {B} right &nbsp; <b>Left and right on this page: standing behind the tail, looking to the nose.</b></p>"""
if __name__ == "__main__":
    f = H + "/_t.html"; open(f, "w").write(f"<meta charset=utf-8><style>{css}</style><div class=a>{page}</div>")
    js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');const s=await p.$eval('.a',x=>[x.scrollHeight,x.clientHeight]);console.log(JSON.stringify(s));if(s[0]>s[1])process.exitCode=1;await p.pdf({{path:'{H}/FIRST_REAL_PULL.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    r = subprocess.run(["node", "-e", js], env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f); raise SystemExit("does not fit on one page" if r.returncode else 0)
