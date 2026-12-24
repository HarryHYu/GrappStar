"""USE_THE_SCOOP.pdf: page 1 how, page 2 form.  python make_pdf.py  (needs Chromium)"""
import os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); CH = os.environ.get("CHROMIUM", "/opt/pw-browsers/chromium")
CAP = ["<b>Lay it down,</b> never drop it. Nose and line end on the sand, <b>both sides equally high,</b> nose toward the soft place, 2.2 m before it.",
 "<b>Pull it in by hand,</b> low and slow, until the scale shows 2.5 kg. It digs in within 20 to 45 cm.",
 "<b>Now it sits.</b> It holds only while the line is flat. Never step over or lift the line.",
 "<b>Hook in the rover.</b> Its line leaves at the back, low, in the middle. Rear 0.8 m or more from the scoop.",
 "<b>Drive straight away from it.</b> A curve is fine inside the green part. The line must lie still on the sand.",
 "<b>Out again:</b> first the line off the rover. Then lift the line end, not the hoop. Fill the hole."]
pics = "".join(f'<div class=p><img src="file://{H}/img/{i}.png"><p><b class=n>{i}</b> {c}</p></div>' for i, c in enumerate(CAP, 1))
rows = "".join(f"<tr><td class=c>{i}</td>"+"<td></td>"*6+"</tr>" for i in range(1, 11))
html = f"""<meta charset=utf-8><style>@page{{size:A4;margin:9mm 12mm}}body{{font:10.5pt/1.27 'Liberation Sans',Arial;margin:0}}h1{{font-size:17pt;margin:0 0 2px}}h2{{font-size:11.5pt;margin:7px 0 2px}}p{{margin:2px 0}}ul,ol{{margin:1px 0 1px 17px;padding:0}}li{{margin:1px 0}}table{{border-collapse:collapse;width:100%;margin:3px 0}}td,th{{border:1px solid #000;padding:2px 5px;text-align:left;font-size:10pt;vertical-align:top}}th{{background:#eee}}.g{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4px 8px}}.p img{{width:100%;border:1px solid #bbb;display:block}}.p p{{font-size:9.8pt;line-height:1.17}}.n{{background:#000;color:#fff;border-radius:7px;padding:0 5px}}.box{{border:1.5px solid #000;padding:3px 7px}}.t td{{height:31px}}.c{{width:5%;text-align:center}}.b{{page-break-before:always}}</style>
<h1>Use the scoop: laid by hand, before the crossing</h1>
<p class=box>For <b>loose dry sand, at least 18 cm deep where the scoop lies</b>, a 2 or 3 kg rover, level ground. <b>Everything is calculated, nobody has done it.</b> Do the sand day first. Scoop: the one of the sand day (file middle_scoop_sharp_PLA, 118 g, about 260 g with all its coins, as on the sand sheet). You carry it, so its weight does not matter.</p>
<div class=g>{pics}</div>
<p><b>Before you go:</b> nothing to file, only pull threads and blobs off both front edges. <b>They should be about as thick as three sheets of paper.</b> Do not make the middle rib thinner. An old scoop with a 0.5 mm edge slides on top in 6 of 10 sands (by one sum).</p><h2>Two people, under 3 minutes if it digs in at once (guessed). One is the adult</h2>
<table><tr><th style="width:11%">Clock</th><th>A, at the scoop</th><th>B, at the scale and the rover</th></tr>
<tr><td>before</td><td>searches the way for glass and wire, marks the soft place</td><td>checks the scale: 2 litres of water show 2.0 kg. Pen mark on the rover's line, 0.8 m from its hook</td></tr>
<tr><td>0:00</td><td>lays the scoop (1), stands aside</td><td>hooks in 2 m of cord and the scale, crouches</td></tr>
<tr><td>0:25</td><td>watches the scoop, says "digs" or "slides"</td><td>pulls (2). Calls the kilos. <b>2.5: stop</b> (2 kg rover: 1.8)</td></tr>
<tr><td>1:10</td><td>when B says LOOSE: takes the cord off, hooks in the rover's line</td><td>lets go slowly, says LOOSE, sets the rover down (4)</td></tr>
<tr><td>1:50</td><td>looks along the line: flat, straight, not under a wheel</td><td>winds until the line is just tight, then sets the drum free</td></tr>
<tr><td>2:20</td><td colspan=2>Both step back, 3 m, never in line with it. "Clear?" "Clear." Drive (5).</td></tr></table>
<p><b>120 cm pulled and never 2.5 kg?</b> Lay it once more, 40 cm to the side. Again not: <b>do not cross here.</b> That is a result, not a failure.</p>
<h2>Stuck</h2><ol><li><b>Wheels stop at once.</b> Every turn digs deeper.</li><li>Winch on until the line is tight. Then the wheels backward too, slowly, a little faster than the line comes in.</li><li><b>The line sags: wheels stop first,</b> else they wind it up. Winch on.</li><li><b>Pen mark at the rover: stop.</b> Nearer, the line gets steep and lifts the scoop out.</li></ol>
<h2>When not</h2><ul><li><b>Firm, damp or grown-over ground under the scoop:</b> it slides on top. Lawn: never.</li><li><b>Slope:</b> up to 9 cm for each metre (5 degrees), then pull to 3 kg by hand. Steeper with the way back uphill: no, a 3 kg rover then needs more than the small winch gives.</li><li><b>Blocked wheels:</b> no. They need about 3 kg without any reserve, more than the small winch gives.</li><li>Longest crossing: line minus 1.5 m. The rover turns by more than 45 degrees: come back first, lay it new.</li></ul>
<div class=b></div><h1>The first ten tries: does it dig in, stay in, come out?</h1>
<p>No rover, no winch. Scoop, 2 m of your 1 mm line or a cord that hardly stretches (<b>no nylon</b>), scale, ruler, stick with marks at 60 and 120 cm. An adult is there. <b>Glasses on. Nobody in line with the cord, never wrap it round a hand.</b> Ask the owner, look for glass.</p>
<ol><li>Loosen a lane 20 cm deep and smooth it. Each try 40 cm beside the last one. <b>Ten tries, all of them count.</b></li>
<li><b>Lay it,</b> pull at 1 cm a second, hand under 20 cm. How many cm until <b>2.5 kg</b>? Stop there. Never reached in 120 cm: write "no" and the highest kg.</li>
<li>Stick a pencil beside the line end. <b>Let the cord hang loose for one minute, then pull to 2.5 kg again.</b> How many cm did the scoop move?</li>
<li><b>Now the wrong way, on purpose:</b> stand up beside the line, hand at hip height (1 m), pull slowly along it. At how many kg does it come out? It holds more than 2 kg: stop, write "2+".</li>
<li>Look at the nose: cracks, white places? Then stop for today. Do not film from in front.</li></ol>
<table class=t><tr><th class=c>Try</th><th style="width:15%">cm until 2.5 kg, or "no"</th><th style="width:13%">highest kg, if "no"</th><th style="width:14%">2nd pull: scoop moved, cm</th><th style="width:15%">from hip height: out at kg</th><th style="width:12%">seconds, lay to 2.5</th><th>what happened</th></tr>{rows}</table>
<p>Date ______________ Place ______________________ Days since rain ______ Edge like 3 sheets of paper: yes / no</p>
<p class=box><b>Our guess, before any try:</b> 9 or 10 of 10 reach 2.5 kg, after 20 to 40 cm. The second pull moves it less than 1 cm. From hip height it comes out at about 1 kg. One sum says 38 cm, the other 20. Real sand is worse than a sum: we would not be surprised by 7 of 10.</p>
<table><tr><th style="width:46%">Result</th><th>Then</th></tr>
<tr><td><b>8 or more of 10</b> reach 2.5 kg, and the second pull moves them less than 5 cm</td><td>next: the whole drill with the 3 kg test cart and the hand winch (its own sheet, its own stop rules)</td></tr>
<tr><td>It reaches 2.5 kg but slides on in the second pull</td><td>the hand pull proves nothing. Do not trust it before a crossing</td></tr>
<tr><td>6 or 7 of 10</td><td>look at the edge and write down dents, ten more on another day. Count all twenty: 16 must reach it</td></tr>
<tr><td>5 or fewer</td><td>this scoop is not for your sand</td></tr>
<tr><td>From hip height it holds 2 kg or more</td><td>good news: our rule "never lift the line" is too strict. Tell us</td></tr></table>
<p>Smaller scoop (104 g with coins): stop at 2.5 kg too, never over 4 kg. It should reach 2.5 kg in only about 7 of 10.</p>"""
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f: f.write(html)
subprocess.run([CH, "--headless", "--no-sandbox", "--allow-file-access-from-files", "--no-pdf-header-footer", "--print-to-pdf="+H+"/USE_THE_SCOOP.pdf", f.name], check=True, stderr=subprocess.DEVNULL, timeout=60); os.unlink(f.name)
