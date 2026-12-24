#!/usr/bin/env python3
"""25 facts where an old value would hurt somebody or ruin a print: the right value, where it stands, and how an old one looks.

    python3 docs/safety/facts_25.py            reads everything (about two minutes) and writes THE_25_FACTS.md
    python3 -m pytest -q docs/build/test_25_facts.py      the same reading, stops at a new old value

Read: every text, program, web page and PDF in git, the sheets inside the zips, and the settings inside every print project (3mf).
Not read: words inside photos and drawings (no program here can read them). It compares words, it does not know if a value is wise.
"""
import concurrent.futures as cf
import functools, html, io, json, os, re, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
N, B, S, P = "docs/next_version/", "docs/build/", "docs/safety/", "base/print_sets/"
BLACK, OPEN = N + "faster_print/BLACK_PLASTIC.md", P + "ready/HOW_TO_OPEN_AND_PRINT.pdf"
B1, B3, MOTOR = P + "BOOK_1_launcher_by_hand.pdf", P + "BOOK_3_springs_and_shots.pdf", P + "HOW_TO_BUILD_2_motor_side.pdf"
HAND, TM, CARD, WEEK, PARENT = S + "TEST_DAY_CARD_HAND.pdf", S + "TEST_DAY_CARD_MOTOR.md", S + "SMALL_TESTS_CARD.md", S + "SAFE_THIS_WEEK.pdf", S + "FOR_A_PARENT.pdf"
EB, PULL, THIN = B + "ELECTRONICS_BUILD.md", "kedge/DART_PULLTEST.md", B + "thin/THIN_FOLDER.pdf"
SCOOP, BITE, FORM = N + "one_scoop/TEST_SHEET.pdf", N + "drill_bite/BITE_TEST.pdf", N + "anchor_tests/PULL_FORM.pdf"
C = r" ?(?:°|deg|C\b)"

