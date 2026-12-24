"""DART_ONE_EVENING.pdf, one A4 page: twelve pictures, one sentence and the time each.  python make_page.py  (needs playwright with chromium)"""
import os, subprocess
H = os.path.dirname(os.path.abspath(__file__))
S = [(45, "Clean", "Glasses on. <b>Cut away from the hand that holds it.</b> Pull all support out of the orange places (the deep hole goes 38 mm down) and scrape under the long lips."),
     (20, "Drills", "Drill onto its arm until it stops, then push the paperclip wire into the small slanted hole: it must turn, but not come off."),
     (15, "Brass", "<b>Ruler first:</b> about 4 mm wide, melt five in at 220 °C <b>(iron in its stand, window open, adult at home)</b>; about 5 mm wide, melt none and use tape tonight."),
     (10, "Holder", "Belly up: card roll in the holder, holder straight down into the deep hole, then one screw."),
     (5, "Shafts", "Turn it over, stand roll 2 in its pocket, push in both round shafts; 15 mm stay outside, flat side up."),
     (20, "Corner", "Hold the arm on its shaft, swing it, turn the drill a little, swing again: where the thread catches, file the corner to a slope. Arms off."),
     (5, "Trays", "From the tail, corner marks up: first the lower one, then the upper one, which jams at the end. That is right."),
     (5, "Lid", "Straight down, then 4 mm forward; it stops? Then a round shaft does not have its flat side up."),
     (10, "Covers", "Push both covers in from the tail, the end that stood on the bed comes last, then the tail cover with two screws."),
     (5, "Leg", "Lay it down from above. Now stand the dart on the table, nothing holds the leg yet."),
     (20, "Sides", "Left side, then right: arm on the shaft, six-sided piece through the leg with a screw as handle, handle off, cap on, same screw."),
     (10, "Swing", "By hand, slowly: drills down and back, leg over the nose and back. Film it. Write down what is too tight or too loose.")]
B = [("Thin tongue of the lid", "tape over the lid, build on"), ("Tongue of a tray, or a tray", "leave both trays out tonight, nothing else needs them"), ("Six-sided piece", "the plate has two spares"),
     ("One drill or one arm", "build the other side and the leg. The good drill can still do the drill test"), ("One cap", "tape over that side: arm and leg still move, gently"), ("One cover", "leave it out, the rest holds without it"),
     ("Leg", "everything else can be built and swung"), ("Holder", "leave it out: the arms still work, leave the leg off"), ("Round shaft", "no spare. Build the other side"), ("Body: a lip or the front block", "<b>stop.</b> Photo of the broken face, keep the piece")]
css = "@page{size:A4;margin:7mm 10mm}body{font:8.6pt/1.2 'Liberation Sans',Arial;margin:0;color:#000}h1{font-size:17pt;margin:0}h2{font-size:10.5pt;margin:4pt 0 1pt}p{margin:1.5pt 0}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:2.5pt 9pt;margin-top:3pt}.g div{border-top:.7pt solid #000;padding-top:1.5pt}.g img{width:100%;height:29mm;object-fit:contain;display:block}.t{display:flex;justify-content:space-between;font-weight:bold;font-size:9.6pt}table{border-collapse:collapse;width:99.6%}td{border:.5pt solid #000;padding:1pt 3pt;font-size:8.1pt}"
N = ["cleaning", "14", "0", "3", "4, 13", "15", "9", "16", "17, 19", "20", "15, 20", "22"]; o, t = "", 0
for i, (m, n, x) in enumerate(S): o += f"<div><span class=t><span>{i+1} {n}</span><span><i style='font-weight:normal;font-size:8pt'>sheet {N[i]}</i> &nbsp;{m} min</span></span><img src='file://{H}/img/{i+1:02d}.png'>{x}</div>"; t += m
rows = "".join("<tr>"+"".join(f"<td><b>{a}</b></td><td>{b}</td>" for a, b in B[k:k+2])+"</tr>" for k in range(0, len(B), 2))
html = f"""<meta charset=utf-8><style>{css}</style><h1>The dart in one evening</h1><p><b>For the plastic dart that is already printed. No motors, no battery, no wires, no glue. Almost 3 hours</b> (a guess, nobody has done it yet). On the table: knife, flat file, pliers, tweezers, ruler, soldering iron, 5 screws M3 x 8, 5 brass inserts or tape, 2 paperclips, tape, cereal box, pen.</p>
<p><b>First:</b> write L and R on drills, arms and caps. One small dent on the drill = left, two = right. <b>Left is on YOUR left when the nose points at you.</b> Roll two strips of card, 33 mm wide, to 10 mm thick: they stand in for the motors. <b>Thumbs only, never a hammer. It stops? Out again, find the shiny spot, file there.</b> More about a step: "sheet" is its number in KEDGE_v37_build_in_pictures.pdf (folder kedge/pack_v37). The order here is another one, so that the caps go on only once.</p>
<div class=g>{o}</div>
<h2>Something broke? Most of it can still be built</h2><table>{rows}</table>
<p><b>Tightest places</b> (from the drawing, with 0.2 mm of printing error): six-sided piece in the leg, arm on its shaft, edges of the covers. <b>Cannot be undone:</b> melted brass, filed corners. So measure and try first. <b>Tired after step 6 or 9?</b> Good places to stop: keep the small parts in a cup.</p>
<h2>What it can show in the film tonight</h2><p>Your hands cleaning a part (shot K, <b>film it in step 1</b>). The whole dart turned slowly in the hand (shot A). The leg swung over the nose, with a card "moved by hand" (shot B). Say "plastic model, moved by hand". It cannot drill, throw or hold yet. <b>Later, with motors inside: never swing arms or leg by hand,</b> that breaks the gears.</p>"""
f = H+"/_t.html"; open(f, "w").write(html); js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');await p.pdf({{path:'{H}/DART_ONE_EVENING.pdf',preferCSSPageSize:true}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f); print(t, "min")
