"""One folder and one zip with the next prints, plain names in the right order, every setting inside each file, the page in front.
   python print_these_next.py make      copies the files, puts settings into those without, slices them, writes list.json, the page, the zip; then checks
   python print_these_next.py page      only the page and the zip again, after a change of the words
   python print_these_next.py check     opens every file of the folder with the real program and compares minutes and grams with the PAGE: more than 2 percent off = stop
BAMBU_STUDIO, BAMBU_WORK as in make_plates.py; a Chromium called google-chrome for the page. Minutes, grams and numbers of parts are read from the files, nothing is typed."""
import sys, os, json, base64, hashlib, re, shutil, subprocess, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "attack"), os.path.join(H, "supports")]
import attack as A; from attack import R, ROOT; from settings_inside import add; from sign import sign
import numpy as np
OUT = os.path.join(H, "print_these_next"); PAGE = "00_READ_THIS_FIRST.pdf"; ZIP = os.path.join(H, "Print_these_next.zip")
N, RD, DART = "docs/next_version/", "base/print_sets/ready/", "kedge/pack_v39/print_now/ready/"
IN = "Open as project, change nothing. "
SAND, KEYS_FIT, DRY = "wait/only_with_dry_sand_in_reach", "wait/only_when_the_four_bearing_pieces_fit", "wait/only_after_the_black_roll_dried_12_hours"
# Not in the list: the two older ground screws (set_before_1_by_hand). The small screw with its key asks the same with less plastic and has a page of its own.
# plain name, folder, source, title, when, what it is, look at these three, when it is done, settings to put in (None: the file has its own)
GP = N + "anchor_tests/GARDEN_PULL_TEST_plate_PLA.3mf"; THREE = "#thick_stick,long_screw,middle_stick"; SIX = "#wide_screw,thin_stick,dart_drill,plate,flat_plough,folded_plough"          # behind the #: only these pieces of the file, each where it stands
L = [("garden_first_three", "", GP + THREE, "{n} pieces for the garden", "Now, first", "Thick stick, long screw, middle stick. For the ground, to pull out with a luggage scale. Enough for the first garden day.", "All straight, no layer splits. Cut off the brim, hold the thick end. <b>Print it twice: the second set is your spare.</b>", dict(layer=.28, brim=8)),
     ("garden_other_six", "", GP + SIX, "{n} more for the garden", "Can wait, for a third garden day", "Wide screw, thin stick, the dart's drill, a plate, two ploughs. The garden sheet shows all nine on one plate: they are the same. Both files together {both}.", "Cut off the brim and the thin foot under the folded plough.", dict(layer=.28, brim=8)),
     ("small_screw_and_key", "", N + "set_before/machine/FIRST_HOUR_plate_PLA.3mf", "One small screw and a key", "Now. For one hour in the garden", "Does a small screw hold in your garden? You turn it in with the key, then pull with a luggage scale.", "Break the thin stand off, file the point sharp. The head must slide into the key: if not, scrape the slot flat. Then the sheet Small screw in the folder sheets.", None),
     ("white_card", "", "base/stages/0_measuring_card/measuring_card.3mf", "White card", "Now. Take the <b>white</b> roll", "The open wiper motor lies in it while you take photos. The photos measure the motor.", "It lies flat on the table, no corner curls up. The lines are easy to see.", dict(plastic="PLA")),
     ("wheels_and_scoops", "", N + "wheel_test/table_plate_common_PLA.3mf", "Small cart, scoops and plough", "Now. For one evening at the kitchen table", "For a box of salt. Does a stuck rover get out more easily when its wheels turn?", "Brims off. Snap the post off the plough's arm, file the stubs flat. Then the sheets Wheel test and Scoop test.", None),
     ("drill_guide", "", N + "drill_bite/guide/DRILL_GUIDE_PLA.3mf", "Guide for the drill, {n} parts", "Now. It helps with the drill test", "A bottle of water pushes the drill instead of your hand, a tube keeps it straight. So every try gets the same push.", "The rod slides through the tube and turns easily. How to build it: page 2 of the sheet Does one drill bite.", dict(layer=.28, brim=8, again=True)),
     ("small_dart_plate_hard", "", DART + "round11_try_today_hard_pieces_PLA.3mf", "Small dart plate, hard", "Now. Fits in well after 1a", "An open box, a dummy battery, a key for the ON plug, a small tail cover. <b>Never a real battery in the open box.</b>", "Cut the rims off flush, clean the slots. Then the sheet Small dart plate. Printed it before, without a dummy? Ask for one in the chat.", dict(plastic="PLA")),
     ("small_dart_plate_soft", "", DART + "round11_try_today_soft_pieces_TPU.3mf", "Small dart plate, soft", "Right after number 6, with the soft roll", "Soft bridge, soft rings, a soft collar, a soft dummy for the camera.", "The two small bridges stand on a tiny foot. Both there and not bent? Brim off, strings off.", dict(plastic="TPU", brim=3)),
     ("soft_nose_of_the_dart", "", RD + "3_dart_soft_parts_TPU.3mf", "Soft nose and clamps of the dart", "Same soft roll", "The rubbery nose and two battery clamps.", "Squeeze the nose: it comes back at once, no layer splits.", None),
     ("soft_bumpers", "", RD + "2_launcher_soft_parts_TPU.3mf", "Soft bumpers and fingers", "Same soft roll", "They stop the sled of the launcher and brake its rope drum.", "Squeeze a bumper flat: round again at once. The long side of the fingers is smooth.", None),
     ("bearing_pieces", "", RD + "0_try_the_keys_first_PLA_with_brim.3mf", "{n} pieces for the steel bearing", "Before the first long plate", "They show whether the steel ring bearing fits, before the long prints.", "The bearing goes in by hand. Wide or narrow side of the small key? Write it down and send it.", None),
     ("winch_turning_parts", KEYS_FIT, RD + "1_launcher_by_hand_PLA_1a_winch_turning_parts.3mf", "Winch, {n} turning parts", "Wait until number {bearing} fits", "Shaft, rope drum, collar, round plate and two small keys.", "Drum over the shaft: it slides down by itself. The collar runs on the coarse screw with one finger. If not, do not print 11b, write in the chat.", None),
     ("winch_frame_and_crank", KEYS_FIT, RD + "1_launcher_by_hand_PLA_1b_winch_frame_and_crank.3mf", "Winch, frame and crank", "After 11a, on a day under 30 degrees", "Frame, hand crank and a gear. Then the winch can be built: BOOK 1.", "Weigh all nine clean parts of 11a and 11b together: a little less than both numbers, the brim is off. Much less: stop and write in the chat.", None),
     ("four_drill_ends", "wait/only_if_the_drill_did_not_bite", N + "drill_bite/plate/DRILL_ENDS_1_with_knob_PLA.3mf", "Four drill ends", "Only if the drill did not bite", "Four different points to turn into the ground by hand, and a small winding tool.", "Points sharp, screws straight. The thin one bends most: look at its top end.", None),
     ("cart_deck", SAND, N + "test_cart/cart_1_deck_PLA.3mf", "Test cart, the deck", "For the first sand morning", "A small rover without a motor. It gets stuck in dry sand, you pull it out.", "Flat, no corner up. It needs 4 screws M3 x 8.", None),
     ("cart_wheels", SAND, N + "test_cart/cart_2_wheels_PLA.3mf", "Test cart, wheels and axles", "Right after 13a", "Four wheels, four axles, four pins that lock the wheels.", "An axle slides through a wheel and the wheel turns freely. How to build it: the sheet of the sand test.", None),
     ("small_scoop_sharp", SAND, N + "scoop_edge/small_scoop_sharp_PLA.3mf", "Small sharp scoop", "After the salt test with number 4", "For the drops in a tray of sand. Its edge is thinner than the one in number 4: no filing.", "Five light strokes with fine sandpaper on each side. Do not bend the edge, do not run a finger along it.", None),
     ("big_scoop_sharp", SAND, N + "scoop_edge/middle_scoop_sharp_PLA.3mf", "Big sharp scoop", "Only if the small scoop dug in", "For the second sand morning. It only slid? Then do not print this one.", "Five light strokes with fine sandpaper. Never drop it, never throw it. No crack where arm and blade meet.", None),
     ("ribs_for_the_cart", SAND, N + "wheels_first/rib_ring/rib_cart_4_wheels_PLA.3mf", "Ribs for the cart's wheels", "Before the second sand morning", "Rings with ribs, two halves for each wheel. Do ribs keep a wheel from getting stuck?", "The halves close round a wheel of 13b with 8 screws M3 x 8. Sheet Ribs for the wheels, envelope 3.", None),
     ("first_black_piece", DRY, N + "faster_print/black/FIRST_BLACK_PIECE_PPACF_with_brim.3mf", "First black piece", "Before any other black part", "A short plug. It shows whether the roll is dry and the bearing fits.", "No popping while it prints. Layers hold, the plug goes into the bearing by hand.", None)]
