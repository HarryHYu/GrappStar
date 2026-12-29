#!/usr/bin/env python3
"""The dart's own numbers, read out of the drawing, and the papers that say them.
    python3 docs/build/dart_numbers.py      writes docs/build/DART_NUMBERS.md and names every paper that says something else
    python3 -m pytest -q docs/build/test_dart_numbers.py      the same check as a test
Two darts: the PLASTIC one that is printed (kedge/out37, all throw and pull sums use it) and ROUND 11, the black one (kedge/out39). A paper may give either, nothing else."""
import json, math, os, re, subprocess, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); OUT = "docs/build/DART_NUMBERS.md"
load = lambda f: json.load(open(os.path.join(ROOT, f), encoding="utf-8"))
half_up = lambda x: int(math.floor(x + .5 + 1e-9))      # NOT round(): Python makes 252 out of 252.5, that is where the wrong 252 g of the first round 11 dart came from


def drawing(v):
    J = load(f"kedge/{v}/parts.json"); P = J["P"]; PP = {p["name"]: p for p in J["parts"]}; a = math.radians(P["DEPLOY_DEG"])
    z = np.load(os.path.join(ROOT, f"kedge/{v}/drill_leg_L_auger.npz"))["v"].astype(float); q = PP["drill_leg_L_auger"]
    while q.get("parent"): z = z + q["pos"]; q = PP[q["parent"]]          # the drill in its arm; then the arm is swung to its stop and set on its axle
    depth = J["ground"] - (q["pos"][2] + float((-q.get("sgn", 1) * z[:, 0] * math.sin(a) + z[:, 2] * math.cos(a)).min()))
    return dict(mass=load(f"kedge/{v}/mass_props.json")["totals"]["folded"]["mass_g"], length=P["L_HULL"], angle=P["DEPLOY_DEG"], depth=depth, leg=P["LEG_DEG"])


def numbers():
    a, b = drawing("out37"), drawing("out39"); W = {w["key"]: w["mean"] for w in load("docs/next_version/drill_bite/tricks/more_push.json")["ways"]}; R = load("kedge/round11/checks/push_round11.json")
    for k, w in (("push", "now, slack rope"), ("push_leg", "leg out in front of the nose")): a[k], b[k] = W[w], R[w]["mean"]
    return a, b


PLAS, NEW = numbers()
MP, PJ, PU = "`kedge/out37` and `out39`, `mass_props.json`: totals, folded", "`kedge/out37` and `out39`, `parts.json`", "`docs/next_version/drill_bite/tricks/more_push.json`, `kedge/round11/checks/push_round11.json`"
# key: what, unit, source, note
TABLE = {"mass": ("Weight", "g", MP, "not weighed. The first round 11 dart had 253 g; its drill sockets were made stronger on 24 December"), "length": ("Length without the rope's end", "mm", PJ + ": L_HULL", ""),
         "angle": ("Drill arms swing down by", "degrees", PJ + ": DEPLOY_DEG", "papers may say 50"), "depth": ("Points of the drills under the belly, arms on their stops", "mm", "`drill_leg_L_auger.npz` of both, swung to the stop", "round 11 has drills 4 mm longer. The hold sums use 46 mm, so they are a little careful"),
         "leg": ("The leg swings", "degrees", PJ + ": LEG_DEG", ""), "push": ("Push on each drill at the start, by the dart's weight", "g", PU, "middle of the first 2 cm"),
         "push_leg": ("The same with the leg out in front of the nose", "g", PU, "")}
