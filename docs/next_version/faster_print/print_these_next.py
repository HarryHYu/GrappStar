"""One folder and one zip with the next prints, plain names in the right order, every setting inside each file, the page in front.
   python print_these_next.py make      copies the files, puts settings into those without, slices them, writes list.json, the page, the zip; then checks
   python print_these_next.py page      only the page and the zip again, after a change of the words
   python print_these_next.py check     opens every file of the folder with the real program and compares minutes and grams with the PAGE: more than 2 percent off = stop
BAMBU_STUDIO, BAMBU_WORK as in make_plates.py; a Chromium called google-chrome for the page. Minutes, grams and numbers of parts are read from the files, nothing is typed."""
import sys, os, json, base64, hashlib, re, shutil, subprocess, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "attack"), os.path.join(H, "supports")]
sys.path.append(os.path.join(H, "../../build")); from make_student_set import where          # how a sheet is named: folder and file
import attack as A; from attack import R, ROOT; from settings_inside import add; from sign import sign
import numpy as np
sys.path.append(os.path.join(H, "first_week")); import first_week as FW          # the small zip: its page and two sheets
OUT = os.path.join(H, "print_these_next"); PAGE = "00_READ_THIS_FIRST.pdf"; ZIP = os.path.join(H, "Print_these_next.zip"); ZIP_LATER = os.path.join(H, "Later.zip"); PAGE_LATER = "00_WHY_LATER.pdf"
N, RD, DART = "docs/next_version/", "base/print_sets/ready/", "kedge/pack_v39/print_now/ready/"
LATER_STAYS = True          # 24 December: Later.zip and the 00_WHY_LATER.pdf in it went out and stay byte for byte. Its page still says "after the police have answered", PRINT_THESE_NEXT.pdf says "after a yes from the police". False makes both again
MADE = "26 December 2026"          # change it with every zip that goes out: the only way to tell two of them apart on a computer
TOP = "Print these next, 26 December/"          # the folder a Mac makes from the zip
TOP_LATER = "Later, not before 15 January/"
LATER = "after_15_January"; DOOR = "wait/only_with_Conrad_and_"; DRY = LATER + "/when_the_black_roll_dried_12_hours"
POLICE = LATER + "/only_after_the_police_have_answered"; KEYS_FIT = POLICE + "/and_when_the_four_bearing_pieces_fit"          # nothing of the launcher is printed while the letter waits: docs/safety/LETTER_STAYS_TRUE.md
GP = N + "anchor_tests/GARDEN_PULL_TEST_plate_PLA.3mf"; THREE = "#thick_stick,long_screw,middle_stick"; SIX = "#wide_screw,thin_stick,dart_drill,plate,flat_plough,folded_plough"          # behind the #: only these pieces of the file, each where it stands
# Three groups (docs/review/attack_beginner/DOES_IT_DECIDE.md): the folder says which. "" = the first two weeks, wait/ = only after a result, after_15_January/ = nothing before the hand-in needs it, or the police must answer first: these lie in Later.zip.
# plain name, folder, source, title, when, what it is, when it is done, settings. The small cart in salt (number 4, wheel_test/table_plate_common_PLA.3mf) left the plan on 24 December: no number 4 any more, the others keep theirs.
L = [("garden_first_three", "", GP + THREE, "{n} pieces for the garden", "First. Then once more: the second set is your spare", "Thick stick, long screw, middle stick. To pull out of the ground with a luggage scale.", "All straight, no layer splits. Glasses on. Cut off the brim (the thin rim), hold the thick end.", dict(layer=.28, brim=8)),
     ("small_screw_and_key", "", N + "set_before/machine/FIRST_HOUR_plate_PLA.3mf", "One small screw and a key", "Between the two sets", "Does a small screw hold in your garden? Turn it in with the key, then pull. One free hour.", "Glasses on. Break the thin stand off, file the point sharp. The head must slide into the key: if not, scrape the slot flat. Sheet Small screw.", None),
     ("white_card", "", "base/stages/0_measuring_card/measuring_card.3mf", "White card", "Last. Take the <b>white</b> roll", "The open wiper motor lies in it while you take photos. The photos measure the motor.", "It lies flat, no corner curls up. All holes are open.", dict(plastic="PLA")),
     ("garden_other_six", "wait/only_for_a_third_garden_day", GP + SIX, "{n} more for the garden", "Two garden days are done, you want a third", "Wide screw, thin stick, the dart's drill, a plate, two ploughs. Both files together {both}.", "Cut off the brim and the thin foot under the folded plough. Sheet PULL_FORM_page_2.", dict(layer=.28, brim=8)),
     ("drill_guide", DOOR + "HALF_and_your_hand_did_it", N + "drill_bite/guide/DRILL_GUIDE_PLA.3mf", "Guide for the drill, {n} parts", "With Conrad: door HALF, and it looks as if your hand did it", "A bottle of water pushes the drill instead of your hand, a tube keeps it straight.", "The rod slides through the tube and turns easily. Building it: sheet Drill guide, page 2.", dict(layer=.28, brim=8, again=True)),
     ("four_drill_ends", DOOR + "the_drill_test_HALF_or_NO", N + "drill_bite/plate/DRILL_ENDS_1_with_knob_PLA.3mf", "Four drill ends", "With Conrad: door HALF or NO", "Four different points to turn into the ground by hand, and a small winding tool.", "Cut the rims off. Points sharp, screws straight. The thin one bends most: look at its top end.", None),
     ("small_scoop_sharp", "wait/only_when_you_get_to_dry_sand", N + "scoop_edge/small_scoop_sharp_PLA.3mf", "Small sharp scoop", "You get to dry sand in January", "For ten drops into a tin of salt at home. Thin edge, no filing.", "Glasses on. Cut the rim off. Pull off loose threads and blobs with scissors or tweezers. <b>No filing, no sandpaper, no finger along the edge.</b> Sheet Ten drops.", None),
     ("big_scoop_sharp", "wait/only_Diamond_and_the_ten_drops_say_yes", N + "scoop_edge/middle_scoop_sharp_PLA.3mf", "Big sharp scoop", "Only Diamond: the ten drops say, print the big one", "For the second sand morning. The sheet Ten drops calls it middle_scoop_sharp.", "Glasses on. Cut the rim off. Pull off loose threads and blobs with scissors or tweezers. <b>No filing, no sandpaper, no finger along the edge.</b> Never drop it.", None),
     ("cart_deck", "wait/only_when_the_sand_day_is_fixed", N + "test_cart/cart_1_deck_PLA.3mf", "Test cart, the deck", "The sand day is fixed, no pram, no toy with four wheels", "A small rover without a motor. It gets stuck in dry sand, you pull it out. In the evening: sheet SAND_EVENING.", "Cut the rim off. Flat, no corner up. It needs 4 screws M3 x 8.", None),
     ("cart_wheels", "wait/only_when_the_sand_day_is_fixed", N + "test_cart/cart_2_wheels_PLA.3mf", "Test cart, wheels and axles", "Right after 13a", "Four wheels, four axles, four pins that lock the wheels.", "Cut the rims off axles and pins, flush. An axle slides through a wheel and the wheel turns freely. Building it: sheet Test cart.", None),
     ("ribs_for_the_cart", LATER + "/when_the_first_sand_morning_is_done", N + "wheels_first/rib_ring/rib_cart_4_wheels_PLA.3mf", "Ribs for the cart's wheels", "First sand morning done, 13b printed. First to leave out", "Rings with ribs. Do ribs keep a wheel from getting stuck?", "The halves close round a wheel with 8 screws M3 x 8. Sheet Ribs for the wheels.", None),
     ("small_dart_plate_hard", LATER, DART + "round11_try_today_hard_pieces_PLA.3mf", "Small dart plate, hard", "", "An open box, a dummy battery, a key for the ON plug and a spare one, a small tail cover. <b>Never a real battery in the open box.</b>", "Cut the rims off flush, clean the slots. Sheet Small dart plate. It says \"try today\": it can wait.", dict(plastic="PLA")),
     ("small_dart_plate_soft", LATER, DART + "round11_try_today_soft_pieces_TPU.3mf", "Small dart plate, soft", "", "Soft bridge, soft rings, a soft collar, a soft dummy for the camera.", "The two small bridges stand on a tiny foot. Both there, not bent? Brim off, strings off.", dict(plastic="TPU", brim=3)),
     ("soft_nose_of_the_dart", LATER, RD + "3_dart_soft_parts_TPU.3mf", "Soft nose and clamps of the dart", "", "The rubbery nose and two battery clamps.", "Squeeze the nose: it comes back at once, no layer splits.", None),
     ("bearing_pieces", POLICE, RD + "0_try_the_keys_first_PLA_with_brim.3mf", "{n} pieces for the steel bearing", "Only after a yes from the police", "They show whether the steel ring bearing fits. Two are real launcher parts.", "The bearing goes in by hand. Wide or narrow side of the small key? Write it down and send it.", None),
     ("soft_bumpers", POLICE, RD + "2_launcher_soft_parts_TPU.3mf", "Soft bumpers and fingers", "Only after a yes from the police", "They stop the sled of the launcher and brake its rope drum.", "Squeeze a bumper flat: round again at once.", None),
     ("winch_turning_parts", KEYS_FIT, RD + "1_launcher_by_hand_PLA_1a_winch_turning_parts.3mf", "Winch, {n} turning parts", "Only after a yes from the police, and when number {bearing} fits", "Shaft, rope drum, collar, round plate and two small keys.", "The drum slides down the shaft by itself. The collar runs on the coarse screw with one finger. If not, no 11b: write in the chat.", None),
     ("winch_frame_and_crank", KEYS_FIT, RD + "1_launcher_by_hand_PLA_1b_winch_frame_and_crank.3mf", "Winch, frame and crank", "After 11a, on a day under 30 degrees", "Frame, hand crank and a gear. Then the winch can be built: sheet WINCH_EVENING.", "Weigh the clean parts of 11a and 11b together. Much less than both numbers: stop, write in the chat.", None),
     ("first_black_piece", DRY, N + "faster_print/black/FIRST_BLACK_PIECE_PPACF_with_brim.3mf", "First black piece", "Only when the black roll dried 12 hours", "A short plug to break, no part of any machine. It shows whether the roll is dry.", "No popping while it prints. Layers hold, the plug goes into the bearing by hand. Sheet BLACK_DRYING, two evenings before.", None)]