# Pieces that get a wider brim here than in their source file (why: risks/PRINT_RISKS.md). Only the brim, no shape and no place
BRIM = dict(wheels_and_scoops=(8, "scoop small_scoop flat_scoop plough"), small_dart_plate_hard=(5, "on_key_2 dummy_cell_4"), small_dart_plate_soft=(5, "soft_bridge_1 soft_bridge_2"))
def wider(f, mm, names):
    with zipfile.ZipFile(f) as z: q = {n: z.read(n) for n in z.namelist()}
    k = "Metadata/model_settings.config"; t = q[k].decode()
    for n in names.split():
        a = re.search(rf'(<object id="\d+">\s*)((?:(?!</object>|<part ).)*?key="name" value="{n}"/>)', t, re.S); assert a, (f, n); i = a.start(2); j = re.search("<part |</object>", t[i:]).start() + i
        t = t[:i] + f'<metadata key="brim_type" value="outer_only"/>\n    <metadata key="brim_width" value="{mm}"/>\n    ' + re.sub(r'<metadata key="brim_(?:type|width)" value="[^"]*"/>\s*', "", t[i:j]) + t[j:]
    q[k] = t.encode(); R.save(f, q)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
WORD = "zero one two three four five six seven eight nine ten eleven twelve".split()
SHEETS = [("Small_dart_plate.pdf", "kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf"), ("Small_screw.pdf", N + "set_before/machine/FIRST_HOUR.pdf"), ("Wheel_test_do_this_first.pdf", N + "wheel_test/WHEEL_TEST_SHEET.pdf"), ("Scoop_test.pdf", N + "table_test/TABLE_TEST_SHEET.pdf"), ("What_it_should_look_like.pdf", N + "faster_print/look/WHAT_IT_SHOULD_LOOK_LIKE.pdf")]          # the kitchen test is in none of the student's envelopes
def spares():
    """the folder spare_dart_pieces: made by spares/make.py, one page and the ready files, not in the order list"""
    d = os.path.join(H, "spares"); return [("spare_dart_pieces/00_THIS_BROKE.pdf", d + "/SPARE_PIECES.pdf")] + [("spare_dart_pieces/" + q["file"], f"{d}/ready/{q['file']}") for q in json.load(open(d + "/spares.json"))["files"]]
