"""Makes fix_it.html (one file, works offline), SOURCES.md. python3 build.py [--pics to draw the pictures again]
The questions are in tree_a.py and tree_b.py, the page itself in page.html. Every node names the words of the paper it stands on;
this program looks for them and stops when a paper no longer says so."""
import base64, io, json, os, re, subprocess, sys
from PIL import Image, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path.insert(0, H)
DG = "docs/next_version/dry_ground/DRY_GROUND.md"
F = dict(TF="docs/build/thin/THIN_FOLDER.pdf", OH="docs/next_version/anchor_tests/ONE_HOUR.pdf", PRA="docs/next_version/hand_or_thing/PRESS_AFTER.pdf", SHO="docs/build/dart_one_evening/SHOW_IT.pdf", LGT="docs/build/one_motor/leg_table/LEG_TABLE.pdf", FTS="firmware/dart/power/FIRST_TEN_SECONDS.pdf", KN="docs/build/fix_it/README.md", CN="scripts/copy_note.html", SI="testkit/tests/STORED_INPUT.md", RM="docs/build/today_page/remember.js", SUP="docs/next_version/faster_print/supports/TAKE_THE_SUPPORTS_OFF.pdf", CO="docs/next_version/scoop_tips/COINS.md", DG=DG, PWS="docs/next_version/faster_print/print_these_next/sheets/PULL_WITHOUT_A_SCALE.pdf", MP="docs/next_version/drill_bite/MORE_PUSH.md", SFW="docs/safety/SAFE_THIS_WEEK.md", LK="docs/review/attack_dart11/LOOK_ALIKES.md", HC="firmware/dart/harness_check/HARNESS_CHECK.pdf", HL="firmware/dart/harness_check/harness_check/check_logic.h", FB="firmware/dart/power/FIRST_TEN_MINUTES.pdf", PW="firmware/dart/power/POWER.md", EDGE="docs/next_version/scoop_edge/EDGE.md", WP="docs/review/attack_smart_rover/WEBCAM_PAGE.md",
         FHP="docs/next_version/set_before/machine/FIRST_HOUR.pdf", TY="kedge/pack_v39/print_now/TRY_TODAY_small_plate.pdf", WC="kedge/pack_v39/KEDGE_round11_what_changed.pdf",
         O1="docs/build/one_motor/ONE_MOTOR.pdf", O2="docs/build/one_motor/README.md", PD="docs/next_version/faster_print/doctor/PRINT_DOCTOR.pdf",
         WR="docs/next_version/winch_rescue/WINCH_RESCUE.pdf", WQ="docs/next_version/winch_rescue/README.md", HA="docs/next_version/winch_rescue/HANDS.md", AW="docs/review/attack_winch_rescue/ATTACK_WINCH_RESCUE.md",
         WI="firmware/dart/WIRING.md", BT="firmware/dart/BENCH_TEST.md", FM="firmware/dart/FAILURE_MODES.md", RD="firmware/dart/README.md", API="firmware/dart/API.md", KL="firmware/dart/kedge_dart/kedge_logic.h",
         BW="firmware/base/WIRING.md", BB="firmware/base/BENCH_TEST.md", BC="firmware/base/CALIBRATION.md", BP="firmware/base/PROTOCOL.md", BR="firmware/base/README.md", EB="docs/build/ELECTRONICS_BUILD.md", SH="docs/build/START_HERE.md",
         TS="docs/build/src/13_troubleshooting.md", PR="docs/build/src/04_printing.md", SF="docs/build/src/02_safety.md", CB="docs/safety/BATTERY_CARD.md", CE="docs/safety/EMERGENCY_CARD.md", TH="docs/safety/TEST_DAY_CARD_HAND.md", TM="docs/safety/TEST_DAY_CARD_MOTOR.md",
         JR="jetson/README.md", SL="docs/build/started_late/STARTED_LATE.md", DP="kedge/DART_PULLTEST.md", HG="docs/test_runs/HARD_GROUND.md", ED="firmware/set_before/EVENING_D.pdf", SBR="firmware/set_before/README.md", SG="base/tools/stages.py", LS="git:origin/helper/launcher-fix:docs/next_version/which_ground/SAND_DAY.pdf", LP="git:origin/helper/launcher-fix:docs/next_version/test_days/SAND_DAY_PLAN.md",
         ON="docs/build/dart_one_evening/DART_ONE_EVENING.pdf", RE="docs/build/dart_one_evening/REHEARSAL.md", SE="docs/build/dart_one_evening/SECOND_EVENING.pdf", FH="docs/next_version/set_before/machine/FIRST_HOUR.md", RF="docs/next_version/faster_print/print_these_next/00_READ_THIS_FIRST.pdf",
         GT="docs/next_version/anchor_tests/GARDEN_PULL_TEST.md", EW="testkit/tools/enter_words.js", TR="docs/next_version/test_cart/README.md", HT="docs/next_version/anchor_tests/results/HOW_TO.md", GY="docs/next_version/test_days/GARDEN_DAY.md", SY="docs/next_version/test_days/SAND_DAY_PLAN.md", RH="docs/next_version/test_days/REHEARSAL.md", SS="docs/next_version/which_ground/SAND_DAY.pdf", SM="docs/next_version/which_ground/SAND_DAY.md", WH="docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf", DD="docs/next_version/which_way/DOES_IT_DIG_IN.md", TA="docs/next_version/table_test/TABLE_TEST_SHEET.pdf", TB="docs/next_version/table_test/TABLE_TEST.md", TC="docs/next_version/test_cart/BUILD_SHEET.pdf", DX="docs/next_version/drill_bite/plate/DRILL_ENDS_TEST.pdf", NP="docs/next_version/faster_print/PRINT_THESE_NEXT.pdf", BL="docs/next_version/faster_print/BLACK_PLASTIC.md", SC="docs/safety/SMALL_TESTS_CARD.md", EL="docs/build/ELECTRONICS_BENCH.pdf", OM="docs/report/paper/ONE_MORNING.md", PP="docs/report/paper/PLAN.md", DK="jetson_smart/DESK_PLAN.md", WB="jetson_smart/WEBCAM_ALONE.md", DM="jetson_smart/smart_rover/demo.py", CK="jetson_smart/smart_rover/check.py", MN="jetson_smart/smart_rover/__main__.py", ST="jetson_smart/start.py", BI="docs/next_version/drill_bite/BITE_TEST.md", PY="docs/report/after_the_drill_test/PLAN_YES.md", PA="docs/report/after_the_drill_test/PLAN_HALF.md", PN="docs/report/after_the_drill_test/PLAN_NO.md", L5="base/stages/5_all_together/img/5_all_together.md", GC="kedge/sim_righting/ground_check/REPORT.md", T1="testkit/protocols/T1_drill_bite.md", T2="testkit/protocols/T2_pull_out.md", T3="testkit/protocols/T3_righting.md", T6="testkit/protocols/T6_winch.md",
         P10="kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md", FT="kedge/pack_v39/img/KEDGE_round11_fit_test_sheet.md", WT="kedge/pack_v39/wire_cut_list.csv", DE="base/spec/DECISIONS.md", NU="git:origin/helper/brief:NUMBERS.md",
         B1="base/print_sets/BOOK_1_launcher_by_hand.pdf", B3="base/print_sets/BOOK_3_springs_and_shots.pdf", L3="base/stages/3_winch_by_hand/img/3_winch_by_hand.md", L4="base/stages/4_launcher/img/4_launcher.md", H2="base/print_sets/HOW_TO_BUILD_2_motor_side.pdf", OP="base/print_sets/ready/HOW_TO_OPEN_AND_PRINT.pdf",
         PH="kedge/pack_v37/KEDGE_v37_after_the_print.pdf", R10="kedge/pack_v39/KEDGE_round11_run_sheet.pdf", MS="docs/rover/MOUNTING_SHEET.pdf")