K, R, S, N = "docs/learn/KNOW_YOUR_MACHINE.md", "docs/report/GrappStar_Report.md", "site/dart.html", "docs/next_version/"
# who says it: key: [(paper, pattern; every group is one number)]. A paper made again must still say it
PLACES = {
    "mass": [("docs/NUMBERS.md", r"Dart, weight \| \*\*(\d+) g \(round 11: (\d+) g\)"), ("docs/README_long.md", r"160 mm long, (\d+) g"), (K, r"when folded, (\d+) g"), (R, r"\| (\d+) g \(round 11\); (\d+) g for"), ("docs/report/NEWTONS_PER_GRAM.md", r"Our dart \| (\d+) g"),
             (S, r"weighs (\d+) g"), ("site/index.html", r"160 mm long and (\d+) g"), ("kedge/soil/SOIL_CHECK.md", r"Dart mass, length \| (\d+) g"), (N + "SYSTEM_SUM.md", r"throw sum \| no, (\d+) g"), (N + "anchor_b/ANCHOR_B.md", r"instead of (\d+) g"),
             (N + "light_launcher/HALF_WAY.md", r"(\d+) g dart"), ("docs/report/paper/anchors_table.csv", r"Our dart, \w+ ?\w*\",screw dart,calculated,[\d.]+,(\d+) g"), ("site/data/small_anchors.csv", r"Our dart, \w+ ?\w*\",screw dart,calculated,[\d.]+,(\d+) g"),
             ("docs/build/TEST_NUMBERS.md", r"drop test (\d+) g, newest dart (\d+) g"), ("docs/build/src/01_system.md", r"thick, about (\d+) g"), ("kedge/pack_v39/KEDGE_round11_run_sheet.pdf", r"Mass about (\d+) g")],
    "length": [("docs/NUMBERS.md", r"Dart, length \| \*\*(\d+) mm"), ("docs/README_long.md", r"Dart \| (\d+) mm long"), (K, r"(\d+) mm long, 65 mm wide"), (R, r"Size \| (\d+) mm long"), (R, r"a dart of (\d+) mm"), (S, r"It is (\d+) mm long"), ("site/index.html", r"(\d+) mm long and"),
               ("docs/build/src/01_system.md", r"\*\* (\d+) mm long"), ("kedge/soil/SOIL_CHECK.md", r"Dart mass, length \| \d+ g \([\d.]+ N\), (\d+) mm")],
    "angle": [(K, r"leaning at ([\d.]+)°"), (R, r"swing down by (\d+) degrees"), ("firmware/dart/API.md", r"The pods swing ([\d.]+) deg"), ("kedge/V37_LAUNCH_INTERFACE.md", r"deploy angle ([\d.]+) deg"), ("kedge/pack_v39/img/KEDGE_round11_build_in_pictures.md", r"until they stop \(about (\d+) degrees\)"), ("docs/media/README.md", r"The arms go to ([\d.]+) degrees")],
    "depth": [(K, r"tips ([\d.]+) mm deep"), (R, r"drawn to reach ([\d.]+) mm deep.{0,60}reach about (\d+) mm"), (S, r"Drill tips reach</th><td class=\"r\">([\d.]+) mm deep"), ("site/films.html", r"tips are ([\d.]+) mm deep"), ("docs/media/README.md", r"tips end about (\d+) mm deep"),
              ("kedge/DART_PULLTEST.md", r"about (\d+) mm is all the way, (\d+) mm for the plastic"), ("kedge/round11/first_pull/make_card.py", r"drills are about (\d+) mm deep"), ("kedge/round11/first_pull/FIRST_REAL_PULL.pdf", r"drills are about (\d+) mm deep"),
              ("docs/build/fix_it/tree_b.py", r"About (\d+) mm is all the way, (\d+) mm for the plastic"), ("docs/build/dart_one_evening/second_page.py", r"\"(\d+) mm \(43 to 49\)"), ("kedge/soil/SOIL_CHECK.md", r"61 mm, (\d+) mm \(round 11: 65 mm, (\d+) mm")],
    "leg": [(K, r"swings out through (\d+) degrees"), (S, r"swing through (\d+) degrees"), ("firmware/dart/API.md", r"its swing 0 to (\d+) deg"), ("firmware/dart/BENCH_TEST.md", r"nose top \(0 to (\d+) deg"), ("firmware/dart/kedge_dart/kedge_logic.h", r"swings 0 to (\d+) deg")],
    "push": [(N + "drill_bite/MORE_PUSH.md", r"instead of (\d+) g"), (N + "drill_bite/second_chance/SECOND_CHANCE.md", r"Program as it is, (\d+) g"), (R, r"at the start (\d+) g"), ("docs/report/WHAT_THE_TESTS_MUST_ANSWER.md", r"the dart has only (\d+) g"), ("kedge/round11/LEG_HOLD.md", r"of push instead of (\d+)"), ("site/try.html", r"like (\d+) g resting"), ("kedge/round11/ROUND_12.md", r"on each drill instead of (\d+)")],
    "push_leg": [(N + "drill_bite/MORE_PUSH.md", r"leg only, (\d+) g"), (N + "drill_bite/second_chance/SECOND_CHANCE.md", r"leg out, (\d+) g"), ("kedge/round11/LEG_HOLD.md", r"each drill gets (\d+) g"), ("kedge/round11/ROUND_12.md", r"starts?: (\d+) g on each drill"), ("site/try.html", r"twice as much, (\d+) g")]}
# these speak of the black dart only: the plastic one's number is wrong there
BLACK = ("kedge/round11/first_pull/", "kedge/pack_v39/")
# a paper that nobody listed: these words with another number are wrong too
SWEEP = [("mass", r"\bdart\b[^.|\n]{0,40}?\b(2[45]\d) g\b(?! \(limit)|\b(2[45]\d) g dart"), ("length", r"\b[Dd]art\b[^.|\n]{0,40}?\b(1[0-9]\d) mm long")]


