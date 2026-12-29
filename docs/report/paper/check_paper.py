#!/usr/bin/env python3
"""Reads every main number of the two small papers and of the poster text again out of the file it comes from. Called by docs/report/make_report.py; alone: python3 docs/report/paper/check_paper.py
It also looks for words in the abstracts that sound like a result. As long as nothing is measured there must be none."""
import csv, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "..", "..", ".."))
T = lambda f: re.sub(r"\s+", " ", open(os.path.join(ROOT, f), encoding="utf-8").read().replace("\\,", " ").replace("\\%", "%"))
def g(f, pattern):
    m = re.search(pattern, T(f))
    if not m: raise SystemExit(f"check_paper: {f} has no text like {pattern!r} any more")
    return m.group(1) if m.lastindex == 1 else m.groups()
P = "docs/report/paper/"; TEX, CART, PROT, READ, QUES, TEACH, POST = P + "paper/paper.tex", P + "cart_paper/cart_paper.tex", P + "CART_PAPER_PROTOCOL.md", P + "README.md", P + "QUESTION.md", P + "TEACHER.md", "docs/next_version/anchor_tests/results/ABSTRACT_POSTER.md"
SOUND = r"\b(?:we (?:found|measured|saw|showed|pulled|observed|confirmed)|(?:was|were|has been|have been) (?:pulled|measured|found|tested|higher|lower)|the (?:screw|peg|pegs|stick|cart|carts) (?:held|needed|was|were)|results? (?:show|showed|is|are)|showed?s? that|proves?|confirms?|turned out|significant(?:ly)?|clearly|surprising(?:ly)?)\b"