# Pieces that get a wider brim here than in their source file (why: risks/PRINT_RISKS.md). Only the brim, no shape and no place
BRIM = dict(small_dart_plate_hard=(5, "on_key_2 dummy_cell_4 on_key_5"), small_dart_plate_soft=(5, "soft_bridge_1 soft_bridge_2"),
            four_drill_ends=(8, "today_knob thin_knob lips_knob wire_knob winding_tool"), cart_deck=(5, "deck"), cart_wheels=(5, "axle_1 axle_2 axle_3 axle_4 pin_1 pin_2 pin_3 pin_4"))          # risks/TEN_RISKIEST.md
def wider(f, mm, names):
    with zipfile.ZipFile(f) as z: q = {n: z.read(n) for n in z.namelist()}
    k = "Metadata/model_settings.config"; t = q[k].decode()
    for n in names.split():
        a = re.search(rf'(<object id="\d+">\s*)((?:(?!</object>|<part ).)*?key="name" value="{n}"/>)', t, re.S); assert a, (f, n); i = a.start(2); j = re.search("<part |</object>", t[i:]).start() + i
        t = t[:i] + f'<metadata key="brim_type" value="outer_only"/>\n    <metadata key="brim_width" value="{mm}"/>\n    ' + re.sub(r'<metadata key="brim_(?:type|width)" value="[^"]*"/>\s*', "", t[i:j]) + t[j:]
    q[k] = t.encode(); R.save(f, q)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
