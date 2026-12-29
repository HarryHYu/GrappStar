"""Writes BEACH_HOUR.pdf (one A4 page): one hour of pulls at the beach with anchors that are bought or found.  python make.py   (needs chromium; set CHROME if it is not on the path)"""
import os, pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent
rows = "".join(f"<tr><td>{n}</td><td></td><td></td><td></td><td></td><td></td></tr>" for n in ("tent peg", "spoon", "stick"))
PIC = """<svg viewBox="0 0 600 130" width="100%" font-family="Liberation Sans, Arial" font-size="17"><rect x="0" y="95" width="600" height="35" fill="#ddd"/>
<path d="M70 80 L62 125" stroke="#000" stroke-width="8"/><path d="M68 95 L330 70" stroke="#000" stroke-width="2.5"/><rect x="330" y="55" width="100" height="30" rx="6" fill="#fff" stroke="#000" stroke-width="2.5"/>
<path d="M430 70 H500" stroke="#000" stroke-width="2.5"/><circle cx="514" cy="70" r="14" fill="#fff" stroke="#000" stroke-width="2.5"/>
<text x="20" y="66">anchor, 5 cm in</text><text x="340" y="45">luggage scale</text><text x="462" y="112">your hand, low</text><text x="170" y="62">string, flat</text></svg>"""
BODY = f"""<h1>One hour at the beach: peg, spoon, stick</h1>
<p><b>Question:</b> which holds more in the same sand: a tent peg, a spoon or a stick? 4 pulls each, 12 pulls.</p>
<p><b>First:</b> an adult is there. Ask the council or owner and wait for a yes. Never in dunes. Glasses on. Stand <b>beside</b> the string, never in line; never round a hand; no jerks. <b>Never deeper than 5 cm. Stop at 3 kg, write 3+.</b> Not at 35 °C or more. Fill your holes.</p>
<p><b>Take:</b> a tent peg, a spoon, a stick as thick as a finger · 2 m of string that does not stretch (no nylon) · a ruler · a luggage or fishing scale · phone, pen.</p>
{PIC}
<ol><li>Mark 5 cm on each piece.</li><li><b>Write your guess:</b> most ______ least ______</li><li>Smooth a fresh patch. Push one piece in to the mark, the spoon with its hollow side toward the pull.</li>
<li>Tie the string at sand level. Hook on the scale. Pull <b>slowly</b> and flat until the piece has moved 2 cm. Write the <b>highest</b> number.</li><li>Next piece. Go round peg, spoon, stick, then again, always on fresh sand.</li></ol>
<p><b>No scale, or numbers too small to read:</b> run the string over a bottle lying on a bucket of sand, to a bag that hangs in the air. Pour in water until the piece moves 2 cm. 1 litre = 1 kg.</p>
<table><tr><th>piece</th><th>1</th><th>2</th><th>3</th><th>4</th><th>middle</th></tr>{rows}</table>
<p>Middle = the two middle numbers, added, halved. Sand: dry / damp. Date: ________</p>
<p><b>You may say:</b> "In one hour on one beach, the ______ held most: ____ kg (middle of 4 pulls)." Not: "proves", "all sand", or anything about our dart.</p>"""
CSS = "@page{size:A4;margin:12mm 14mm} body{font:12.5pt/1.35 'Liberation Sans',Arial,sans-serif;margin:0;color:#000} h1{font-size:19pt;margin:0 0 6pt} p{margin:5pt 0} li{margin:3pt 0} table{border-collapse:collapse;width:100%} td,th{border:1px solid #000;height:26pt;text-align:center;width:16%}"
t = HERE / "_t.html"; t.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{BODY}", encoding="utf-8")
subprocess.run([os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'BEACH_HOUR.pdf'}", t.as_uri()], check=True, capture_output=True); t.unlink()
