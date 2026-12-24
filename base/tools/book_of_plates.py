"""The launcher by hand crank as ONE book (24 Dec 2026): a double page for every plate. Left: clean, check. Right: build, test.
It takes the place of AFTER_EACH_PLATE (plates 1 to 8) and HOW_TO_BUILD_1_by_hand. What comes after it, springs and shots, is a book of its own.

    cd base; GRAPPSTAR_BUILD=D51 OMP_NUM_THREADS=1 ../kedge/.venv/bin/python -m tools.book_of_plates          both books
    ... -m tools.book_of_plates plates | springs                                                               only one of them

    print_sets/BOOK_1_launcher_by_hand.pdf      page 1: the order, 2: cleaning, 3: how a fit feels, from page 4 on: left page = clean and check, right page = build and test
    print_sets/BOOK_3_springs_and_shots.pdf     (book 2 is HOW_TO_BUILD_2_motor_side) made from the sheet of stages/4_launcher (tools/stages.py), only what comes after the tests without springs

Nothing here is measured by hand: pictures, gaps and the parts on each plate come from tools.after_each_plate (it stops when a gap in the drawing has changed),
times and weights from print_sets/ready/ready.json, the numbers of screws and inserts from cad/parts/hardware.py. {name} in the text is a gap of the drawing.
"""
from __future__ import annotations

import base64
import html
import json
import math
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from tools import after_each_plate as A            # noqa: E402
from tools import print_sets as PS                 # noqa: E402
from tools import ready_to_print as RP             # noqa: E402

BOOK, SPRINGS = (os.path.join(PS.OUT, n) for n in ("BOOK_1_launcher_by_hand.pdf", "BOOK_3_springs_and_shots.pdf"))
HAND = [k for k, _ in A.ORDER][:8]
STAGE = lambda s, n: os.path.join(BASE, "stages", s, "img", n)