# name, right value, [(paper, words that must stand there)], how an old value looks (None: no old one is known, only the right words are held)
FACTS = [
    ("Black plastic: drying", "110 to 120 °C, 12 hours, on the printer's bed. Never the kitchen oven", [(BLACK, r"110 to 120 °C"), (OPEN, r"12 h on the heatbed at 110 to 120 °C, not the kitchen oven")],
     rf"(?:PPA|black|filament|spool|roll)[^.|]{{0,80}}\bdr(?:y|ied|ying)\b[^.|]{{0,60}}?\b[678]\d{C}|dried \([678]\d"),
    ("Black plastic: nozzle and bed", "290 and 100 °C (the maker allows 280 to 310 and 100 to 120)", [(BLACK, r"290, 100, 60 °C")], rf"nozzle 290 to 320|about 300 C and 100 C|PPA[^.;|]{{0,40}}nozzle (?:at )?2[0-7]\d{C}"),
    ("Black plastic: which nozzle", "hardened steel, 0.4 mm, never brass", [(BLACK, r"must be hardened steel, 0\.4 mm"), (OPEN, r"only with a hardened nozzle")], None),
    ("Black plastic: first layer", "thin coat of glue stick, door closed", [(BLACK, r"thin coat of glue stick"), (BLACK, r"Door closed"), (OPEN, r"Thin coat of glue stick on the plate")], None),
    ("Black dart: supports", "tree supports from the build plate only, 8 mm brim on frame and leg", [(BLACK, r"tree supports from the build plate only"), (BLACK, r"8 mm brim on frame and leg")], None),
    ("Print projects: heat inside the file", "PLA 220 and 55, soft 240 and 35, clear 255 and 70, black 290 and 100 °C", [], None),
    ("Hot iron for the brass inserts", "about 220 °C in PLA, about 280 °C in black plastic", [(B1, r"Iron at 220 °C"), (B3, r"about 280 °C for the black plastic")], r"\b290 to 300 ?°?C?[^.;|]{0,20}PPA-CF"),
    ("Printed parts and batteries in the heat", "never in a closed car", [(CARD, r"[Nn]othing printed, no battery in a closed car")], None),
    ("Too hot to test", "35 °C or more: not today", [(WEEK, r"35 °C or more: not today")], r"(?:over|above|from) (?:3[6-9]|4\d) ?°C[^.;|]{0,25}(?:not today|no test|go home)"),
    ("Battery swells, hisses, smells, smokes", "do not touch it, everybody out, close the door, 000", [(S + "BATTERY_CARD.md", r"Do not touch it\. Everybody out, close the door, call 000")], None),
    ("Flat battery of the rover, empty", "under 9.0 V at rest: never charge it again", [(EB, r"Under 9\.0 V at rest: do not recharge it")], r"[Uu]nder (?:[678]\.\d|9\.[1-9]) V at rest: do not recharge"),
    ("Dart battery before it is used", "7.4 to 8.4 V. Under 7.4 V: charge first", [(EB, r"must read 7\.4 to 8\.4 V"), (EB, r"under 7\.4 V: charge first")], r"[Uu]nder (?:6\.\d|7\.[0-35-9]) V: charge first"),
    ("Push on a drill in the hand", "never more than 1 kg", [(BITE, r"Never push harder than 1 kg"), (THIN, r"your push 1 kg")], r"never push harder than (?!1 kg)[\d.]+ kg"),
    ("Dart, drills in the ground", "stop at 4 kg, also the strong black one", [("testkit/protocols/T2_pull_out.md", r"4 kg on PLA, 4 kg on the strong dart\. Never more")], r"strong dart gets 8|[1-9]\d* kg on PLA, (?!4 kg)\d+ kg on the strong"),
    ("Winch", "its program stops at 40 N, never over 50 N", [(PULL, r"only its program stops it, at 40 N, never over 50 N")], r"program stops it, at (?!40 N)\d+ N"),
    ("Scoop in the sand", "the one scoop: stop at 7 kg. The smaller one (104 g with its coins): never over 4 kg", [(SCOOP, r"Stop at 7 kg"), (N + "use_the_scoop/USE_THE_SCOOP.pdf", r"Smaller scoop \(104 g with coins\): stop at 2\.5 kg too, never over 4 kg"), (THIN, r"[Ss]coop 7 kg")], r"scoop[^.|;]{0,30}never over (?!7 kg)[\d.]+ kg|smaller scoop \(104 g[^|;]{0,50}never over (?!4 kg)[\d.]+ kg"),
    ("Big garden pieces", "stop at 15 kg", [(FORM, r"stop 15 kg"), (THIN, r"big pieces 15 kg")], r"three big pieces (?!15 kg)[\d.]+ kg"),
    ("Small red screw", "stop at 3 kg", [(CARD, r"[Ss]mall red screw \(10 cm\) \| 3 kg"), (THIN, r"red screw 3 kg")], r"(?:small red|ten centimetre) screw,? (?!3 kg)[\d.]+ kg"),
    ("Behind and beside a tight rope", "3 m to the side, never in line", [(TM, r"Stand 3 m to the side"), (PULL, r"from 3 m to the side"), (S + "SMALL_TESTS_CARD.pdf", r"All others 3 m away")], r"\b[12] m away from the rope"),
    ("Free space in front of the launcher", "20 m long, 10 m wide. Everybody 3 m behind", [(B3, r"20 m long and 10 m wide"), (B3, r"goes back 3 m, behind the launcher"), (TM, r"20 m long, 10 m"), (HAND, r"20 m long, 10")],
     r"zone[^.;|]{0,12}\b15 ?(?:m )?(?:x|by) ?10 ?m|nobody within 1 m beside the rail"),
    ("Glasses", "on everybody before the first spring, and when you pull, hammer, cut, solder", [(B3, r"glasses on, always, for everybody in the room, from the moment the first spring is on"), (WEEK, r"Glasses on when you pull, hammer, cut, clip wire, solder")], None),
    ("Each spring before it is used", "hung with 3 kg it is 36 to 42 cm long. Shorter: nobody draws", [(B3, r"3 kg down slowly[^|]{0,200}36 to 42 cm: go on\. Shorter than 36 cm"), (HAND, r"hung with 3 kg: 36 to 42 cm")], r"hung with (?!3 kg)[\d.]+ kg|3 kg: (?!36 to 42)\d\d to \d\d cm"),
    ("Motor after shots with springs", "rests 30 minutes after 5 shots", [(MOTOR, r"After 5 shots with springs the motor rests 30 minutes")], r"shots? with springs the motor rests (?!30 min)\d+"),
    ("Screws and water", "the small screws are M3 x 8. Dry ground: 30 litres a square metre in three goes", [(B1, r"small screws \(M3 x 8\)"), (MOTOR, r"28 screws M3 x 8"), (N + "dry_ground/DRY_GROUND.md", r"30 litres on each square metre, in three goes of 10")],
     r"small screws \(M3 x (?!8\b)\d+|[Ww]ater[^.|]{0,40}\b10 (?:l|litres) (?:a|on each|per) square"),
    ("Before any spring", "the police have answered in writing", [(B3, r"police have answered in writing and allow it"), (HAND, r"police registry has answered in writing"), (PARENT, r"police have allowed it in writing")], r"no answer (?:from the police )?is a yes"),
]
HEAT = {"PLA": ("220", "55"), "TPU": ("240", "35"), "PETG": ("255", "70"), "PPA-CF": ("290", "100")}

