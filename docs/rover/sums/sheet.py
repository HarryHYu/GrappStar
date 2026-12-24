"""The one page mounting sheet for the student. Run it here: python3 sheet.py
Writes MOUNTING_SHEET.html and .pdf into the folder above, and drawing_side.svg, drawing_top.svg here. All sizes to scale, launcher frame, mm.
Needs only parts.json, holes.json and the picture inside drawing_side.svg (or a new side.png from draw.py). With --png FILE also a picture to look at."""
import base64, io, json, math, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(H); os.chdir(H)
G = json.load(open("parts.json"))["geo"]; FP = G["footprint"]; DECK_BOT = G["deck_z"] - 8.0
hol = json.load(open("holes.json")); B = [(x, y) for n in ("frame_deck_1", "frame_deck_2") for x, y, d in hol[n]["holes"] if 6.0 < d < 6.2]
UNDER = [(-100., 67.), (-65., 121.), (-65., 159.), (-175.5, 186.)]
if os.path.exists("side.png"):
    from PIL import Image
    im = Image.open("side.png"); im = im.resize((im.width * 5 // 8, im.height * 5 // 8), Image.LANCZOS); b = io.BytesIO(); im.quantize(200, method=Image.Quantize.FASTOCTREE).save(b, "PNG", optimize=True); PNG = base64.b64encode(b.getvalue()).decode()
else: PNG = re.search(r"data:image/png;base64,([^\"]+)", open("drawing_side.svg").read()).group(1)
RED, INK, GR, ORG, BL = "#c0392b", "#1d2733", "#1e8449", "#d9730d", "#2b6cb0"
def tx(x, y, s, size=11, col=INK, anchor="middle", w=400, rot=None): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{w}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>'
def dim(x1, y1, x2, y2, s, off=(0, -4), size=11, rot=None, anchor="middle", col=INK): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1.1" marker-start="url(#a)" marker-end="url(#a)"/>' + tx((x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], s, size, col, anchor, 600, rot)
DEF = '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L7 4 L0 7" fill="none" stroke="#1d2733" stroke-width="1.3"/></marker><marker id="r" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 z" fill="#c0392b"/></marker></defs>'
def side():
    """x right = forward, picture units = mm; y = -z"""
    z = lambda v: -v; xf, xr = FP[1] + 60, FP[1] + 60 - 300; g = DECK_BOT - 150; r = 55
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-335 -262 760 640" font-family="Helvetica,Arial,sans-serif">', DEF]
    o.append(f'<rect x="-335" y="{z(g)}" width="760" height="10" fill="#d8cdb8"/><line x1="-335" x2="425" y1="{z(g)}" y2="{z(g)}" stroke="#8a7a5c" stroke-width="1.5"/>')
    # rover
    o.append(f'<rect x="-275" y="{z(DECK_BOT)}" width="{xf+20+275:.0f}" height="7" fill="#8ea3b5" stroke="{INK}" stroke-width=".8"/><rect x="{xr-25:.0f}" y="{z(DECK_BOT)+7}" width="{xf-xr+50:.0f}" height="62" rx="8" fill="#e6edf3" stroke="#8ea3b5" stroke-width="1.3" stroke-dasharray="6 4"/>')
    for x in (xr, xf): o.append(f'<circle cx="{x}" cy="{z(g)-r}" r="{r}" fill="#46525e"/><circle cx="{x}" cy="{z(g)-r}" r="{r*.52:.0f}" fill="#c9d3dc"/><circle cx="{x}" cy="{z(g)-r}" r="5" fill="#46525e"/>')
    o.append(tx((xf + xr) / 2, z(DECK_BOT) + 45, "your rover", 17, "#5b6b7a", w=600))
    o.append(f'<rect x="-240" y="{z(DECK_BOT)-25}" width="43" height="25" rx="3" fill="#2b6cb0"/>')
    o.append(f'<image x="-262" y="-236" width="504" height="412" href="data:image/png;base64,{PNG}"/>')
    # rope
    a = math.radians(8.); e = (425, z(229.5) + (425 - 237) * math.tan(a))
    o.append(f'<path d="M-243.8 {z(-60.6)} L0.6 {z(98.8)} L226 {z(230.5)} Q234 {z(234)} 238 {z(229.5)} L{e[0]} {e[1]:.1f}" fill="none" stroke="{RED}" stroke-width="2.6"/><line x1="330" y1="{z(229.5)+(330-237)*math.tan(a)-15:.1f}" x2="400" y2="{z(229.5)+(400-237)*math.tan(a)-15:.1f}" stroke="{RED}" stroke-width="3" marker-end="url(#r)"/>')
    o.append(tx(420, z(229.5) - 12, "the rope pulls here", 15, RED, "end", 700))
    # sizes
    o.append(f'<line x1="246" x2="300" y1="{z(230)}" y2="{z(230)}" stroke="#7b8794" stroke-width=".8" stroke-dasharray="3 3"/><line x1="{xf+20}" x2="300" y1="{z(DECK_BOT)}" y2="{z(DECK_BOT)}" stroke="#7b8794" stroke-width=".8" stroke-dasharray="3 3"/>')
    o.append(dim(290, z(DECK_BOT), 290, z(228), "40 cm", (9, 40), 17, anchor="start"))
    o.append(f'<line x1="237" x2="237" y1="{z(222)}" y2="{z(-118)}" stroke="#7b8794" stroke-width=".8" stroke-dasharray="3 3"/><line x1="{FP[1]}" x2="{FP[1]}" y1="{z(-130)}" y2="{z(-150)}" stroke="#7b8794" stroke-width=".8"/>')
    o.append(dim(FP[1] + 2, z(-122), 236, z(-122), "18 cm", (22, -7), 16)); 
    o.append(f'<line x1="-259" x2="-259" y1="{z(-120)}" y2="{z(-5)}" stroke="#7b8794" stroke-width=".8" stroke-dasharray="3 3"/><line x1="{FP[0]}" x2="{FP[0]}" y1="{z(-108)}" y2="{z(-5)}" stroke="#7b8794" stroke-width=".8" stroke-dasharray="3 3"/>')
    o.append(dim(-259, z(-10), FP[0], z(-10), "7.5 cm", (0, -7), 15)); o.append(tx(-333, z(-146), "battery", 14, BL, "start", 700)); o.append(tx(-333, z(-162), "lies here", 14, BL, "start", 700))
    # tipping
    o.append(f'<circle cx="{xf}" cy="{z(g)}" r="7" fill="{RED}"/><path d="M{xf+88} {z(g)-150} A 170 170 0 0 1 {xf+168} {z(g)-44}" fill="none" stroke="{RED}" stroke-width="4" marker-end="url(#r)"/>')
    o.append(tx(424, z(g) - 105, "It tips", 16, RED, "end", 700)); o.append(tx(424, z(g) - 86, "over these", 16, RED, "end", 700)); o.append(tx(424, z(g) - 67, "wheels", 16, RED, "end", 700))
    o.append(dim(xr, z(g) + 34, xf, z(g) + 34, "wheel base: 25 cm or more", (0, 18), 15)); o.append(f'<line x1="{xr}" x2="{xr}" y1="{z(g)}" y2="{z(g)+40}" stroke="#7b8794" stroke-width=".8"/><line x1="{xf}" x2="{xf}" y1="{z(g)}" y2="{z(g)+40}" stroke="#7b8794" stroke-width=".8"/>')
    return "\n".join(o) + "</svg>"
def top():
    y = lambda v: -v; x0, x1, y0, y1 = FP
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-335 -330 760 480" font-family="Helvetica,Arial,sans-serif">', DEF]
    o.append(f'<rect x="{x0-75}" y="{y(166)}" width="75" height="150" fill="#fbe3c8"/><rect x="{x1}" y="{y(189)}" width="{425-x1:.0f}" height="100" fill="#fbe3c8"/><rect x="-112" y="{y(306)}" width="224" height="84" fill="#fbe3c8"/><rect x="{x1}" y="{y(50)}" width="50" height="106" fill="#fbe3c8"/>')
    o.append(f'<rect x="{x0}" y="{y(y1)}" width="{x1-x0}" height="{y1-y0}" rx="8" fill="#f4f1ea" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<rect x="-182" y="{y(195)}" width="130" height="135" fill="none" stroke="{ORG}" stroke-width="1.6" stroke-dasharray="6 4"/>' + tx(-117, y(98), "electronics box", 13.5, ORG, w=600))
    o.append(f'<rect x="-43" y="{y(48)}" width="90" height="103" fill="none" stroke="#7b8794" stroke-width="1.3" stroke-dasharray="6 4"/>' + tx(2, y(-8), "computer", 13.5, "#5b6b7a", w=600)); o.append(f'<rect x="-185" y="{y(-34)}" width="150" height="38" fill="none" stroke="#7b8794" stroke-width="1.3" stroke-dasharray="6 4"/>' + tx(-108, y(-58), "motor", 13.5, "#5b6b7a", w=600))
    o.append(f'<line x1="{x0-60}" y1="{y(139)}" x2="400" y2="{y(139)}" stroke="{RED}" stroke-width="2.6"/><line x1="380" y1="{y(139)}" x2="418" y2="{y(139)}" stroke="{RED}" stroke-width="3" marker-end="url(#r)"/>' + tx(265, y(147), "rope", 16, RED, w=700))
    for h in B:
        u = h in UNDER; o.append(f'<circle cx="{h[0]}" cy="{y(h[1])}" r="8" fill="{ORG if u else GR}" stroke="#fff" stroke-width="1.6"/>')
    o.append(dim(x0, y(y0) + 17, x1, y(y0) + 17, "24 cm", (0, 18), 16)); o.append(dim(x1 + 66, y(y0), x1 + 66, y(y1), "28 cm", (8, 62), 16, anchor="start"))
    o.append(tx(0, y(284), "hand crank swings here:", 13.5, "#8a4b08", w=600) + tx(0, y(267), "nothing higher than", 13.5, "#8a4b08", w=400) + tx(0, y(250), "6 cm over the plate", 13.5, "#8a4b08", w=400))
    o.append(tx(330, y(170), "dart and rope: keep free", 13.5, "#8a4b08", w=600)); o.append(tx(330, y(112), "5 cm to each side", 13.5, "#8a4b08")); o.append(tx(330, y(96), "of the rope", 13.5, "#8a4b08"))
    o.append(tx(x0 - 37, y(70), "drum", 13.5, "#8a4b08", w=600) + tx(x0 - 37, y(54), "7.5 cm", 13.5, "#8a4b08")); o.append(tx(x1 + 25, y(12), "plugs", 13.5, "#8a4b08", w=600) + tx(x1 + 25, y(-4), "5 cm", 13.5, "#8a4b08"))
    o.append(tx(424, y(-60), "front of the rover", 14, INK, "end", 600) + f'<line x1="300" y1="{y(-74)}" x2="418" y2="{y(-74)}" stroke="{INK}" stroke-width="2" marker-end="url(#a)"/>')
    return "\n".join(o) + "</svg>"
S, T = side(), top(); open("drawing_side.svg", "w").write(S); open("drawing_top.svg", "w").write(T)
rows_ = [("Weight of the rover with its battery", "kg", "3 to 15 kg was calculated"), ("Front axle to rear axle (wheel base)", "cm", "25 cm or more. Shorter: only one spring, only level ground"), ("Left wheel to right wheel, middle to middle", "cm", "25 cm or more"),
     ("Plate: which material, how thick, how high over the ground", "", "low is better: 10 to 15 cm"), ("Free flat place on the plate", "cm", "24 x 28 cm, and the orange places in the drawing"), ("Motors off: how hard is it to push the rover with your hand scale?", "kg", "more than a quarter of the weight: never winch while the wheels stand still"),
     ("Slowest speed at which the wheels still turn", "turns / min", "about 10 to 15 for a 10 cm wheel"), ("Balance point with the launcher on: how far ahead of the rear axle?", "cm", "see step 3"), ("Tipping pull", "kg", "see step 4")]
meas = "".join(f"<tr><td class=n>{i+1}</td><td>{a}</td><td class=b>{u}</td><td class=w>{w}</td></tr>" for i, (a, u, w) in enumerate(rows_))
HT = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Putting the launcher on the rover</title><style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box}}body{{margin:0;font:12.4px/1.36 Arial,"Liberation Sans",sans-serif;color:#111;background:#fff}}.pg{{position:relative;width:794px;height:1122px;padding:26px 32px 16px;overflow:hidden;break-after:page}}.pg:last-child{{break-after:auto}}
h1{{font-size:21px;margin:0 0 2px}}.sub{{margin:0 0 7px;font-size:12.4px;color:#4a5866}}h2{{font-size:15px;margin:0 0 3px;color:#111}}.g{{display:grid;grid-template-columns:1fr 1fr;gap:9px 16px}}svg{{width:100%;display:block}}
table{{border-collapse:collapse;width:100%}}td{{border:1px solid #8a949e;height:31px;padding:1px 5px;vertical-align:middle}}.n{{width:18px;text-align:center;font-weight:700}}.b{{width:120px;text-align:right;color:#5b6b7a;background:#fafbfc}}.w{{color:#333;width:255px;font-size:11.4px}}ol,ul{{margin:0;padding-left:15px}}li{{margin:1.2px 0}}p{{margin:0 0 3px}}
.box{{border:1.6px solid {RED};border-radius:6px;padding:6px 9px 5px;background:#fdf4f3}}.box h2{{color:{RED}}}.c{{list-style:none;padding:0}}.c li{{padding-left:16px;position:relative}}.c li:before{{content:"";position:absolute;left:0;top:2px;width:9px;height:9px;border:1.3px solid {INK};border-radius:2px}}
.pic{{display:grid;grid-template-columns:450px 1fr;gap:14px;align-items:center;margin-top:4px}}.nt p{{margin:0 0 7px;font-size:13px}}.two{{font-size:13px;line-height:1.36}}.two h2{{font-size:15.5px}}.two .c li{{padding-left:22px;margin:3px 0}}.two .c li:before{{width:12px;height:12px;top:2px}}.two li{{margin:2px 0}}
.k{{display:inline-block;width:9px;height:9px;border-radius:50%;vertical-align:-1px}}.s{{margin-top:8px}}.f{{position:absolute;left:32px;right:32px;bottom:14px;font-size:11px;color:#5b6b7a}}</style></head><body><div class="pg">
<h1>Putting the launcher on the rover</h1><p class="sub">The launcher weighs about 6 kg. The rope pulls high up, so a small rover tips forward. This sheet is about stopping that.</p>
<div class="pic"><div class="d">{S}</div><div class="nt"><p><b>Side view.</b> The rope pulls 40 cm above the deck, that is why it tips.</p></div></div>
<div class="pic"><div class="d">{T}</div><div class="nt"><p><b>From above.</b></p><p><span class="k" style="background:{GR}"></span> 7 holes you can reach from above.</p><p><span class="k" style="background:{ORG}"></span> 4 holes under the electronics box: screw these in before the box goes on (it has one screw).</p><p><b>In the orange strip in front</b> no part of the rover may reach more than 10 cm ahead of the deck. The dart hangs there when it comes home.</p></div></div>
<div class="s"><h2>1. Measure the rover and write it down</h2><table>{meas}</table></div>
<p class="f">Page 1 of 2. All numbers here are calculated from the drawings.</p></div>
<div class="pg two"><h1>Fix it, balance it, test it</h1><p class="sub">Page 2 of 2. Step 4 needs two people.</p><div class="g s"><div><h2>2. Fix the deck (use all 11 holes)</h2><p>The deck is your drill guide. First stick it down with tape and mark the holes. <b>Battery off the rover before you drill or screw. Afterwards no screw end may point at it.</b></p><ul>
<li><b>Plastic plate, 5 mm or thicker:</b> drill 2.5 mm and use the same small screws as everywhere (8 mm long). The head sinks into the deck and 5 mm comes out below. <b>11 screws on top of the launcher's 57:</b> count them first.</li>
<li><b>Wooden plate, 18 mm or thicker:</b> the wood screws from the test board.</li>
<li><b>Thin metal, up to 2 mm:</b> drill 3.4 mm, small screw from above, plain nut below. No nuts? Leave the launcher on its wooden board and tie the board on, as for thin wood.</li>
<li><b>Thin wood, tubes, thick metal, round shapes:</b> leave the launcher on its wooden board. Saw the board to about 28 x 32 cm. Tie it to the rover's frame at all four corners with the strong rope, four turns each, with a knot. Screw a block of wood in front and behind so it can't slide.</li></ul><p style="margin-top:3px"><b>Test:</b> lift the launcher at the deck. The rover must come up with it, and nothing may move.</p></div>
<div><h2>3. Find the right place, front to back</h2><p>Put a round stick under the rover, across, with launcher and battery on. Roll it until the rover balances.</p><ul>
<li>The balance point belongs in the <b>middle between the axles, or up to 3 cm behind it</b>.</li><li>It must stay <b>at least 12 cm ahead of the rear axle</b>. Less, and the rover can fall over backward on a slope or in a shot.</li><li>Too far forward? Move the launcher back. Lay the battery flat under the drum, a hard cover between.</li><li>Left to right: middle of the deck on the middle of the rover.</li></ul>
<p style="margin-top:3px"><b>Still tips too early?</b> Tie two wooden sticks under the rover, left and right, at least 10 cm beside the rope. Let them reach 20 cm ahead of the front wheels, 2 cm over the ground. <b>In sand each end needs a flat shoe, or it sinks in:</b> a piece of board, 7 x 9 cm.</p></div></div><div class="s"><div class="box"><h2>4. Tipping test, before the winch ever pulls</h2><ol><li><b>No springs.</b> Tie strong cord from the front spring pins to the pins on the fork, tight, where the springs would sit. It keeps the sled at the front. No dart in the launcher. Bricks in front of the front wheels.</li><li>Let the winch wind in a little, against your hand. Before that the drum runs free. Then press STOP. The gearbox holds the rope.</li><li>Hook the hand scale into the rope, 3 m straight ahead, close to the ground. One person holds the rover from behind.</li><li><b>Glasses on. Stand beside the rope, never in line.</b> Pull slowly until the <b>rear wheels just lift</b>. Read the scale. Do it three times and take the lowest. <b>With sticks:</b> the wheels lift 3 cm, then the sticks stand on the ground. Pull on and read when the wheels lift again. Stop at 6 kg.</li><li><b>Web page, "Tipping pull": type the reading itself.</b> 2.7 kg on the scale is 27 N, so type 27. The page takes two thirds of it by itself.</li><li><b>Launcher: type two thirds</b>, here 18 N. If 80 percent of the dart's own pull test is less, take that. Never more than 40 N.</li></ol><p style="margin-top:3px">The program doesn't notice tipping. It goes on winding. From wheels up to rover on its nose takes only about 5 seconds.</p><p><b>Afterwards: this cord comes OFF before anybody draws the launcher.</b> Two people look and say "cord off". <b>Springs</b> go on only when the police have answered in writing and allow it, with an adult there.</p></div>
<div class="s" style="margin-top:10px"><h2>5. Check list before the first pull</h2><ul class="c"><li>All 11 screws tight. Battery tied down. Hand crank off.</li><li>Rope runs straight ahead, at most 30 degrees to the side. Past about 45 degrees it jumps off the launcher's nose.</li><li>Rope isn't under a wheel. All wires go out to the back or right.</li><li>Dart at least 3 m away. Tipping test done, limit typed in.</li><li>Wheels dug in deep? Dig them free by hand first. The winch is probably too weak for that.</li><li>Everybody at the side, nobody in line with the rope. Glasses on.</li><li>One person watches only the <b>rear wheels</b>, with a finger on STOP.</li><li>Turn the wheels <b>slowly while the winch pulls</b>. It helps. How much: test it. Too fast makes the rope loose, and it gets under a wheel.</li><li><b>The very first pull is on a post with the luggage scale, never on the dart.</b> Then 10 N, 15 N, up to your limit.</li><li>Rear wheels lift (with sticks: more than 5 cm): STOP, hold the rover, roll it forward by hand.</li></ul></div></div>
<p class="f">All numbers here are calculated from the drawings. Nothing has been fired, pulled or tested on a rover yet. Trust your own measurements more than this sheet.</p></div></body></html>"""
open(OUT + "/MOUNTING_SHEET.html", "w").write(HT)
with tempfile.TemporaryDirectory() as T_:
    C = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--user-data-dir=" + T_]
    subprocess.run(C + ["--no-pdf-header-footer", "--print-to-pdf=" + OUT + "/MOUNTING_SHEET.pdf", "file://" + OUT + "/MOUNTING_SHEET.html"], capture_output=True, timeout=110, check=True)
    if "--png" in sys.argv: subprocess.run(C + ["--force-device-scale-factor=2", "--window-size=794,1122", "--screenshot=" + sys.argv[sys.argv.index("--png") + 1], "file://" + OUT + "/MOUNTING_SHEET.html"], capture_output=True, timeout=110, check=True)
