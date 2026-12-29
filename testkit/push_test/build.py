"""Writes push_test.html (the offline phone page), how.png (the picture) and PUSH_TEST.pdf (one A4 sheet).  python build.py   (needs chromium)"""
import os, pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent
(HERE / "push_test.html").write_text((HERE / "page.html").read_text(encoding="utf-8").replace("/*CURVES*/null", (HERE / "curves.json").read_text()), encoding="utf-8")
chrome = os.environ.get("CHROME") or shutil.which("chromium") or "/opt/pw-browsers/chromium"

PIC = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 300" width="100%" font-family="Liberation Sans, Arial" font-size="14">
<rect x="0" y="212" width="360" height="88" fill="#e6c98f"/>
<path d="M146 62 q12 -22 30 -18 l52 4 q14 6 0 14 l-60 8 z" fill="#f1c7a3" stroke="#111" stroke-width="2"/><text x="236" y="46">flat hand pushes,</text><text x="236" y="62">slowly, straight</text>
<rect x="110" y="72" width="140" height="14" fill="#ddd" stroke="#111" stroke-width="2"/><rect x="118" y="86" width="124" height="30" rx="4" fill="#fff" stroke="#111" stroke-width="2"/><rect x="186" y="92" width="48" height="18" fill="#cfe8d0" stroke="#111"/><text x="210" y="106" text-anchor="middle" font-size="13">350 g</text><text x="256" y="92">kitchen scale</text><text x="256" y="108">(film it)</text>
<rect x="96" y="116" width="168" height="10" fill="#b98a52" stroke="#111" stroke-width="2"/><text x="270" y="134">small board</text>
<rect x="174" y="126" width="12" height="114" fill="#d9a066" stroke="#111" stroke-width="2"/><rect x="172.5" y="229" width="15" height="11" fill="#06c"/><text x="194" y="264">ring of tape at the tip</text>
<path d="M150 140 q14 -10 28 0 q8 14 -6 18 l-24 2 z" fill="#f1c7a3" stroke="#111" stroke-width="2"/><text x="32" y="146">other hand keeps</text><text x="32" y="163">it upright</text>
""" + "".join(f'<path d="M174 {240 - 14 * i}h12" stroke="#111" stroke-width="2"/><text x="194" y="{244 - 14 * i}" font-size="11">{i}{" cm" if i == 5 else ""}</text>' for i in range(1, 6)) + """
<text x="10" y="232">marks 1 to 5 cm:</text><text x="10" y="249">read each one as it</text><text x="10" y="266">reaches the ground</text><text x="10" y="290" font-weight="bold">never deeper than 5 cm</text></svg>"""

rows = lambda names: "".join(f"<tr><td>{n if i == 0 else ''}</td><td>{i + 1}</td>" + "<td></td>" * 5 + "</tr>" for n in names for i in range(10))
table = lambda names: "<table><tr><th>ground</th><th>spot</th>" + "".join(f"<th>{z} cm</th>" for z in range(1, 6)) + "</tr>" + rows(names) + "</table>"
SHEET = f"""<h1>Push test: how hard is the top 5 cm?</h1>
<div class="two"><div>
<p><b>Why:</b> our "drills almost never get into settled garden soil" rests on a guess about the first 5 cm. This finds out. About 4 minutes for each ground (10 spots).</p>
<p><b>Need:</b> a round blunt stick <b>6 mm</b> (6 to 8: dowel, chopstick) · tape · thread · ruler · pen · kitchen scale · a small flat board or lid · a helper to write.</p>
<p><b>Set up:</b> marks at 1, 2, 3, 4, 5 cm from the tip. Two turns of tape as a ring right at the tip (less rubbing). Wind thread 10 turns round the tip, unwind, measure the length. Weigh board + scale: balance them on a ruler over a pencil against a water bottle, then weigh the bottle.</p>
<p><b>Push:</b> scale on the board on the stick. Push slowly, stop a second at each mark, call the grams. Sinks by itself: write <b>s</b>. Over 4.5 kg: <b>o</b>, stop there.</p>
<p><b>Safe:</b> owner's yes. Never deeper than 5 cm. Something hard: stop, new spot. Glasses on.</p>
<p><b>Then:</b> type the numbers into <b>push_test.html</b> on the phone.</p>
<p><b>How exact:</b> about ±15 % for the middle of 10 spots (guessed). That tells "full from the top" from "grows from zero" easily, from "half" only just. Adding water to a tray on the stick is worse: it tips, widens the hole and takes hours.</p>
</div><div>{PIC}</div></div>
<p>Thread, 10 turns: ______ cm &nbsp; Board + scale: ______ g &nbsp; Date: ______ &nbsp; Rain in the last 3 days: yes / no &nbsp; Bed dug lately: yes / no</p>
<div class="two">{table(("lawn", "flower bed"))}{table(("beach dry", "beach damp"))}</div>"""
CSS = """@page{size:A4;margin:8mm 9mm} body{font:9.6pt/1.28 'Liberation Sans',Arial,sans-serif;margin:0;color:#000} h1{font-size:16pt;margin:0 0 3pt} p{margin:2pt 0}
.two{display:grid;grid-template-columns:1fr 1fr;gap:4mm;align-items:start} table{border-collapse:collapse;width:100%;table-layout:fixed} td,th{border:1px solid #000;height:11.6pt;padding:0 2pt;text-align:center;font-size:8.5pt} th:first-child{width:21%} th:nth-child(2){width:10%} tr:nth-child(10n+1) td{border-bottom:2.5px solid #000}"""

def chrome_do(html, *args):
    t = HERE / "_t.html"; t.write_text(html, encoding="utf-8")
    subprocess.run([chrome, "--headless", "--no-sandbox", "--hide-scrollbars", *args, t.as_uri()], check=True, capture_output=True); t.unlink()

chrome_do(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{SHEET}", "--no-pdf-header-footer", f"--print-to-pdf={HERE / 'PUSH_TEST.pdf'}")
chrome_do(f"<!doctype html><meta charset=utf-8><body style='margin:0;background:#fff'>{PIC}</body>", "--window-size=720,600", "--force-device-scale-factor=1.5", f"--screenshot={HERE / 'how.png'}")