TAG = "1a 1b 2 3 4 5 6 7 8 9 10 11a 11b 12 13a 13b 13c 13d 13e 14".split()          # the garden plate and the winch come in two halves
assert len(TAG) == len(L)
def name(t, k): return ("0" + t if len(t.rstrip("abcde")) == 1 else t) + f"_{k}.3mf"
def pieces(src): f, _, q = src.partition("#"); return [p for p in R.read(os.path.join(ROOT, f)) if not q or p[0] in q.split(",")]
def file(p): return os.path.join(OUT, p["folder"], p["file"])
def opened(f):
    """the real program opens the file as it is, no setting given, and slices it. A copy, because it sees only its work folder"""
    r = A.cut(f); assert not r.get("stopped"), (f, r["stopped"]); assert r["settings_from"] == "file", (f, "has no settings inside"); return r

def long(m): return f"{m} minutes" + (f" ({m // 60} h {m % 60:02d})" if m >= 100 else "")
def cards(P):
    c = {False: "", True: ""}; both = f'{(P[0]["minutes"] + P[1]["minutes"]) / 60:.1f} hours, {P[0]["grams"] + P[1]["grams"]:.0f} g'; fits = next(p["tag"] for p in P if "bearing_pieces" in p["file"])
    for p, l in zip(P, L):
        parts = R.read(file(p)); lo, hi = np.min([v.min(0) for _, v, _ in parts], 0), np.max([v.max(0) for _, v, _ in parts], 0); s = p["settings"]; pl = p["plastic"]
        k = min(1.9, 215 / max(hi[0] - lo[0], hi[1] - lo[1], (hi[2] - lo[2]) * 1.5)); q = [(n, (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]) * k + [128, 128, 0], t) for n, v, t in parts]
        im = base64.b64encode(R.picture(q, {"PLA": "#5f8fc4", "TPU": "#d79a2b", "PPA-CF": "#5d646c"}[pl], 560)["Metadata/plate_1.png"]).decode(); p["picture"] = im
        w = l[3].format(n=WORD[p["parts"]]); w = p["title"] = w[0].upper() + w[1:]
        see = f'Check three: {dict(PLA="PLA", TPU="soft TPU, roll outside, not the AMS")[pl] if pl != "PPA-CF" else "black PPA-CF, glue stick on the plate, hardened nozzle"}; layers {s["layer_height"]}; inside {s["sparse_infill_density"]}' + (f', walls {s["wall_loops"]}' if s["wall_loops"] != "4" else "") + "."
        c[bool(p["folder"])] += f'<div class=c><img src="data:image/png;base64,{im}"><div><h2>{p["tag"]}. {w}</h2><p class=w>{l[4].format(bearing=fits)}</p><p class=n>{long(p["minutes"])}, {p["grams"]:.0f} g, {dict(PLA="PLA", TPU="soft TPU").get(pl, "black PPA-CF")}</p><p>{l[5].format(both=both)}</p><p>{see}</p><p><b>When done.</b> {l[6]}</p><p class=f>{(p["folder"] + "/<br>") if p["folder"] else ""}{p["file"]}</p></div></div>'
    return c