OLD = re.compile(r"^(kedge/(dist_|out|gs/|site/|round\d/|round10|pack_gs|pack_proto|pack_v(2\d|3[0-8])/|runsheet3[0-7]|buildsheet3)|base/(out|site|spec|pack)/|originals/|docs/(LOG|NUMBERS|test_runs/|review/)|knowledge/|review/|render/)")
# tests, lists of old values and the report of an old finding quote them on purpose
QUOTES = re.compile(r"(^|/)test_[^/]*\.py$|^docs/build/machine_numbers\.py$|^docs/safety/(facts_25\.py|THE_25_FACTS\.md|three_rules/)|^scripts/reproduce/|DRY_GROUND|^docs/safety/(HAZARD_ANALYSIS|READER_)|BLACK_PLASTIC")
# known old values in files of other sessions, told on 24 December: (fact, file) -> owner. A repaired one may be taken out of the list
ROPE, ZONE, HOT, DART = FACTS[18][0], FACTS[19][0], FACTS[1][0], FACTS[13][0]
WAIT = {(ROPE, "jetson/README.md"): "rover program", (ROPE, "jetson/grappstar/cli.py"): "rover program", (ROPE, "jetson/grappstar/desk.py"): "rover program", (ROPE, "jetson/grappstar/mission.py"): "rover program",
        (ROPE, "jetson/grappstar/ui/static/index.html"): "rover program", (ROPE, B + "GrappStar_Build_Guide.md"): "follows the rover program", (ROPE, B + "GrappStar_Build_Guide.pdf"): "follows the rover program",
        (HOT, "base/tools/pack.py"): "launcher prints"}


def flat(t):
    t = re.sub(r"[-\d.,eE\[\]\s]{150,}|[A-Za-z0-9+/=]{300,}", " ", t)  # the points of the 3D models, packed files
    return re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", t))