WORD = "zero one two three four five six seven eight nine ten eleven twelve".split()
SHEETS = [("Small_dart_plate.pdf", "kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf"), ("Small_screw.pdf", N + "set_before/machine/FIRST_HOUR.pdf"), ("Ten_drops.pdf", N + "which_way/DOES_IT_DIG_IN.pdf"), ("Drill_guide.pdf", N + "drill_bite/BITE_TEST.pdf"), ("Test_cart.pdf", N + "test_cart/BUILD_SHEET.pdf"), ("Ribs_for_the_wheels.pdf", N + "wheels_first/rib_ring/RIB_RING.pdf"), ("Take_the_supports_off.pdf", N + "faster_print/supports/TAKE_THE_SUPPORTS_OFF.pdf"), ("What_it_should_look_like.pdf", N + "faster_print/look/WHAT_IT_SHOULD_LOOK_LIKE.pdf"), ("White_card_on_paper.pdf", "base/stages/0_measuring_card/measuring_card_paper.pdf"),
          ("The_dart_in_one_evening.pdf", "docs/build/dart_one_evening/DART_ONE_EVENING.pdf"), ("Second_evening_ask_the_dart.pdf", "docs/build/dart_one_evening/SECOND_EVENING.pdf"), ("PULL_WITHOUT_A_SCALE.pdf", "docs/build/HAVE_IT/PULL_WITHOUT_A_SCALE.pdf"), ("PULL_IT_THERE.pdf", N + "drill_bite/PULL_IT_THERE.pdf"), ("EXPECT.pdf", N + "drill_bite/expect/EXPECT.pdf"),
          ("Drill_test.pdf", N + "faster_print/first_week/Drill_test.pdf"), ("Garden_pull.pdf", N + "faster_print/first_week/Garden_pull.pdf"),
          # sheets that other papers of the student send him to on a test day, under the name these papers use (docs/build/test_named_sheets.py finds the next one)
          ("SAND_EVENING.pdf", N + "which_ground/SAND_EVENING.pdf"), ("PULL_FORM_page_2.pdf", N + "faster_print/first_week/PULL_FORM_page_2.pdf"), 
          ("T0_check_tools.pdf", "testkit/protocols/T0_check_tools.pdf"), ("T7_soil.pdf", "testkit/protocols/T7_soil.pdf"), ("T9_stick.pdf", "testkit/protocols/T9_stick.pdf"), ("MOTOR_LEAD.pdf", "docs/build/MOTOR_LEAD.pdf"), ("Drill_print_check.pdf", N + "drill_bite/print/PRINT_CHECK.pdf"), ("BLACK_DRYING.pdf", N + "faster_print/black/BLACK_DRYING.pdf"), ("WINCH_EVENING.pdf", "docs/build/winch_evening/WINCH_EVENING.pdf")]
# The small download, First_week.zip: the plates of the first group (folder "") and these sheets. Everything else lies only in the big one
SMALL = "Drill_test.pdf Small_screw.pdf Garden_pull.pdf Take_the_supports_off.pdf PULL_WITHOUT_A_SCALE.pdf".split(); ZIP_SMALL = os.path.join(H, "First_week.zip"); TOP_SMALL = "First week, " + TOP.split(", ")[1]
# These sheets lie in Later.zip, with the prints of the third group (folder after_15_January). The two big zips have no file in common
LATE = "Small_dart_plate.pdf Ribs_for_the_wheels.pdf T0_check_tools.pdf T7_soil.pdf T9_stick.pdf MOTOR_LEAD.pdf BLACK_DRYING.pdf WINCH_EVENING.pdf".split()
def content(P):
    """what lies in Print_these_next.zip: (name in the zip, file on the disk, does it also lie in the small zip). First come the first pages, each in its own zip"""
    return [q for q in everything(P) if not is_late(q[0])]
