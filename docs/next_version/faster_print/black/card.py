"""BLACK_CARD.pdf: one A4, two halves to cut apart. Top: dry and keep the black roll. Bottom: the pulls before the first shot.  python card.py
Facts: ../BLACK_PLASTIC.md (maker's pages, read again on 24 December 2026) and the dart's run sheet, section 9. Change them there first."""
import os, subprocess; H = os.path.dirname(os.path.abspath(__file__)); B = "&#9744;"
css = "@page{size:A4;margin:7mm 10mm}body{font:10.2pt/1.25 'Liberation Sans',Arial;margin:0;color:#000}.h{height:138mm;overflow:hidden}.h+.h{border-top:1pt dashed #000;padding-top:5mm}h1{font-size:16pt;margin:0 0 2pt}p{margin:2.5pt 0}table{font:inherit;border-collapse:collapse;width:99.7%;margin:3pt 0}td,th{border:.7pt solid #000;padding:2.6pt 5pt;text-align:left;vertical-align:top}.b{border:1.6pt solid #000;padding:3pt 6pt;margin:3pt 0}.x{font-size:15pt;line-height:1;width:6mm;text-align:center;vertical-align:middle}"
row = lambda *c: "<tr>"+"".join(f"<td{' class=x' if x == B else ''}>{x}</td>" for x in c)+"</tr>"
top = f"""<h1>The black roll: dry it, then keep it dry</h1><p>Wet black plastic can look fine, and its layers still come apart. <b>Dry it before every print, 12 hours, on the printer's own hot bed.</b></p>
<table>{row(B, "<b>The spool.</b> The maker's cardboard spool may get this hot. Another brand: its label must say 120 °C or more. No label: ask first.")}
{row(B, "<b>7 in the morning.</b> Plate empty, also under it. Printer's screen: Settings, Toolbox, Dry Filament. <b>110 to 120 °C, 12 hours.</b> Lay the roll flat on the plate, its cardboard box upside down over it, door closed, start.")}
{row(B, "<b>1 in the afternoon.</b> Turn the roll over. Gloves, it is hot.")}
{row(B, "<b>7 in the evening.</b> Let it cool 5 to 10 minutes. Now print the small black piece (44 minutes), or put the roll away at once.")}
{row(B, "<b>Put away:</b> closed box or bag with drying bags in it. Write the date on it. Next print: dry it again.")}</table>
<div class=b><b>Never the kitchen oven or the microwave,</b> the maker says so. The filament box on the printer (AMS) does not get it dry, and this plastic must not run through it. Somebody is at home and awake all 12 hours, smoke alarm in the room.</div>
<p><b>The judge is the small piece.</b> Glasses, gloves. Try to peel and snap it apart between the layers.</p>
<table>{row(f"{B} nothing opens, no popping while it printed, dull black, about 10 g", "dry enough. On to the big plate, if the other sheets say so")}{row(f"{B} it opens, or it popped, strings, bubbles", "dry 12 hours more, print it again. Opens again: stop, send a photo")}</table>"""
bot = f"""<h1>Black dart: these pulls come before the first shot</h1><p>In this order. <b>One gives way? Good that it was here. Stop, photo, dry the roll, print that part again,</b> and start at 1. Glasses on, an adult is there, nobody in line with the rope.</p>
<table><tr><th></th><th style="width:20%">What</th><th>How</th><th style="width:31%">Good</th></tr>
{row(B, "<b>1 Small black piece</b>", "peel and snap it by hand, gloves on", "nothing opens between the layers")}
{row(B, "<b>2 Drills</b>, before they go on the dart. Only with a second set printed", "arm in a vice, bucket on a string 78 mm from the hinge. Bucket and water together <b>2 kg</b>, ten times, just above the floor. Never more", "no white line round the drill's sleeve. Look most at 17 mm from its open end")}
{row(B, "<b>3 Leg</b>", "leg half way up by its motor, power off. Dart on its tail, 250 ml bottle on the leg's end, 10 seconds. Then dart nose down, the same. Never more weight", "slots at the hinge stay closed, no creak, leg comes back")}
{row(B, "<b>4 Rope</b>", "luggage scale 30 cm behind the tail, towel over the rope. Somebody holds the body. Pull straight back, slowly, to <b>8 kg</b>, 5 seconds. Never more", "no creak. Rope slack again, then look through the small window: nothing white at the post")}</table>
<p>Date ____________ &nbsp; Black parts printed on ____________ &nbsp; Roll dried on ____________</p>
<div class=b><b>After every landing:</b> torch on the leg's slots at the hinge. A white line: new leg. The bottle shows only a third of what a leg can get when the dart rocks back on it.<br><b>After every hard jerk on the rope:</b> number 4 again.</div>
<p style="font-size:8.8pt">All calculated, nothing black was printed yet. More: run sheet of the dart, section 9.</p>"""
if __name__ == "__main__":
    f = H+"/_t.html"; open(f, "w").write(f"<meta charset=utf-8><style>{css}</style><div class=h>{top}</div><div class=h>{bot}</div>"); js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{f}');console.log(JSON.stringify(await p.$$eval('.h',e=>e.map(x=>[x.scrollHeight,x.clientHeight]))));await p.pdf({{path:'{H}/BLACK_CARD.pdf',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
    subprocess.run(["node", "-e", js], check=True, env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()}); os.remove(f)