# For every plate: title, clean, check [(do, must, if not)], screws and inserts that go in for good, build, test, picture(s) of the test, what comes again in black.
T = dict(
    p1=dict(title="The winch", screws=1, inserts=0,
            clean=["In the folder Print these next the two files are called 11a and 11b.", "Brim (the thin rim) off all {parts} parts, also between the gear teeth and off the two tiny keys. Do not lose the keys.", "Knife once round every red edge."],
            check=[("All {parts} parts on the kitchen scale.", "About {grams} g.", "Under {less} g: not printed full. Stop."),
                   ("Drum over the upright shaft, then the round bearing plate.", "The drum slides down by itself. The plate turns freely.", "Scrape the red edges again. Still stuck: stop."),
                   ("Collar, teeth first, onto the coarse screw of the shaft.", "Runs with one finger, rattles a little.", "Cut off strings. Still stiff: stop."),
                   ("Round bearing plate into the frame, 1 screw in and out, once. This hole is used most of all.", "The screw bites.", "It slips, or the plastic splits: stop."),
                   ("One small key and one steel bearing into the drive gear, as on the right page, steps 1 and 2.", "In without a hammer, the last bit a little harder. The inner ring turns one way only.", "Scrape the seat, never the teeth. Still tight: stop, no hammer."),
                   ("Crank onto the six sided end.", "It clicks and stays.", "Clean the hole's corners and the slots. No force: the tongue breaks.")],
            build=["**Which side of the steel bearing?** In your hand, turn the inner ring with a finger: the side where it **grips clockwise** looks at you in the gear.", "**Small loose key.** Hold its wide nose to the slot outside on the steel bearing. It goes in: use that side. Not: turn the key round. Key into the pocket in the drive gear, from inside, that nose to the middle. Bearing in with your thumbs, slot over the nose.",
                   "Vaseline, very thin: on the coarse screw, **on the ring at its end**, on the round parts of the shaft.",
                   "Drum and collar from above into the WIDE space of the frame. The drum beside the big round opening. The collar's teeth look at the drum's, else the shaft does not go in.",
                   "Shaft through the big opening, six sided end first. Lift the drum with two fingers until the shaft slides through, turn it into the collar, out on the other side.",
                   "Round bearing plate over the thick end, peg into the small hole, **1 screw**.", "Crank on, handle outward, any of the six sides, **until its tongue clicks.** Pull: it stays. Off: pull the tongue's round end aside."],
            test=["Lay one finger lightly on the collar. Look at the crank from its side.", "**Counter-clockwise:** the collar walks into the drum, the drum turns along.", "**Clockwise:** it walks out, the drum is free.", "30 times. It must work every time.",
                  "One of the two small keys is left: keep it for the big gear, plate 3."],
            pics=["key"],
            note="Only to pull a cart out of sand? A strong stick, turned in the line, does it without 11 hours of printing.",
            black="winch shaft, collar and the two keys"),
    soft=dict(title="The soft parts: the winch is complete", screws=2, inserts=0,
              # the winch alone, no spring: docs/review/attack_launcher/by_hand/BY_WINCH.md
              bench="<h2>The winch alone on the table: no spring, no motor</h2><p><b>Take:</b> winch and soft fingers, <b>4 small screws</b> in all, hex key, 5 m of line, vaseline, scissors, a board of real wood (only 12 cm wide: lay it 3 cm back from the edge) and 2 wood screws (or strong string), books, towel, 2 litre bottle, luggage scale. Not needed: steel bearing, keys, drive gear, brass, soldering iron. Only the winch now? Open the soft file, delete the two bumpers: about half an hour, not 4 hours.</p>"
                    "<p><b>First pull with the luggage scale,</b> after test 3 on the right page:</p><ol><li>Two layers of sticky tape over the board's far edge, where the line runs: bare wood brakes the line.</li><li>Tie the line to the scale's handle. A loop of string tight round the bottle's neck, under the ring, onto the hook. A towel under both.</li>"
                    "<li>Lift it a hand high and hold still. The scale says <b>about 2 kg</b>. Then lift slowly, three times: a second person reads the highest number.</li><li><b>Never hook the scale to something that can't move,</b> a table leg or a door: a small turn of the crank makes 5 kg and more, and the wood screws come out. On this board nothing heavier than the bottle.</li></ol>",
              clean=["In the folder Print these next the file is called 09_soft_bumpers.", "No brim on this plate. Pull off thin strings.", "The long flat side of the two soft fingers must be smooth."],
              check=[("Squeeze a bumper flat, let go.", "Round again at once.", "It cracks or stays flat: dry the roll, print again."),
                     ("Bend a soft finger a little, half a finger wide, ten times.", "It comes back every time.", "The same."),
                     ("A small screw through the hole in each foot.", "Goes through by hand.", "Turn it through once.")],
              build=["Crank off, screw out. Turn the shaft out of the collar: it pushes the round plate out. **Drum and collar** out too. The frame is empty.", "The two soft fingers onto the front wall inside the frame, **1 screw each**. Both the same: foot at the bottom, long side up. Stick the screw on the key with vaseline.",
                     "End of the line from the drum's groove through the small hole into the big hole. **One** figure of eight, pull it tight, cut the end short, back into its pocket. The shaft must turn freely past it.",
                     "Put the winch together as before. **No vaseline where the soft fingers rub.** Crank on until it clicks, then **a screw from the side:** the holes meet by themselves."],
              test=["Free drum: one big step of line on it, frame held up with the two-hole wall down. 120 g pulls the line off, 30 g does not.",
                    "Wind on 5 m, turn beside turn, no gap, tight. Glove only on the hand that guides the line.",
                    "Board and winch flat on the table. **2 wood screws** through the two holes into the END of the board, the crank past the table's edge (it needs 9 cm below). **Heavy books on the board.** The line leaves the TOP of the drum and runs over the board. Lift a full 2 litre bottle 20 cm over a towel, three times. **Feet away. Never let go of the crank.** It slipped? Hands off, let it spin.",
                    "**Ten times:** bottle down, crank clockwise a seventh of a turn: the drum must spin freely. Not free: more vaseline on the ring at the end of the screw. Then crank off."],
              pics=["bench"], black=""),
    p6=dict(title="Big gear, sled and the brake", screws=0, inserts=0,
            clean=["Brim off, also between the teeth.", "The sled stood on one long edge: cut there along the whole length until your nail feels no step.", "Knife round the red edges."],
            check=[("Sled on a flat table, on the edge it was printed on. Try a bank card under it.", "The card does not go under.", "Do not bend it. Wash the plate, print only the sled again."),
                   ("**In your hand first:** the side where the inner ring grips **counter-clockwise** will look at you. Then second key and this bearing into the back of the big gear. Gear axle through both.", "In by hand. The gear turns one way only.", "Scrape, look at the rib. Not solved: stop. **This is the brake that holds the springs later.**"),
                   ("Torch: look along the slot of both bearings.", "Plastic fills it from side to side.", "Paper folded twice (4 layers) goes in: no key, or the wrong nose."),
                   ("Extension onto the launch sleeve, crank onto the extension.", "On and off by hand.", "Clean the corners."),
                   ("Both gears flat on the table, teeth in teeth, once round.", "They rattle a tiny bit, nothing sticks.", "Look for brim between the teeth. Still sticks: stop.")],
            build=["Look at the open side with the bearing, hold the gear still, turn the inner ring.", "**Drive gear: it grips clockwise.**", "**Big gear: it grips counter-clockwise.**", "Wrong way round? Drive gear: push the bearing out from behind with your thumbs. Big gear: push it out from behind with a pencil through its two holes, a little at each in turn. Turn it over, in again.",
                   "Launch sleeve into the bearing of the drive gear, its rib in the slot."],
            test=["Hold the drive gear, turn the crank.", "One way it takes the gear along, the other way it runs free.", "Never skip the grip test: nothing else tells you that a bearing is the wrong way round."],
            black="sled, gear axle, launch sleeve"),
    p4=dict(title="The right side plate", screws=0, inserts=0,
            clean=["No brim on this plate.", "Knife round the red edges."],
            check=[("Plate on the table, bank card under every corner.", "It does not go under.", "A little is fine. 2 mm: print it again. (That is when three cards together go under.)"),
                   ("Square of the gear axle into the big square hole, from outside.", "In until its round flange touches, both small holes in line.", "Scrape the corners. **Never pull it in with the screws.**"),
                   ("Thin end of the launch sleeve through the big round hole.", "Turns freely.", "Scrape the edge. Still stuck: stop."),
                   ("Plain ring over the axle, ring with a nose over the sleeve.", "They drop on.", "Cut off strings.")],
            build=["Somebody holds the plate upright.", "Big gear against the plate, bearing towards the plate. Axle in from outside, 2 screws, only for this test.",
                   "Drive gear beside it, bearing towards the plate, teeth in teeth. Sleeve in from outside.", "Extension and crank on. Hold both gears on with your other hand."],
            test=["Look from the side with the crank.", "**Counter-clockwise: both gears turn.**", "**Clockwise: only the crank turns.**", "That is why the sled cannot slip back later."],
            black=""),
    p3=dict(title="The left side plate", screws=0, inserts=0,
            clean=["No brim on this plate.", "Knife round the red edges."],
            check=[("Both side plates together, flat sides facing. Hold them against a lamp.", "All small holes in line.", "Out by half a millimetre: print that one again."),
                   ("Thin ends of axle and sleeve into the two round holes.", "Both turn freely.", "Scrape the edges. Still stuck: stop."),
                   ("A square block into each square hole of the winch frame.", "In by hand, half of it stays outside.", "Scrape the hole. Still tight: stop."),
                   ("A small screw into the hole of one pin, twice.", "It bites, the pin does not split.", "Stop.")],
            build=["**Crank and extension off.** Take the right plate with its gears from last time.", "Plain ring onto the axle. Ring with a nose onto the sleeve, **nose first**.", "Left plate over both ends. No screws yet, press it on lightly."],
            test=["Extension and crank on. Turn it both ways: the same as last time.", "Nothing scrapes, nothing gets stiff.", "Then take it all apart, the crank first. Next time the rail goes in first."],
            black="the four pins"),
    p7=dict(title="The rear rail", screws=6, inserts=4,
            clean=["Brim off, also inside the long channel: the sled runs there.", "Knife along the red edge."],
            check=[("Dummy dart on the kitchen scale.", "255 g, 10 g more or less.", "Much lighter: not printed full."),
                   ("A cold brass insert on a hole at the rear end.", "It stands on the hole.", "It drops in, or it is about 5 mm wide: **melt nothing in**, send the number."),
                   ("Sled into the channel, teeth down. Tilt the rail.", "It slides by its own weight.", "Scrape the red edge and the sled's long edge. Still stuck: stop."),
                   ("Square lugs of the rail into both side plates.", "In until the plate lies flat.", "Scrape the square holes. **Never pull the plate on with the screws.**"),
                   ("Red bar from the left through both windows.", "It goes through, slides back 3 mm and hooks itself.", "Cut off strings. Still not: **stop.** This bar keeps hands safe later.")],
            build=["**4 inserts** into the rail: 2 in the rear end, 2 in the LEFT side. Iron at 220 °C, slowly, straight, level. **The iron burns:** hold only its handle, back in its stand each time, window open.",
                   "Right side plate upright between two piles of books: **right up to 14 cm high, left only 8 cm**, the gears pass over it. **From here on somebody holds both gears against it until the left plate is on.** This is the hardest evening: take your time. A towel under everything: a gear that falls loses teeth.",
                   "Rail against its flat side, lugs in the holes, **2 screws** from outside.",
                   "Big gear up into its slot, bearing towards the right plate. Axle in from outside, **2 screws: never leave these out.**",
                   "Drive gear up a little further back, bearing towards the right plate, then forward into the teeth. Sleeve in from outside. Turn the big gear: its long gap without teeth looks up.",
                   "Rings on, nose first. Left pile away: the helper now holds the plate too, **it falls to the left**. Left plate over both ends, **2 screws** into the brass. Extension and crank on."],
            test=["The big gear turns **clockwise only**, seen from the left.", "Sled in from the front, teeth down, round nose to the front (is there an arrow? It points to the front), push it back until the gear takes it. **It sticks? Never crank harder,** the gear can't turn back. Sled out, turn the gap up, again. It does not come out: left plate off first.", "Crank counter-clockwise: the gear pulls it the last 7 cm and lets it go. One hand behind the rail, **no finger in it.**",
                  "Leave the winch off: it would tip over."],
            black=""),
    p5=dict(title="Front rail and yoke: the whole launcher", screws=14, inserts=6,
            clean=["Brim off, also in the channel and in the slots of the yoke.", "Knife along the red edges."],
            check=[("Tongue of the yoke into the slot of the sled.", "In by hand, four holes in line.", "Scrape the tongue. Never pull it in with the screws."),
                   ("Bumpers onto the square pegs of the two ears.", "On with a firm push.", "Clean the pegs."),
                   ("A pin through the slots at the front of the rail, then through the fork of the yoke.", "In and out by hand. Put the pins away.", "Cut off strings. Still tight: stop, never tap it."),
                   ("Dummy dart into the half pipe.", "Lies flat, comes out when you lift it.", "Cut off strings. It sticks: stop.")],
            build=["**6 inserts:** 2 in the LEFT side of the front rail, 4 under the yoke.", "**Crank, extension and sled off first.** Left plate off, somebody holds both gears. Piles of books as last time, **one more, 27 cm high, right in front** until the winch is on.",
                   "**Turn the gap of the big gear up.** Front rail 1 cm to the left of the right plate, **from above** over the big gear, then right until its lugs are in, **2 screws**. Left pile away, left plate on, now also **2 screws** into the front rail.",
                   "Bumpers onto the ears, **1 screw each**. Yoke onto the sled, **4 screws** from below. Thin vaseline under the sled.",
                   "Gap of the big gear up. Sled in from the REAR, round nose first (is there an arrow? It points to the front), teeth down, to the front. Tape it there.",
                   "Tape the line to the drum. Square blocks with vaseline into the WINCH. Winch onto the rear end, six sided end to the RIGHT, **2 screws** (the right one stuck on the hex key). Tape off.",
                   "Extension and crank on, **1 screw each**. **Hold the launcher**, it has no deck. To put it away: only the screw at the extension out, both come off together."],
            test=["The sled slides down by its own weight. Tight at the joint: loosen all 8 side screws, tighten evenly.", "Crank counter-clockwise: the sled goes back. Let go half way: **nothing moves.**", "**No finger in the rail.** Turn on: the sled comes free and stays at the rear. **Push it to the front with your hand**, again, ten times.",
                  "Yoke between the two lines: red bar into the window **just in front of the yoke**. No free window: no hand goes near."],
            pics=["mark"], black="the yoke"),
    p2=dict(title="The big deck tile", screws=2, inserts=2,
            clean=["No brim on this plate.", "Feel along the red edge with your nail. Cut off only what sticks out."],
            check=[("Tile on the table, bank card under the corners.", "It does not go under.", "A little is fine. 2 mm: print it again. (That is when three cards together go under.)"),
                   ("Big and small tile together from above.", "Down with the weight of your hands.", "Scrape the bottom edges. No hammer."),
                   ("Feet of the launcher back under the two bridges, nose down.", "They drop behind the two low steps.", "Cut off strings. Tight under a bridge: **stop, do not press.**")],
            build=["**2 inserts** into the deck, just behind the two low steps.", "Tiles together: the big one right, the small one left, low steps at the front.", "Screw them to a board with wood screws, first the four holes round the bridges. No board? Leave that out for now.",
                   "Lift the nose, feet back under the bridges, nose down.", "Press the nose down hard: **the rear must not lift.** It does: packing tape on top of the rear tabs, layer by layer. A white line at a bridge: stop.", "**1 screw** at the front of each foot."],
            test=["All tests of the last page once more.", "Then send a video in the chat.", "**This book ends here. No spring goes on.** What comes next: **HOW_TO_BUILD_2_motor_side** (the motor). **BOOK_3_springs_and_shots** opens when the police have answered and the strong black parts are printed."],
            pics=["feet"], black=""),
)
AGAIN = {"soft": 1}                   # the round bearing plate's screw goes out and in again: counted once, with plate 1