def is_late(a): return a.startswith(LATER) or a.startswith("sheets/") and a[7:] in LATE
def everything(P):
    """THE list, of both big zips"""
    return [(p["file"] if not p["folder"] else os.path.join(p["folder"], p["file"]), file(p), group(p) == 0) for p in P] + [("sheets/" + n, f"{OUT}/sheets/{n}", n in SMALL) for n, _ in SHEETS] + [(n, f, False) for n, f in spares()] + [("drill_for_the_hand_test/HAND_TEST_one_drill_PLA.3mf", os.path.join(ROOT, N + "drill_bite/print/HAND_TEST_one_drill_PLA.3mf"), False)]
def spares():
    """the folder spare_dart_pieces: made by spares/make.py, one page and the ready files, not in the order list"""
    d = os.path.join(H, "spares"); return [("spare_dart_pieces/00_THIS_BROKE.pdf", d + "/SPARE_PIECES.pdf")] + [("spare_dart_pieces/" + q["file"], f"{d}/ready/{q['file']}") for q in json.load(open(d + "/spares.json"))["files"]]
TAG = "1a 2 3 1b 5 12 13c 13d 13a 13b 13e 6 7 8 10 9 11a 11b 14".split()          # the numbers are older than the order: names that may be printed already never change
assert len(TAG) == len(L)
def name(t, k): return ("0" + t if len(t.rstrip("abcde")) == 1 else t) + f"_{k}.3mf"
def pieces(src): f, _, q = src.partition("#"); return [p for p in R.read(os.path.join(ROOT, f)) if not q or p[0] in q.split(",")]
def file(p): return os.path.join(OUT, p["folder"], p["file"])
def opened(f):
    """the real program opens the file as it is, no setting given, and slices it. A copy, because it sees only its work folder"""
    r = A.cut(f); assert not r.get("stopped"), (f, r["stopped"]); assert r["settings_from"] == "file", (f, "has no settings inside"); return r

def long(m): return f"{m} minutes" + (f" ({m // 60} h {m % 60:02d})" if m >= 100 else "")
def tight(b):
    """the picture without its empty margin"""
    import io; from PIL import Image; i = Image.open(io.BytesIO(b)).convert("RGBA"); w = Image.new("RGB", i.size, "white"); w.paste(i, mask=i.split()[3]); a = np.asarray(w).astype(int); m = (np.abs(a - a[0, 0]).sum(2) > 12); y, x = np.where(m.any(1))[0], np.where(m.any(0))[0]; o = io.BytesIO(); w.crop((x[0], y[0], x[-1] + 1, y[-1] + 1)).save(o, "PNG"); return o.getvalue()
def group(p): return 0 if not p["folder"] else 1 if p["folder"].startswith("wait") else 2
def rows(P):
    """one table row for each print, by group; the picture goes into p as well"""
    c = ["", "", ""]; T = {p["tag"]: p for p in P}; both = f'{(T["1a"]["minutes"] + T["1b"]["minutes"]) / 60:.1f} hours, {T["1a"]["grams"] + T["1b"]["grams"]:.0f} g'
    for p, l in zip(P, L):
        parts = R.read(file(p)); lo, hi = np.min([v.min(0) for _, v, _ in parts], 0), np.max([v.max(0) for _, v, _ in parts], 0); s = p["settings"]; pl = p["plastic"]
        k = min(1.9, 215 / max(hi[0] - lo[0], hi[1] - lo[1], (hi[2] - lo[2]) * 1.5)); q = [(n, (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0]) * k + [128, 128, 0], t) for n, v, t in parts]
        im = (R.picture(q, {"PLA": "#5f8fc4", "TPU": "#d79a2b", "PPA-CF": "#5d646c"}[pl], 440)["Metadata/plate_1.png"]); p["picture"] = im = base64.b64encode(tight(im)).decode()
        w = l[3].format(n=WORD[p["parts"]]); w = p["title"] = w[0].upper() + w[1:]; when = l[4].format(bearing=10)
        c[group(p)] += f'<tr><td class=i><img src="data:image/png;base64,{im}"></td><td class=a><b>{p["tag"]}. {w}</b><br>{long(p["minutes"])}, {p["grams"]:.0f} g, {dict(PLA="PLA", TPU="soft TPU").get(pl, "black PPA-CF")}<br><span class=f>{p["file"]}</span></td><td>{f"<b>{when}.</b> " if when else ""}{l[5].format(both=both)}</td><td>{l[6]}</td></tr>'
    return c