DEEP = 4          # steps from Danger now that are there at once
flat = lambda t: re.sub(r"\s+", "", t.replace("**", "").replace("\ufb01", "fi").replace("\ufb02", "fl").replace("\u2019", "'"))
_c = {}
def load(k):
    """[(place, text without spaces and line breaks)] of one paper, joined, with the place of every letter"""
    if k in _c: return _c[k]
    f = F[k]; L = []
    if f.startswith("git:"): L = [[(f"line {i}", l) for i, l in enumerate(subprocess.run(["git", "-C", R, "show", f[4:]], capture_output=True, text=True, check=True).stdout.split("\n"), 1)]]
    elif f.endswith(".pdf"):
        for a in ([], ["-layout"], ["-raw"]):
            pg = subprocess.run(["pdftotext", *a, f"{R}/{f}", "-"], capture_output=True, text=True, check=True).stdout.split("\f")
            L.append([(f"page {i}", t) for i, t in enumerate(pg, 1)])
    else: L = [[(f"line {i}", l) for i, l in enumerate(open(f"{R}/{f}", encoding="utf-8").read().split("\n"), 1)]]
    o = []
    for V in L:
        s, at = "", []
        for p, t in V: t = flat(t); s += t; at.append((len(s), p))
        o.append((s, at))
    _c[k] = o; return o
def find(k, q):
    w = flat(q)
    for s, at in load(k):
        i = s.find(w)
        if i >= 0: return next(p for e, p in at if e > i)
    return None