# The times in WRONG were read out of the program's own slices of 1a and 1b (Z heights and remaining minutes), the rescue times by slicing the pieces alone.
# Piece after piece (print_sequence "by object") was tried on the whole plate: Bambu Studio refuses, eight of the nine are taller than the 32.8 mm under the head's rod.
WRONG_FOR = "a3d69fe91d35854eb562766705c3c7f3fc8e8144f57c3d54a49007a06cc42838"
WRONG = f"""<h1>If a print goes wrong</h1><p class=t style="border:1.5pt solid #000;padding:1mm 2mm"><b>{R.RULE}</b> Look after 20 minutes, after 1 hour, then every hour. Nothing near the printer that burns, and it does not stand in the way out.</p><p class=t>Written for the first file, 01a, which ends after 2 h 50. Let the plate cool before you take pieces off. <b>How it should look</b> after 20 minutes, after 1 hour and at the end: What_it_should_look_like in the folder sheets.</p>
<table><tr><th>What</th><th>After 20 minutes: pieces 7 mm high</th><th>After 1 hour: pieces 3 cm high</th><th>At the end: 10 cm high</th></tr>
<tr><td><b>The rim lifts</b></td><td>An edge curls up. Stop, wash the plate with dish soap, dry it, start again.</td><td>The piece stands firm? Let it run. It wobbles? Skip it.</td><td>A foot that is a little bent is fine. The stick must be straight.</td></tr>
<tr><td><b>A stick falls over</b></td><td>Stop, wash the plate, start again.</td><td>One piece is gone or lies beside its place. The middle stick is the likeliest. Skip it.</td><td>The others are good. Print the missing one alone.</td></tr>
<tr><td><b>Spaghetti</b>, loose threads in the air</td><td>Stop, clean the plate, start again.</td><td>Pause, wait until the head stands still, away from the threads. Tweezers only, fingers never: <b>the nozzle is very hot</b>. You cannot reach it like that? Stop. Skip the piece they come from. All pieces? Stop.</td><td>Pieces without threads are good.</td></tr>
<tr><td><b>A step sideways</b>, in all pieces at the same height</td><td>Stop, start again.</td><td>Stop, start again. Nothing is whole yet.</td><td>Do not pull a stick or screw with a step: it is weak there. Print it again.</td></tr>
<tr><td><b>A point snaps</b> when the rim comes off</td><td></td><td></td><td>Hold the thick end, never the thread. Cut the rim off in small bits, do not twist. Only the tip gone? File it sharp and write it down. Broken in the thread? Print that one again.</td></tr></table>
<p class=t><b>Skip</b> means: stop one piece, the others go on. Look for "Skip Objects" on the printer's screen or in the phone app. We could not check it on your printer. Not there? Pause and ask in the chat.</p>
<p class=t><b>Print only what is missing:</b> open the file again, click each piece you do not need, press Delete, slice. One piece of 01a takes 1 h to 1 h 20. All three are ready only in the last minutes: a print that stops before leaves nothing whole.</p>
<p class=t><b>File 01b, six pieces:</b> the same signs. The dart's drill and the thin stick fall most easily. Stopped early? The small plate is whole after 45 minutes, the flat plough after 2 hours, the other four in the last ten minutes. The first garden day does not need any of them.</p>
<p class=t><b>The other files:</b> the same five signs. Up to 90 minutes: just print it again. Longer: print the failed piece alone. Fine hairs on the soft plastic are normal.</p>
<p class=t><b>A piece of the plastic dart broke?</b> Look in the folder <b>spare_dart_pieces</b>, at 00_THIS_BROKE first: most breaks need no new print.</p>"""
def order(P):
    """the one list of what comes when; hours of everything in 'now' from the slicer's minutes"""
    now = [p for p in P if not p["folder"] and p["tag"] != "1b"]; h = (sum(p["minutes"] for p in now) + P[0]["minutes"]) / 60; m = {p["tag"]: p["minutes"] / 60 for p in P}
    return f'''<div class=o><h2>The order</h2><p><b>Now, {h:.0f} hours together:</b> 1a, 1a once more, then 2 to 10 as they stand here. The soft roll goes in once, for 7, 8 and 9.</p><p><b>Only after a result:</b></p><ul><li><b>1b</b>: two garden days are done, you want a third</li><li><b>11a, 11b</b> ({m["11a"] + m["11b"]:.0f} h): the pieces of 10 fit the bearing</li><li><b>12</b>: the drill did not bite</li><li><b>13a, 13b</b> ({m["13a"] + m["13b"]:.0f} h): you can get to dry sand</li><li><b>13c</b>: the salt test with 4 is done. It dug in? <b>13d</b></li><li><b>13e</b>: the first sand morning is done</li><li><b>14</b>: the black roll dried for 12 hours</li></ul></div>'''