def text(f):
    p = os.path.join(ROOT, f)
    t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True, check=True).stdout if f.endswith(".pdf") else open(p, encoding="utf-8", errors="replace").read()
    return " ".join(t.split()) if not f.endswith(".csv") else t


def fits(key, said, darts=None):
    """said as in the paper: '46.5' must be right to the half, '50' to the whole number"""
    v = float(said); ok = [half_up(x[key]) for x in darts or (PLAS, NEW)] + [50 if key == "angle" else -1]
    if key == "depth" and not darts: ok.append(46)             # 46.5, cut off instead of rounded: it stands so in the soil sums (46.3 there)
    if key == "depth" and v == 50: return True      # 'about 50 mm': 49.2 in the drawing
    return v in ok or ("." in said and any(abs(v - x[key]) <= .06 for x in darts or (PLAS, NEW)))


def faults(places=PLACES, text=text):
    bad = []
    for key, ps in places.items():
        for f, rx in ps:
            m = list(re.finditer(rx, text(f)))
            if not m: bad.append(f"{key}: {f} does not say it any more ({rx})")
            bad += [f"{key}: {f} says {s}, the drawing {PLAS[key]:.1f} (plastic) and {NEW[key]:.1f} (round 11)" for q in m for s in q.groups() if s and not fits(key, s, (NEW,) if f.startswith(BLACK) else None)]
    return bad


def stray(files=None):
    from machine_numbers import MARK, papers, read
    out = []
    for f in files or papers():
        for i, l in enumerate(read(f).splitlines(), 1):
            for key, rx in SWEEP: out += [f"{key}: {f}:{i} says {m[0]}" for m in re.finditer(rx, l) if not MARK.search(l[max(0, m.start() - 200):m.end() + 200]) and not all(fits(key, s) for s in m.groups() if s)]
    return out



# 50 g (47) is the push at best: only with the leg out in front, and that part of the dart's program is still switched off. Today it is about 25 g. Who gives the 50 to the dart must say "leg" near it
BEST = re.compile(r"\b(?:4[5-9]|50|fifty) ?(?:g|grams?)\b", re.I); DARTS = re.compile(r"\bdart (?:itself )?(?:has|can|gives?|starts?|presses|pushes|at its best)\b|(?:on|for|gives|push) each drill|each drill gets|\bdart's (?:own )?push\b", re.I)


def no_leg(t, near=130):
    """the places where 50 g is called the dart's push and no leg stands beside it. A new cell of a table or a new paragraph is another place"""
    out = []
    for part in re.split(r"\n\s*\n|(?<=\|)|</?t[dhr]\b[^>]*>", t):
        part = " ".join(part.split())
        for m in BEST.finditer(part):
            w = part[max(0, m.start() - near):m.end() + near]
            if DARTS.search(w) and not re.search(r"\bleg\b", w, re.I): out.append(w)
    return out


def best_without_leg(files=None):
    from machine_numbers import papers, read
    return [f"{f}: {w}" for f in files or papers() for w in no_leg(read(f))]


def page():
    f = lambda k, x: f"{x[k]:.2f}".rstrip("0").rstrip(".") if k == "angle" else f"{x[k]:.1f}".removesuffix(".0")
    o = ["# The dart's own numbers", "", "Made by `docs/build/dart_numbers.py`. **Change nothing here by hand.** The numbers are read out of the drawing, and a test compares the papers with them (`test_dart_numbers.py`).", "",
         "**All calculated. The dart was never weighed and never drilled.** \"Plastic\" is the dart that can be printed now; all sums of throws and holds use it. \"Round 11\" is the black one.", "",
         "| What | Plastic | Round 11 | Comes from | Papers checked | |", "|---|---|---|---|---|---|"]
    return "\n".join(o + [f"| {w} | {f(k, PLAS)} {u} | **{f(k, NEW)} {u}** | {s} | {len({p for p, _ in PLACES[k]})} | {n} |" for k, (w, u, s, n) in TABLE.items()] + ["", f"Whole numbers in the papers: {NEW['mass']:.1f} g is written as **{half_up(NEW['mass'])} g**. One paper gives both darts? Then it says which is which.", ""])


if __name__ == "__main__":
    open(os.path.join(ROOT, OUT), "w", encoding="utf-8").write(page()); print(page()); b = faults() + stray() + best_without_leg(); print("\n".join(b)); sys.exit(bool(b))