# The times in WRONG were read out of the program's own slices of 1a and 1b (Z heights and remaining minutes), the rescue times by slicing the pieces alone.
# Piece after piece (print_sequence "by object") was tried on the whole plate: Bambu Studio refuses, eight of the nine are taller than the 32.8 mm under the head's rod.
WRONG_FOR = "a3d69fe91d35854eb562766705c3c7f3fc8e8144f57c3d54a49007a06cc42838"
WRONG = f"""<h1>If a print goes wrong</h1><p class=t style="border:1.5pt solid #000;padding:1mm 2mm"><b>{R.RULE.replace("Big prints start at 7 in the morning.", "Over 4 hours: start at 7 in the morning.")}</b> Look after 20 minutes, after 1 hour, then every hour. Nothing near the printer that burns, and it does not stand in the way out. 01a may start until 7 in the evening.</p><p class=t>Written for the first file, 01a, which ends after 2 h 52. Let the plate cool before you take pieces off. <b>How it should look</b> after 20 minutes, after 1 hour and at the end: What_it_should_look_like in the folder sheets. <b>The very first layer:</b> its last page.</p>
<table><tr><th>What</th><th>After 20 minutes: pieces 7 mm high</th><th>After 1 hour: pieces 3 cm high</th><th>At the end: 10 cm high</th></tr>
<tr><td><b>The rim lifts</b></td><td>An edge curls up. Stop, wash the plate with dish soap, dry it, start again.</td><td>The piece stands firm? Let it run. It wobbles? Skip it.</td><td>A foot that is a little bent is fine. The stick must be straight.</td></tr>
<tr><td><b>A stick falls over</b></td><td>Stop, wash the plate, start again.</td><td>One piece is gone or lies beside its place. The middle stick is the likeliest. Skip it.</td><td>The others are good. Print the missing one alone.</td></tr>
<tr><td><b>Spaghetti</b>, loose threads in the air</td><td>Stop, clean the plate, start again.</td><td>Pause, wait until the head stands still, away from the threads. Tweezers only, fingers never: <b>the nozzle is very hot</b>. You cannot reach it like that? Stop. Skip the piece they come from. All pieces? Stop.</td><td>Pieces without threads are good.</td></tr>
<tr><td><b>A step sideways</b>, in all pieces at the same height</td><td>Stop, start again.</td><td>Stop, start again. Nothing is whole yet.</td><td>Do not pull a stick or screw with a step: it is weak there. Print it again.</td></tr>
<tr><td><b>A point snaps</b> when the rim comes off</td><td></td><td></td><td>Glasses on. Hold the thick end, never the thread. Cut the rim off in small bits, do not twist. Only the tip gone? File it sharp and write it down. Broken in the thread? Print that one again.</td></tr></table>
<p class=t><b>Skip</b> means: stop one piece, the others go on. Look for "Skip Objects" on the printer's screen or in the phone app. We could not check it on your printer. Not there? Pause and ask in the chat.</p>
<p class=t><b>Over 30 degrees, front door open, and the printer pauses?</b> It watches its door. Look for "Open Door Detection" in its settings. We could not check it on your printer.</p>
<p class=t><b>The roll is empty in the middle?</b> The printer should pause. Put in a roll of the same kind and go on, within about 10 minutes (a guess). The white card and things to look at are fine like that. <b>Whatever you pull, turn, hammer or lean on: print it again.</b> The seam is a weak place, how weak we do not know. Black plastic: never go on, only the fit test may.</p>
<p class=t><b>Print only what is missing:</b> open the file again, click each piece you do not need, press Delete, slice. One piece of 01a takes 1 h to 1 h 20. All three are ready only in the last minutes: a print that stops before leaves nothing whole.</p>
<p class=t><b>File 01b, six pieces:</b> the same signs. The dart's drill and the thin stick fall most easily. Stopped early? The small plate is whole after 45 minutes, the flat plough after 2 hours, the other four in the last ten minutes. The first garden day does not need any of them.</p>
<p class=t><b>The other files:</b> the same five signs. Up to 90 minutes: just print it again. Longer: print the failed piece alone. Fine hairs on the soft plastic are normal.</p>
<p class=t><b>A piece of the plastic dart broke?</b> Look in the folder <b>spare_dart_pieces</b>, at 00_THIS_BROKE first: most breaks need no new print.</p>
<h1 style="margin-top:3mm">The same print failed twice?</h1><p class=t>First print only the missing piece. That fails too? Photo into the chat. These you may leave out. The wood is our judgement, nobody has tried it.</p>
<table><tr><th>Missing</th><th>What you lose</th><th>What does the job instead</th></tr>
<tr><td><b>01a, middle stick</b></td><td>Not the main question (does the screw hold as much as the thick stick?). Only the second one: does the core alone hold?</td><td>A straight round rod of wood, <b>18 mm</b> thick, not more than 1 mm off. 10 cm long, the lowest 2 cm pointed, a line 8 cm from the tip, a small groove for the cord just above it. An adult helps with the saw. Stop at 15 kg here too. Write "wood" on the form.</td></tr>
<tr><td><b>01a, thick stick</b></td><td>The main question.</td><td>The same, <b>25 mm</b> thick: some broom handles. Measure first. A branch is too crooked.</td></tr>
<tr><td><b>01a, long screw</b></td><td>The garden test. Without it there is nothing to compare.</td><td>Nothing. A bought screw is thinner and would lose for that reason alone.</td></tr>
<tr><td><b>01a, second time</b></td><td>Your spares: one crack ends the garden day.</td><td>Nothing. You may go. One crack ends the day.</td></tr>
<tr><td><b>02, screw and key</b></td><td>One free hour. Nothing you hand in waits for it.</td><td>Nothing. Do it later.</td></tr>
<tr><td><b>03, white card</b></td><td>Nothing.</td><td>White_card_on_paper in the folder sheets. Print it at 100 percent. The line on it must be 100 mm long. It is not? Print it again, "fit to page" off.</td></tr></table>"""
def hours(P):
    """group 1 with the second set of 01a"""
    now = [p for p in P if group(p) == 0]; return (sum(p["minutes"] for p in now) + P[0]["minutes"]) / 60, sum(p["grams"] for p in now) + P[0]["grams"]