def pages(P):
    """page 1 in the shape of a phone: tonight's print in five lines. Then one sheet with the prints for now, one page about failed prints, one sheet with those that wait"""
    c = cards(P); a, b = P[0], P[1]; h = '<!DOCTYPE html><meta charset=utf-8><title>Print these next</title><style>*{box-sizing:border-box;margin:0}body{font-family:"Liberation Sans",Arial;color:#000}'
    phone = h + f'''@page{{size:100mm 190mm;margin:6mm}}h1{{font-size:23pt;line-height:1.25}}img{{width:18mm;display:block;margin:0 auto}}p{{font-size:12.6pt;line-height:1.2;margin-top:2.3mm}}.f{{font:bold 13pt "Liberation Mono",monospace}}.s{{font-size:10pt;border-top:1pt solid #000;padding-top:2mm}}</style>
<h1>Print this one first</h1><img src="data:image/png;base64,{a["picture"]}">
<p class=s style="border:1.5pt solid #000;padding:1.5mm"><b>Then, by hand:</b> write to the Conrad organiser, a parent in copy: how much AI help is allowed? (Only Diamond: no mail.) <b>Away until 28 December?</b> An adult asks for the cable plans at byda.com.au today.</p>
<p><b>Which:</b> <span class=f>{a["file"]}</span></p><p><b>How long:</b> about {a["minutes"] / 60:.1f} hours, {a["grams"]:.0f} g of PLA. <b>After 7 pm?</b> Print {P[2]["file"]} instead ({P[2]["minutes"]} min), this one tomorrow.</p><p><b>What for:</b> {WORD[a["parts"]]} pieces to pull out of the ground with a luggage scale.</p>
<p><b>How:</b> unzip, drag the file into Bambu Studio, <b>Open as project</b>, change nothing, slice, print.</p><p><b>Over 30 degrees?</b> Front door open, top glass off.</p><p><b>Stop</b> and send a photo when time or grams are more than a quarter off. Goes wrong later: page 3.</p>
<p class=s><b>{R.RULE}</b></p><p class=s style="border:0;padding:0">After it: <b>the same file once more</b> (spares). The folder <b>wait</b> really waits.</p>'''
    A4 = h + '''@page{size:A4;margin:9mm 9mm 7mm}body{font-size:8.4pt;line-height:1.25}h1{font-size:16pt}.t{font-size:9pt;margin:1mm 0 2mm}.g{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm}.c{display:grid;grid-template-columns:29mm 1fr;gap:2mm;border-top:.8pt solid #000;padding:1.5mm 0;break-inside:avoid;min-height:%s}.c img{width:29mm}h2{font-size:10.2pt;line-height:1.1}.w{font-size:8.8pt}.o{border:1.2pt solid #000;padding:1.5mm 2.5mm;margin-top:1.5mm}.o ul{padding-left:4mm}.n{font-weight:bold;font-size:8.8pt;margin-bottom:.5mm}.f{font:6.2pt "Liberation Mono",monospace;margin-top:.5mm}</style>'''
    now = f'''<h1>Print these next</h1><p class=t>In this order, all from this folder. Drag a file into Bambu Studio, choose <b>Open as project</b>, change nothing, slice, print. Every setting is inside. Do not press Arrange or Auto orient, no plate needs supports. Main nozzle: the left one. Which roll? The file cannot know: read the label. <b>Time or grams more than a quarter off? Stop, send a photo.</b> The label of the PLA roll says Bambu PLA Basic? Choose that: up to a third less time, the same grams. Times are calculated, none of these plates has been printed yet.</p>'''
    wait = "<h1>These wait</h1><p class=t>They lie in the folder <b>wait</b>. The name of each folder inside it says what they wait for. Opened and printed like the others.</p>"
    assert P[0]["source_sha256"] == WRONG_FOR, "the garden plate has changed: slice it, look at every time in WRONG again, then set WRONG_FOR to its new sha256"
    T = "<style>table{border-collapse:collapse;width:100%;margin:1mm 0 2mm}td,th{border:.6pt solid #000;padding:.8mm 1.3mm;text-align:left;vertical-align:top;font-size:8.4pt}th{background:#eee}td:first-child{width:27mm}</style>"
    return [phone, A4.replace("%s", "42.4mm").replace("font-size:8.4pt;line-height:1.25", "font-size:8pt;line-height:1.2") + now + f"<div class=g>{c[False]}{order(P)}</div>", A4.replace("%s", "49mm")  + T + WRONG, A4.replace("%s", "44mm") + wait + f"<div class=g>{c[True]}</div>"]