WIDE, QUAL = 540, 28          # a phone shows a picture 340 to 390 wide. Big enough for the small words in the pictures: looked at one by one
DRAWN = json.load(open(H + "/boards.svg.json", encoding="utf-8"))          # made by make_pics.js: every board once, and the pins of each picture. 62 pictures in 80 kB, sharp at every size
def pic(n):
    if n in DRAWN["p"]:
        d = DRAWN["p"][n]
        return [d, 330, 184] if isinstance(d, str) else [d, sum(q[1] for q in d) + 6 * (len(d) - 1), max(q[2] for q in d)]
    p = next((f"{H}/pics/{n}.{e}" for e in ("jpg", "png") if os.path.exists(f"{H}/pics/{n}.{e}")), None)
    if not p: raise SystemExit("no picture: " + n)
    m = Image.open(p).convert("RGB"); bb = ImageChops.difference(m, Image.new("RGB", m.size, "white")).point(lambda v: 255 if v > 12 else 0).getbbox()
    if bb: m = m.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(m.width, bb[2] + 8), min(m.height, bb[3] + 8)))
    b = io.BytesIO()
    m.thumbnail((WIDE, WIDE), Image.LANCZOS); m.save(b, "WEBP", quality=QUAL, method=6); t = "webp"         # a third smaller than JPEG and PNG; the today page uses it too
    return [f"data:image/{t};base64," + base64.b64encode(b.getvalue()).decode(), m.width, m.height]

sys.path.insert(0, R + "/jetson")
from grappstar.comms import console_words                       # the same words that the rover computer's console takes
def send(n):
    """the launcher's commands on this page, as the console takes them and as the Arduino Serial Monitor takes them"""
    o = []
    for c in re.findall(r"<code>([^<]+)</code>", " ".join([n.get("q", ""), *n.get("look", []), *n.get("do", [])])):
        if c.split()[0] not in console_words.COMMANDS or c.startswith("{"): continue
        if c == "fire": c = "fire 123456"
        d = json.dumps({"id": 1, **console_words.parse(c)}, separators=(",", ":"))
        if [c, d] not in o: o.append([c, d])
    return o

def faults(N, FA):
    """the list for the search box. w: other words people use. d: under Danger now. via: the red page that has to be read first"""
    from find_words import WORDS
    red = {n["go"]: i for i, n in N.items() if n["k"] == "s"}          # menu or page -> the red page in front of it
    menu = {(x["t"], x["go"]): i for i, n in N.items() if n["k"] == "m" for x in n["items"]}
    o = []
    for a, g, m in FA:
        f = dict(t=a, go=g, m=m); i = menu[a, g]
        if (a, g) in WORDS or g in WORDS: f["w"] = WORDS.get((a, g), []) + WORDS.get(g, [])
        if i == "danger": f["d"] = 1
        if N[g].get("risk") and N[g]["k"] != "s": f["via"] = red[i]
        o.append(f)
    bad = [k for k in WORDS if (k if isinstance(k, str) else k[1]) not in {g for _, g, _ in FA}]
    if bad: raise SystemExit(f"find_words.py: no fault leads to {bad}")
    return o

def same():
    """word -> the numbers of its groups, words cut as in the page (stem)"""
    from find_words import SAME
    return [l.split() for l in SAME.strip().split("\n")]