ONE = 'body{font-size:9.2pt;line-height:1.13}h1{font-size:15pt}.t{font-size:9.2pt;margin:.8mm 0 .8mm}h2{font-size:11pt;margin-top:1.3mm}h2 span{font-weight:normal;font-size:9pt}table{border-collapse:collapse;width:100%;table-layout:fixed;margin-top:.5mm}td{border-top:.6pt solid #000;padding:.4mm 1.2mm;vertical-align:middle}.i{width:15mm;padding:0}.i img{max-width:14.5mm;max-height:13mm;display:block;margin:auto}.a{width:60mm;font-size:9.5pt}.f{font:7pt "Liberation Mono",monospace}.first td{font-size:9pt}.first .a{font-size:9.4pt}.first .i img{max-height:13mm}'
def pages(P):
    """page 1 in the shape of a phone: the prints by day, nothing on it that must wait. Then one sheet with all prints of this zip in two groups, one page about failed prints, and the page of Later.zip"""
    c = rows(P); T = {p["tag"]: p for p in P}; a = P[0]; h = '<!DOCTYPE html><meta charset=utf-8><title>Print these next</title><style>*{box-sizing:border-box;margin:0}body{font-family:"Liberation Sans",Arial;color:#000}'; H1, G1 = hours(P)
    hm = lambda p: f"{p['minutes']} minutes" if p["minutes"] < 100 else f"{p['minutes'] // 60} h {p['minutes'] % 60:02d}"; TOY = "sand day fixed, no toy or pram with four wheels"
    line = lambda t, when, why: f'<tr><td><i></i><td><b class=f>{T[t]["file"]}</b><br><b>{when},</b> {hm(T[t])}{". Only if: " + why if why else ""}</tr>'
    phone = h + f'''@page{{size:100mm 214mm;margin:4mm 6mm 3mm}}h1{{font-size:18pt;line-height:1.1;margin:1.2mm 0}}p{{font-size:10pt;line-height:1.12;margin-top:1.2mm}}.f{{font:bold 9.6pt "Liberation Mono",monospace}}.s{{border-top:1pt solid #000;padding-top:1.6mm}}.n{{border-collapse:collapse;width:100%;margin-top:1.4mm}}.n td{{border-top:.6pt solid #888;padding:.9mm 0;font-size:9.6pt;line-height:1.14;vertical-align:top}}.n th{{text-align:left;font-size:11pt;background:#e6e6e6;padding:.8mm 1mm}}.n td:first-child{{width:7mm}}.n i{{display:inline-block;width:4.4mm;height:4.4mm;border:1.2pt solid #000}}</style>
<p style="font-size:9pt;margin:0">Made {MADE}. An older folder? Into the bin. What must wait is not in here: it lies in Later.zip.</p><h1>Which print is next?</h1>
<p><b>Go down from the top. The first line that fits you and has no tick: print that one.</b> Then tick it.</p>
<table class=n>{line("1a", "Ready by Sunday 27 December", "")}{line("2", "After it", "")}{line("1a", "Once more: your spares", "")}{line("3", "White roll", "")}{line("13c", "Tuesday 29", "you get to dry sand in January")}
<tr><th colspan=2>You hand in for Conrad too</th></tr>{line("12", "Tuesday 29", "the drill test said HALF or NO. (HALF, and your hand did it: 05 before it)")}{line("13a", "Thursday 7 January", TOY)}{line("13b", "Friday 8, at 7 am", "13a is ready")}
<tr><th colspan=2>Only Diamond: never 05 or 12</th></tr>{line("13a", "Tuesday 29", TOY)}{line("13b", "Wednesday 30, at 7 am", "13a is ready")}{line("13d", "4 to 7 January, at 7 am", "page 9 of the thin folder says print")}</table>
<p>From 13c on they lie in the folder <b>wait</b>. <b>No line left? Print nothing, that is right.</b> 01b: only for a third garden day. How to print: page 2. Trouble: page 3.</p>
<p class=s><b>{R.RULE.replace("Big prints start at 7 in the morning.", "Over 4 hours: start at 7 in the morning. All others: before 7 in the evening.")}</b></p>'''
    A4 = h + '''@page{size:A4;margin:7mm 8mm 6mm}body{font-size:8.4pt;line-height:1.25}h1{font-size:16pt}.t{font-size:9pt;margin:1mm 0 2mm}</style>'''
    one = f'''<style>{ONE}</style>
<h1>Print these next</h1><p class=t>In this order. Drag a file into Bambu Studio, choose <b>Open as project</b>, change nothing, slice, print. Every setting is inside, no supports. Main nozzle: the left one. Which roll? The file cannot know: read the label. <b>Time or grams more than a quarter off? Stop, send a photo.</b> The PLA label says Bambu PLA Basic? Choose that: up to a third less time is then right. All sheets named here are in the folder <b>sheets</b>. Times are calculated, nothing here has been printed yet. A piece of the plastic dart broke? Folder <b>spare_dart_pieces</b>. Over 30 degrees in the room: front door open, top glass off.</p><p class=t><b>Enough on the roll?</b> Weigh it with its spool, take off an empty spool of the same kind (none? 300 g, a careful guess). Less left than the grams of the print plus 100? Take a fuller roll.</p>
<h2>1. The first two weeks: {H1:.1f} hours, {G1:.0f} g, with 1a twice</h2><table class=first>{c[0]}</table>
<h2>2. Only after a result <span>(folder wait). Bold: the result that opens the print. No such result? Do not print it.</span></h2><p class=t><b>Door</b> = what your drill test said: YES, HALF or NO. <b>Only Diamond</b> = you hand in for Diamond, not for Conrad.</p><table>{c[1]}</table>'''
    later = f'''<style>{ONE}</style><h1>Later: nothing in here before 15 January</h1><p class=t><b>Why?</b> Nothing here helps before you hand in. <b>10, 9, 11a and 11b are pieces of the launcher: the letter to the police says that no piece of it is printed, so they wait for a yes from the police.</b> The black roll must dry a whole day first. Do not open this folder before 15 January.</p><p class=t>In this order. The bold words say what must have happened before. How to print, and what to do when a print fails: pages 2 and 3 of the other folder, Print these next. All sheets named here are in the folder <b>sheets</b>. Soft TPU: roll outside, not the AMS. There is no number 4 any more.</p>
<table>{c[2]}</table>'''
    assert P[0]["source_sha256"] == WRONG_FOR, "the garden plate has changed: slice it, look at every time in WRONG again, then set WRONG_FOR to its new sha256"
    X = "<style>table{border-collapse:collapse;width:100%;margin:1mm 0 2mm}td,th{border:.6pt solid #000;padding:.8mm 1.3mm;text-align:left;vertical-align:top;font-size:8.4pt}th{background:#eee}td:first-child{width:27mm}</style>"
    return [phone, A4 + one, A4 + X + WRONG, A4 + later]