def make():
    old = {}
    if os.path.isdir(OUT):                       # throw away only what this program made: files named in its own list
        for p in json.load(open(OUT + "/list.json"))["plates"] if os.path.exists(OUT + "/list.json") else []:
            if os.path.exists(file(p)): old[file(p)] = (sign(file(p)), open(file(p), "rb").read()); os.remove(file(p))
    P = []
    for i, (k, folder, src, *_, put) in enumerate(L, 1):
        src_file = os.path.join(ROOT, src.split("#")[0]); p = dict(nr=i, tag=TAG[i - 1], file=name(TAG[i - 1], k), folder=folder, source=src, source_sha256=sha(src_file)); os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        if "#" in src: assert len(pieces(src)) == src.count(",") + 1, src; R.write(file(p), pieces(src), R.Job(p["file"], "PLA"))          # the settings follow in the next line
        else: shutil.copyfile(src_file, file(p))
        if put and ("#" in src or A.inside(file(p)) is None or put.get("again")): add(file(p), **{a: b for a, b in put.items() if a != "again"})          # a source that has its own settings by now is left as it is
        if k in BRIM: wider(file(p), *BRIM[k])
        if file(p) in old and old[file(p)][0] == sign(file(p)): open(file(p), "wb").write(old[file(p)][1])          # the program gives new random ID numbers every time: nothing else new, then the old file stays
        P.append(p)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        for p, r in zip(P, ex.map(opened, map(file, P))):
            assert not r["warnings"] and r["outside"] == "false" and not r["support"], (p["file"], r); s = A.inside(file(p))
            p.update(minutes=round(r["h"] * 60), grams=r["g"], parts=len(R.read(file(p))), plastic=s["filament_settings_id"].split(" @")[0].replace("Generic ", ""), settings=s, sha256=sha(file(p)))
            assert R.same_place(pieces(p["source"]), R.read(file(p))) < .002, p["file"]
    json.dump(dict(note="made by print_these_next.py, do not edit", plates=P), open(OUT + "/list.json", "w"), indent=1)
    paper(P)
