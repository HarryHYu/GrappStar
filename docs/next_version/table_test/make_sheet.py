"""TABLE_TEST_SHEET.pdf, one page.  python make_sheet.py"""
import os; from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=('scoop','plough','plate','block','small scoop','flat scoop'); G=('160 (90 to 220)','155 (80 to 210)','240 (120 to 480)','30 (20 to 45)','65 (35 to 120)','110 (70 to 150)')
rows=''.join(f"<tr><td>{i}</td>"+'<td></td>'*6+'</tr>' for i in range(1,6))
h=f"""<!DOCTYPE html><meta charset=utf-8><title>Kitchen table test</title><style>@page{{size:A4;margin:7mm 11mm}}body{{font:8.6pt/1.17 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}}h1{{font-size:16pt;margin:0}}h2{{font-size:11pt;margin:5pt 0 1pt}}p{{margin:2pt 0}}ol,ul{{margin:1pt 0;padding-left:15pt}}li{{margin:.6pt 0}}
table{{border-collapse:collapse;width:99.7%;margin:3pt 0}}td,th{{border:.6pt solid #000;padding:1.2pt 4pt;font-size:8pt;text-align:left}}.f td{{height:18pt}}</style>
<h1>Kitchen table test: which small anchor digs in?</h1><p><b>Not needed for the big scoop. The ten drops decide that (DOES_IT_DIG_IN.pdf, thin folder page 9). This sheet is for a free evening: which shape is best?</b> Two hours. Everything on this page is calculated, nobody has pulled one yet. Do not change our guesses afterwards.</p>
<img src="file://{H}/img/pieces.png" style="width:86%"><img src="file://{H}/img/setup.png" style="width:46%;float:right;margin-left:6pt">
<p><b>Print</b> table_test_plate_PLA.3mf (from Print_these_next.zip: 04_wheels_and_scoops.3mf has these pieces), about 1.4 hours, 28 g. Cut the brims off.</p>
<p><b>You need:</b> a tin or box, inside at least <b>30 cm long, 14 cm wide, 5 cm deep</b>. About 2.5 kg of dry table salt for that size, <b>and 1 kg more to pour</b>: the tin alone takes about 2.3 kg. Dry sand or sugar also works. Rice only if you have nothing else, its grains are too big. Smooth thread, a light tub of 1 litre as cup (a paper cup holds only about 240 g), a kitchen scale, coins, tape, a fork, a ruler, a stool with a towel.</p>
<p><b>Safety:</b> no salt in the eyes. The small edges are sharp. Do not eat the salt afterwards.</p><p><b>On the phone:</b> testkit/enter.html takes these numbers and judges them at once.</p>
<h2 style="clear:both">Do this</h2><ol>
<li>Put the tin at the edge of the table. Guide on its rim, tape it. Fill in the salt up to 5 mm under the rim. Tape marks for the start and for <b>20 cm</b> of way. The start is 3 cm from the back wall.</li>
<li><b>Before every pull:</b> stir with the fork down to the bottom, smooth it with the ruler, do not press or shake.</li>
<li><b>Scoops and plough:</b> nose 5 mm in the salt, line end on the salt. <b>Plate:</b> upright, its top edge 1 cm under the salt, flat side to the cup. <b>Block:</b> on top, 50 g of coins in it.</li>
<li>Thread from the piece over the guide to the cup. Pour salt <b>slowly</b> into the cup, a teaspoon each second. Stop when the piece has moved 20 cm, when it runs away, or at <b>1 kg</b> in the cup.</li>
<li>Weigh the cup with the salt, cup included. Write the grams. The scale switched itself off? Take the cup off, switch on, weigh again. If it slides on top and never digs in, write <b>S</b> beside the number.</li></ol>
<p><b>Order:</b> write the names on slips. In every round draw all of them from a bowl. <b>Scoop = the one 7 cm long without a hole in its wing. Small scoop = 5 cm long. Flat scoop = with the hole.</b> First: scoop, plough, plate, block, 5 rounds. Time left: the last two columns as well.</p>
<p>Date ____________ Material: salt / dry sand / sugar / rice &nbsp;&nbsp; Inside of the tin: ____ x ____ x ____ cm</p>
<table class=f><tr><th>round</th>{''.join(f'<th>{c}, g</th>' for c in C)}</tr>{rows}<tr><td><b>middle one</b></td>{'<td></td>'*6}</tr><tr><td style="height:auto"><b>our guess, salt</b></td>{''.join(f'<td style="height:auto">{g}</td>' for g in G)}</tr></table>
<p>Dry sand: guesses times 1.2. Sugar: times 0.77. Rice: times 0.8. <b>Thread friction, once:</b> one cup on each end of the thread, both hanging, thread over the guide. 50 g in one. Fill the other until it sinks. Other cup: ______ g. We guess 85 g. If it is over 110 g, take a smoother thread.</p>
<h2>What it means for the big scoop</h2><table><tr><th style="width:38%">You see</th><th>It means</th></tr>
<tr><td>Scoop digs in, 90 to 220 g</td><td>The shape works in loose dry grains. In salt, grams divided by 30 is our kg for the big one: 160 g is 5.3 kg. 60 to 90 g: it works, but weaker than we think. 25 to 60 g: in between, says nothing.</td></tr>
<tr><td>Scoop slides on top, under 25 g</td><td>Too light to bite. Tape a small screw (0.6 g) to the line end and try 5 more: the big one has coins there. Still slides: the big one will most likely slide in loose sand too. The ten drops decide, not this line.</td></tr>
<tr><td>Scoop is not clearly above the block (under 60 g)</td><td>It digs too little to be worth it. A bad sign. The ten drops decide.</td></tr>
<tr><td>Plough clearly over the scoop (more than 1.3 times)</td><td>The rival's shape is better. Copy that one.</td></tr>
<tr><td>Plate holds more than all others</td><td>We expect that: it was buried by hand. It shows what depth is worth.</td></tr>
<tr><td>Scoop divided by small scoop: 2 to 3.2</td><td>Force grows with length cubed, so we may calculate up. About 1.9 or less: we may not.</td></tr>
<tr><td>Flat scoop slides, scoop digs</td><td>25 degrees is too flat. Both dig: the angle does not matter much.</td></tr></table>
<p><b>It can not show:</b> hard or packed sand, garden soil, damp ground, landing after a throw, whether it breaks, or the real kg better than about half to double. The thin edge is only about one grain thick here, and dry salt can stick together in damp air.</p>"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None); q=b.new_page(); open(H+'/_s.html','w').write(h); q.goto('file://'+H+'/_s.html'); q.pdf(path=H+'/TABLE_TEST_SHEET.pdf',prefer_css_page_size=True,print_background=True); b.close(); os.remove(H+'/_s.html')