def read(name, b):
    """[(name, words)]: a zip gives one entry for each sheet in it."""
    e = name.rsplit(".", 1)[-1].lower()
    if e == "pdf":
        return [(name, flat(subprocess.run(["pdftotext", "-", "-"], input=b, capture_output=True).stdout.decode("utf-8", "ignore")))]
    if e == "zip":
        if not zipfile.is_zipfile(io.BytesIO(b)):
            return []
        z = zipfile.ZipFile(io.BytesIO(b))
        return [x for n in z.namelist() if n.lower().endswith((".pdf", ".md", ".txt", ".html", ".zip")) for x in read(name + "!" + n, z.read(n))]
    t = b.decode("utf-8", "ignore")
    if e in ("html", "js", "svg"):
        t = html.unescape(re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", " ", t))
        t = re.sub(r"</?(?:b|i|br|small|p|li|span|td|tr|th|strong|em|h\d|div|text|tspan)\b[^<>]{0,200}>", " ", t)
    return [(name, flat(t))]


@functools.lru_cache(None)
def tracked():
    return [f for f in subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n") if f and os.path.exists(os.path.join(ROOT, f))]


@functools.lru_cache(None)
def everything():
    L = [f for f in tracked() if f.lower().endswith((".pdf", ".md", ".txt", ".tex", ".html", ".js", ".svg", ".py", ".ino", ".h", ".zip")) and not re.search(r"\.min\.js|node_modules", f)]
    with cf.ThreadPoolExecutor(8) as x:
        return dict(p for r in x.map(lambda f: read(f, open(os.path.join(ROOT, f), "rb").read()), L) for p in r)


def missing(texts):
    """right values that no longer stand in their own paper"""
    return [(n, f, rx) for n, _, right, _ in FACTS for f, rx in right if not re.search(rx, texts.get(f, ""))]


def old_ones(texts):
    """[(fact, file, words)] of every old value, archives too"""
    o = []
    for n, _, _, rx in FACTS:
        if rx:
            r = re.compile(rx, re.I)
            for f, t in texts.items():
                m = None if QUOTES.search(f) else r.search(t)
                if m:
                    o.append((n, f, t[max(0, m.start() - 40):m.end() + 40]))
    return o


@functools.lru_cache(None)
def projects():
    """{3mf: None (no settings inside) or its settings}"""
    o = {}
    for f in tracked():
        if f.endswith(".3mf"):
            z = zipfile.ZipFile(os.path.join(ROOT, f))
            n = [x for x in z.namelist() if x.endswith("project_settings.config")]
            o[f] = json.loads(z.read(n[0])) if n else None
    return o


def wrong_heat(ps):
    o = []
    for f, c in ps.items():
        if c and not OLD.match(f):
            one = lambda k: (c.get(k) or [""])[0] if isinstance(c.get(k), list) else c.get(k)
            got = one("filament_type"), one("nozzle_temperature"), one("textured_plate_temp")
            if HEAT.get(got[0]) != got[1:]:
                o.append((f, got))
    return o


def table():
    olds, ps = old_ones(everything()), projects()
    bare = [f for f, c in ps.items() if c is None]
    now = [f for f in bare if not OLD.match(f)]
    L = ["# The 25 facts: right value, and where an old one stands", "",
         "Made by [facts_25.py](facts_25.py). It reads the words of every text, program, web page and PDF, the sheets inside the zips and the settings inside the print projects. It cannot read words inside pictures. It finds the old values it was told to look for, not every possible one. "
         "The values themselves come from the papers named, most of them are calculated or from a maker's sheet. Being in this table does not mean tested.", "",
         "| | Fact | Right value | Stands in | An old one, in use | Old folders |", "|---|---|---|---|---|---|"]
    for i, (n, v, right, rx) in enumerate(FACTS, 1):
        live = [f for m, f, _ in olds if m == n and not OLD.match(f)]
        dead = [f for m, f, _ in olds if m == n and OLD.match(f)]
        who = "; ".join(f"`{f}` ({WAIT.get((n, f), 'NEW, nobody told')})" for f in live) or ("none found" if rx else "no old one known")
        if n.startswith("Print projects"):
            bad = wrong_heat(ps); who = "; ".join(f"`{f}`" for f, _ in bad) or "none, %d projects read" % sum(1 for f, c in ps.items() if c and not OLD.match(f))
        L.append(f"| {i} | {n} | {v} | {', '.join(dict.fromkeys(os.path.basename(f) for f, _ in right)) or 'the 3mf files'} | {who} | {len(dead) or ''} |")
    L += ["", "## Old folders that still hold an old value", "", "Nobody should print or test from them. The number in the table is how many files.", ""]
    d = {}
    for n, f, _ in olds:
        if OLD.match(f):
            d.setdefault((n, "/".join(f.split("!")[0].split("/")[:3])), []).append(f)
    L += [f"- {n}: `{k}` ({len(v)})" for (n, k), v in sorted(d.items())]
    L += ["", "## Print projects without any settings", "", f"{len(bare)} print files hold only shapes. They print with whatever was set last. {len(bare) - len(now)} lie in old folders. These do not. This list does not say that a file may be printed now:", ""]
    twin = lambda f: next((x for x, c in ps.items() if c and x != f and os.path.basename(x) == os.path.basename(f) and os.path.dirname(x).startswith(os.path.dirname(f))), None)
    L += [f"- `{f[:-4]}`" + (f": same name, with settings: `{twin(f)[:-4]}`" if twin(f) else ": no file of the same name with settings") for f in now]
    L += ["", "## Pictures", "", "No program here reads words inside a picture. On 24 December a helper looked by eye at:", "",
          "- 155 pictures in the test, class pack, electronics, today, safety and test kit folders;",
          "- the 211 different pictures inside 68 PDFs: thin folder, student folder, both reports, Know your machine, hazard analysis, the teacher's page and how hard to pull;",
          "- the 71 pictures of the site. The site's pictures of whole sheets were compared by program: all nine come from the PDFs of today.", "",
          "No old value of the 25 facts and no old part was seen that is not marked as old. Two small differences in pictures, not dangerous, the zone stays the same: "
          "one spring throws 1.7 m in the report and 1.6 m on the test sheets; without a line 5.6 m in Know your machine and 5.5 m in the report.", "",
          "Not looked at: the rest, for example the drawings of the fix-it page and of the step sheets, and the frames of the films."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    for m in missing(everything()):
        print("RIGHT VALUE MISSING", *m)
    open(os.path.join(HERE, "THE_25_FACTS.md"), "w").write(table())