def paper(P):
    """the page and the zip, from the files and the list that are there"""
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(pages(P)):
            open(f"{d}/{i}.html", "w", encoding="utf-8").write(t); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={d}/{i}.pdf", f"{d}/{i}.html"], check=True, capture_output=True)
        for i in range(4): assert "Pages:           1\n" in subprocess.run(["pdfinfo", f"{d}/{i}.pdf"], capture_output=True, text=True).stdout, f"page {i + 1} runs over"
        subprocess.run(["pdfunite", *[f"{d}/{i}.pdf" for i in range(4)], f"{OUT}/{PAGE}"], check=True)
    os.makedirs(OUT + "/sheets", exist_ok=True); [shutil.copyfile(os.path.join(ROOT, f), f"{OUT}/sheets/{n}") for n, f in SHEETS]
    shutil.copyfile(f"{OUT}/{PAGE}", H + "/PRINT_THESE_NEXT.pdf")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for a, f in [(PAGE, f"{OUT}/{PAGE}")] + [("sheets/" + n, f"{OUT}/sheets/{n}") for n, _ in SHEETS] + [(os.path.join(p["folder"], p["file"]), file(p)) for p in P] + spares(): z.writestr(zipfile.ZipInfo("Print these next/" + a, (2026, 12, 24, 0, 0, 0)), open(f, "rb").read(), zipfile.ZIP_DEFLATED)

def said():
    """minutes and grams of every plate as the page says them, read out of the PDF"""
    t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-raw", f"{OUT}/{PAGE}", "-"], capture_output=True, text=True, check=True).stdout)
    return {n: (int(m), int(g)) for n, m, g in re.findall(r"(?<![\d.])(\d{1,2}[a-e]?)\. [A-Z][^.]*?(?:\. [A-Z][^.]*?)? (\d+) minutes(?: \(\d+ h \d\d\))?, (\d+) g,", t)}

def quick():
    """without the real program: folder, list, page and zip belong together, nothing is older than its source. Returns the faults"""
    P = json.load(open(OUT + "/list.json"))["plates"]; S = said(); bad = []
    if sorted(S) != sorted(TAG): bad.append(f"the page names plates {sorted(S)}")
    drawn = {q["tag"]: q["sha256"] for q in json.load(open(H + "/look/look.json"))}; bad += [p["file"] + ": the pictures of look/ are older, run look/make.py, then page" for p in P if not p["folder"] and drawn.get(p["tag"]) != p["sha256"]]
    with zipfile.ZipFile(ZIP) as z:
        if len(z.namelist()) != len(P) + 1 + len(SHEETS) + len(spares()): bad.append("the zip has another number of files")
        for n, q in spares():
            if z.read("Print these next/" + n) != open(q, "rb").read(): bad.append(n + ": the spare piece has changed, run page again")
        for n, q in SHEETS:
            if z.read("Print these next/sheets/" + n) != open(os.path.join(ROOT, q), "rb").read(): bad.append(n + ": the sheet has changed, run make again")
        for p in P:
            f = file(p); src = os.path.join(ROOT, p["source"].split("#")[0])
            if sha(f) != p["sha256"] or z.read("Print these next/" + os.path.join(p["folder"], p["file"])) != open(f, "rb").read(): bad.append(p["file"] + ": changed after it was made")
            if os.path.exists(src) and sha(src) != p["source_sha256"]: bad.append(p["file"] + ": its source has changed, run make again")
            if A.inside(f) is None or not all(A.inside(f)[k] for k in ("layer_height", "wall_loops", "sparse_infill_density", "brim_type", "filament_settings_id")): bad.append(p["file"] + ": a setting is missing")
            if p["tag"] in S and (abs(S[p["tag"]][0] - p["minutes"]) > .5 or abs(S[p["tag"]][1] - p["grams"]) > .51): bad.append(p["file"] + f": the page says {S[p['tag']]}")
    return bad

def check():
    bad = quick(); P, S = json.load(open(OUT + "/list.json"))["plates"], said()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        for p, r in zip(P, ex.map(opened, map(file, P))):
            m, g = S.get(p["tag"], (0, 0)); a, b = r["h"] * 60, r["g"]; ok = abs(a - m) <= max(.02 * m, .6) and abs(b - g) <= max(.02 * g, .51)          # half a minute, half a gram: the page rounds
            print(f"{'ok  ' if ok else 'STOP'} {p['file']:32s} page {m:4d} min {g:4d} g   program {a:6.1f} min {b:6.1f} g  {r['warnings'] or ''}"); bad += [] if ok else [p["file"] + ": time or grams"]
    print("PRINT THESE NEXT", "OK" if not bad else f"NOT OK {bad}"); return bool(bad)
if __name__ == "__main__":
    w = sys.argv[1:]
    if w == ["page"]: paper(json.load(open(OUT + "/list.json"))["plates"]); q = quick(); print(q or "page and zip made again, nothing sliced"); sys.exit(bool(q))
    if w != ["check"]: make()
    sys.exit(check())