def say():
    W, CAS, SOIL, GROUND = "docs/next_version/wheel_test/WHEEL_TEST.md", "docs/next_version/who_gets_stuck/CASES.md", "kedge/soil/SOIL_CHECK.md", "docs/next_version/which_ground/WHICH_GROUND.md"
    n = g(CAS, r"# Who has the problem\? (\d+) robots"); loose, hard, mud = g(CAS, r"loose soil . (\d+) ."), g(CAS, r"hard things: [^|]*. (\d+) ."), g(CAS, r"mud or soft wet soil . (\d+) .")
    loam, sand = (g(SOIL, rf"\| {k} \| \*\*(\d+) N\*\* \| (\d+) to (\d+) N") for k in ("Settled moist loam", "Dry sand")); lo, hi = g(GROUND, r"(0\.84) to (0\.97) times")
    typed = g("docs/report/GrappStar_Report.md", r"The dart holds (\d+) N in loam and 17 N in dry sand[^|]*\|[^|]*\| (\d+) N")
    pts = [r for r in csv.DictReader(open(os.path.join(H, "anchors_table.csv"), encoding="utf-8")) if r["state"] == "measured"]; names = {r["name"].split(",")[0] if r["name"].startswith("Tent stake") else r["name"] for r in pts}
    row = lambda q: next(r for r in pts if r["name"].startswith(q)); st, pl = row("Tent stake, loam"), row("Thrown plough")
    a = [g(W, rf"\| {k} \| (\d\.\d+ \([^)]*\))[^|]*\| (\d\.\d+ \([^)]*\))") for k in ("Blocked", "Turning freely", "Blocked divided by turning")]
    low = g("docs/next_version/wheel_test/predict.py", r"came out (2 to 2\.7) times too low")
    pred = json.load(open(os.path.join(ROOT, "docs/next_version/anchor_tests/prediction.json"))); lows = {round(v, 2) for v in find(pred, "low")}; highs = {round(v, 2) for v in find(pred, "high")}
    sys.path.insert(0, os.path.join(H, "cart_paper")); sys.dont_write_bytecode = True
    import cart
    for (c, k), v in cart.GUESS.items():                                                          # the program of the cart paper knows the same guesses as the test sheet
        want = a[("blocked", "free", "ratio").index(k)][("table", "outdoor").index(c)]
        if [float(x) for x in re.findall(r"\d+\.\d+|\d+", want)] != [float(x) for x in v]: raise SystemExit(f"check_paper: cart.py guesses {v} for {c} {k}, the wheel test says {want}")
    pw = lambda f, n=8, s=.3: f"{100 * cart.power_t(n, s, f, .025):.0f}"
    out = [(TEX, q) for q in (f"We read {n} public reports", f"{ {'9': 'Nine'}.get(hard, hard)} were caught on hard things", f"{mud} were in mud, and only {loose} in loose soil", f"needed {lo} to {hi} times the load", f"holds {typed[0]} N in garden soil", f"a pull of {typed[1]} N for each of its two drills",
        f"about {loam[0]} N in settled garden soil ({loam[1]} to {loam[2]}) and about {sand[0]} N in dry sand ({sand[1]} to {sand[2]})", f"{len(pts)} points for {len(names)} devices", f"held {float(pl['force_N']):.0f} N on average in dry beach sand", f"took a sideways (lever) load of {float(st['force_N']):.0f} N, but only 54 N pulled along its own axis",
        "launcher of %s g more, our dart one of %s" % g("docs/report/GrappStar_Report.md", r"Mass of launcher and winch \| (\d+) g \| (about \d) kg"))]
    out += [(READ, f"{len(pts)} points measured by others on {len(names)} anchors"), (QUES, f"Of {n} public reports only {loose} were in loose soil, {hard} on hard things and {mud} in mud"), (QUES, f"needed {lo} to {hi} of its load"), (QUES, f"gave {low} times too little"), (QUES, f"a sideways (lever) load of {float(st['force_N']):.0f} N upright in loam, but only 54 N along its own axis"), (TEACH, f"Loose soil may be a rare reason for a stuck robot ({loose} of {n} public reports)"),
        (POST, f"In {n} public reports of stuck robots, {loose} were in loose soil, {hard} on hard things and {mud} in mud"), (POST, f"plough of {1000 * float(pl['own_mass_kg']):.0f} g held {float(pl['force_N']):.0f} N"), (POST, f"took a sideways (lever) load of {float(st['force_N']):.0f} N in loam, but only 54 N along its own axis"), (POST, f"{typed[0]} N for our anchor became {loam[0]} N"), (POST, "1.00 times as much as the stick (0.63 to 1.15)" if .63 in lows and 1.15 in highs else "?"),
        (CART, f"{n} public reports of stuck robots counted {loose} in loose soil, {mud} in mud and {hard} on hard things"), (CART, f"at {lo} to {hi} of it"), (CART, f"it gave {low} times too little"), (CART, f"factor of 2 in {pw(2)} % of cases if equal pulls scatter by 30 %, a factor of 1.6 in {pw(1.6)} %, and 1.3 in only {pw(1.3)} %"), (CART, f"Six rounds see a factor of 2 in {pw(2, 6)} %, 1.6 in only {pw(1.6, 6)} % and 1.3 in {pw(1.3, 6)} %"), (CART, f"six rounds see the factor 2 in {100 * cart.power_t(6, .3, 2, .05):.0f} %"),
        (PROT, f"{lo} to {hi} of its load"), (PROT, f"gave {low} times too little"), (PROT, f"seen in {pw(2, 6)} of 100 cases ({100 * cart.power_t(6, .3, 2, .05):.0f} when the table was clear), our own guess of 1.8 in {pw(1.8, 6)}, and"), (PROT, f"A factor of 3 shows in {pw(3, 6)}"), (PROT, "1.049 instead of 0.836:** 2.571" if abs(2.5706 / 6 ** .5 - 1.049) < 5e-4 else "?"), (PROT, "0.836 is 2.365" if abs(2.3646 / 8 ** .5 - .836) < 5e-4 else "?")]
    for i, k in enumerate(("locked", "free", "locked / free")): out += [(CART, f"Table, 185 g, {k} & {a[i][0]}" if i < 2 else f"Table, {k} & {a[i][0]}"), (CART, f"Outside, 5 kg, {k} & {a[i][1]}" if i < 2 else f"Outside, {k} & {a[i][1]}")]
    out += [(PROT, "| Table: 185 g, wheels 4 x 1.8 cm, table salt | " + " | ".join(x[0] for x in a)), (PROT, "| Outside: 5 kg, wheels 9.5 x 1.4 cm, dry sand | " + " | ".join(x[1] for x in a))]
    out += [(PROT, " | ".join(f"{b}{x} %{b}" for x in (pw(1.3, n, s), pw(1.6, n, s), pw(2, n, s)))) for n in (8, 6) for s, b in ((.2, ""), (.3, "**"), (.4, ""))]
    return out

def find(o, k):
    if isinstance(o, dict): return [v for q, v in o.items() if q == k and isinstance(v, (int, float))] + [x for v in o.values() for x in find(v, k)]
    return [x for v in o for x in find(v, k)] if isinstance(o, list) else []

def abstracts():
    """the words of each abstract as it stands today, without red notes and without the part that only a filled paper shows"""
    for f in (TEX, CART):
        t = g(f, r"\\begin\{abstract\}(.*?)\\end\{abstract\}"); t = re.sub(r"\\iffilled.*?\\fi", " ", t); yield f, re.sub(r"\\(?:todo|gap)\{[^{}]*\}", " ", t)
    yield POST, g(POST, r"\*\*Author, school:\*\*(.*?)\*\*Use of AI")

def check():
    S = say(); bad = [(f, q) for f, q in S if q not in T(f)]
    for f, q in bad: print(f"ERROR: the files now say this, {f} does not: {q}")
    loud = [(f, m.group(0)) for f, t in abstracts() for m in re.finditer(SOUND, t, re.I)]
    for f, w in loud: print(f"ERROR: the abstract of {f} sounds like a result: '{w}'")
    print(f"small papers and poster: {len(S) - len(bad)} of {len(S)} sentences agree with the files, {len(loud)} words in 3 abstracts sound like a result"); return not bad and not loud
if __name__ == "__main__": sys.exit(0 if check() else 1)