def numbers():
    """What the text may say about the drawing. Stops when screws, inserts, gaps or parts do not fit."""
    from cad.parts import hardware as HW
    from spec import params as P
    A.check()
    by = HW.by_stage(P)
    pins = 4                                                                      # one screw for each spring pin: in the book about the springs
    s, i = sum(t["screws"] for t in T.values()), sum(t["inserts"] for t in T.values())
    want = by[3]["screws"] + by[4]["screws"] - pins, by[3]["inserts"] + by[4]["inserts"]
    assert (s, i) == want, f"the book uses {s} screws and {i} inserts, the drawing {want}"
    for k, t in T.items():
        said = sum(int(n) * (2 if "each" in e else 1) for n, e in re.findall(r"\*\*(\d) screws?( each)?", " ".join(t["build"])))
        said += 1 if k == "p2" else 0                                             # "1 screw at the front of each foot": two feet
        assert said == t["screws"], (k, "the steps name", said, "screws, the table says", t["screws"])
    ready = json.load(open(os.path.join(PS.OUT, "ready", "ready.json")))
    whole = 5 * round(0.98 * sum(A.model()["A"][re.sub(r"^(bearing_key)_\d$", r"\1", nm)].volume() for nm in A.NEEDS["p1"]) * 1.24e-3 / 5)
    num = {k: f"{v:.2f} mm" for k, v in A.WANT.items()}
    num.update(grams=str(whole), less=str(10 * int(whole * 0.085)), parts="zero one two three four five six seven eight nine ten eleven twelve".split()[ready[A.FILE["p1"] + ".3mf"]["parts"]])
    return num, {k: [(n, ready[n + ".3mf"]) for n in RP.prints(A.FILE[k])] for k in HAND}, s, i          # every plate: the one, two or three files it is printed as


CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}body{font:12pt/1.32 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}
.p{width:210mm;height:297mm;padding:12mm 14mm 14mm;position:relative;page-break-after:always;overflow:hidden}.p:last-child{page-break-after:auto}
.l{padding-right:16mm}.r{padding-left:16mm}h1{font-size:22pt;line-height:1.12;margin:0 0 1.5mm}h2{font-size:14.5pt;margin:3.5mm 0 1mm;border-top:1.5pt solid #000;padding-top:2mm}p{margin:0 0 1.6mm}
.f{font-weight:bold;overflow-wrap:anywhere}.n{position:absolute;bottom:6mm;left:14mm;right:14mm;font-size:9pt;display:flex;justify-content:space-between}
ol,ul{margin:0;padding-left:6.5mm}li{margin:0 0 1.3mm}.two{display:grid;grid-template-columns:1fr 1fr;gap:5mm;align-items:end}.two img{width:100%;max-height:84mm;object-fit:contain}.two p{font-size:10pt;text-align:center;margin:1mm 0 0}
.big{display:block;margin:0 auto;max-width:100%;max-height:106mm;object-fit:contain}.small{max-height:76mm}.t2{display:grid;grid-template-columns:1fr 84mm;gap:5mm;align-items:start}.t2 img{width:100%;max-height:70mm;object-fit:contain}
table{border-collapse:collapse;width:100%}td,th{border:.8pt solid #000;padding:1.3mm 1.8mm;vertical-align:top;text-align:left}.c{font-size:11pt;line-height:1.25}.c td:first-child{width:7mm;padding:1.6mm}
.k{display:inline-block;width:4mm;height:4mm;border:1.3pt solid #000}.w{border:2pt solid #000;padding:2.4mm 3mm;margin:2.5mm 0}.s{display:flex;gap:3mm}.s div{flex:1;text-align:center;font-size:10pt}.s img{width:100%;height:27mm;object-fit:contain}
.o td,.o th{padding:.45mm 1.6mm;font-size:10.5pt;line-height:1.2}.o .k{width:3.2mm;height:3.2mm}
.first{display:flex;gap:6mm;font-size:12pt;margin:0 0 2mm}.first b{white-space:nowrap}"""


def x(t):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(t, quote=False))


def img(fn, cls=""):
    from PIL import Image
    import io
    im = Image.open(fn).convert("RGB")
    im.thumbnail((1100, 1100))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=86)
    return f'<img class="{cls}" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'


def to_pdf(pages, title, fn):
    """pages: [(class, body)]. Stops when a page is too full."""
    from playwright.sync_api import sync_playwright
    import tempfile
    h = [f"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>{title}</title><style>{CSS}</style>"]
    for i, (c, b) in enumerate(pages, 1):
        no = f"<span>{i}</span><span>{title}</span>" if i % 2 == 0 else f"<span>{title}</span><span>{i}</span>"
        h.append(f'<section class="p {c}"><div class=in>{b}</div><div class=n>{no}</div></section>')
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        t = os.path.join(d, "b.html")
        open(t, "w", encoding="utf-8").write("".join(h))
        exe = "/opt/pw-browsers/chromium"
        b = pw.chromium.launch(**({"executable_path": exe} if os.path.exists(exe) else {}))
        q = b.new_page(viewport=dict(width=794, height=1123))
        q.goto("file://" + t)
        full = q.evaluate("[...document.querySelectorAll('.p')].map((p,i)=>[i+1, Math.round((p.querySelector('.in').getBoundingClientRect().bottom - p.querySelector('.n').getBoundingClientRect().top)/3.78)]).filter(z=>z[1]>-1)")
        assert not full, f"too much on a page [page, mm too long]: {full}"
        q.pdf(path=fn, prefer_css_page_size=True, print_background=True)
        b.close()
    print("written:", fn, len(pages), "pages")


def plates():
    num, r, ns, ni = numbers()
    d = A.pictures()
    fill = lambda t: re.sub(r"\{([^}]+)\}", lambda m: num[m.group(1)], t)
    P = lambda kind, k: os.path.join(d, f"{kind}_{k}.jpg")
    hours, longest = sum(q["time_h"] for f in r.values() for _, q in f), max(q["time_h"] for f in r.values() for _, q in f)
    assert longest < 12, ("a print of more than 12 hours", longest)
    row = "".join(f"<tr><td><i class=k></i></td><td><b>{i if not j else ''}</b></td><td>{html.escape(n)}</td><td>{A._hm(q['time_h'])}</td><td>{q['grams']:.0f} g</td><td>{2 * i + 2 if not j else ''}</td></tr>" for i, k in enumerate(HAND, 1) for j, (n, q) in enumerate(r[k]))
    small = [("p1", 1), ("p6", 3), ("p4", 4), ("p7", 6), ("p5", 7)]
    pages = [("", f"<h1>The launcher by hand: plate by plate</h1><p>Eight plates. Some are cut into two or three smaller prints. When all prints of a plate are done: two pages, <b>clean and check</b> on the left, <b>build and test</b> on the right.</p>"
              f"<p class=w><b>{RP.RULE}</b></p>"
              "<p class=w><b>No spring goes on in this book. No motor, no battery.</b></p>"
              "<p><b>Before plate 1:</b> the police have answered? Then 0_try_the_keys_first_PLA_with_brim, 50 minutes, 20 g. The keys fit? Then plate 1.</p>"
              f"<table class=o><tr><th></th><th>No.</th><th>File, in the folder ready</th><th>Time</th><th>Weight</th><th>Page</th></tr>{row}</table>"
              f"<p style='margin-top:2.5mm'><b>Print in this order, not by the numbers in the names.</b> {hours:.0f} hours in all, no print longer than {math.ceil(longest)} hours. How to open a file: HOW_TO_OPEN_AND_PRINT. The program says another time or weight? <b>Stop only when it is more than a quarter off.</b></p>"
              "<p>The folder base/stages has the same launcher in many small files. <b>Follow this book.</b> Use the small files only to test one piece, or to print one part again.</p>"
              "<p><b>Before each plate:</b> is there more plastic on the roll than the weight in the table, plus 100 g? No: take a full roll. <b>Somebody is at home and awake until it ends.</b> Look after 20 minutes, after 1 hour, then every hour. Smoke alarm in the room, nothing near that burns, not in the way out.</p>"
              "<div class=s style='margin:3mm 0'>" + "".join(f"<div>{img(P('n', k))}after plate {i}</div>" for k, i in small) + "</div>"
              "<h2>Three rules</h2><ol><li>The next plate starts only when all boxes of the last one are ticked.</li><li><b>Stop</b> means: do not print on. Photo of the two parts with a ruler beside them, into the chat.</li>"
              "<li>Left, right, front, rear: as you see it standing behind the launcher, looking the way the dart flies. The crank is on the left.</li></ol>")]
    pages.append(("l", "<h1>The same after every plate</h1><ol><li>Let the plate get cold. Then the parts come off by themselves.</li><li>Nothing has to be broken out of holes: there are no supports.</li>"
                  "<li>Some parts have a thin rim all round, called <b>brim</b> (sand colour in the pictures). Pull it off. Cut the rest with the knife flat along the part, away from your fingers. <b>A thick glove on the hand that holds the part.</b></li>"
                  "<li><b>Red edges</b> have to fit onto something. Go round them once with the knife held at a slant, until your nail feels no lip.</li><li>Scrape, file and sand nothing else. <b>Never the gear teeth.</b></li><li><b>Before the next print: wash the metal plate</b> with dish soap, dry it, touch only its edge. On grease big flat parts lift their corners. <b>A corner lifted once?</b> Print it again with a 5 mm rim. In Bambu Studio: Others, Brim type: Outer brim only, Brim width: 5.</li></ol>"
                  f"<p style='margin:5mm 0'>{img(P('lip', '').replace('lip_.jpg', 'lip.jpg'), 'big')}</p>"
                  "<h2>Too tight?</h2><p>Red edge once more. Then turn the two parts in each other a few times. <b>Thumbs only, never over 5 kg.</b> Still tight: <b>stop.</b> Only one part? Print it again. <b>No hammer, no pulling in with screws, no harder cranking:</b> it can crack unseen, and springs pull on it later.</p><p><b>Tight everywhere on plate 1?</b> That is the printer, not you. Do not file. In Bambu Studio, Quality, Precision: X-Y contour compensation <b>-0.05</b>, X-Y hole compensation <b>0.05</b>. Print only the round bearing plate again and try it. It fits: use the same two numbers for every plate. Still tight, or a part moves by more than a bank card is thick: <b>stop.</b></p>"
                  "<h2>A screw straight into plastic</h2><p>Set it on, turn it <b>backward</b> until you feel a small click, then forward: it finds its old thread. Stop when the head touches, then a little bit more with two fingers. <b>Never harder:</b> it tears the thread out.</p>"
                  "<h2>A brass insert</h2><p>While it is still warm: a screw 3 turns in. It must stand <b>square, like the corner of a bank card</b>, and the brass no higher than the plastic. Leaning or too high? Screw out, warm it once more. Let it get cold before you tighten.</p>"
                  "<h2>One part is bad?</h2><p>Open the same file, delete the other parts, print only that one.</p>"))
    fit = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{num[g]}</td></tr>" for a, b, g in (
        ("steel bearing in the drive gear", "in with your thumbs, no hammer", "bearing in drive gear"), ("round bearing plate in the frame", "in by hand, hardly any play", "round plate in frame"),
        ("shaft in the round bearing plate", "turns freely, a light wobble", "shaft in round plate"), ("drum on the shaft", "slides by itself, wobbles clearly", "drum on shaft"), ("collar on the coarse screw", "runs easily and rattles", "collar on screw")))
    pages.append(("r", f"<h1>How it should feel</h1><p>Plate 1 has every kind of gap that the launcher uses. If plate 1 feels like this, the others will too.</p><table><tr><th>On plate 1</th><th>Feels like this</th><th>Drawn gap on each side</th></tr>{fit}</table>"
                  f"<h2>Put this on the table before plate 1</h2><ul><li>sharp knife, ruler, bank card, kitchen scale, vaseline, sticky tape, scissors</li><li><b>{ns} small screws</b> (M3 x 8) and the hex key that turns them</li><li><b>{ni} brass inserts</b> and the soldering iron (from plate 6 on)</li>"
                  "<li>the two steel one-way bearings: rings, 47 mm wide, 20 mm hole</li><li>9 m of the dart's line, about ten big steps</li><li>for plate 2: a board about 18 mm thick and 20 cm wide or wider, 2 wood screws (or strong string through the two holes and round the board), a full 2 litre bottle, a thick glove, two bags of rice, 30 g and 120 g</li>"
                  "<li>for plates 2, 6 and 7: heavy books, an old towel</li><li>for plate 8: a board about 60 x 40 cm, 11 wood screws 3 x 20 mm, packing tape</li></ul>"
                  "<p class=w><b>Melt no brass insert in before the answer to your photo of the five things is there</b> (one photo with a ruler: a steel bearing, two screws, two brass inserts, the small computer board, the motor driver). About 4 mm wide is right. About 5 mm wide: melt nothing in.</p>"
                  "<p><b>Buy nothing, glue nothing.</b> No board or wood screws for plate 8: page 19 says how without. Something else is missing, or no full roll: photo of what you have, wait for the answer.</p><p>Bearings not there yet? Do their checks later, but before you print plate 6.</p><p style='font-size:10pt'>All pictures are drawn by a computer. Times, weights and gaps are calculated. Nobody has printed these parts yet.</p>"))
    for i, k in enumerate(HAND, 1):
        t = T[k]
        under = os.path.exists(P("u", k))
        two = f"<div><p style='margin:0'>{img(P('t', k))}</p><p>{'From above' if len(r[k]) == 1 else 'From above, all files of this plate in one picture'}</p></div>" + (f"<div><p style='margin:0'>{img(P('u', k))}</p><p>Turned over. " + ("Sand: brim. " if "brim" in A.FILE[k] else "") + "Red: knife</p></div>" if under else "<div></div>")
        ck = "".join(f"<tr><td><i class=k></i></td><td>{x(fill(a))}</td><td><b>{x(fill(b)).replace('<b>', '').replace('</b>', '')}</b></td><td>{x(fill(c))}</td></tr>" for a, b, c in t["check"])
        pages.append(("l", f"<h1>{i}. {t['title']}</h1><p>" + "<br>".join(f"<span class=f>{n}</span>, {A._hm(q['time_h'])}, {q['grams']:.0f} g" for n, q in r[k]) + f"</p><div class=two>{two}</div>"
                      "<h2>Clean</h2><ul>" + "".join(f"<li>{x(fill(q))}</li>" for q in t["clean"]) + "</ul>"
                      f"<h2>Check</h2><table class=c><tr><td></td><td>Do</td><td><b>Must</b></td><td>If not</td></tr>{ck}</table>" + t.get("bench", "")))
        need = [f"<b>{t['screws']} screw{'s' * (t['screws'] != 1)}</b>"] * bool(t["screws"]) + [f"<b>{t['inserts']} inserts</b>"] * bool(t["inserts"])
        top = STAGE("3_winch_by_hand", "explode.jpg") if k == "soft" else P("b", k)
        extra = [dict(key=os.path.join(os.path.dirname(BASE), "docs", "build", "today", "keys.jpg"), bench=STAGE("3_winch_by_hand", "bench.jpg"), mark=STAGE("4_launcher", "mark.jpg"), feet=STAGE("4_launcher", "feet.jpg"))[q] for q in t.get("pics", [])]
        tests = "<ol>" + "".join(f"<li>{x(fill(q))}</li>" for q in t["test"]) + "</ol>"
        pages.append(("r", f"<h1>{i}. Build and test</h1>{img(top, 'big small' if k in ('p1', 'p5', 'soft') else 'big')}<h2>Build{': ' + ', '.join(need) if need else ''}</h2><ol>" + "".join(f"<li>{x(fill(q))}</li>" for q in t["build"]) + "</ol>"
                      f"<h2>Test</h2>" + (f"<div class=t2><div>{tests}</div>{img(extra[0])}</div>" if extra else tests)
                      + (f"<p style='margin-top:2mm'><b>{x(t['note'])}</b></p>" if t.get("note") else "")
                      + (f"<p style='margin-top:2mm;font-size:10.5pt'>Comes again in strong black plastic before the first spring: {t['black']}.</p>" if t["black"] else "")))
    assert not re.search("[\u2013\u2014]", "".join(b for _, b in pages)), "no long dashes"
    to_pdf(pages, "The launcher by hand", BOOK)


def springs():
    """The part of the launcher's sheet that comes after the tests without springs. Same words, same source (tools/stages.py)."""
    sys.path.insert(0, os.path.join(os.path.dirname(BASE), "docs", "build"))
    import make_guide as MG
    s = PS._stage_md("4_launcher", "The springs and the first shots")
    sec = {re.match(r"## (.*)", q).group(1): q for q in re.split(r"(?m)^(?=## )", s) if q.startswith("## ")}
    box = re.search(r"(?m)^> .*$", s).group(0)
    bar = sec["Test 1: without springs"]
    bar = bar[bar.index("![Seen from the left and from above"):]
    need = sec["You need as well"].splitlines()
    keep = [q for q in need if not re.search(r"inserts M3|one-way bearings|winch and the hand crank", q)]
    assert len(need) - len(keep) == 3, "the list of things has changed"
    no = re.search(r"(?m)^\*\*No board, no screws\?\*\*.*$", sec["Put it together"]).group(0).replace("in step 9", "")
    md = ["# The springs and the first shots", "",
          "**Open this book only when all four are true:**", "", "- BOOK_1 is finished: every box ticked, all tests without springs passed", "- the police have answered in writing and allow it", "- the strong black parts are printed (page 2 says how they go in)", "- an adult is beside you", "",
          box, "", "\n".join(keep).replace("## You need as well", "## You need") + "\n- 4 screws M3 x 8 for the four spring pins, and 4 brass inserts for the black yoke.", "", no, "", "## The red bar", "", "You know it from the last test of BOOK_1.", "", bar, ""]
    tape = re.search(r"\*\*Against play in the brake:\*\*.*", s).group(0).replace("(picture)", "(picture below)")
    pic = re.search(r"!\[Step 4: ([^\]]*)(\]\([^)]*tape\.jpg[^)]*\))", s)
    sec["Changing to the strong black parts"] = sec["Changing to the strong black parts"].rstrip() + f"\n\n{tape}\n\n![{pic.group(1)[0].upper() + pic.group(1)[1:]}{pic.group(2)}\n"
    for h in ("Changing to the strong black parts", "The first spring", "The 10 minute test, once, before the first shot", "A shot", "A day in the garden", "Send back"):
        t = sec[h]
        assert not h.startswith("Changing") or all(f in t for f in RP.prints("5_launcher_strong_parts_PPACF_with_brim")[:3]) and "not needed before the first spring" in t, "the names of the black files have changed"
        md += (["@@pagebreak"] if h.startswith(("A shot", "A day in")) else []) + [t.replace("put on new tape (step 4)", "put on new tape (part Changing to the strong black parts)").replace("in the reverse order of the steps", "in the reverse order of BOOK_1").replace("Do tests 1 and 2 of the winch and test 1 of the launcher once more", "Do all tests of BOOK_1 once more"), ""]
    t = "\n".join(md)
    t = re.sub(r" \((?:17|18)\)", "", t).replace("a pin through from outside", "a spring pin through from outside")      # the numbers of the parts belong to BOOK_1's picture
    t = re.sub(r"\n\| 1  ?(sled|ten turns|backstop|red bar)[^\n]*", "", t)            # these results belong to BOOK_1
    one = re.compile(r'(!\[One spring on the right side[^)]*spring\.jpg )"130 mm"\)')          # a little smaller here: it fits on the page of its steps
    assert len(one.findall(t)) == 1, "the picture of the first spring has changed"
    t = one.sub(r'\1"100 mm")', t)
    assert "\u2014" not in t and "\u2013" not in t
    MG.build_pdf(t, SPRINGS, "The springs and the first shots")
    print("written:", SPRINGS)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] != ["springs"]:
        plates()
    if a[:1] != ["plates"]:
        springs()