def make():
    old = {}
    if os.path.isdir(OUT):                       # throw away only what this program made: files named in its own list
        for p in json.load(open(OUT + "/list.json"))["plates"] if os.path.exists(OUT + "/list.json") else []:
            if os.path.exists(file(p)): old[p["file"]] = (sign(file(p)), open(file(p), "rb").read()); os.remove(file(p))
    P = []
    for i, (k, folder, src, *_, put) in enumerate(L, 1):
        src_file = os.path.join(ROOT, src.split("#")[0]); p = dict(nr=i, tag=TAG[i - 1], file=name(TAG[i - 1], k), folder=folder, source=src, source_sha256=sha(src_file)); os.makedirs(os.path.join(OUT, folder), exist_ok=True)
        if "#" in src: assert len(pieces(src)) == src.count(",") + 1, src; R.write(file(p), pieces(src), R.Job(p["file"], "PLA"))          # the settings follow in the next line
        else: shutil.copyfile(src_file, file(p))
        if put and ("#" in src or A.inside(file(p)) is None or put.get("again")): add(file(p), **{a: b for a, b in put.items() if a != "again"})          # a source that has its own settings by now is left as it is
        if k in BRIM: wider(file(p), *BRIM[k])
        if p["file"] in old and old[p["file"]][0] == sign(file(p)): open(file(p), "wb").write(old[p["file"]][1])          # the program gives new random ID numbers every time: nothing else new, then the old file stays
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
        subprocess.run(["pdfunite", *[f"{d}/{i}.pdf" for i in range(3)], f"{OUT}/{PAGE}"], check=True); LATER_STAYS or shutil.copyfile(d + "/3.pdf", f"{OUT}/{PAGE_LATER}"); subprocess.run(["pdfunite", f"{OUT}/{PAGE}", d + "/3.pdf", H + "/PRINT_THESE_NEXT.pdf"], check=True)          # the last one: all prints on one paper, for the phone page and the project
    os.makedirs(OUT + "/sheets", exist_ok=True); [os.remove(f"{OUT}/sheets/{f}") for f in os.listdir(OUT + "/sheets") if f not in dict(SHEETS)]; [shutil.copyfile(os.path.join(ROOT, f), f"{OUT}/sheets/{n}") for n, f in SHEETS]
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w", encoding="utf-8").write(FW.first([p for p in P if group(p) == 0], MADE, R.RULE.replace(" Big prints start at 7 in the morning.", ""))); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={H}/FIRST_WEEK.pdf", d + "/a.html"], check=True, capture_output=True); assert FW.pages(H + "/FIRST_WEEK.pdf") == 1, "the page of the small zip runs over"
    for z_, top, name_, one, L_ in ((ZIP, TOP, PAGE, f"{OUT}/{PAGE}", content(P)), (ZIP_SMALL, TOP_SMALL, PAGE, H + "/FIRST_WEEK.pdf", [q for q in content(P) if q[2]]), (ZIP_LATER, TOP_LATER, PAGE_LATER, f"{OUT}/{PAGE_LATER}", [q for q in everything(P) if is_late(q[0])])):
        if z_ == ZIP_LATER and LATER_STAYS: continue
        with zipfile.ZipFile(z_, "w", zipfile.ZIP_DEFLATED) as z:
            for a, f in [(name_, one)] + [(a, f) for a, f, _ in L_]: z.writestr(zipfile.ZipInfo(top + a, (2026, 12, 24, 0, 0, 0)), open(f, "rb").read(), zipfile.ZIP_DEFLATED)

