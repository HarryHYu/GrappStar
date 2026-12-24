"""WHEEL_TEST_SHEET.pdf, two pages: 1 at the table, 2 outside.  python make_sheet.py"""
import os; from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); LOT = {'A': 'FB FB FB BF BF FB BF BF'.split(), 'B': 'BF FB FB BF FB BF BF FB'.split()}; N = dict(B='blocked', F='turning')      # drawn once by computer: numpy default_rng(231226), four of each order
def tab(k, u): return f'<table class=f><tr><th>round</th><th>first</th><th>{u}</th><th>second</th><th>{u}</th><th>blocked divided by turning</th></tr>'+''.join(f'<tr><td>{i+1}</td><td>{N[o[0]]}</td><td></td><td>{N[o[1]]}</td><td></td><td></td></tr>' for i, o in enumerate(LOT[k]))+'</table>'
h = f"""<!DOCTYPE html><meta charset=utf-8><title>Wheel test</title><style>@page{{size:A4;margin:7mm 11mm}}body{{font:8.8pt/1.22 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}}h1{{font-size:16pt;margin:0}}h2{{font-size:11pt;margin:5pt 0 1pt}}p{{margin:2pt 0}}ol,ul{{margin:1pt 0;padding-left:15pt}}li{{margin:.6pt 0}}
table{{border-collapse:collapse;width:99.7%;margin:3pt 0}}td,th{{border:.6pt solid #000;padding:1.2pt 4pt;font-size:8.2pt;text-align:left}}.f td{{height:12.5pt}}</style>
<h1>Wheel test 1, at the table: blocked or turning?</h1><p>One hour, 16 pulls. Everything on this page is calculated, nobody has pulled it yet. Do not change our guesses afterwards.</p>
<img src="file://{H}/img/cart.png" style="width:78%;display:block"><img src="file://{H}/img/setup.png" style="width:54%;float:right;margin-left:6pt">
<p><b>Print</b> table_plate_common_PLA.3mf: 3.4 hours, 82 g. It holds the seven pieces of the scoop test <b>and</b> this cart. No supports. Cut the brims off the scoops. Snap the thin post off the plough's long arm, file the three stubs flat.</p>
<p><b>You need:</b> tin, salt, guide, thread, cup, scale, fork and ruler of the scoop test (inside at least 30 x 14 x 5 cm). And: 4 screws M3 x 8, 4 pieces of paperclip wire 5 cm long, about 130 g of coins, tape.</p>
<p><b>Safety:</b> glasses on, wire ends are sharp, no salt in the eyes. Do not eat the salt afterwards.</p>
<h2>Build</h2><ol><li>Screw the wheels on, the small hole toward the frame, until they just turn freely. Bend each wire into an L.</li><li>Tape coins on the middle until the cart weighs <b>185 g</b> without the wires.</li>
<li><b>Check on the bare table:</b> wires out, thread to the cup. It must roll with less than 15 g. More: loosen the screws.</li></ol>
<h2 style="clear:both">Every pull</h2><ol>
<li>Stir with the fork down to the bottom, smooth with the ruler, 5 mm under the rim. Do not press or shake.</li>
<li><b>All four wires in, also for "turning".</b> Set the cart down, rear wheels 1 cm from the back wall. Wiggle it down sideways until the salt reaches the middle of the screw holes. So both kinds get the same bed.</li>
<li>"Turning": now pull the four wires out, straight and gently. "Blocked": leave them in.</li>
<li>Thread to the cup. Pour salt <b>slowly</b>, a teaspoon each second. <b>Stop when the cart has moved 4 cm</b> or runs away. Weigh cup and salt, write the grams.</li>
<li><b>Stop at 650 g in the cup:</b> write "over 650". Blow the salt out of the wheels before the next pull.</li></ol>
<p><b>The order is drawn already, keep to it.</b> Something went wrong (thread off, wheel hits the wall)? Do the whole round again. Never leave a round out because you do not like it.</p>
<p>Date ____________ Material: salt / dry sand / sugar / rice &nbsp; Tin inside: ____ x ____ x ____ cm &nbsp; Thread check of the scoop sheet, other cup: ______ g (we guess 85)</p>
{tab('A', 'g in the cup')}
<table><tr><th></th><th>middle of 8</th><th>our guess, g</th><th>wheel share = g divided by 240</th><th>our guess</th></tr><tr><td>blocked</td><td></td><td>340 (215 to 600)</td><td></td><td>1.4 (0.9 to 2.5)</td></tr><tr><td>turning</td><td></td><td>170 (70 to 310)</td><td></td><td>0.7 (0.3 to 1.3)</td></tr><tr><td>blocked divided by turning</td><td></td><td>2.0 (1.2 to 3.5)</td><td colspan=2>needs no thread check: the thread takes the same part of both</td></tr></table>
<p><b>Middle of 8:</b> sort them, take the two in the middle, add, halve. <b>240</b> = 185 g x 1.3 for the thread. Other cup 70 g instead of 85: divide by 219. 100 g: by 262.</p>
<div style="page-break-before:always"></div>
<h1>Wheel test 2, outside: the same question with 5 kg</h1><p>In dry loose sand, at least 18 cm deep. About one and a half hours, 16 pulls. Calculated only. Ask the owner of the place. An adult is there.</p>
<p><b>Print:</b> cart_1_deck_PLA.3mf and cart_2_wheels_PLA.3mf (folder test_cart), 8 hours, 301 g. Build and load it as its own sheet says: <b>5 kg, cart and bottles together</b>, weighed with the luggage scale. Wheels 95 mm high, 14 mm wide.</p>
<p><b>Take along:</b> luggage scale, 2 m of cord that does not stretch, ruler, small spade, stick, phone, tape, this page, water, glasses and closed shoes for both.</p>
<h2>Every pull</h2><ol>
<li>Look for glass with the stick. Loosen a lane 20 cm deep, smooth it. Fresh or freshly loosened sand for every pull, 40 cm beside the last one.</li>
<li>Turn each wheel once by hand and shake the sand out. <b>All four pins in, also for "turning".</b> Wiggle the cart down until the sand reaches the middle of the axles. If it will not go: dig two slots, set it in, push the sand back. Every time the same way.</li>
<li>"Turning": now pull the pins out. "Blocked": leave them in.</li>
<li>Cord in the hole under the front edge. Pull <b>level</b>, slowly, 1 cm each second, <b>40 cm far</b>. Film the display. Write two numbers: the <b>highest</b>, and the one <b>at the end</b> while it still moves.</li>
<li><b>Stop at 15 kg</b>, or when plastic cracks, or when the rear wheels lift. Write "limit", "broke" or "lifts". Nobody in line with the cord, never round a hand.</li></ol>
<p>Order drawn already. Broken or a stone: the whole round again. Stop after round 8, good or bad. Fill the holes.</p>
<p>Date ____________ Place ______________________ Sand: dry / a little damp &nbsp; Cart with load: ______ kg</p>
{tab('B', 'kg, highest / end')}
<table><tr><th></th><th>middle of 8, highest / end</th><th>our guess, highest, kg</th><th>at the end, kg</th><th>older guess in SAND_DAY, highest</th></tr><tr><td>blocked</td><td></td><td>5.0 (3.5 to 9.5)</td><td>4.3 (3 to 6)</td><td>5.7 (4 to 11.5)</td></tr><tr><td>turning</td><td></td><td>2.8 (1.3 to 5.5)</td><td>2 (0.5 to 4)</td><td>2.5 (1 to 5)</td></tr><tr><td>blocked divided by turning</td><td></td><td>1.8 (1.1 to 3.2)</td><td></td><td>2.3</td></tr></table>
<p><b>Wheel share</b> = highest kg divided by the weight of the cart with load.</p>
<h2>What the numbers mean, for both tests</h2><table><tr><th style="width:40%">You see</th><th>It means</th></tr>
<tr><td>Blocked is higher in 7 or 8 of 8 rounds</td><td>Turning wheels really help. By pure luck that happens in about 4 of 100 tests.</td></tr>
<tr><td>Blocked is higher in 6 or fewer</td><td>Not shown. Either it helps little, or the pulls scatter too much.</td></tr>
<tr><td>Middle one of "divided by" is 2 or more</td><td>"Let the wheels turn" is worth as much as an anchor twice as strong. First rule of every rescue.</td></tr>
<tr><td>Under 1.2</td><td>Turning does not help much. We were wrong, the system page gets new numbers.</td></tr>
<tr><td>Wheel share, turning: under 0.35</td><td>The light launcher as drawn is enough, in our sums, for rovers of 2, 3 and 5 kg on level sand.</td></tr>
<tr><td>0.35 to 0.5 &nbsp; / &nbsp; 0.5 to 0.7</td><td>Enough for 2 and 3 kg &nbsp; / &nbsp; only for 2 kg.</td></tr>
<tr><td>Over 0.7</td><td>Nothing drawn so far is enough. Do not draw on. First test wheels that a motor turns.</td></tr>
<tr><td>Both tests give a share that differs more than 2 times</td><td>The small one may not be calculated up. Believe the big one.</td></tr></table>
<p><b>It can not show:</b> wheels turned by a motor. Those should need less than freely turning ones if they turn slowly, and they can dig in deeper if they spin. Also not: slopes, damp or hard ground, other wheels, Mars. The two carts have different wheels: the small one wide with ribs, the big one narrow and smooth.</p>"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium' if os.path.exists('/opt/pw-browsers/chromium') else None); q = b.new_page(); open(H+'/_s.html', 'w').write(h); q.goto('file://'+H+'/_s.html'); q.pdf(path=H+'/WHEEL_TEST_SHEET.pdf', prefer_css_page_size=True, print_background=True); b.close(); os.remove(H+'/_s.html')