def main():
    if "--pics" in sys.argv: subprocess.run([sys.executable, H + "/make_pics.py"], check=True); subprocess.run(["node", H + "/make_pics.js"], check=True)
    import tree_m; N, FA = tree_m.N, tree_m.FAULTS
    bad, src = [], {}
    for i, n in N.items():
        if n["k"] == "m": continue
        if n["k"] != "s" and send(n): n["send"] = send(n)          # never on a red page
        S = n.pop("src", []); o = []
        if not S: bad.append(f"{i}: no source")
        for k, q in S:
            if k == "ANY": k, q = next((x for x in q if find(*x)), q[0])      # a sheet that is just being changed: old or new words
            p = find(k, q)
            if not p: bad.append(f"{i}: {F[k]} does not say: {q}")
            else: o.append((k, p, q))
        src[i] = o
    if bad: raise SystemExit("\n".join(bad) + f"\n{len(bad)} sources are wrong")
    used = sorted({n["pic"] for n in N.values() if n.get("pic")} | {x["pic"] for n in N.values() for x in n.get("items", []) if x["pic"]})
    P = {k: pic(k) for k in used}; P["*"] = dict(css=DRAWN["css"], v=DRAWN["v"])
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    size = {k: v[1:] for k, v in P.items() if k != "*"}; first, q = {"danger": 0}, ["danger"]          # the start page and the danger pages, a few steps deep: they stand in front of everything else
    while q:
        i = q.pop(0); n = N[i]
        for g in [x["go"] for x in n["items"]] if n["k"] == "m" else [n[a] for a in ("yes", "no", "dk", "go", "still") if n.get(a)]:
            if g not in first and first[i] < DEEP: first[g] = first[i] + 1; q.append(g)
    N0 = {i: N[i] for i in ["home", *first]}; z = {n.get("pic") for n in N0.values()} | {x["pic"] for n in N0.values() for x in n.get("items", [])}
    note = H + "/../../../scripts/copy_note.html"         # the sentence that all phone pages share
    if os.path.exists(note) and open(note, encoding="utf-8").read().strip() not in open(H + "/page.html", encoding="utf-8").read(): raise SystemExit("page.html: take the sentence of scripts/copy_note.html again")
    t = open(H + "/page.html", encoding="utf-8").read().replace("/*FIRST*/", js(dict(start="home", danger="danger", size={k: size[k] for k in sorted(z - {None})}, nodes=N0))).replace("/*TREE*/", js(dict(start="home", danger="danger", faults=faults(N, FA), same=same(), size=size, nodes=N))).replace("/*PICS*/", js(P))
    open(H + "/fix_it.html", "w", encoding="utf-8").write(t)
    # which questions belong to which fault: the first menu entry that leads there
    kind = dict(q="Question", s="Red page", e="Answer"); M = ["# Where every answer comes from", "",
        "Made by `build.py`: it looks for the quoted words in the paper and stops when they are gone. Line = line of the text file, page = page of the sheet.", "",
        f"{len(N)} pages: {sum(n['k'] == 'm' for n in N.values())} choices, {sum(n['k'] == 'q' for n in N.values())} questions, {sum(n['k'] == 's' for n in N.values())} red pages, {sum(n['k'] == 'e' for n in N.values())} answers. {len(FA)} fault buttons.", "",
        "All numbers in these papers are CALCULATED or taken from data sheets unless the paper says measured. Nothing here has been tried on a finished machine.", ""]
    M += ["## Our own words, not from a paper", "", "Said on the page, but in no paper of this project (general workshop knowledge, please check them once):", "",
          "- Meter ranges (20 volts, 200, 2000, 20 k, 200 k): the smallest range above the expected value.", "- Washing the printer's plate with water and dish soap. The papers only say: wash the plate.",
          "- Test a USB cable with a phone: does the computer show its files?", "- The three bank cards (3 x 0.76 mm = 2.3 mm) for the 2 mm rule.", "- On many chargers red means charging. The page says that our papers do not know this charger's lights.",
          "- Curly quotes come from phones and text programs.", "- Small tests: hold the rim cutting knife away from the hand; let a piece get cold first; look for a HOLD button; write both numbers when two people disagree; a scale that ends early sets the stop number; nothing else may move in the webcam's picture (no hands, no cat).", "- Water hard ground and wait an hour.", "- The pencil test for hard ground.", "- 15 kg are 33 lb, 2 litres of water show about 4.4 lb (1 lb = 0.4536 kg). Many scales have a button for the unit.", "- How a zip is opened on Windows, Mac and phone.", "- The sentence for a neighbour.", "- A white page: wait, load again, another browser. Never clear the browser's data.", "- Bend the battery spring a little longer when it does not press.", "- The second voltage converter may replace the first one after it is set to 5.04 volts.", "- Watch or keep cells outside for an hour after a wrong charge or when they warm up without a reason.", ""]
    M += ["## The faults", "", "| Fault | First page |", "|---|---|"] + [f"| {a} ({m}) | `{g}` |" for a, g, m in FA] + ["", "## Page by page", "", "| Page | What it says | Source | Words in the source |", "|---|---|---|---|"]
    cell = lambda t: re.sub(r"<[^>]+>", "", t).replace("|", "\\|")
    for i, S in src.items():
        n = N[i]
        for j, (k, p, q) in enumerate(S): M.append(f"| {'`' + i + '`' if not j else ''} | {kind[n['k']] + ': ' + cell(n.get('q') or n['t']) if not j else ''} | {F[k].replace('git:origin/helper/brief:', 'branch helper/brief: ')}{':' + p[5:] if p.startswith('line') else ' ' + p} | {cell(q)} |")
    open(H + "/SOURCES.md", "w", encoding="utf-8").write("\n".join(M) + "\n")
    print(f"{len(N)} pages, {len(FA)} faults, {len(used)} pictures, {sum(len(s) for s in src.values())} sources, {os.path.getsize(H + '/fix_it.html') / 1e6:.2f} MB")
if __name__ == "__main__": main()