def said():
    """minutes and grams of every plate as the page says them, read out of the PDF"""
    t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-raw", H + "/PRINT_THESE_NEXT.pdf", "-"], capture_output=True, text=True, check=True).stdout)
    return {n: (int(m), int(g)) for n, m, g in re.findall(r"(?<![\d.])(\d{1,2}[a-e]?)\. [A-Z][^.]*?(?:\. [A-Z][^.]*?)? (\d+) minutes(?: \(\d+ h \d\d\))?, (\d+) g,", t)}

def inside_faults(p):
    """opened from the other side: what a slicer would find in the finished file. Returns (faults, size of the whole plate in mm)"""
    import trimesh
    s = json.loads(zipfile.ZipFile(file(p)).read("Metadata/project_settings.config")); bad = []; q = R.read(file(p)); v = np.concatenate([v for _, v, _ in q])
    for n, a, t in q:
        m = trimesh.Trimesh(a, t, process=True)
        if not m.is_watertight or m.volume <= 0: bad.append(n + ": not closed")
        if sum(b.volume > 0 for b in m.split(only_watertight=False)) != 1:          # a closed hollow inside, as in the rod of 05, has a volume below 0: that is meant
            bad.append(n + ": more than one body in one part")
        if abs(a[:, 2].min()) > .02: bad.append(n + ": does not stand on the bed")
    if v[:, :2].min() < 0 or v[:, :2].max() > R.BED: bad.append("outside the bed")
    if "X2D" not in s["printer_settings_id"] or s["curr_bed_type"] != R.PLATE: bad.append("another printer or bed plate")
    if len(s["filament_settings_id"]) != 1 or s["filament_type"][0] != p["plastic"]: bad.append(f"plastic {s['filament_type']}")
    if s["enable_support"] != "0": bad.append("support is on")
    return [f"{p['file']}: {b}" for b in bad], [round(float(x), 1) for x in np.ptp(v, axis=0)]

def quick():
    """without the real program: folder, list, page and zip belong together, nothing is older than its source. Returns the faults"""
    P = json.load(open(OUT + "/list.json"))["plates"]; S = said(); bad = []
    if sorted(S) != sorted(TAG): bad.append(f"the page names plates {sorted(S)}")
    drawn = {q["tag"]: q["sha256"] for q in json.load(open(H + "/look/look.json"))}; bad += [p["file"] + ": the pictures of look/ are older, run look/make.py, then page" for p in P if p["tag"] in drawn and drawn[p["tag"]] != p["sha256"]]
    if json.load(open(H + "/first_week/sources.json")) != FW.sources(): bad.append("a paper behind Drill_test or Garden_pull has changed: run first_week/first_week.py, then page")
    with zipfile.ZipFile(ZIP) as z, zipfile.ZipFile(ZIP_SMALL) as y, zipfile.ZipFile(ZIP_LATER) as l:
        for q, top, pg, L_ in ((z, TOP, PAGE, content(P)), (l, TOP_LATER, PAGE_LATER, [q for q in everything(P) if is_late(q[0])])):
            if sorted(q.namelist()) != sorted([top + pg] + [top + a for a, _, _ in L_]): bad.append(f"{top} has other files than the list")
        read = lambda a: l.read(TOP_LATER + a) if is_late(a) else z.read(TOP + a)
        want = {a: f for a, f, s in content(P) if s}; got = {n[len(TOP_SMALL):] for n in y.namelist()}
        if got != set(want) | {PAGE}: bad.append(f"the small zip has other files: {sorted(got ^ (set(want) | {PAGE}))}")
        bad += [a + ": not the same in both zips" for a in want if a in got and not y.read(TOP_SMALL + a) == z.read(TOP + a) == open(want[a], "rb").read()]
        for n, q in spares():
            if z.read(TOP + n) != open(q, "rb").read(): bad.append(n + ": the spare piece has changed, run page again")
        for n, q in SHEETS:
            if LATER_STAYS and is_late("sheets/" + n): continue          # Later.zip keeps the sheet of its day. T0_check_tools has a newer text since then
            if read("sheets/" + n) != open(os.path.join(ROOT, q), "rb").read(): bad.append(n + ": the sheet has changed, run make again")
        for p in P:
            f = file(p); src = os.path.join(ROOT, p["source"].split("#")[0])
            if sha(f) != p["sha256"] or read(os.path.join(p["folder"], p["file"])) != open(f, "rb").read(): bad.append(p["file"] + ": changed after it was made")
            if os.path.exists(src) and sha(src) != p["source_sha256"]: bad.append(p["file"] + ": its source has changed, run make again")
            if A.inside(f) is None or not all(A.inside(f)[k] for k in ("layer_height", "wall_loops", "sparse_infill_density", "brim_type", "filament_settings_id")): bad.append(p["file"] + ": a setting is missing")
            if p["tag"] in S and (abs(S[p["tag"]][0] - p["minutes"]) > .5 or abs(S[p["tag"]][1] - p["grams"]) > .51): bad.append(p["file"] + f": the page says {S[p['tag']]}")
    return bad

def check():
    bad = quick(); [bad.extend(inside_faults(p)[0]) for p in json.load(open(OUT + "/list.json"))["plates"]]; P, S = json.load(open(OUT + "/list.json"))["plates"], said()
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
