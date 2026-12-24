"""TEST_SHEET.pdf, one page. python make_sheet.py"""
import os
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); th=lambda *a:'<tr>'+''.join(f'<th>{x}</th>' for x in a)+'</tr>'
d=''.join(f'<td>{i}</td>' for i in range(1,11)); e='<td></td>'
rows=''.join(f'<tr><td>{i}</td>{e*4}<td class=e>out &nbsp; limit &nbsp; broke &nbsp; stone</td>{e}</tr>' for i in range(1,6))
h=f"""<!DOCTYPE html><meta charset=utf-8><title>One scoop, test sheet</title><style>@page{{size:A4;margin:10mm 12mm}}body{{font:9.8pt/1.28 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}}h1{{font-size:16pt;margin:0}}h2{{font-size:11.5pt;margin:6pt 0 1pt}}p{{margin:2pt 0}}ol,ul{{margin:1pt 0;padding-left:15pt}}li{{margin:1pt 0}}
img{{width:100%}}table{{border-collapse:collapse;width:100%;margin:3pt 0}}td,th{{border:.6pt solid #000;padding:1.5pt 4pt;font-size:8.8pt;text-align:left}}td{{height:17pt}}.e{{font-size:7.6pt;white-space:nowrap}}</style>
<h1>One scoop for dry sand: drop it, pull it</h1><p><b>Dry sand only.</b> Everything here is calculated, nobody has tried it.</p>
<img src="file://{H}/img/scoop.png">
<p><b>Print first: quick_scoop_PLA.3mf</b>, 1.4 hours, 27 g, 13 cm high. It is only for the ten drops. <b>Then, if it passes: middle_scoop_PLA.3mf</b>, 4.4 hours, 119 g, for the pulls. Both PLA, one piece, solid, brim, no supports. Print them as they stand, look at them now and then. Cut the brim off. Do not file yet.</p><h2>Safety</h2><ul><li><b>Glasses on, for everyone.</b> Nobody stands in line with the cord. Cord: your 1 mm line, 2 m or longer, no nylon, no elastic. Never round your hand.</li><li><b>Stop at 7 kg</b>, or when plastic cracks. <b>Never throw it</b>: a thrown point is dangerous. Closed shoes, nobody else within 2 m. Ask whose ground it is, no pipes or cables. Look before a hand goes into a hole.</li></ul>
<h2>Test 1: ten drops from 1 m, small piece, 10 minutes</h2><p>Tape 3 screws M3 x 8 (2 g) flat on the blade near the nose and 3 more at the line end. Wrap the nose twice with tape. <b>Only on dry sand or soil that you loosened at least 5 cm deep. Drop only the small piece, never the big one: its nose would break.</b> Hold it out at arm's length, 1 m above the ground, feet well back, each time another way up. Let go. <b>Does its nose touch the ground, with the screws on the nose looking up or sideways?</b> Do not help it. Write yes or no. Look at the front of the blade after every drop: a crack ends the test.</p>
<table><tr><th>drop</th>{d}<th>yes</th></tr><tr><th>nose down?</th>{e*10}{e}</tr></table>
<p>Our guess: 7 of 10. <b>5 or fewer: dead.</b> 6: do ten more.</p>
<h2>Test 2: five pulls, big piece, 20 minutes</h2><p>Tape on 10 g of coins near the nose and 5 g on each side of the line end. <b>File both front edges as thin as you can</b>, from the lower side: in our sums this decides whether it digs in. Measure the edge with a caliper before and after each pull and write it in the note. Mark a lane at 5, 60 and 120 cm, sand at least 18 cm deep. Lay it down on its nose and line end. Cord low, level and <b>straight, never from the side</b>, <b>one centimetre every second</b>, 120 cm far. Film scale and marks. Fresh ground each time.</p>
<p>Date ____________ Soil (circle): dry sand / damp sand / dug bed &nbsp; Edge filed: yes / no</p>
<table>{th('pull','highest in the first 5 cm, kg','highest 60 to 120 cm, kg','dug in? yes / no','straight up, kg','end (circle)','note')}{rows}</table>
<p>Our guess in dry sand, 60 to 120 cm: <b>5.5 kg</b> (3 to 7, at 7 you stop). First 5 cm: almost nothing. <b>Under 4.3 kg on average: dead</b>, then the best plough we know holds more for each gram.</p>
<p>In damp sand and a dug bed it will probably slide on top, under 1 kg. Only a very thin, fresh edge can change that.</p>"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None); q=b.new_page(); open(H+'/_s.html','w').write(h); q.goto('file://'+H+'/_s.html'); q.pdf(path=H+'/TEST_SHEET.pdf',prefer_css_page_size=True,print_background=True); b.close(); os.remove(H+'/_s.html')
