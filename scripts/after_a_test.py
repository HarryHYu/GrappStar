#!/usr/bin/env python3
"""After a test: one command.

    python3 scripts/after_a_test.py FILE            the file that the phone page saved, or a filled table. Several files at once are fine
    python3 scripts/after_a_test.py --undo          takes the last run back
    python3 scripts/after_a_test.py --look FILE     only says the sentences, writes nothing
    python3 scripts/after_a_test.py --said "TEXT"  keeps a number that somebody only mentioned in the chat. It is no result, --state shows it until the form is here
    python3 scripts/after_a_test.py --state         where are we? What is measured, what we heard, what comes next. Writes nothing

It sees by itself what is in the file. For every test it says five plain sentences: what I got, what came out, what it means, what we guessed before, what comes next.
Then it keeps the file in its place, writes the facts into the report, the plan and a page of facts for the logbook, and compares with our guesses.
It never changes a number and never guesses one. Invented numbers are only shown, never kept. Nothing is sent anywhere.
It never writes your competition text. It gives you facts and questions, the words are yours.

Options: --replace   the new file counts, also where it has other numbers than the one I have
         --pdf       makes the PDF of the report as well (some seconds)
         --day 2027-01-03   the day of the test, if the file does not know it
         --ground two       the garden table holds two grounds and it was really another one. A slip of the finger: --ground "settled soil"
         --empty NAME       prints the empty table for a filled PAPER page (drill, small_screw, garden, sand, sand_long, scoop_morning, salt, drops, motor). For a photo: docs/build/WHEN_A_PHOTO_COMES.md
Needs: python3 -m pip install numpy scipy matplotlib pillow"""
import argparse, contextlib, csv, datetime, glob, hashlib, html, io, json, math, os, re, shutil, statistics as st, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import logbook_facts
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.dirname(HERE)
class Stop(Exception): pass

NEVER = """This program never writes your competition text, not one sentence of it. It gives facts and questions only. It also never writes:
- why something happened (that is your idea, and your next test)
- what you felt, decided or learned
- who did what
- "it works", "we proved", "the first", or a number for another soil, another day or the whole machine
- a reason to leave a number out"""
ASK = dict(
    # the first question of each test is the one for the same evening: no form has a line for it and no film gives it back in January
    drill=("What did you see or feel in the try that was different from the others?", "What did the soil feel like under your thumb, and when did it rain last?", "What would you change on the point of the drill, and how would you test that?"),
    hour=("Where did the screw stop, and what did you feel in your hand just then?", "Did it come out slowly or all at once?", "What would you try next: more push, a hole, or another shape? Why?"),
    garden=("What did the holes look like afterwards, stick beside screw?", "What surprised you most when you pulled?", "Somebody says: that was only luck. What do you answer?"),
    sand1=("What did the sand do around the wheels, turned and locked?", "What went wrong this morning, and how did you notice?", "What should a rover do in the first second after it gets stuck? What in your numbers says so?"),
    sand2=("Did the scoop dig in at once, late, or not at all? What does the film show?", "Was the sand the same as on morning 1? How do you know?", "Which number would you show a judge first, and why?"),
    drops=("What did the scoop do in the tries that were a no?", "Which try were you not sure about, and how did you decide?", "What would you change on the scoop, and how would you test that?"),
    eye=("What did the camera see that you did not expect?", "Which ground was hardest for it? What was different to look at?", "What would you try next, so that it sees more?"),
    slip=("When did you see it yourself that the cart stood still, before or after the program?", "What went wrong while you turned, and how did you notice?", "Where would this go wrong on a real rover in sand?"),
    other=("What did you expect before?", "What went wrong, and how did you notice?", "What would you do differently next time?"))
asks = lambda q: ASK.get(q.get("job"), ASK[q["key"]])
PLANS = {p: f"docs/report/after_the_drill_test/PLAN_{p}.pdf" for p in ("YES", "HALF", "NO")}
OPEN, CLOSE = "### The first real numbers, test by test", "*The first real numbers end here. The program after_a_test.py wrote them, do not change them by hand.*"
SAID_BEFORE = re.compile(r"[Nn]othing (?:here )?(?:has been|was) (?:tested|measured)|[Nn]obody has (?:pulled|tried|measured)|[Nn]o drill has been in soil")


# ---------------------------------------------------------------- the paper pages of the thin folder and of the one motor, for numbers that come as a photo
PULLS = "soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"
def flat_push():
    """the push for the ten flat tries behind door YES, as the sheet says it today"""
    return int(re.search(r"10 FLAT WITH (\d+) g", open(os.path.join(CODE, "docs/next_version/drill_bite/BITE_TEST.md"), encoding="utf-8").read())[1])
FLAT = flat_push()
def ORDERS(folder, name, which="ORDER"):
    """the printed order of the pulls, from the one file where it stands"""
    old = sys.path[:]; sys.path.insert(0, os.path.join(CODE, folder))
    try: return getattr(__import__(name), which)
    finally: sys.path[:] = old
def GARDEN_(day, more, slips):
    """page 8 as it is printed: the boxes go in the order of pulling, with the number of the slip"""
    O = ORDERS("docs/next_version/anchor_tests", "garden_order"); W = dict(T="thick stick", L="long screw", M="middle stick")
    return f"# Page 8, day {day}, the lines in the order of the boxes: from left to right, round by round. end: out, limit, broke, stone or other. A round that was done again: three more lines with the round number that stands on the form (16 or 17, on day two 18 or 19; an old number is fine too) and the note \"again\". Another ground than settled soil: change it in every line\n# What did the scale show with 2 litres of water, with its unit? Like 2.0 kg\n# two litres showed: \n" + PULLS + "".join(f"settled soil,{r + more},{W[c]},,,,no. {3 * (r - 1) + n + slips}\n" for r in range(1, 7) for n, c in enumerate(O[r + more], 1))
EMPTY = dict(
    drill="# Page 4. mm = at 40 turns. going: yes = ticked, not ticked: no, or leave it empty up to 20 mm. pull_kg: only where the page has a box for kg. wet: the ground 8 cm deep: dry, moist, soaked (the page says wet) or watered; not on the page? Leave it empty, and ask\n# own guess, how many of 3 go in: \n# loose soil, bed or bucket, and its day: \n# dents, way of turning and point looked at (only for a NO): \npart,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,pull_kg,note,wet\n" + "".join(f"first,{g},{p},{l},{w},,,,,,,\n" for g, p, l, w in (("ordinary", 150, 45, "right"), ("ordinary", 150, 45, "wrong"), ("ordinary", 1000, 45, "right"), ("ordinary", 150, 20, "right"), ("bed", 150, 45, "right"), ("bed", 1000, 45, "right"), ("bed", 150, 20, "right")) for _ in range(3)),
    drill_again="# Page 6, only the drill, the second visit. Door YES as it stands here. Door HALF: one line of ten, change push, lean and ground in all ten to the push and ground that said yes, delete the other ten. Door NO: 5 lines ordinary, 5 lines bed, push 1000, lean 45. Too dry the first time: not this table, take drill_watered. Give only these lines, the first visit is kept already. wet: the ground 8 cm deep: dry, moist, soaked (the page says wet) or watered; not on the page? Leave it empty, and ask\n# only pressed, not turned, mm of the first 5: \npart,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,pull_kg,note,wet\n" + "".join(f"repeat,ordinary,{g},{l},right,,,,,,,\n" for g, l in ((150, 45), (FLAT, 20)) for _ in range(10)),
    drill_watered="# After \"too dry to say\": three tries with 1 kg on the watered spot. Give only these lines, the first visit is kept already\npart,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,pull_kg,note,wet\n" + "repeat,ordinary,1000,45,right,,,,,,,watered\n" * 3,
    garden=GARDEN_("one", 0, 0),
    garden_two=GARDEN_("two", 6, 18),
    sand="# Page 12, from left to right, as the boxes stand: L first, six T, L last. One number each: the highest. Turned: from the scale, WITHOUT the helper's push, \"slow\" into the note. S, the wooden stick, goes into the line above the table. end: out or limit\n# What did the scale show with 2 litres of water? 4.4 is pounds, also when kg is printed beside it\n# two litres showed: \n# the push below is the one from the page, half way between dry run and 0.7 already: added as it is. Better: type D and S of the dry run, then I work it out\n# dry run D and S kg: \n# helper_push_kg=\n# cart and load kg: \n# wheels cm high and wide: \n# dry and loose down to cm: \n# every cut ran flat: \n# plain stick 20 cm deep, kg: \n" + PULLS + "".join(f"dry sand,{r},{dict(L='cart locked', T='cart turned')[c]},,,,\n" for r in range(1, 7) for c in ORDERS("docs/next_version/which_ground", "sand_short")[r]),
    sand_old="# Page 12 as it was printed until 24 December, three pulls in a round, column by column, from top to bottom, as the boxes stand. One number each: the highest. Turned: from the scale, WITHOUT the helper's push, \"slow\" into the note. Short form without turned: those lines stay empty. end: out or limit\n# What did the scale show with 2 litres of water? 4.4 is pounds, also when kg is printed beside it\n# two litres showed: \n# the push below is the one from the page, half way between dry run and 0.7 already: added as it is. Better: type D and S of the dry run, then I work it out\n# dry run D and S kg: \n# helper_push_kg=\n# cart and load kg: \n# wheels cm high and wide: \n# dry and loose down to cm: \n" + PULLS + "".join(f"dry sand,{r},{dict(L='cart locked', F='cart free', T='cart turned')[c]},,,,\n" for r in range(1, 7) for c in ORDERS("docs/next_version/which_ground", "sand_short", "OLD_ORDER")[r]),
    sand_long="# Sand test, morning 1, the long page with 8 pulls. The wooden stick at the end goes into its line above the table. First number = highest, second = at the end. Turned: only the highest, from the scale, WITHOUT the helper's push. end: out, limit, broke or stone\n# What did the scale show with 2 litres of water? The printed kg beside the box proves nothing: 4.4 is pounds\n# two litres showed: \n# the push below is the one from the page, half way between dry run and 0.7 already: added as it is. Better: type D and S of the dry run, then I work it out\n# dry run D and S kg: \n# helper_push_kg=\n# cart and load kg: \n# wheels cm high and wide: \n# dry and loose down to cm: \n# every cut ran flat: \n# plain stick 20 cm deep, kg: \n" + PULLS + "".join(f"dry sand,{r},{p},,,,\n" for r in range(1, 7) for p in ("cart locked", "cart turned") if p == "cart turned" or r in (1, 6)),
    sand_long_old="# Sand test, morning 1, the long page as it was printed until 24 December, 18 pulls. First number = highest, second = at the end. Turned: only the highest, from the scale, WITHOUT the helper's push. end: out, limit, broke or stone\n# What did the scale show with 2 litres of water? The printed kg beside the box proves nothing: 4.4 is pounds\n# two litres showed: \n# the push below is the one from the page, half way between dry run and 0.7 already: added as it is. Better: type D and S of the dry run, then I work it out\n# dry run D and S kg: \n# helper_push_kg=\n# cart and load kg: \n# wheels cm high and wide: \n# dry and loose down to cm: \n" + PULLS + "".join(f"dry sand,{r},{p},,,,\n" for r in range(1, 7) for p in ("cart locked", "cart free", "cart turned")),
    small_screw=open(os.path.join(CODE, "docs/next_version/anchor_tests/first_numbers/paper/first_hour.csv"), encoding="utf-8").read(),
    scoop_morning="# Sand morning 2: the scoop and the locked cart. The scoop's kg (highest between 60 and 120 cm) go into the SECOND number, 0 = only slid on top. end: out, limit, broke or stone\n# two litres showed: \n# dry and loose down to cm: \n" + PULLS + "".join(f"dry sand,{r},{p},,,,\n" for r in range(7, 12) for p in ("one scoop", "cart locked")),
    salt="# The long sheet \"Wheel test 1, at the table\". Grams of the full cup. 240 = the cart with an 85 g cup in the thread check; 219 or 262 when that cup was 70 or 100 g\nwhere,round,blocked,turning,cart_weight,note\n" + "".join(f"table,{i},,,240,\n" for i in range(1, 9)),
    drops="# Page 9. Y = yes, N = no, empty = not done. B laid down by hand decides. A dropped and C by hand with coins are for fun\ndrop,dropped,set_by_hand,by_hand_coins,note\n" + "".join(f"{i},,,,\n" for i in range(1, 11)),
    eye="# EYE_TEST. Better: the table that the program itself wrote (folder eye_test on the small computer). Only the paper there? Day into every line, like 2026-12-27. word: STUCK where an S stands behind the number\nday,clock,push,round,true_cm,came_cm,seconds,saw_percent,word,light,counts\n" + "".join(f",,{i},{r},{0 if r == 5 else 30},,,,,,yes\n" for i, r in enumerate((r for r, n in enumerate((5, 3, 3, 3, 2, 3, 3, 3), 1) for _ in range(n)), 1)),
    onehour="# ONE_HOUR.pdf, the one hour in the garden: only the thick stick. hour_kg: highest kg in the first 5 cm, from the film. end: out, limit (15 kg), broke, stone or other. Another ground than settled soil: change it in every line\nhour_pull,ground,hour_kg,end,note\n" + "".join(f"{i},settled soil,,,\n" for i in range(81, 88)),
    motor="# One motor, step 0. past_level: one word for each try in its row, like: yes yes no\nbag_g,past_level,ma,note\n" + "".join(f"{g},,,\n" for g in (0, 60, 82, 150, 214)))
OWN = dict(onehour=("hour_pull", "ground", "hour_kg", "end"), bites=("drop", "dropped", "set_by_hand"), motor=("bag_g", "past_level", "ma"), eye=("day", "clock", "push", "round", "true_cm", "came_cm"), slip=("day", "clock", "run", "round", "turns", "wheel_cm", "came_cm", "slip_percent"))
def paper_rows(text):
    """(names of the columns, [(line, row)]), comma or semicolon"""
    L = [(i, l) for i, l in enumerate(text.splitlines(), 1) if l.strip() and not l.lstrip().startswith("#")]
    if not L: return [], []
    d = max(",;\t", key=L[0][1].count); head = [x.strip().strip('"').lower() for x in L[0][1].split(d)]; o = []
    for i, l in L[1:]:
        c = [x.strip() for x in next(csv.reader([l], delimiter=d))]
        if len(c) > len(head) and any(c[len(head):]): raise Stop(f"Line {i} has too many commas:\n    {l.strip()}\nWrite points in numbers (1.2, not 1,2), then give me the file again. Nothing was kept.")
        o.append((i, dict(zip(head, c + [""] * len(head)))))
    return head, o
def own_kind(text): h = paper_rows(text.split("\n\n")[0] if "{" in text else text)[0] if re.search(r"set_by_hand|past_level|came_cm|hour_pull", text) else []; return next((k for k, c in OWN.items() if h[:len(c)] == list(c)), None)
def number(i, r, c, lo, hi, unit):
    """a number off a paper page, or None for an empty box. One that cannot be is asked back, never repaired"""
    t = r.get(c, "").replace(",", ".")
    if not t: return None
    v = float(t) if re.fullmatch(r"[+-]?(\d*\.?\d+|\d+\.)", t) else None
    if v is None: raise Stop(f"Line {i}: \"{r[c]}\" is not a number. Look at the photo again, or ask. Nothing was kept.")
    if not lo <= v <= hi: raise Stop(f"Line {i}: {t} {unit} cannot be. On this page it lies between {lo:g} and {hi:g}. Do not repair it yourself: ask the student what the scale showed. Nothing was kept.")
    return v
def LIM(key):
    """(from, to), out of the one table for paper, phone and laptop"""
    c = json.load(open(os.path.join(CODE, "docs/next_version/anchor_tests/limits.json"), encoding="utf-8"))["numbers"][key]; return c["min"], c["max"]
def same_line(r): return tuple((r.get(c) or "").strip() for c in ("part", "ground", "push_g", "lean_deg", "way"))
def far_try(A):
    """a drill try far from the others of its line: read it again. More than three times, and 15 mm apart"""
    o, L = [], {}; [L.setdefault((r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right", r.get("part") or "first"), []).append(r["mm40"]) for r in A if r.get("mm40") is not None]
    for k, v in L.items():
        for n, x in enumerate(v if len(v) > 2 else (), 1):
            m = [y for j, y in enumerate(v, 1) if j != n]
            if all(abs(x - y) > 15 and (x > 3 * y or y > 3 * x) for y in m): o.append(f"{k[1]:g} g{', the WRONG way' if k[3] == 'wrong' else ''}{', flat' if k[2] < 30 else ''}, {'bed' if k[0] == 'bed' else 'ordinary ground'}, try {n}: {x:g} mm, far from the other {len(m)}. Read the box and the film once more. It stays in")
    return o
def possible(kind, text):
    """typed numbers that cannot be, for the tables that the older programs take without a word"""
    if kind == "drill":
        R = [(i, r, [number(i, r, c, *LIM("drill_mm"), "mm") for c in ("mm10", "mm20", "mm40")][2], number(i, r, "pull_kg", *LIM("drill_pull_kg"), "kg")) for i, r in paper_rows(text)[1]]
        for i, r, v, _ in R:                                                        # 5.2 beside 48 and 55: centimetres
            o = [y for _, q, y, _ in R if y is not None and q is not r and same_line(q) == same_line(r)]
            if v is not None and v % 1 and o and .6 < 10 * v / max(st.median(o), 1) < 1.7: raise Stop(f"Line {i}: {v:g} mm, and the others of this line about ten times as much. Centimetres? Do not change it yourself: ask the student. It really was so? Then write whole mm. Nothing was kept.")
    if kind == "wheel": [number(i, r, c, *LIM("wheel_cup_g"), "g") for i, r in paper_rows(text)[1] for c in ("blocked", "turning") if r.get("where") == "table" and "over" not in r.get(c, "")]
SEES = dict(eye=("eye_read", "push", "the eye test"), slip=("slip_read", "run", "the slip evening"))
def seen(kind, text):
    """(the program with the rules, [(day, its pushes or runs)]) for the two webcam tables. The rules stand in jetson_smart/smart_rover/eye_read.py and slip_read.py. Every day stands alone"""
    sys.path.insert(0, os.path.join(CODE, "jetson_smart", "smart_rover")); E = __import__(SEES[kind][0]); R = [r for _, r in paper_rows(text)[1] if r.get("came_cm")]
    if any(not re.fullmatch(r"\d{4}-\d\d-\d\d", r["day"]) for r in R): raise Stop(f"In {SEES[kind][2]} every line needs its day, like 2026-12-27: each day stands alone. Nothing was kept.")
    try: return E, [(d, v) for d in sorted({r["day"] for r in R}) for v in [E.check([r for r in R if r["day"] == d])] if v]
    except E.Bad as e: raise Stop(f"{e} Nothing was kept.")
def own_test(kind, text):
    """the rule of the page itself, for the three paper tables that no other program knows"""
    R = paper_rows(text)[1]
    if kind == "eye":
        E, D = seen(kind, text)
        if not D: raise Stop("There is no push in this table that counts.")
        W = [E.words(v) for _, v in D]; many = len(D) > 1; say_ = lambda i, t: (nice(D[i][0]) + ": " if many else "") + t
        left = [k for k in "12345678" if all(len(E.of(v, k)) < E.NEED[k] for _, v in D)]; few = "1" in left
        return dict(extra=dict(n=f"{sum(len(v) for _, v in D)} pushes", next=("Finish round 1 first: five pushes, without it the other rounds say nothing." if few else "Change nothing at the camera, also if it always says a little too much. " + (f"Still to do, on another day: round {', '.join(left)}. Round 1 comes first again on every new day." if left else "All eight rounds are done.")), **({} if few else dict(may=["The webcam looked down at the ground from 20 cm. A person pushed it 30 cm by hand, along a ruler. Round 1: on a pattern, in 5 seconds."] + [x for i, w in enumerate(W) for x in [say_(i, w[0])] + [y + (" That is a mistake of the program." if re.search(r"said STUCK in [1-9]", y) else "") for y in w[1][:-1]]] + ["Before, by the AI tool: on 8 real recordings of a big robot the webcam alone did not notice one stuck robot in time."], maynot=""))), test="How well the webcam sees", sentence=" ".join(say_(i, w[0]) for i, w in enumerate(W)), rules=['EYE_TEST.pdf: "Right in round 1 means 27 to 33 cm."'], notes=[" ".join(say_(i, " ".join(w[1])) for i, w in enumerate(W))], key="eye", day=" and ".join(nice(d) for d, _ in D), few=all(len(E.of(v, "1")) < E.NEED["1"] for _, v in D), guess=tuple((f"EYE-{k}", n) for k, n in (("30cm", "30 cm in 5 seconds"), ("10s-stuck", "Stuck by mistake in 10 seconds"), ("20s-stuck", "Stuck by mistake in 20 seconds"), ("dark", "Right in the dark"), ("cloth", "Right on cloth"), ("table", "Right on the bare table"), ("carpet", "Right on carpet"))))
    if kind == "slip":
        E, D = seen(kind, text)
        if not D: raise Stop("There is no run in this table that counts.")
        W = [E.words(v) for _, v in D]; many = len(D) > 1; say_ = lambda i, t: (nice(D[i][0]) + ": " if many else "") + t; done = [all(len(E.of(v, k)) >= E.NEED for k in "12") for _, v in D]; few = not any(done); three_ = any(len(E.of(v, "3")) >= E.NEED for _, v in D); ruler_ = any(q["ruler"] is not None for _, v in D for q in v)
        may = {} if few else dict(may=["A person turned a broomstick that pulled a small cart with the webcam over a flat table. The stick stood for a wheel, and the program was told how far it turned."] + [x for i, w in enumerate(W) if done[i] for x in [say_(i, w[0])] + [y for y in w[1][:-1] if "send a photo" not in y]], maynot="")
        return dict(extra=dict(n=f"{sum(len(v) for _, v in D)} runs", next="Finish rounds 1 and 2 first: three runs each." if few else "Round 3 next: the stop on the way, three runs." if not three_ else "Send a photo of the paper: the numbers of the ruler stand only there." if not ruler_ else "All rounds are done. Round 4 is for the film.", **may), test="Slip, live", sentence=" ".join(say_(i, w[0]) for i, w in enumerate(W)), rules=['SLIP_EVENING.pdf: "from 70 % STUCK"'], notes=[" ".join(say_(i, " ".join(w[1])) for i, w in enumerate(W))], key="slip", day=" and ".join(nice(d) for d, _ in D), few=few, guess=(("SLIP-free", "Slip with a free way"), ("SLIP-held", "STUCK when held"), ("SLIP-ruler", "Camera against ruler")))
    if not any(r.get(c) for _, r in R for c in OWN[kind][1:]): raise Stop("This is an empty table: there is no try in it.")
    if kind == "onehour":
        G_ = F.A; p_ = []; seen_ = set()
        for i, r in R:
            if not (r["hour_kg"] or r["end"]): continue
            if not r["hour_pull"].isdigit() or int(r["hour_pull"]) not in G_.HOUR or r["hour_pull"] in seen_: raise Stop(f"Line {i}: the pulls of the one hour are called 81, 82 and so on, each number once. Nothing was kept.")
            if r["ground"].lower() not in G_.SOILS: raise Stop(f"Line {i}: the ground \"{r['ground']}\" must be one of: {', '.join(G_.SOILS)}. Nothing was kept.")
            e_ = (r["end"] or "out").lower(); e_ = "limit" if e_.replace(" ", "") == "15kg" else e_; e_ = "stone" if e_ in ("other", "slipped", "broke") else e_
            if e_ not in ("out", "limit", "stone"): raise Stop(f"Line {i}: end must be out, limit, broke, stone or other. Nothing was kept.")
            k_ = number(i, r, "hour_kg", .05, 15.75, "kg, the page says stop at 15. Pounds? Divide by 2.2")
            if e_ != "stone" and k_ is None: raise Stop(f"Line {i}: the kilos are empty. No film: end \"stone\" and \"no film\" in the note. Nothing was kept.")
            seen_.add(r["hour_pull"]); p_.append(dict(soil=r["ground"].lower(), kg=k_, end=e_, why=f"pull {r['hour_pull']}: {(r.get('note') or '').strip() or (r['end'] or '').lower()}"))
        g_ = list(dict.fromkeys(p["soil"] for p in p_)); 
        if len(g_) != 1: raise Stop("The one hour is one ground. There are " + (", ".join(g_) or "no pulls") + " in this table. Nothing was kept.")
        ok_ = [p["kg"] for p in p_ if p["end"] != "stone"]; w_ = G_.hour_words(p_); few = len(ok_) < G_.HOUR_LEAST; t95 = {5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262, 11: 2.228, 12: 2.201, 13: 2.179, 14: 2.160, 15: 2.145}; import math
        lim_ = G_.HOUR_LIMIT.get(g_[0]); at15 = sum(p["end"] == "limit" for p in p_)
        if not few: ln = [math.log(x) for x in ok_]; mean = st.mean(ln); half = t95[len(ln)] * st.stdev(ln) / len(ln) ** .5; rng = f"typical pull {r1(math.exp(mean))} kg" + (f", at least, because {at15} ended at the 15 kg stop" if at15 else f", true value most likely between {r1(math.exp(mean - half))} and {r1(math.exp(mean + half))} kg")
        return dict(test="One hour in the garden, the thick stick", sentence=w_, rules=["ONE_HOUR.pdf: \"All over the limit, all under it, or not decided.\""], notes=[f"{len(ok_)} pulls count, {len(p_) - len(ok_)} left out" + ("" if len(ok_) == len(p_) else " (" + "; ".join(p["why"] for p in p_ if p["end"] == "stone") + ")") + "." + ("" if few else f" {rng[0].upper() + rng[1:]}.")], few=few,
                    later=f"Our two sums for {g_[0]}: {lim_[1]:g} kg and {lim_[2]:g} kg. We did not say which one is right." if lim_ else "We had no sum with a limit for this ground.",
                    extra=dict(job="onehour", bad=[p["why"] for p in p_ if p["end"] == "stone"], n=f"{len(ok_)} pulls that count, {len(p_)} were made", next=(f"A second hour in the same ground goes on with slip {max(int(x) for x in seen_) + 1}, by the same rule. " if few else "") + "These pulls stand alone. They never count in the big garden test with its twelve rounds.", may=[f"We pulled one printed stick, 25 mm wide and 8 cm deep, level out of one garden by hand, on one day, in {g_[0]}: {len(ok_)} pulls count, {len(p_) - len(ok_)} left out."] + ([] if few else [f"The pulls lay between {r1(min(ok_))} and {r1(max(ok_))} kg, {rng}.", w_]), maynot="" if not few else "any answer: fewer than five pulls count"))
    page = lambda *x: [f'{"ONE_MOTOR.pdf" if kind == "motor" else "THIN_FOLDER.pdf, page 9"}: "{y}"' for y in x]; said_ = {}; say = lambda n, s, rules, notes: dict(test=n, sentence=s, rules=page(*rules), notes=notes, **said_)
    if kind == "bites":
        def ticks(c):
            for i, r in R:
                if r[c].lower() not in ("yes", "y", "no", "n", ""): raise Stop(f"Line {i}: \"{r[c]}\" must be Y, N or empty. Nothing was kept.")
            return [r[c].lower() in ("yes", "y") for _, r in R if r[c]][:10]
        W = {c: ticks(c) for c in ("dropped", "set_by_hand", "by_hand_coins") if c in R[0][1]}; way = dict(dropped="dropped", set_by_hand="laid down by hand", by_hand_coins="by hand with 8 g of coins"); name = "Does the small scoop bite?"; full, over = "8 Y in the same line: stop, you are done.", "3 N in the same line: 8 can not be reached any more, stop too."
        said_["later"] = " ".join(f"We said {g} of 10 when it is {w}, it was {sum(W[c])} of {len(W[c])}." for c, g, w in (("set_by_hand", 9, "laid down by hand"), ("dropped", 6, "dropped")) if W.get(c))
        said_["may"] = ["We tried if a small printed scoop bites into salt or sand, on the table. Yes = pulled with 50 g it held: it moved less than 1 cm.", "Yes in " + ", ".join(f"{sum(v)} of {len(v)} tries {w_}" for c, w_ in (("dropped", "when dropped from 30 cm"), ("set_by_hand", "when laid down by hand"), ("by_hand_coins", "when laid down with coins on it")) for v in [W.get(c)] if v) + ". The mark was 8 of 10, laid down by hand. 3 times no ends it early."]
        out = ["It had bitten: " + ", ".join(f"{way[c]} {sum(v)} of {len(v)}" for c, v in W.items() if v) + "."]; miss = lambda v: "1 miss" if len(v) - sum(v) == 1 else f"{len(v) - sum(v)} misses"
        c, fun = "set_by_hand", [w for w in ("dropped", "by_hand_coins") if W.get(w)]; v = W.get(c, []); y = f"{sum(v)} of {len(v)}" + (" so far, that is enough" if len(v) < 10 else "")          # only line B decides, since 24 December
        if fun: out.append("Only the line laid down by hand decides about the print. The others are for fun.")
        if sum(v) >= 8: return say(name, f"{y}. Yes: the big scoop may be printed, after both competitions.", [full], out)
        if len(v) - sum(v) < 3: said_["extra"] = dict(next=f"line B, {way[c]}, try {len(v) + 1}. Go on until 8 Y or 3 N in this line, tonight or another evening. Then send the page again."); return say(name, "Not decided: " + (f"{way[c]}, {sum(v)} bitten, {miss(v)}. Go on until 8 Y or 3 N." if v else f"line B is missing, {way[c]}. Only that line decides."), [over], out)
        return say(name, f"No: do not print the big scoop. Laid down by hand {miss(v)}, 8 of 10 cannot be reached.", ["Do not print it. That is a result too: it saves 4.4 hours and a morning."], out)
    q = {r["bag_g"]: ([{"yes": 1, "y": 1, "no": 0, "n": 0}.get(x) for x in r["past_level"].lower().split()], number(i, r, "ma", 10, 400, "mA")) for i, r in R}
    if any(x is None for t, _ in q.values() for x in t): raise Stop("past_level must be yes or no for each try, like: yes yes no. Nothing was kept.")
    t, ma = q.get("82", ([], None)); a, b = t[:3], t[3:6]; go, name = "82 g goes past level in 3 of 3 tries.", "One motor, step 0"; out = ["Past level: " + ", ".join(f"{'no bag' if g == '0' else g + ' g'} {sum(x)} of {len(x)}" for g, (x, _) in q.items() if x) + "."] + ([f"{ma:g} mA at 82 g. By the formula of the page that is {12.6 / (ma - 23):.2f} N m."] if ma and ma > 30 else [])
    if len(a) < 3: return say(name, "Not finished: 82 g needs three tries.", [go], out)
    if sum(a) < 2 or not all(b): return say(name, "STOP. Try the other right-angle motor, by the same rule. Cut nothing.", ["STOP: two or more fail."], out)
    if sum(a) == 2 and len(b) < 3: return say(name, f"Not decided: one of the first three failed, so three more are needed and all three must go up. {3 - len(b)} still missing.", ["One of the three fails: three more tries, and all three must go up."], out)
    return say(name, "GO." + (f" The stop number is {ma:g} mA." if ma else " But the mA at level is missing: without it there is no stop number."), [go if all(a) else "One of the three fails: three more tries, and all three must go up."], out)


# ---------------------------------------------------------------- the programs that are there already. The rules stand there and on the sheets, not here
def programs():
    global F, M, T, N
    try: import numpy, scipy, matplotlib, PIL  # noqa: F401
    except ImportError as e: raise Stop(f"A part of Python is missing on this computer ({e.name}). Type this line once, wait until it is done, then start me again:\n    python3 -m pip install numpy scipy matplotlib pillow")
    sys.path.insert(0, os.path.join(CODE, "docs/next_version/anchor_tests/first_numbers"))
    if "from_phone" not in sys.modules: sys.modules.pop("analyse", None)         # two programs of the project have this name, each wants its own
    import from_phone as F; M = F.small_tests(); T = F.kit_program()
    sys.path.insert(0, os.path.join(CODE, "docs/report/predictions")); old = sys.modules.get("analyse"); sys.modules["analyse"] = T
    try: import score as N
    finally: sys.modules.update(analyse=old) if old else sys.modules.pop("analyse", None)
class Places:
    """where the numbers live. The older programs look there already"""
    def __init__(s, root):
        p = lambda *a: os.path.join(root, *a); s.root, s.kit, s.guess = root, p("testkit/data"), p("docs/report/predictions"); s.garden, s.sand, s.hand = (os.path.join(s.guess, n) for n in ("my_pulls.csv", "sand_short.csv", "measured.csv"))
        s.out = p("docs/report/measured"); s.raw, s.undo, s.report = os.path.join(s.out, "raw"), os.path.join(s.out, "undo"), p("docs/report/GrappStar_Report.md"); s.short = p("docs/report/short/SHORT_REPORT.md"); s.up = os.path.join(s.raw, "my_pulls_up.csv"); s.days = os.path.join(s.out, "days.json")
    def watched(s):
        """every file that a run may touch"""
        f = [s.report, s.short, s.garden, s.sand, s.hand] + [os.path.join(s.guess, n) for n in ("RESULT.md", "result.csv", "result.png")]
        for d in (s.kit, os.path.join(s.root, "docs/report/garden"), s.out): f += [os.path.join(a, x) for a, _, X in os.walk(d) for x in X if not a.startswith(s.undo)]
        return sorted(set(f))


# ---------------------------------------------------------------- reading
def read(fn):
    name = os.path.basename(fn)
    if not os.path.exists(fn): raise Stop(f"I cannot find the file {fn}. Drag it from the folder onto this window, then its whole name stands here.")
    if os.path.isdir(fn): raise Stop(f"{name} is a folder. Give me the file inside it.")
    b = open(fn, "rb").read()
    if not b.strip(): raise Stop(f"{name} is empty. Save it once more on the phone page: \"Send all results\", or \"Save the table\".")
    if b[:2] == b"PK": raise Stop(f"{name} is a spreadsheet file. Open it, choose \"Save as\" or \"Download\", take CSV, and give me that file.")
    if b[:4] == b"%PDF" or b[:3] in (b"\xff\xd8\xff", b"\x89PN"): raise Stop(f"{name} is a picture or a PDF. I can only read the file that the phone page saves (.txt or .csv).")
    try: t = b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeDecodeError: t = b.decode("cp1252", "replace")
    if "<html" in t[:2000].lower(): raise Stop(f"{name} is the page itself, not your numbers. Open it on the phone and press \"Send all results\".")
    if re.search(r"[\w.+-]+@[\w-]+\.\w+", t): raise Stop(f"There is an e-mail address in {name}. This project is open for everybody on the internet. Take the address out, then give me the file again. Nothing was kept.")
    return name, t.replace("\r\n", "\n").replace("\r", "\n")
def torn(text):
    """a comma as decimal point, or semicolons from a spreadsheet: back to the table as the phone page writes it. (text, what I did)"""
    L = text.split("\n"); k = next((i for i, l in enumerate(L) if not l.lstrip().startswith("#") and "round" in l.lower() and "piece" in l.lower()), None)
    if k is None: return text, []
    d = max(",;\t", key=L[k].count); head = [x.strip().lower().strip('"') for x in L[k].split(d)]; said, o = [], L[:k] + [",".join(head)]
    if head[:3] != ["soil", "round", "piece"] or "end" not in head: return text, []
    for i, l in enumerate(L[k + 1:], k + 2):
        if not l.strip() or l.lstrip().startswith("#"): o.append(l); continue
        c = [x.strip() for x in next(csv.reader([l], delimiter=d))]
        if d != ",": c = [re.sub(r"^(\d+),(\d+)$", r"\1.\2", x) if 2 < j < 5 else x for j, x in enumerate(c)]
        e = next((j for j, x in enumerate(c) if j > 3 and x.lower() in F.ENDS), None); n = c[3:e] if e else []; kg = None
        if e and len(n) > 2:                                                   # one number, or both, torn in two
            whole = lambda x: re.fullmatch(r"\d+", x) is not None
            both = [[a, b] for a, b in ([n[0] + "." + n[1], n[2] if len(n) == 3 else n[2] + "." + n[3] if len(n) == 4 else None], [n[0], n[1] + "." + n[2]] if len(n) == 3 and n[2] else [None, None]) if a and b is not None and all(map(whole, filter(None, n)))]
            stick = c[2].lower() in F.THREE or c[2].lower() == "cart turned"
            both = [x for x in both if not stick or x[1] in ("", "0")] if stick else [x for x in both if c[2].lower() not in ("cart locked", "cart free") or not x[1] or float(x[1]) <= float(x[0])]
            if len(both) != 1: raise Stop(f"Line {i}: a comma instead of a point has torn a number in two, and I cannot see which one it was:\n    {l.strip()}\nWrite points instead of commas in this line (6.5, not 6,5), then give me the file again. Nothing was kept.")
            kg = both[0]; said.append(f"Line {i}: read {kg[0]}" + (f" and {kg[1]}" if kg[1] not in ("", "0") else "") + " kg. The comma was a decimal point.")
        if e: c = c[:3] + (kg or (n + ["", ""])[:2]) + [c[e]] + [", ".join(x for x in c[e + 1:] if x)]
        b = io.StringIO(); csv.writer(b, lineterminator="").writerow(c); o.append(b.getvalue())
    if d != ",": said.insert(0, "The table came from a spreadsheet with semicolons. I read it all the same.")
    return "\n".join(o), said
def again(text):
    """what only the paper form has: "other" (scale went off, cord slipped), and a round that was done again: then only the new one counts, whole"""
    L = text.split("\n"); k = next((i for i, l in enumerate(L) if l.lower().startswith("soil,round,piece")), None)
    if k is None: return text, []
    R = [(i, next(csv.reader([l]))) for i, l in enumerate(L[k + 1:], k + 1) if l.strip() and not l.lstrip().startswith("#")]; R = [(i, c) for i, c in R if len(c) > 5]; new = {c[1].strip() for _, c in R if "again" in ",".join(c[6:]).lower()}; said = []
    for i, c in R:
        old = list(c)
        if c[5].strip().lower() == "other": c[5], more = ("broke", ["scale off or cord slipped"]) if c[2].strip().lower().startswith("cart ") or c[2].strip().lower() == "one scoop" else ("slipped", []); c[6:] = [", ".join([x for x in c[6:] if x] + more)]
        if c[2].strip().lower().startswith("cart ") and not c[3].strip() and c[5].strip(): c[5] = ""; said.append(f"Round {c[1]}, {c[2]}: no number, so this pull is left out.")
        if c[1].strip() in new and "again" not in ",".join(c[6:]).lower() and c[5].strip().lower() not in ("stone", "broke", "slipped"): c[5] = "stone"; c[6:] = [", ".join([x for x in c[6:] if x] + ["this round was done anew"])]
        if c != old: b = io.StringIO(); csv.writer(b, lineterminator="").writerow(c); L[i] = b.getvalue()
    for r in sorted(new, key=lambda x: int(x) if x.isdigit() else 0): said.append(f"Round {r} was done again: only the new three pulls count.")
    return "\n".join(L), said
STICK = "plain stick 20 cm deep, kg"                                                   # the one pull at the end of sand morning 1, a line above the table
def stick_guess(P):
    """the wooden stick for the list of our guesses. On the cart morning it stands beside the trench: dry on top, damp below. On the scoop morning in loosened dry sand"""
    t = open(P.sand, encoding="utf-8").read() if os.path.exists(P.sand) else ""; v, d = head_(t, STICK), head_(t, "dry and loose down to cm"); return {} if v is None else {"SAND-stick-beside": (v, 1)} if "one scoop" not in t.lower() else {} if d is not None and d < 18 else {"SAND-stick": (v, 1)}
def head_(text, name):
    """the number behind "# name:" above a sand table, or None"""
    m = re.search(rf"^#[ \t]*{name}[ \t]*[:=][ \t]*([\d.,]+)", text, re.M | re.I); return float(m[1].strip(".,").replace(",", ".")) if m else None
def halfway(own):
    """the push that is added: half way between the dry run, 4 x (S - D) / D, and our guess of 0.7 kg. The factor 4 is only known as 1.5 to 5.5: TURNED_DECIDES.md"""
    return float(r1((own + .7) / 2))
MACHINE = "Nobody turned the wheels, so the question about a machine for a 3 kg rover stays open."
def close_call(t, kg_):
    """2.1 to 2.9 kg for the 5 kg cart, both ends belong to it. Another weight: the same share"""
    k = 1 if abs(kg_ - 5) <= .25 else kg_ / 5; return 2.1 * k - 1e-6 <= t <= 2.9 * k + 1e-6
STOPS = {"cart locked": 15, "cart free": 15, "cart turned": 6, "cart half speed": 6, "one scoop": 7}
def sandy(text):
    """(text, what must be said) about a sand table: the helper's push, damp sand, pulls over the stop"""
    never = re.search(r"^#[ \t]*helper_push_kg[ \t]*=[ \t]*(?:[A-Za-z][^\n]*|[\d.,]*[^\n]*guess[^\n]*)$", text, re.M); text = re.sub(r"^#[ \t]*helper_push_kg[ \t]*=[ \t]*$\n?", "", text, flags=re.M); said = []; turned = False; slow = []
    if never: text = text.replace(never[0], "# the helper's push was asked for: not measured")
    dry_run = re.search(r"^#[ \t]*dry run D and S kg[ \t]*:[^\d\n]*(\d+(?:[.,]\d+)?)[^\d\n]+(\d+(?:[.,]\d+)?)", text, re.M); plain_ = re.search(r"^#[ \t]*helper_push_kg[ \t]*=[ \t]*([\d.,]+)[ \t]+plain[^\n]*$", text, re.M); had = head_(text, "helper_push_kg"); own = None
    if dry_run:
        D, S = (float(x.replace(",", ".")) for x in dry_run.groups())
        if not .3 <= D <= 9 or not .3 <= S <= 9: raise Stop(f"Dry run: D {D:g} and S {S:g} kg. That cannot be right, both should lie near 1.5. Look at the page again. Nothing was kept.")
        own = 4 * (S - D) / D
        if own < -1e-9: said.append(f"Dry run: S {S:g} is smaller than D {D:g}. That cannot be. Were the two exchanged? Look at page 11: D = wheels locked, S = wheels loose. If not, measure again."); text = re.sub(r"^#[ \t]*helper_push_kg[^\n]*$\n?", "", text, flags=re.M); own = None
    elif plain_: own = float(plain_[1].strip(".,").replace(",", "."))
    if own is not None:
        half = halfway(own); text = re.sub(r"^#[ \t]*helper_push_kg[^\n]*$\n?", "", text, flags=re.M); text = f"# helper_push_kg={half:g}\n" + text
        said.append(f"The dry run alone gives a push of {r1(own)} kg. I add {half:g}: half way to our guess of 0.7." + (f" The page says {had:g}. I took the one that I worked out." if dry_run and had is not None and abs(had - half) > .051 else ""))
    if (own if own is not None else 2 * (head_(text, "helper_push_kg") or 0) - .7) > 1.3 + 1e-9: said.append("The helper pushed the cart, more than the turning needs. Practise the dry run and measure again: the answer about turned wheels hangs on it.")
    for i, l in enumerate(text.splitlines(), 1):
        c = [x.strip() for x in next(csv.reader([l]))] if l.strip() and not l.startswith("#") else []
        if len(c) < 6 or c[2].lower() not in STOPS or not (c[3] or c[4]): continue
        k = c[2].lower(); turned |= k == "cart turned"; slow += [c[1]] if k == "cart turned" and "slow" in ",".join(c[6:]).lower() and "first try" not in ",".join(c[6:]).lower() else []; v = [float(x) for x in c[3:5] if re.fullmatch(r"\d+(\.\d+)?", x)]
        fell = re.search(r"\b(fell|falls|tipped|fallen)\b", ",".join(c[6:]), re.I) if k == "one scoop" else re.search(r"\bleaned\b", ",".join(c[6:]), re.I) if k == "cart turned" else None
        if fell and c[5].lower() in ("out", "limit") and "sure" not in ",".join(c[6:]).lower(): raise Stop(f"Round {c[1]}, {k}: the note says \"{fell[0]}\". " + ("Did it fall over before the cord was tight? Then this pull does not count: write \"stone\" as its end, and the round is done again. It fell later, while it was pulled? That is a result: it stays, write \"sure\" behind the note." if k == "one scoop" else "The helper leaned on the cart? Then the page says the round again: write \"stone\" as its end. It was nothing? Write \"sure\" behind the note.") + " Nothing was kept.")
        if v and max(v) > 20: raise Stop(f"Round {c[1]}, {k}: {max(v):g} kg. The page says stop at {STOPS[k]}, and over 20 kg I take no number, also with \"sure\". Pounds or newtons? Ask which letters stood beside the number in the film. Nobody knows any more: leave the kilos empty and write \"stone\" as its end, with what was seen in the note. Nothing was kept.")
        if v and max(v) > STOPS[k] * 1.03 and "sure" not in ",".join(c[6:]).lower(): raise Stop(f"Round {c[1]}, {k}: {max(v):g} kg, but the page says stop at {STOPS[k]}. Ask the student what the scale showed, do not repair it. It really was so? Write \"sure\" into the note of this pull. Nothing was kept.")
    raw = [c[3] for l in text.splitlines() if l.strip() and not l.startswith("#") for c in [[x.strip() for x in next(csv.reader([l]))]] if len(c) > 5 and c[2].lower() == "cart turned" and c[3] and "sure" not in ",".join(c[6:]).lower()]
    if len(raw) >= 3 and 2 * sum(x in ("4", "4.0", "4.00") for x in raw) >= len(raw): raise Stop("Turned wheels: 4 stands there again and again. 4 is the way in cm and the count of the helper. What did the scale show? Look at the films and page 12. The scale really showed 4 kg? Write \"sure\" into the note of these pulls. Nothing was kept.")
    w = head_(text, "cart and load kg")
    if w is not None and (w < 1 or w > 40): raise Stop(f"Cart and load: {w:g} kg. " + (f"That looks like grams: {w / 1000:g} kg? " if 1000 <= w <= 20000 else "The plan says 5. ") + "Look at the page and write the kilos. Nothing was kept.")
    q_ = head_(text, STICK)
    if q_ is not None and q_ > 6.6: raise Stop(f"Wooden stick: {q_:g} kg, but the page stops at 6. " + (f"{q_ / 2.20462:.1f} kg, read in pounds? " if q_ <= 14.6 else "A comma forgotten? ") + "Look at the page again. Nothing was kept.")
    d = head_(text, "dry and loose down to cm")
    if d is not None and d > 60: raise Stop(f"Dry down to {d:g} cm? {f'{d / 10:g} cm, written in mm? ' if d >= 100 else ''}Look at the page again. Nothing was kept.")
    d = head_(text, "dry and loose down to cm"); need_ = 18 if "one scoop" in text.lower() else 10; damp = d is not None and d < need_                    # damp: the morning is done anew, so nobody is asked for its push or weight
    if turned and not damp and head_(text, "helper_push_kg") is None: said.append(("The helper's push was not measured." if never or "push was asked for" in text else "The helper's push is not written down (box \"Helper's push\", from the dry run on page 3): ask for it.") + " I add our guess of 0.7 kg, and that is a guess. It can still be measured at home: the dry run, with the same cart, sticks and helper.")
    if slow: said.append(f"Turned, round {', '.join(slow)}: marked \"slow\". Wheels turned slower than the cart is pulled brake, so these numbers are too high. They stay in, say it beside the result.")
    if damp: said.append(f"The sand was dry only down to {d:g} cm. The page wants {18 if need_ == 18 else 12}. When the morning was done again on dry sand, give the new table with --replace.")
    w = head_(text, "cart and load kg")
    if w and w > 8 and "the scale showed lb" in text: text = re.sub(r"(cart and load kg:)[ \t]*[^\n]*", rf"\1 {w / 2.20462:.2f} (the scale showed {w:g} lb)", text, flags=re.I); said.append(f"Cart and load: {w:g} on a scale that shows lb, so {w / 2.20462:.1f} kg.")
    if turned and not damp and head_(text, "cart and load kg") is None: said.append("Nobody wrote what cart and load weigh. I take the 5 kg of the plan: ask for it, the numbers for the letter hang on it.")
    return text, said
def cell_units(text):
    """17.2 lb or 60 N in one box, when the scale changed its unit in the middle: changed to kg here, and the note keeps what the scale showed"""
    said = []
    def one(l):
        if l.lstrip().startswith("#") or not re.search(r",\s*\d+(\.\d+)?\s*(lb|lbs|n)\s*,", l, re.I): return l
        c = next(csv.reader([l])); was = []
        for j in (3, 4):
            m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(lbs?|n)\s*", c[j], re.I) if len(c) > 5 else None
            if m: k, n = (2.20462, "lb") if m[2].lower().startswith("l") else (9.80665, "N"); was.append(f"scale showed {m[1]} {n}"); c[j] = f"{float(m[1]) / k:.2f}"
        if not was: return l
        said.append(f"Round {c[1]}, {c[2]}: {was[0]}, that is {c[3]} kg."); c[6:] = [", ".join([x for x in c[6:] if x] + was)]; b = io.StringIO(); csv.writer(b, lineterminator="").writerow(c); return b.getvalue()
    t = "\n".join(one(l) for l in text.split("\n")); return t, said
def unit(text):
    """what the scale showed with 2 litres of water says its unit. Pounds and newtons are changed to kg, openly; anything else is asked back"""
    m = re.search(r"^#[ \t]*two litres showed:[ \t]*([^\n]*)$", text, re.M | re.I)
    if not m: return text, []
    q = re.match(r"([\d.,]+)\s*([A-Za-z]*)", m[1]); keep_ = text.replace(m[0] + "\n", "")
    if not q and "not measured" in m[1].lower(): return text, ["What the scale showed with 2 litres of water was not measured. So nobody knows if these are kilos: say that beside every number."]
    if not q: return keep_, ["Nobody wrote what the scale showed with 2 litres of water. Ask: about 2.0 is kg, about 4.4 is pounds, about 20 is newtons."]
    v = float(q[1].strip(".,").replace(",", ".")); w = q[2].lower()[:2]; name, k = next(((n, k) for n, k, a, b in (("kg", 1, 1.8, 2.3), ("lb", 2.20462, 4., 4.9), ("N", 9.80665, 17.5, 21.5)) if a <= v <= b), (None, 1))
    if not name or w and w not in {"kg": ("kg", "ki"), "lb": ("lb", "po"), "N": ("n", "ne")}[name]: raise Stop(f"2 litres of water weigh 2.0 kg, but the scale showed \"{m[1].strip()}\". That fits neither kg (2.0) nor pounds (4.4) nor newtons (20). Ask before you use one number of this day: which letters stand beside the number, and was it at 0.0 before? Nothing was kept.")
    if name != "kg" and "already" in m[1].lower(): return text.replace(m[0], f"# the scale showed {name} ({v:g} with 2 litres of water). The student had changed the numbers to kg before writing"), [f"The scale showed {name}, but the numbers on the page were in kg already. I changed nothing."]
    if name == "kg": return text.replace(m[0], f"# scale checked with 2 litres of water: {v:g} kg"), []
    L = text.replace(m[0], f"# the scale showed {name} ({v:g} with 2 litres of water). All numbers here are already changed to kg").split("\n"); h = next((i for i, l in enumerate(L) if l.lower().startswith("soil,round,piece")), len(L)); n = 0
    for i in range(h):                                                         # the wooden stick stands above the table, it changes with the others
        m_ = re.match(r"(# plain stick 20 cm deep, kg:[ \t]*)(\d+(?:[.,]\d+)?)[ \t]*$", L[i], re.I)
        if m_: L[i] = f"{m_[1]}{float(m_[2].replace(',', '.')) / k:.2f} (the scale showed {m_[2]} {name})"; n += 1
    for i in range(h + 1, len(L)):
        c = next(csv.reader([L[i]])) if L[i].strip() and not L[i].startswith("#") else []
        note = ",".join(c[6:])                                                  # as it was typed: what is added for the first number must not stop the second one
        for j in (3, 4):
            if len(c) > 5 and "scale showed" not in note.replace(f"scale showed {c[j]}", "") and re.fullmatch(r"\d+(\.\d+)?", c[j].strip()) and float(c[j]): old = c[j].strip(); c[j] = f"{float(old) / k:.2f}"; n += 1; c[6:] = [", ".join([x for x in c[6:] if x] + [f"scale showed {old} {name}"])]
        if len(c) > 5: b = io.StringIO(); csv.writer(b, lineterminator="").writerow(c); L[i] = b.getvalue()
    return "\n".join(L), [f"The scale showed {name}, not kg: {v:g} with 2 litres of water. The student had changed them to kg already? Then write \"{v:g} {name}, already kg\" in that line. I divided all {n} numbers by {k:.4g}. What the scale showed stands in the note of each pull."]
def kit_text(rows, day=""):
    d = dict(kit="grappstar_testkit", rows=rows); d["check"] = T.check_code(rows); return f"GrappStar garden tests {day}\n\n" + json.dumps(d, indent=0, ensure_ascii=False) + "\n"
def parts(name, text):
    """[(kind, text)], what I had to say. kinds: kit, garden, up, sand, or paper:<table of small_tests>"""
    d = T.pasted(text)
    if d:
        said = []
        if d.get("check") and d["check"] != T.check_code(d["rows"]): said.append("The numbers in this file are not the ones that the phone wrote: somebody changed the file afterwards. I use it as it is, but write into the logbook what was changed.")
        gone = 0
        for r in (r for v in d["rows"].values() for r in v):
            for k in ("place", "who"):
                if r.get(k): r[k] = ""; gone += 1
        if gone: said.append("I left out the boxes \"place\" and \"who\": this project is open for everybody.")
        return [("kit", kit_text(d["rows"]))], said
    if '"kit"' in text and "grappstar_testkit" in text: raise Stop(f"{name} is cut off: the end is missing. Send it from the phone once more.")
    if own_kind(text): own_test(own_kind(text), text); return [("paper:" + own_kind(text), text)], []
    if M.kind(text): possible(M.kind(text), text); return [("paper:" + M.kind(text), text)], []
    m = re.search(r"(?<![A-Za-z])([ST]\d)(?!\d)", name); first = next((l for l in text.splitlines() if l.strip() and not l.startswith("#")), "").lower()
    if m and "date" in first and "nr" in first:                                # a filled table of testkit/templates
        with tempfile.TemporaryDirectory() as t:
            f = os.path.join(t, "x.csv"); open(f, "w", encoding="utf-8").write("\n".join(l for l in text.splitlines() if not l.startswith("#"))); R = [r for r in T.read_csv(f) if any(r.values())]
        if not R: raise Stop(f"{name} is an empty form: there is no try in it.")
        for i, r in enumerate(R): r["row_id"] = r.get("row_id") or "csv" + hashlib.sha1((m[1] + json.dumps(r, sort_keys=True) + str(i)).encode()).hexdigest()[:9]; r["place"] = r["who"] = ""
        return [("kit", kit_text({m[1]: R}))], []
    P = re.split(r"^#?\s*(straight up:|sand test[^\n]*:)\s*$", text, flags=re.M | re.I); o, said = [], []
    for h, b in [("", P[0])] + list(zip(P[1::2], P[2::2])):
        b = re.sub(r"^([^\n,]*,\s*\d+\s*,\s*)(locked|free|turned|half speed)\s*,", r"\1cart \2,", b, flags=re.M | re.I); b = re.sub(r"^(?:loose |dry |beach )?sand(,\s*\d+\s*,\s*(?:cart |one scoop))", r"dry sand\1", b, flags=re.M | re.I); b, s = torn(b); said += s; b, s = again(b); said += s; b, s = cell_units(b); said += s; b, s = unit(b); said += s
        if re.search(r"^[^\n]*,\s*(cart (locked|free|turned|half speed)|one scoop)\s*,", b, re.M | re.I): b, s = sandy(b); said += s
        rows = [l for l in b.splitlines() if l.strip() and not l.lstrip().startswith("#")]
        if not any("piece" in l.lower() for l in rows[:1]): continue
        if len(rows) < 2: continue
        sand = bool(re.search(r"^[^\n]*,\s*(cart (locked|free|turned|half speed)|one scoop)\s*,", b, re.M | re.I)) and not re.search(r"^[^\n]*,\s*(thick stick|long screw|middle stick)\s*,", b, re.M | re.I)
        if not sand:                                                            # pulls 81 and up of the thick stick are the one hour test, a test of its own
            one_ = [l for l in rows[1:] if re.match(r"^[^,]*,\s*(8[1-9]|9[0-5])\s*,\s*thick stick\s*,", l, re.I)]
            if one_:
                c_ = [next(csv.reader([l])) + [""] * 7 for l in one_]; d_ = re.search(r"^#\s*typed on (\d{4}-\d\d-\d\d)", b, re.M); t_ = (f"# typed on {d_[1]}\n" if d_ else "") + "hour_pull,ground,hour_kg,end,note\n" + "".join(f"{c[1].strip()},{c[0].strip()},{c[3].strip()},{c[5].strip()},\"{', '.join(x.strip() for x in c[6:] if x.strip())}\"\n" for c in c_); own_test("onehour", t_); o.append(("paper:onehour", t_))
                b = "\n".join(l for l in b.splitlines() if l not in one_); rows = [l for l in rows if l not in one_]
                if len(rows) < 2: continue
        o.append(("sand" if sand else "up" if h.lower().startswith("straight") or re.search(r"_up\b", name) else "garden", b.strip() + "\n"))
    if not o: raise Stop(f"I do not know what is in {name}. I can read what the two phone pages save (\"Send all results\", \"Save the table\"), and the tables in docs/next_version/anchor_tests/first_numbers/paper. " + ("There are names of columns in it, but no pull." if "piece" in text.lower() else "Is it the right file?"))
    return o, said
def invented(name, text):
    """None, or how I noticed"""
    m = F.FAKE.search(text) or F.FAKE.search(name)
    if m: i = text.find(m[0]); return f"the word {m[0].upper()} stands in " + (f"line {text[:i].count(chr(10)) + 1}" if i >= 0 else "the name of the file")
    ids = lambda t: set(re.findall(r'"row_id"\s*:\s*"([^"]+)"', t)); mine = ids(text); ours = set().union(*(ids(open(x, encoding="utf-8").read()) for x in glob.glob(os.path.join(F.H, "pretend", "*.txt"))))
    return "most of its numbers are the ones of our own example" if len(mine & ours) > .5 * len(mine) > 0 or F.is_fake(text, name) else None


# ---------------------------------------------------------------- keeping
def eyes(was, text, replace, what="push"):
    """every start of the ruler writes its own small table: all of them together, each push once"""
    a, b = paper_rows(was)[1], paper_rows(text)[1]; key = lambda r: (r["day"], r["clock"], r[what]); A = {key(r): r for _, r in a}; other = [r for _, r in b if key(r) in A and A[key(r)] != r]
    if other and not replace: raise Stop(f"{what.capitalize()} {other[0][what]} of {other[0]['day']}, {other[0]['clock']}: I already have other numbers. Is the new one right? Then start me again with --replace. Nothing was changed.")
    A.update({key(r): r for _, r in b}); h = list(dict.fromkeys(list(paper_rows(was)[0]) + list(paper_rows(text)[0]))); o = io.StringIO(); w = csv.writer(o, lineterminator="\n"); w.writerow(h); [w.writerow([A[k].get(c, "") for c in h]) for k in sorted(A)]; return o.getvalue()
def pulls_of(t):
    """[(ground, round, piece, kilos or None, end)] of a table of pulls, as it was typed"""
    o = []
    for l in t.splitlines():
        c = [x.strip() for x in next(csv.reader([l]))] if l.strip() and not l.lstrip().startswith("#") else []
        if len(c) > 5 and c[1].isdigit(): o.append((c[0].lower(), int(c[1]), c[2].lower(), float(c[3]) if re.fullmatch(r"\d+(\.\d+)?", c[3]) else None, c[5].lower()))
    return o
def runs(R):
    """[1, 2, 3, 7] -> 1 to 3, 7"""
    R = sorted(set(R)); o = []
    for r in R:
        if o and o[-1][1] == r - 1: o[-1][1] = r
        else: o.append([r, r])
    return ", ".join(f"{a} to {b}" if b > a else str(a) for a, b in o)
def own_numbers(text, was=""):
    """the phone page starts every new ground at round 1. Two grounds with the same round numbers: the second one gets 20 more, always the same, so that the file may come again. (text, what was said)"""
    first = {}; [first.setdefault((r, p), (g, kg)) for g, r, p, kg, _ in pulls_of(was) + pulls_of(text) if r <= 20]; main = next((g for g, *_ in pulls_of(was) + pulls_of(text)), ""); move = {g for g, r, p, kg, _ in pulls_of(text) if g != main and r <= 20 and first[r, p][0] != g and first[r, p][1] != kg}
    if not move: return text, []
    def one(l):
        c = l.split(",", 2); return f"{c[0]},{int(c[1]) + 20},{c[2]}" if len(c) == 3 and c[0].strip().lower() in move and c[1].strip().isdigit() and int(c[1]) <= 20 else l
    return "\n".join(one(l) for l in text.split("\n")), [f"The rounds in {g} had the same numbers as the ones in {main}. I call them {runs(r + 20 for h, r, *_ in pulls_of(text) if h == g and r <= 20)}." for g in sorted(move)]
def reason(text, said):
    """why a garden pull does not count: the older program calls everything a stone or a slipped cord, the form says more"""
    m = re.match(r"Line (\d+) (\([^)]*\)): left out, (it was called a|the cord slipped off)", said)
    if not m: return said
    c = [x.strip() for x in next(csv.reader([text.splitlines()[int(m[1]) - 1]]))]; note = ",".join(c[6:]); who = f"Line {m[1]} {m[2]}: left out, "
    if "done anew" in note: return who + "the whole round was done again, only the new pulls count."
    if c[5].lower() == "slipped": return who + "\"other\" on the form: the scale went off or the cord slipped" + (f" (noted: {note.strip()})" if re.search("[A-Za-z]{4}", re.sub(r"\bslip\b", "", note)) else "") + "."
    return who + "it was called a stone." if c[5].lower() == "stone" and not re.search(r"jerk|rain|slipp|no film|battery", note, re.I) else said
def twice(t):
    """one page, two photos, two sets of round numbers: three rounds or more with the same kilos in the same pieces are no accident"""
    P = [p for p in pulls_of(t) if p[3] is not None]; seen_ = {}
    for r in sorted({p[1] for p in P}):
        k = tuple(sorted((p[2], p[3]) for p in P if p[1] == r))
        if len(k) >= 2: seen_.setdefault(k, []).append(r)
    same = [v for v in seen_.values() if len(v) > 1]
    if len(same) >= 3: raise Stop(f"Rounds {runs(v[1] for v in same)} hold exactly the same kilos as rounds {runs(v[0] for v in same)}. One page photographed twice, or typed twice? Every pull counts once. Give the table again without the copy. Really pulled twice with the same numbers? Then look at the films first. Nothing was changed.")
    d = [(p[1], p[2], p[3]) for p in pulls_of(t) if p[3] is not None and p[4] not in ("stone", "broke", "other")]; w = [x for x in dict.fromkeys(d) if d.count(x) > 1]
    if len(w) >= 6: raise Stop(f"{len(w)} pulls stand twice in this table, in rounds {runs(x[0] for x in w)}. One page photographed twice? Give each pull once. A second morning in the garden? Its rounds are called 7 to 12. Nothing was changed.")
def jump(P):
    """did the scale change its unit in the middle? P: (round, piece, kilos). All pieces of some rounds in a row about 2.2 times (pounds) or 9.8 times (newtons) the others"""
    N_ = sorted({r for r, _, _ in P}); W_ = sorted({p for _, p, _ in P}); best, L = None, math.log
    def rest(B, k):                                                            # how far the pulls lie from the middle of their piece when the rounds in B are divided by k
        v = {w: [L(x / (k if r in B else 1)) for r, p, x in P if p == w and x > 0] for w in W_}; return sum(abs(x - st.median(a)) for a in v.values() if a for x in a)
    plain_ = rest(set(), 1)
    for i in range(len(N_)):
        for j in range(i, len(N_)):
            B = set(N_[i:j + 1])
            if len(B) == len(N_): continue
            q = [st.median(a) / st.median(b) for w in W_ for a, b in [([x for r, p, x in P if p == w and r in B], [x for r, p, x in P if p == w and r not in B])] if a and len(b) >= 1 and st.median(b) > 0]
            for name, k in (("pounds", 2.205), ("newtons", 9.81)):
                if len(q) >= 2 and all(.8 < x / k < 1.25 for x in q) and rest(B, k) < .6 * plain_ and (best is None or rest(B, k) < best[3]): best = (B, name, k, rest(B, k))
    return best and f"round{'s' if len(best[0]) > 1 else ''} {runs(best[0])}: every piece about {best[2]:.1f} times as much as in the other rounds. Was the scale off in between, and did it come back in {best[1]}? Look at the letters beside the number in the film. It is {best[1]}: write the letters behind each of those numbers ({'17.2 lb' if best[1] == 'pounds' else '60 N'}), I change them, and give the table with --replace"
HEADS_ = ("dry run D and S kg", "helper_push_kg", "cart and load kg", "wheels cm high and wide", "dry and loose down to cm", "every cut ran flat")
def heads(was, text, replace):
    """the lines above the table: a value that comes later is taken over, another value is asked back. (new text of the old table, changed?)"""
    find = lambda t, n: re.search(rf"^#[ \t]*{re.escape(n)}[ \t]*[:=][ \t]*(\S[^\n]*)$", t, re.M | re.I); o, n_ = was, 0
    for n in HEADS_ + ("scale checked with 2 litres of water",):
        a, b = find(was, n), find(text, n)
        if not b or a and a[1] == b[1]: continue
        if a and not replace and "not measured" not in a[1].lower(): raise Stop(f"The line \"{n}\": I already have {a[1]}, the new table says {b[1]}. Is the new one right? Then start me again with --replace. Nothing was changed.")
        o = o.replace(a[0], b[0]) if a else b[0] + "\n" + re.sub(rf"^#[ \t]*{re.escape(n)}[ \t]*[:=][ \t]*$\n?", "", o, flags=re.M | re.I); n_ += 1
    if find(o, "scale checked with 2 litres of water"): o = re.sub(r"^#[ \t]*two litres showed[^\n]*\n", "", o, flags=re.M)
    if find(o, "helper_push_kg"): o = o.replace("# the helper's push was asked for: not measured\n", "")
    if "# no more rounds" in text and "# no more rounds" not in o: o = "# no more rounds\n" + o; n_ += 1
    g = re.search(r"^# grounds: two[^\n]*", text, re.M); soils = lambda t: {p[0] for p in pulls_of(t)}          # asked once: the answer stays, as long as no third ground comes
    if g and "# grounds:" not in o and len(soils(o) | soils(text)) == 2: o = g[0] + "\n" + o; n_ += 1
    for x in F.ended_in(text) - F.ended_in(o): o = f"# ended: {x}\n" + o; n_ += 1
    return o, bool(n_)
def keep(P, kind, text, replace):
    """puts one part into its place. True = something new"""
    def lines(t):
        o = {}
        for l in t.splitlines():
            c = [x.strip() for x in next(csv.reader([l]))] if l.strip() and not l.lstrip().startswith("#") else []
            if len(c) > 5 and c[1].isdigit(): o[c[1], c[2].lower(), tuple(c[3:6]) if c[5].lower() in ("stone", "broke") else "again" if re.search(r"\bagain\b", ",".join(c[6:]), re.I) else ""] = tuple(f"{float(x):g}" if re.fullmatch(r"\d+(\.\d*)?", x) else x for x in c[3:5]) + (c[5].lower(),)
        return o
    def put(f, t): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(t)
    if kind == "kit":
        rows = T.pasted(text)["rows"]; val = lambda r: {k: v for k, v in r.items() if v not in ("", None)}; ids = {(t, r.get("row_id")): val(r) for t, v in rows.items() for r in v}; old = {}
        for f in sorted(glob.glob(os.path.join(P.kit, "*.txt")) + glob.glob(os.path.join(P.kit, "*.json"))):
            d = T.pasted(open(f, encoding="utf-8-sig").read())
            if d: old[f] = {(t, r.get("row_id")): val(r) for t, v in d["rows"].items() for r in v}
        if any(all(o.get(k) == v for k, v in ids.items()) for o in old.values()): return False
        gone = []
        for f, o in old.items():
            same = set(o) & set(ids)
            if not same: continue
            if set(o) <= set(ids) or replace: gone.append(f); continue
            raise Stop(f"I already have {len(o)} tries in {os.path.basename(f)}. The new file has {len(same)} of them, but {len(o) - len(same)} are missing in it. Did the phone lose something? Is the new file right all the same? Then start me again with --replace. Nothing was changed.")
        for f in gone: os.remove(f)
        day = max((r.get("date", "") for v in rows.values() for r in v), default="") or "no_day"; h = hashlib.sha1(text.encode()).hexdigest()[:6]; put(os.path.join(P.kit, f"GrappStar_tests_{day}_{h}.txt"), text); return True
    f = {"garden": P.garden, "sand": P.sand, "up": P.up}.get(kind) or os.path.join(P.raw, kind.split(":")[1] + ".csv")
    if kind == "garden":
        high = [p for p in pulls_of(text) if p[2] in F.THREE and p[3] and p[3] > 15.75 and not any(f",{p[1]},{p[2]}," in l and "sure" in l.lower() for l in text.splitlines())]
        if high: raise Stop(f"Round {high[0][1]}, {high[0][2]}: {high[0][3]:g} kg" + (f", and {len(high) - 1} more" if len(high) > 1 else "") + ", but the page says stop at 15. Which letters stand beside the number in the film" + F.film(high[0][1], high[0][2]) + "? Pounds: write the number as it was shown and lb behind it (17.2 lb), I change it. Newtons: 60 N. In every pull that shows them. It really was so? Write \"sure\" into the note. Nothing was changed.")
    if kind == "garden": text = own_numbers(text, open(f, encoding="utf-8").read() if os.path.exists(f) else "")[0]
    if kind == "sand": text = re.sub(r"^#[ \t]*no more rounds.*$", "# ended: dry sand", text, flags=re.M | re.I)
    if kind in ("garden", "sand"): twice(text)
    if not os.path.exists(f): put(f, text); return True
    was = open(f, encoding="utf-8").read()
    if was == text: return False
    if kind in ("paper:eye", "paper:slip"):
        what = SEES[kind[6:]][1]; t = eyes(was, text, replace, what)
        if paper_rows(t)[1] == paper_rows(eyes(was, was, True, what))[1]: return False
        put(f, t); return True
    if kind == "paper:drill":                                                  # two visits, two photos: the part that is not in the new table stays
        part = lambda t: {w: [l for l in t.splitlines() if l.startswith(w + ",") and re.search(r",(right|wrong)?,[^,]*,[^,]*,[^,]*\d", l)] for w in ("first", "repeat")}; a, b = part(was), part(text); gone = [w for w in a if a[w] and not b[w]]
        if gone and b["first"] + b["repeat"]: head = [l for t in (was, text) for l in t.splitlines() if l.startswith("#")]; text = "\n".join(list(dict.fromkeys(head)) + ["part,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,pull_kg,note,wet"] + [l + "," * (11 - l.count(",")) if l.count(",") < 11 else l for w in ("first", "repeat") for l in (b[w] or a[w])]) + "\n"
        # dry or moist is often answered later: the same tries with one word more
        cut = lambda t: [",".join(l.split(",")[:10]) for l in t.splitlines() if re.match("(first|repeat),", l)]; wet = lambda t: [(l.split(",") + [""] * 2)[11].strip() for l in t.splitlines() if re.match("(first|repeat),", l)]
        if was != text and cut(was) == cut(text) and all(not a or a == b for a, b in zip(wet(was), wet(text))) and any(wet(text)): put(f, text); return wet(was) != wet(text)
        if was == text: return False
    if ":" in kind and not replace:                                            # another evening, the same page with more in it: nothing that was there has changed
        cells_ = lambda t: [[x.strip() for x in next(csv.reader([l]))] for l in t.splitlines() if l.strip() and not l.startswith("#")]; A_, B_ = cells_(was), cells_(text)
        if A_ and B_ and A_[0] == B_[0] and len(B_) >= len(A_) and all(len(a) <= len(b) and all(not x or x == y for x, y in zip(a, b)) for a, b in zip(A_, B_)): put(f, text); return True
    if ":" in kind:
        if set(was.splitlines()) - set(text.splitlines()) and not replace and any(re.search(r"\d", l) for l in set(was.splitlines()) - set(text.splitlines()) - {l for t in EMPTY.values() for l in t.splitlines()}): raise Stop(f"I already have a table of this test, with other numbers ({os.path.relpath(f, P.root)}). Is the new one right? Then start me again with --replace. Nothing was changed.")
        put(f, text); return True
    was = corrected(was, text); was, new_head = heads(was, text, replace); a, b = lines(was), lines(text)
    for k in set(a) & set(b):                                                  # one page has only the highest number, the other one both: the fuller line stays
        if a[k][0] == b[k][0] and a[k][2] == b[k][2] and "" in (a[k][1], b[k][1]) and a[k] != b[k]:
            full = max(a[k], b[k], key=lambda x: len(x[1])); fix = lambda t: "\n".join(re.sub(r"^([^,]*,[^,]*,[^,]*,[^,]*),[^,]*,", lambda m: f"{m[1]},{full[1]},", l) if set(lines(l)) == {k} else l for l in t.splitlines()) + "\n"
            new_head |= a[k] != full; was, text = fix(was), fix(text)
    a, b = lines(was), lines(text); other = [k for k in a if k in b and a[k] != b[k]]
    if other and not replace: k = other[0]; raise Stop(f"Round {k[0]}, {k[1]}: I already have {a[k][0]} kg, the new file says {b[k][0]} kg" + (f" ({len(other)} such lines)" if len(other) > 1 else "") + ". " + (f"Is it another morning? In the garden its rounds are called 7 to 12, and nothing of day one may be replaced. " if kind == "garden" and len(other) > 5 else "") + "Is the new one right? Then start me again with --replace. Nothing was changed.")
    if set(b) <= set(a) and not other:
        if new_head: put(f, was)
        return new_head
    if set(a) <= set(b) or replace: put(f, heads(text, was, True)[0] if not replace else text); return True
    typed = [m[1] for t in (was, text) for m in [re.search(r"^#\s*typed on (.*)$", t, re.M)] if m]; twice(was + "\n" + "\n".join(l for l in text.splitlines() if set(lines(l)) and not set(lines(l)) & set(a))); body = lambda t: [l for l in t.splitlines() if l.strip() and not l.startswith("#")]; rest = [l for l in was.splitlines() if l.startswith("#") and "typed on" not in l]
    new = [l for l in body(text)[1:] if not set(lines(l)) & set(a)]; put(f, again("\n".join(([f"# typed on {'; '.join(typed)}"] if typed else []) + rest + body(was) + new) + "\n")[0]); return True


# ---------------------------------------------------------------- five sentences for each test
k1 = lambda v: ", ".join(f"{x:.1f}" for x in v)
def _nr(x): return "-" if x is None else f"{x:.0f}" if abs(x) >= 20 else (r1(x) if x >= 0 else f"{x:.1f}").rstrip("0").rstrip(".")
def r1(x):
    """one digit behind the point, rounded as at school: 5.25 is 5.3"""
    return f"{int(x * 10 + .5 + 1e-9) / 10:.1f}"
def upto(x): return r1(x) if x < 9.95 else f"{x:.0f}"
def guess(P, want):
    """one sentence: what we said before, what was measured"""
    old = sys.modules.get("analyse"); sys.modules["analyse"] = T
    try: D = N.Data(P.kit, P.guess); L = {q["id"]: q for q in N.score(D)}
    finally: sys.modules.update(analyse=old) if old else sys.modules.pop("analyse", None)
    o = []
    for i, w in want:
        q = L.get(i)
        if not q or q["value"] is None: continue
        lo, hi = float(q["low"]), float(q["high"]); t = q["unit"] == "times"; u = " times as much" if t else " " + q["unit"]; nr = lambda x: (f"{x:.2f}" if t else _nr(x)); best = f"{nr(float(q['best']))} ({nr(lo)} to {nr(hi)})" if lo != hi else nr(lo); o.append(f"{w}: we said {best}{u}, you measured {nr(q['value'])}" + (" in the middle round" if t else "") + ". " + {"inside": "That fits." if lo <= q["value"] <= hi or q["unit"] == "times" else "That fits, within what a ruler or a scale can read.", "too few tries": "Too few tries to judge us.", "stopped too early to say": "You stopped at the limit, so nobody can say."}.get(q["word"], "Our guess was wrong."))
    return " ".join(o) or "We had written down no guess for this."
GUESSED = {"Ribs on the wheels": (("RIBS-smooth", "Smooth wheels"), ("RIBS-ring", "With ribs"), ("RIBS-pairs", "Pairs won by the ribs")), "Does the small scoop bite": (("DIGIN-SCOOP-30cm-2", "Dropped from 30 cm"), ("DIGIN-SCOOP-1m-2", "Dropped from 1 m"))}
def auto_guesses(P, S5, more=()):
    """the first hour typed on the phone or on paper: its values for the list of guesses, which cannot read them itself"""
    g = lambda p, h: [r for r in S5 if r["press_g"] == p and r["hole"] == h][:3]; o = dict(more)
    for i, (p, h) in dict(zip(("600", "900", "1500", "hole"), ((600, False), (900, False), (1500, False), (900, True)))).items():
        v = g(p, h)
        if v and all(r["depth_cm"] is not None for r in v): o[f"FIRSTHOUR-{i}-depth"] = (st.median(r["depth_cm"] for r in v), len(v))
        if v and i in ("900", "hole"): o[f"FIRSTHOUR-{i}-holds"] = (sum(r["peak_kg"] >= 2.5 for r in v), len(v))
    t = [r["turning_g"] for r in S5 if r["turning_g"] is not None]
    if t: o["FIRSTHOUR-turning"] = (st.median(t), len(t))
    was = [l for l in open(P.hand, encoding="utf-8").read().splitlines() if l.strip() and "by after_a_test" not in l] if os.path.exists(P.hand) else ["id,value,tries,note"]; have = {l.split(",")[0] for l in was}; new = [f"{k},{round(v, 2):g},{n},{'at least: stopped there, ' if k.startswith('SAND-stick') and v >= 5.9 else ''}by after_a_test" for k, (v, n) in o.items() if k not in have]
    if new or len(was) > 1: open(P.hand, "w", encoding="utf-8").write("\n".join(was + new) + "\n")
    elif os.path.exists(P.hand): os.remove(P.hand)
def drill_guesses(P, rows, day="9"):
    """page 4 typed by hand, once every line of ordinary ground has its three tries: its values for the list of guesses, by the same filter that the list has for the test kit"""
    o = {}
    if any(sum((r["ground"], r["push_g"], r["lean_deg"], r.get("way") or "right", r.get("part") or "first") == ("ordinary", p, l, w, "first") for r in rows) < 3 for p, l, w in ((150, 45, "right"), (150, 45, "wrong"), (1000, 45, "right"), (150, 20, "right"))): return o
    for q in csv.DictReader(open(os.path.join(CODE, "docs/report/predictions/predictions.csv"), encoding="utf-8")) if rows else ():
        if not (q.get("read") or "").startswith("S2|") or " " in q["fixed"] and str(day)[:10] <= q["fixed"][:10]: continue
        _, what, only = q["read"].split("|"); w = dict(x.split("=") for x in only.split(";")); v = [r["mm40"] for r in rows if what != "pull_kg" and r.get("mm40") is not None and (r.get("part") or "first") == ("first" if any((x.get("part") or "first") == "first" and str(x.get("push_g")).removesuffix(".0") == w.get("push_g") and str(x.get("lean_deg")).removesuffix(".0") == w.get("lean_deg") for x in rows) else "repeat") and all((r.get("way") or "right") == x if k == "turned" else r.get(k) == x or str(r.get(k) or "").removesuffix(".0") == x for k, x in w.items())]
        if len(v) >= int(q["tries"]): v = v[:int(q["tries"])]; o[q["id"]] = (sum(x > 20 for x in v) if what.startswith("count") else st.median(v), len(v))
    return o
def page_guesses(P, R, A, day):
    """answers of pages 5, 6 and 9 for the list of guesses: the door, the ten more, only pressed, and line B of the scoop. A test of 24 December or earlier: the guesses written on that evening do not count for it"""
    o, first = {}, [r for r in A if (r.get("part") or "first") == "first"]; ten = lambda p, l: [r["mm40"] for r in A if r.get("part") == "repeat" and (r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right") == ("ordinary", p, l, "right") and r.get("mm40") is not None]
    full = all(sum((r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right") == ("ordinary", p, l, w) for r in first) >= 3 for p, l, w in ((150, 45, "right"), (150, 45, "wrong"), (1000, 45, "right"), (150, 20, "right")))
    late = str(day)[:10] > "2026-12-24"
    f = os.path.join(P.raw, "drill.csv")
    if late and os.path.exists(f):          # the kilos stand only on the paper page
        for p in ("150", "1000"):
            v = [x for x in (number(i, r, "pull_kg", *LIM("drill_pull_kg"), "kg") for i, r in paper_rows(open(f, encoding="utf-8").read())[1] if (r.get("part") or "first", r.get("ground"), r.get("push_g"), r.get("lean_deg"), r.get("way") or "right") == ("first", "ordinary", p, "45", "right")) if x is not None]
            if len(v) >= 3: o[f"DRILLPULL-{p}"] = (st.median(v[:3]), 3)
    if full:
        m = re.search(r"Plan (YES|HALF|NO)", M.bite(first, T)["sentence"])
        if m and late: o |= {"DOOR-yes": (m[1] == "YES", 1), "DOOR-no": (m[1] == "NO", 1)}
        if m and m[1] == "YES":
            a, b = ten(150, 45), ten(50, 20)
            if len(a) >= 10 and late: o["AGAIN-lean-150"] = (sum(x > 20 for x in a[:10]) >= 5, 10)
            if len(b) >= 10: o |= {"AGAIN-flat-50-A": (st.median(b[:10]), 10), "AGAIN-flat-50-B": (st.median(b[:10]), 10), "AGAIN-flat-50-start": (sum(x > 20 for x in b[:10]) >= 5, 10)}
            q = re.search(r"^# only pressed, not turned, mm of the first 5:[ \t]*(\S[^\n]*)$", open(f, encoding="utf-8").read(), re.M) if os.path.exists(f) else None; v = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", re.sub(r",(?=\s)", " ", q[1]))] if q else []
            if q and len(v) != 5: v = [float(x) for x in re.findall(r"\d+", q[1])]          # 3,4,2,5,3 without a space
            if len(v) == 5 and len(a) >= 5: o |= {"PRESSONLY-depth-A": (st.median(v), 5), "PRESSONLY-depth-B": (st.median(v), 5), "PRESSONLY-pairs": (sum(x - y >= 5 for x, y in zip(a, v)), 5)}
    L = {q["start"]: q for q in next((b["lines"] for b in R.get("S9", [])), [])}.get("hand")
    if L and L["yes"] is not None and (L["yes"] >= 8 or L["n"] - L["yes"] >= 3): o["SCOOP-B-yes"] = (L["yes"] >= 8, 1)
    return {k: (float(v), n) for k, (v, n) in o.items()}
def own_guess(f, v):
    """the student's own guess on page 4, one sentence, if it was typed in"""
    n = head_(open(f, encoding="utf-8").read(), "own guess, how many of 3 go in") if os.path.exists(f) else None
    return f"Your own guess on the page: {n:g} of 3 go in at 150 g. Past 2 cm it was {sum(x > 20 for x in v)} of {len(v)}. " if n is not None and v else ""
TONIGHT = dict(drill="Say the sentence of page 5, \"Tell an adult\", to an adult.", drops="Tell an adult: is the big scoop printed or not, and how many of 10 said so?")
def corrected(was, text):
    """the phone page writes "changed, was 5, long screw, 4.7 kg, out" behind a pull that was corrected there: that old line goes, nobody has to be asked"""
    num_ = lambda x: f"{float(x):g}" if re.fullmatch(r"\d+(\.\d*)?", x or "") else ""; cells = lambda l: [x.strip() for x in next(csv.reader([l]))] if l.strip() and not l.lstrip().startswith("#") else []; key = lambda c: (c[1], c[2].lower(), num_(c[3]), c[5].lower())
    new = [c for l in text.splitlines() for c in [cells(l)] if len(c) > 6 and c[1].isdigit()]; now = {key(c) for c in new}; old = {(r, p.lower(), num_(k), e) for c in new for m in [re.search(r"changed, was (.*)$", ",".join(c[6:]))] if m for r, p, k, e in re.findall(r"(\d+), ([A-Za-z' ]+), ([\d.]+|no)(?: / [\d.]+)? kg, (\w+)", m[1])} - now
    return "\n".join(l for l in was.split("\n") if not (len(c := cells(l)) > 5 and c[1].isdigit() and key(c) in old))
def sand_strip(text, which):
    """the kilos in the order of page 12, to read against the paper: a column for each round"""
    W = dict(L="cart locked", F="cart free", T="cart turned"); at = {(p[1], p[2]): p for p in pulls_of(text)}; o = []; old_ = any(k == W["F"] and r > 3 for r, k in at); O = ORDERS("docs/next_version/which_ground", "sand_short", *(("OLD_ORDER",) if old_ else ())); show_ = lambda p: "empty" if not p else (f"{p[3]:g}" if p[3] is not None else "-") + ("" if p[4] == "out" else f" ({p[4]})")
    for r in range(1, 7):
        v = [at.get((r, W[c])) for c in O[r]]
        if any(v): o.append(f"- Round {r}: " + ", ".join(map(show_, v)))
    if not old_ and any(at.get((r, W["F"])) and at[r, W["F"]][3] is not None for r in (1, 2, 3)): o.append("- Extra, FREE wheels: " + ", ".join(show_(at.get((r, W["F"]))) for r in (1, 2, 3)))
    st_ = head_(text, STICK); o += [f"- S, wooden stick: {st_:g}"] if o and st_ is not None else []
    return ["", "TWO MINUTES, TWO PEOPLE: one reads page 12 aloud, box by box. The other looks here", *o, "- Another number on the paper? The paper is right. Correct it and send it once more."] if o else []
def garden_step(P, soil, two, early, over):
    """(the one next step after a garden morning that is not the last one, what must be looked up tonight, whole rounds). P: pulls_of() the table, one ground. Rounds from 16 on are rounds done again on the phone page"""
    main = [p for p in P if p[2] in F.THREE and p[1] <= F.STEP1]; ok = lambda p: p[3] is not None and p[4] in ("out", "limit"); there = {}; [there.setdefault(p[1], {}).setdefault(p[2], []).append(p) for p in main if p[3] is not None or p[4] in ("stone", "broke", "other", "slipped")]
    whole = F.A.whole_rounds([dict(round=p[1], piece=p[2], end=p[4] if ok(p) else "stone") for p in main if p[3] is not None or p[4] in ("stone", "broke", "other", "slipped")])[0]; norm = [r for r in there if r < F.AGAIN]; redo = [r for r in there if r >= F.AGAIN]; bad = [r for r, v in there.items() if any(not any(map(ok, L)) for L in v.values())]
    gone = [r for r in range(min(norm), max(norm) + 1) if r not in there] if norm else []; gone = gone if len(gone) > len(redo) - len(bad) else []          # a void round may be left empty when its new one is there
    holes = [f"round {r}, no kilos at all" for r in gone] + [f"round {r}, {' and '.join('the ' + n for n in F.THREE if n not in v)}" for r, v in sorted(there.items()) if r not in bad and len(v) < 3]
    stop_ = [f"round {p[1]}, {p[2]}: {p[3]:g} kg is the stop number, but it says \"out\". Did you stop there? Then write \"limit\"" for p in main if p[4] == "out" and p[3] is not None and 14.7 <= p[3] <= 15.75]
    far = [f"round {p[1]}, {p[2]}: {p[3]:g} kg, far from the other pulls of this piece. Read the box and the film once more{F.film(p[1], p[2], p[-1] if isinstance(p[-1], str) else '')}. It stays in" for p in main if ok(p) for o in [[q[3] for q in main if q is not p and ok(q) and q[2] == p[2]]] if len(o) >= 3 and p[4] == "out" and not st.median(o) / 2.5 <= p[3] <= st.median(o) * 2.5]
    look = ([f"There is nothing in the table for {'; '.join(holes[:4])}" + (f" and {len(holes) - 4} more" if len(holes) > 4 else "") + ". Look at the form. Forgotten: type it in. Not pulled, or no film: end \"stone\", with that word in the note"] if holes else []) + [x[0].upper() + x[1:] for x in stop_ + far]
    n12, all12, k8 = F.A.begun([dict(round=p[1], piece=p[2], end=p[4] if ok(p) else "stone") for p in main if p[3] is not None or p[4] in ("stone", "broke", "other", "slipped")]); need, days, top = max(F.A.NEED - k8, 1) if all12 else 12 - n12, max(norm, default=0) > 6, max(norm, default=0)
    if over: step = "This ground is closed. A new garden test starts with round 1 on a new page."
    elif two: step = f"{need} more rounds in {soil}, called {top + 1} and up, never 1 to {top} again."
    elif top < 6: step = f"the other {need} rounds, on the patch beside it, from round {top + 1} on."
    elif not days: step = "the second garden morning, rounds 7 to 12, on the patch beside it." + (f" {6 - whole} round{'s are' if whole < 5 else ' is'} not whole: do {'them' if whole < 5 else 'it'} once more in the rows \"again\" of page 8, if there is time. At least {F.A.NEED} must be whole in the end." if whole < 6 else "")
    elif top < 12: step = f"another morning in the same ground: {need} more rounds, from round {top + 1} on."
    else: step = f"a third morning in the same ground: {need} more round{'s' if need > 1 else ''}, in the rows \"again\" of page 8."
    return step, look, whole
def strip(P):
    """the kilos by the number of the slip, in the order of the reader's strip: two people read them against each other. No piece is named. A sum cannot find two swapped slips, the pieces are too alike"""
    O = ORDERS("docs/next_version/anchor_tests", "garden_order"); W = dict(T="thick stick", L="long screw", M="middle stick"); n = [p for p in P if p[1] <= 12 and p[2] in F.THREE]; late = any(p[1] > 6 for p in n); at = {(p[1], p[2]): p for p in n}; o = []
    for r in range(7, 13) if late else range(1, 7):
        for j, c in enumerate(O[r], 1):
            p = at.get((r, W[c])); o.append(f"{3 * (r - 1) + j}: " + ("empty" if not p else (f"{p[3]:g}" if p[3] is not None else "-") + ("" if p[4] == "out" else f" ({p[4]})")))
    return ["", "TWO MINUTES, TWO PEOPLE: one reads the strip aloud, one looks here. Slip number: kilos", "- " + ", ".join(o), "- Another number on the strip? The strip is right. Correct it and send it once more. A void round may be empty here: leave it. Everything the same? Then no two of these are swapped."] + [f"- Not in this list: {x_}. Compare these on the phone page, strip against page, piece by piece: the order in a row \"again\" is the one of the void round." for x_ in [" and ".join((["the rows \"again\" (slips 51 to 56, 61 to 66)"] if any(p[1] >= F.AGAIN and p[1] <= F.STEP1 for p in P) else []) + (["slips 37 and 38"] if any(p[2] == "stick in screw hole" for p in P) else []))] if x_] if n else []
def tonight(q):
    """what is left to do in the evening, for the small tests that have no evening page of their own"""
    k = q.get("job", q["key"])
    if k not in TONIGHT: return []
    say = TONIGHT[k]; done = not q["open"]
    return ["", "TONIGHT, ABOUT 10 MINUTES, A GUESS (pass it on too)", "- Copy all films of today to the computer, into a folder with the date. Do not delete them on the phone.", f"- One minute into a note on your phone, spoken or written, your own words, the date first: {ASK[k][0]}"] + [f"- {say} That is enough for today." if done else "- No answer yet. That is fine, go on another day."]
def nice(d):
    try: return datetime.date.fromisoformat(d).strftime("%-d %B %Y")
    except ValueError: return d
def days_of(rows): v = sorted({r["date"] for r in rows if r.get("date")}); return " and ".join(nice(d) for d in ([v[0], v[-1]] if len(v) > 1 else v))
def span(P, pulls):
    """from the lowest to the highest that we had guessed for these pieces in this soil"""
    f = os.path.join(P.guess, "predictions.csv"); f = f if os.path.exists(f) else os.path.join(CODE, "docs/report/predictions/predictions.csv"); R = {q["id"]: q for q in csv.DictReader(open(f, encoding="utf-8"))}; q = [R[k] for k in {f"GARDEN-{p['piece'].replace(' ', '_')}-{p['soil'].replace(' ', '_')}" for p in pulls} if k in R]
    return (min(float(x["low"]) for x in q), max(float(x["high"]) for x in q)) if q else (0, 0)
CAME_FREE = re.compile(r"(wheels?|pins?|cord|knot|tape)\b[^,;]*\b(free|loose|open|out|off|turned|slipped|by themselves)|(came|got|went) (free|loose)", re.I)
def strange(W, text, one, kinds, kg_):
    """what a careful scientist would look at twice in a sand morning: one pull far from the others, a note that says something went wrong, a pull that was left out. Nothing is thrown away here; each time it says if the answer hangs on that round"""
    in_rounds = "cart free" in W.plan({k: {p["round"] for p in one if p["piece"] == k} for k in kinds}); said, look_, R = [], {}, [c for l in text.splitlines() if l.strip() and not l.startswith("#") for c in [[x.strip() for x in next(csv.reader([l]))]] if len(c) > 5 and c[2].lower() in kinds]
    for c in R:
        note = ", ".join(x for x in re.split("[,;]", ",".join(c[6:])) if re.search("[A-Za-z]{2}", x) and not re.match(r"\s*(scale showed \d|asked|sure\b|slow\b|first try|film|again)", x)).strip(); k, x = c[2].lower(), c[3]
        if c[5].lower() in ("broke", "stone", "slipped"): said.append(f"Round {c[1]}, {k[5:]}: left out, because the page says the whole round again after \"{c[5].lower()}\"" + (f". The scale had shown {x} kg" if x else "") + (f". Note: {note}" if note else "") + ". It stays written down here and in the table."); continue
        if note and x: look_.setdefault(c[1], []).append(f"round {c[1]}, {k[5:]}, {x} kg: the note says \"{note}\"" + (". Did locked wheels turn? Then this was not a locked pull: ask. Yes: write \"broke\" as its end, and the whole round again" if k == "cart locked" and CAME_FREE.search(note) else ". It was asked, the answer stands there" if re.search(r"\basked\b", ",".join(c[6:]), re.I) else ". Ask what they saw, and what the scale showed before and after"))
    for k in kinds:
        v = [(p["round"], p["kg"]) for p in one if p["piece"] == k]
        for rnd, x in v if len(v) >= 4 else ():
            m = st.median(y for q, y in v if q != rnd)
            if x > 2.5 * m or x < m / 2.5: look_.setdefault(rnd, []).append(f"round {rnd}, {k[5:]}: {r1(x)} kg{' with the push' if k == 'cart turned' else ''}, but the middle one of the others is {r1(m)} kg, " + (f"{x / m:.1f} times as much" if x > m else f"only {x / m:.1f} times as much" if x else "this one is 0") + ". Look at the film: 0.0 before the pull? A stone, a hole that was not refilled, the cord caught on something")
    def answer(rows):
        o = []
        for a, b in (("cart locked", "cart free"), ("cart free", "cart turned")) if in_rounds else ():
            if b in kinds and a in kinds: v = W.ratio(rows, a, b)[0]; w = sum(x > 1 for x in v); o.append("too few" if len(v) < 4 else "yes" if w >= W.enough(max(len(v), 5)) - (len(v) < 5) and st.median(v) >= 1.5 else "no" if w <= 2 else "in between")
        t = [p["kg"] for p in rows if p["piece"] == "cart turned"]
        if t: q = st.median(t) / kg_; o.append("too close to call" if close_call(st.median(t), kg_) else "half or more" if q > .5 else "under half")
        return o
    names_ = [n for n, k in ((("do free wheels help", "cart free"), ("are turned wheels easier than free ones", "cart turned")) if in_rounds else ()) + (("how much do turned wheels need", "cart turned"),) if k in kinds]; full = answer(one)
    for rnd, L in sorted(look_.items()):
        less = answer([p for p in one if p["round"] != rnd]); diff = [f"{n}: \"{b}\" instead of \"{a}\"" for n, a, b in zip(names_, full, less) if a != b]
        said += [f"{L[0][0].upper()}{L[0][1:]}." + "".join(f" And {x}." for x in L[1:]) + " It stays in. " + ("Without this round the answer would be another one, " + "; ".join(diff) + ". So the result hangs on one round: say both." if diff else "Without this round the answers stay the same.")]
    return said
def held(f):
    """the kilos of the paper page: how much a drill held when it was pulled at 5 cm. A fact only, the page has no yes or no for it before 5 cm"""
    if not os.path.exists(f): return ""
    v = {p: [x for x in (number(i, r, "pull_kg", *LIM("drill_pull_kg"), "kg") for i, r in paper_rows(open(f, encoding="utf-8").read())[1] if (r.get("ground"), r.get("push_g"), r.get("lean_deg"), r.get("way") or "right") == ("ordinary", p, "45", "right")) if x is not None] for p in ("150", "1000")}
    return "".join(f" Pulled there, it held {', '.join(f'{x:g}' for x in w)} kg ({n})." for w, n in ((v["150"], "150 g"), (v["1000"], "1 kg")) if w)
def out_of(n, k): return f" {k} more {'was' if k == 1 else 'were'} left out, with the reason in the file." if k else ""
def facts(P, day):
    """[one dictionary for each test that has numbers]"""
    o, tmp = [], tempfile.mkdtemp(); known = json.load(open(P.days)) if os.path.exists(P.days) else {}; when = lambda k: " and ".join(nice(x) for x in known.get(k, day).split(" and ")); paper = {n: os.path.join(P.raw, n + ".csv") for n in M.HEADS}; got = {n: M.table(open(f, encoding="utf-8").read()) for n, f in paper.items() if os.path.exists(f)}
    R, rows, notes, _ = T.analyse(P.kit) if os.path.isdir(P.kit) else ({}, {}, [], 0); use = lambda k: [r for r in rows.get(k, []) if r.get("left_out") != "yes"]; lost = lambda k: len(rows.get(k, [])) - len(use(k)); bad = lambda k: [re.sub(r"^\w\d \([^)]*, line (\d+)\)", r"Try \1", n) for n in notes if n.startswith(k + " ") and "NOT USED" in n]
    S5 = [dict(press_g=round(r["press_kg"] * 1000), hole=r["hole"] == "yes", depth_cm=r["depth_cm"], turning_g=r.get("turning_g"), line=r["line"], key=r["key"], peak_kg=T.right_kg(R["T0"], r["peak_kg"])) for r in sorted(use("S5"), key=lambda r: (r["soil_no"], r.get("nr", 0)))]; hour_paper = got.get("first_hour", (0, [], []))[1]; web = {}; [web.setdefault(k, v) for n in SEES for f in [os.path.join(P.raw, n + ".csv")] if os.path.exists(f) for E, D in [seen(n, open(f, encoding="utf-8").read())] for _, d in D for k, v in E.guesses(d).items()]; drill = got.get("drill", (0, [], []))[1]; auto_guesses(P, S5 or hour_paper, dict(M.kit_guesses(R), **stick_guess(P), **web, **({} if use("S2") else drill_guesses(P, drill, known.get("drill", day))), **page_guesses(P, R, [dict(r, way=r.get("turned", "right")) for r in use("S2")] + drill, known.get("drill", day))))
    if use("S2") or drill or bad("S2"):
        A = [dict(r, way=r.get("turned", "right")) for r in use("S2")] + drill; Q = M.bite(A, T); s = Q["sentence"]; plan = next((p for p in ("YES", "HALF", "NO") if f"Plan {p}" in s), None); head = open(paper["drill"], encoding="utf-8").read() if os.path.exists(paper["drill"]) else ""; looked = re.search(r"^# dents, way of turning and point looked at[^:\n]*:[ \t]*\S", head, re.M)
        short = [f"{n} ({3 - k} {'try' if k == 2 else 'tries'})" for n, p, l, w in (("150 g leaning", 150, 45, "right"), ("150 g the WRONG way round", 150, 45, "wrong"), ("1 kg leaning", 1000, 45, "right"), ("150 g flat", 150, 20, "right")) for k in [sum((r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right", r.get("part") or "first") == ("ordinary", p, l, w, "first") for r in A)] if k < 3]
        if (plan == "HALF" or s.startswith("Not enough tries")) and short and drill: plan = None; s = f"No door yet. Still missing in ordinary ground: {', '.join(short)}. Page 5 says: do that first."          # YES and NO come before this rule, HALF after it
        dry = s.startswith("Too dry to say"); wetted = [r.get("mm40") for r in A if r.get("part") == "repeat" and r["push_g"] == 1000 and r["way"] != "wrong" and r.get("wet") in ("moist", "soaked", "watered") and r.get("mm40") is not None]          # both grounds dry, then one watered spot
        if dry and any(r.get("part") == "repeat" and (r.get("mm40") or 0) >= 10 for r in A): plan = "HALF"; s = "Too dry the first time. In the second visit" + (", in moist or watered ground," if any(x >= 10 for x in wetted) else "") + " one try got to 1 cm or more: Plan HALF."
        elif dry and len(wetted) >= 3: plan = "NO"; s = "Too dry the first time. In moist or watered ground 1 kg did not get this drill in either: Plan NO. First check that you turned the right way and that the point is whole, then try the other drill in a second place."
        if plan == "NO" and any(r.get("part") == "repeat" and (r.get("mm40") or 0) >= 10 for r in A): plan = "HALF"; s = "In the second visit one try got to 1 cm or more: Plan HALF."
        if plan == "NO" and looked: s = re.sub(r"Plan NO\. First check .*", "Plan NO. Now the other drill, in a second place.", s)
        empty = "Still empty: " + ", ".join(short) + ". We compare when every line is full." if short else "We compare when every line is full." if s.startswith("Not enough") else ""
        def line(g, p, l, way="right"): v = [max(r.get(m) or 0 for m in ("mm10", "mm20", "mm40")) for r in A if (r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right", r.get("part", "first")) == (g, p, l, way, "first")]; return f"{sum(x > 20 for x in v)} of {len(v)} (middle {st.median(v):.0f} mm)" if v else "not tried"
        nxt = dict(YES=f"Ten more tries leaning 45 degrees with 150 g, and ten flat with only {flat_push()} g. Under 5 of 10 on one line means Plan HALF. Everything else stands in PLAN_YES.pdf.", HALF=("The drill again: 150 g, 5 times the right way and 5 times the WRONG way." if "Your hand" in s else "The drill again: 10 tries with the lowest push that said yes, in the ground where it said yes. No yes at all? Then 1 kg in the bed." if not any(r.get("part") == "repeat" for r in A) else "Print the four drill ends (1.9 hours).") + " The garden mornings stay as planned. Everything else stands in PLAN_HALF.pdf.", NO="Print the four drill ends (1.9 hours). The garden mornings stay as planned. Everything else stands in PLAN_NO.pdf." if any(r.get("part") == "repeat" for r in A) and not (dry and len(wetted) < 10) else ("" if looked else "First check: two dents turn right, one dent turns left. Is the point whole? Then try ") + ("The" if looked else "the") + " other drill in a second place, 1 kg: 5 tries in ordinary ground, 5 in the bed or bucket. If it stays a no, PLAN_NO.pdf says what comes.").get(plan, "Water one spot, one can, two evenings before. Then three tries with 1 kg there. Until then there is no plan." if s.startswith("Too dry to say") else "One question: 8 cm deep, was the ground dry, moist or wet, and was it watered? The same for the bed or bucket. Then I read the table again." if s.startswith("Not decided: 1 kg") else (f"On another day: {', '.join(short)}. They are done already, only a number or the tick \"going\" is not told? Say it, do not do them again. Then a photo of the same page again. " if short else "") + "Finish the lines that are missing, then give me the new file. Until then there is no plan.")
        again = {}; [again.setdefault((r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right"), []).append(r) for r in A if r.get("part") == "repeat"]; twice = [f"{'in the dug bed' if g == 'bed' else 'in ordinary ground'} with {p:g} g{', flat' if l < 30 else ''}{', turned the wrong way' if w == 'wrong' else ''}: past 2 cm and still going in {sum(max(r.get(m) or 0 for m in ('mm10', 'mm20', 'mm40')) > 20 and r.get('going') == 'yes' for r in v)} of {len(v)}" for (g, p, l, w), v in again.items()]
        if twice and plan == "YES" and "held" in s: nxt = "The garden mornings, as planned. Everything else stands in PLAN_YES.pdf."
        def told(g, p, l, way, text):
            v = [max(q.get(m) or 0 for m in ("mm10", "mm20", "mm40")) for q in A if (q["ground"], q["push_g"], q["lean_deg"], q["way"] or "right", q.get("part", "first")) == (g, p, l, way, "first")]
            return [f"{text}: deeper than 2 cm in {sum(x > 20 for x in v)} of {len(v)} tries, middle one {st.median(v):.0f} mm."] if v else []
        may = ["We pressed one printed drill of the plastic dart against the ground by hand, leaning, and turned it 40 times by hand."] + told("ordinary", 150, 45, "right", "In ordinary garden ground, pressed with 150 g (we calculated that the dart could push about that much, nobody measured it)") + told("ordinary", 1000, 45, "right", "The same with 1 kg") + told("ordinary", 150, 20, "right", "Lying flatter, 150 g") + told("ordinary", 150, 45, "wrong", "Turned the wrong way round, as a check") + [" ".join(b_) for b_ in [told("bed", 150, 45, "right", "In a freshly dug bed, 150 g") + told("bed", 1000, 45, "right", "There with 1 kg") + told("bed", 150, 20, "right", "There, flatter, 150 g")] if b_] + [x.strip() + " The drill sat only a few centimetres deep, the pieces of the garden pulls sit 8 cm deep." for x in [held(paper["drill"])] if x] + (["Second visit, " + "; ".join(twice) + "."] if twice else [])
        o.append(dict(odd=far_try(A), may=may, maynot="" if plan else "yes or no for the drill: lines are still missing", key="drill", later=empty, short=bool(empty), title="The drill by hand", day=days_of(use("S2")) or when("drill"), n=f"{len(A)} tries", lost=lost("S2"), bad=bad("S2"), out=f"Past 2 cm in ordinary ground: with 150 g in {line('ordinary', 150, 45)}, flat in {line('ordinary', 150, 20)}, with 1 kg in {line('ordinary', 1000, 45)}. Turned the wrong way: {line('ordinary', 150, 45, 'wrong')}." + (f" In the dug bed or bucket: with 150 g in {line('bed', 150, 45)}, flat in {line('bed', 150, 20)}, with 1 kg in {line('bed', 1000, 45)}." if any(r["ground"] == "bed" and (r.get("part") or "first") == "first" for r in A) else "") + (" Second visit, " + "; ".join(twice) + "." if twice else "") + held(paper["drill"]), means=s, tries=A, own=own_guess(paper["drill"], [max(r.get(m) or 0 for m in ("mm10", "mm20", "mm40")) for r in A if (r["ground"], r["push_g"], r["lean_deg"], r["way"] or "right", r.get("part", "first")) == ("ordinary", 150, 45, "right", "first")]), guess=(("EXPECT-ordinary-150-A", "Two sums disagreed about the depth at 150 g. The first"), ("EXPECT-ordinary-150-B", "The second")), next=nxt, plan=plan, rules=Q["rules"], open=plan is None))
    if S5 or hour_paper or bad("S5"):
        A = S5 or hour_paper; Q = M.first_hour(A); s = Q["sentence"]; g = lambda p, h: k1([r["peak_kg"] for r in A if (r["press_g"], r["hole"]) == (p, h)]) or "nothing yet"
        nxt = "Finish the twelve sticks in their row." if "Not all 12" in s else "Ten more sticks with exactly that push. 8 of the 10 must hold." if "more" in s and ("set ten" in s or "do ten" in s or "go on," in s and "more tries" in s) else "Do sand morning 1. If the turned wheels need 0.3 of the weight or less, 1.5 kg is enough." if "wheel test first" in s else "Put the small screw away. That is a result: write it down. The sand mornings decide about the next machine." if "drop" in s or "cannot" in s or "not worth" in s else "Tell the chat: the machine that sets the screw may be drawn now."
        o.append(dict(screws=A, key="hour", title="The first hour with the small screw", day=days_of(use("S5")) or when("first_hour"), n=f"{len(A)} sticks", lost=lost("S5"), bad=bad("S5"), out=f"Highest pulls in kg. Pressed with 0.6 kg: {g(600, False)}. With 0.9 kg: {g(900, False)}. With 1.5 kg: {g(1500, False)}. Hole first: {g(900, True)}.", means=s, guess=(("FIRSTHOUR-900-holds", "How many of 3 hold 2.5 kg when pressed with 0.9 kg"), ("FIRSTHOUR-900-depth", "How deep it goes")), next=nxt, rules=Q["rules"], open="more" in s or "Not all" in s))
    if os.path.exists(P.garden):
        with contextlib.redirect_stdout(io.StringIO()): G = F.run(P.garden, P.up if os.path.exists(P.up) else None, os.path.join(tmp, "garden"))
        text = open(P.garden, encoding="utf-8").read(); q, m = G["Q"]; w = lambda c: f"{c['ratio']:.2f} times (range {c['low']:.2f} to {c['high']:.2f})" if "ratio" in c else "no number yet"; early = G.get("words"); kind = G["kind"]; over = bool(early) and early.startswith("Ended"); D = re.findall(r"\d{4}-\d\d-\d\d", (re.search(r"^#\s*typed on (.*)$", text, re.M) or [0, ""])[1])
        head = early if early else dict(yes="The screw held clearly more than a stick as thick as its core.", no="The screw held clearly less than a stick of its full width.", between="The screw held more than its core alone, but less than a stick of its full width.", stop="No clear difference in this ground. That does not mean that they are equal.", muddle="Not decided. That does not mean that they are equal.")[kind]
        if kind == "yes" and q["says"] == "more": head = "The screw held clearly more than a stick as thick as its core, and also clearly more than a stick of its full width."
        nxt = "This ground is closed. Another morning starts with round 1 on a new page." if over else f"Go on to round 12." if early else ("Eight more rounds on another day, numbers 41 to 48. Then once more, and that is the last answer." if kind == "muddle" and G["step"] == 1 else "The pulling is finished. Nobody pulls another round of these three, however nearly good it looks. Next in the calendar: the first sand morning.")
        grounds = {p["soil"] for p in F.clean(text)[0]}; lines = [p.split(",") for p in text.splitlines() if re.match(r"[a-z ]+,\d+,", p)]; lines = [p for p in lines if p[0] in grounds] or lines      # with two grounds only the one that this answer is about
        soil = next((p[0] for p in lines), "settled soil").replace(" ", "_"); ld = [reason(text, x) for x in G["said"] if "left out" in x.lower()]
        usable = [p for p in F.clean(text)[0] if p["piece"] in F.THREE]; ours = sorted(p["kg"] for p in usable); lo, hi = span(P, usable); mid_ = st.median(ours); fit = f"Your pulls lie between {r1(ours[0])} and {r1(ours[-1])} kg. We guessed {r1(lo)} to {upto(hi)} kg" + (". That is normal." if lo <= mid_ <= hi else f". That is {'higher' if mid_ > hi else 'lower'} than we thought. Look before the next round: " + ("does the scale show lb? 2 litres of water must show 2.0" if mid_ > hi else "did the cord run level, was each piece in down to its ring") + ".") if hi else f"Your pulls lie between {r1(ours[0])} and {r1(ours[-1])} kg."
        fit = " ".join([x for x in G["said"] if x.startswith("Two grounds")] + [fit]); by_ = {}; [by_.setdefault(p["round"], set()).add(p["piece"]) for p in usable]; rounds = sum(len(v) == 3 for v in by_.values()); begun = len({p[1] for p in lines}); two_ = any(x.startswith("Two grounds") for x in G["said"])
        base_n = lambda a_, b_: sum({a_, b_} <= v for v in by_.values()); from_ = f"whole rounds: {rounds} of {begun}" + (f"; screw and thick stick both there in {base_n('long screw', 'thick stick')}, screw and middle stick in {base_n('long screw', 'middle stick')}" if rounds < begun else "")
        mine_ = [p for p in pulls_of(text) if p[0].replace("_", " ") == soil.replace("_", " ") or not two_]; step, tonight_, n_ = garden_step(mine_, soil.replace("_", " "), two_, bool(early), over)
        if early: rounds = n_; nxt = " ".join(x + "." for x in tonight_) + (" Then: " if tonight_ else "") + (step if tonight_ or over else step[0].upper() + step[1:])
        elif tonight_: nxt = " ".join(x + "." for x in tonight_) + " " + nxt
        if not early and rounds < min(begun, 12): nxt = nxt.replace("The pulling is finished.", f"The pulling is finished, but only {rounds} of {begun} rounds are whole: always say that beside the answer.")
        jumped = jump([(p["round"], p["piece"], p["kg"]) for p in usable])
        if early: fit = " ".join([x for x in G["said"] if x.startswith("Two grounds")] + ["The kilos look odd, all together. Look before the next round: " + ("does the scale show lb? 2 litres of water must show 2.0" if mid_ > hi else "did the cord run level, was each piece in down to its ring") + "." if hi and not lo <= mid_ <= hi else ""]).strip(); count_ = ", ".join(f"{sum(p['piece'] == k for p in usable)} of the {k}" for k in F.THREE)
        doubt = "The kilos of this test are not ready: the scale seems to have changed its unit in between."
        noted = [f"round {q['round']}, {q['piece']}: {w}" for q in F.clean(text)[0] for w in [", ".join(x.strip() for x in re.split("[,;]", re.sub(r"\b(slip|no\.?)\s*\d+\b|[\w-]+\.(mp4|mov)\b|\b(films?|asked)\b:?", "", q["note"], flags=re.I)) if re.search("[A-Za-z]{2}", x) and not re.match(r"\s*(scale showed|again\s*$)", x, re.I))] if w]
        o.append(dict(key="garden", odd=[jumped] if jumped else [], two=two_, soil=soil.replace("_", " "), begun=begun, over=over, step=step, look=tonight_, strip=strip(mine_), words=early, count=count_ if early else "", gone=len([p for p in pulls_of(text) if p[0].replace("_", " ") == soil.replace("_", " ") or not two_]) - len(usable), noted=noted, early=bool(early), rounds=rounds, fit=fit, ours=ours, span=(lo, hi), may=[f"We pulled three printed pieces level out of our garden by hand, with a luggage scale: {len(ours)} pulls that count, " + (f"{rounds} rounds" if rounds == begun else f"{rounds} whole rounds of {begun}, in the others a pull is missing or was spoiled") + f". In every round each piece once: a long screw, a thick stick as wide as the screw, and a middle stick as wide as the screw's core.", f"The highest number on the scale in each pull lay between {r1(ours[0])} and {r1(ours[-1])} kg." + (f" That is inside what was calculated before, {r1(lo)} to {upto(hi)} kg, but do not call that a good guess: the range was too wide to test anything." if hi and lo <= mid_ <= hi else f" Calculated before: {r1(lo)} to {upto(hi)} kg." if hi else "")] + ([] if early else [f"The screw held {c['ratio']:.2f} times as much as {w_}: {F.SAYS[c['says']]}. The true value lies most likely between {c['low']:.2f} and {c['high']:.2f}." if "ratio" in c else f"Against {w_}: too few rounds for an answer." for c, w_ in ((q, "the thick stick, as wide as itself"), (m, "the middle stick, as thick as its core"))] + ["The middle one of all pulls, printed pieces 8 cm deep, pulled by hand: " + ", ".join(f"{n_} {r1(st.median(v_))} kg" for n_, k_ in (("screw", "long screw"), ("thick stick", "thick stick"), ("middle stick", "middle stick")) for v_ in [[p["kg"] for p in usable if p["piece"] == k_]] if v_) + "."]), maynot="which piece holds more, any kilos, \"times as much\", or \"a clear difference\": " + ("this ground ended without an answer" if over else "that comes after round 12") if early else "", later=early and ("No answer, so nothing is compared." if over else "We compare after round 12, not earlier."), title="The garden pulls", day=" and ".join(nice(d) for d in sorted(set(D))[:3]) or when("garden"), n=re.search(r"(\d+) usable pulls", G["may"][0])[0], lost=0, bad=ld, out=f"Pulls that count: {count_}. {fit}".strip() if early else f"The long screw against a stick as wide as itself: {w(q)}. Against a stick as thick as its core: {w(m)}." + (f" ({from_[0].upper() + from_[1:]}.)" if rounds < begun else ""), means=head, guess=tuple(g_ for c_, g_ in ((q, (f"GARDEN-long_screw_by_thick_stick-{soil}", "Screw against the thick stick")), (m, (f"GARDEN-long_screw_by_middle_stick-{soil}", "Against the middle stick"))) if "ratio" in c_ or early), next=nxt, rules=["GARDEN_PULL_TEST.md: 97 % range after 12 rounds, from half way on once more after 8 more"], open=bool(early) or kind == "muddle" and G["step"] == 1, page=glob.glob(os.path.join(G["out"], "*RESULT.html"))[0], report=G))
        if early: q_ = o[-1]; q_["may"] = q_["may"][:1] + [early]
        if two_: o[-1]["may"].insert(1, f"These numbers are only the ones from the {soil.replace(chr(95), chr(32))}. Pulls in another ground were kept apart and are not in them." + "".join(re.findall(r"the others are not in it\.( In .*)$", x)[0] for x in G["said"] if x.startswith("Two grounds") and re.search(r"not in it\. In ", x)))
        if jumped and not early: q_ = o[-1]; q_["may"] = [q_["may"][0]] + [x for x in q_["may"][2:] if not x.startswith("The middle one of all pulls")] + [doubt]
    if os.path.exists(P.sand):
        A = {q["test"]: q for q in M.sand(P.sand)}; import sand_short as W; Z = W.read(P.sand); v = lambda n: [p["kg"] for p in Z if p["piece"] == n]; mid = lambda n: f"{st.median(v(n)):.1f} kg" if v(n) else "not pulled"; two = {p["round"] for p in Z if p["piece"] == "one scoop"}; first = {p["round"] for p in Z if p["piece"] in ("cart locked", "cart free", "cart turned")} - two; s = lambda k: A[k]["sentence"] if k in A else ""; rules = lambda *k: [r for x in k if x in A for r in A[x]["rules"]]
        if first:
            text = open(P.sand, encoding="utf-8").read(); a, b, c = "Sand day: free wheels", "Sand day: turned against free wheels", "Sand day: wheels turned by a helper"; one = [p for p in Z if p["round"] in first]; kinds = [k for k in ("cart locked", "cart free", "cart turned") if any(p["piece"] == k for p in one)]; there = {k: {p["round"] for p in one if p["piece"] == k} for k in kinds}
            main = W.plan(there); extra = "cart free" in kinds and "cart free" not in main; whole = set.intersection(*(there[k] for k in main)) if len(main) > 1 or main == ["cart turned"] else set(); n = len(whole); solo = main == ["cart turned"]; ended = "no more rounds" in text.lower() or "dry sand" in F.ended_in(text); words = M.cart_words(n, ended); early = bool(words); five_ = n in (4, 5) and not early; short5 = f"{n} of 6 rounds, ended early: " if five_ else ""; spoiled = {r for g, r, p, kg, e in [(q[0], str(q[1]), q[2], q[3], q[4]) for q in pulls_of(text)] if p in main and e in ("stone", "broke", "slipped", "other") and r not in there[p]}; all_r = set().union(*(there[k] for k in main)) | spoiled; redo = {r for r in all_r if int(r) >= F.AGAIN}; norm = [int(r) for r in all_r if int(r) < 7]
            gone = [x for x in map(str, range(1, 7)) if x not in all_r]; gone = gone if len(gone) > len(redo) - len(spoiled) else []; missing = [f"round {x}, {k[5:]}" for x in sorted(all_r - spoiled, key=int) for k in main if x not in there[k]] + [f"round {x}" + (", turned" if solo else "") for x in gone]
            forgot = [f"round {x}, {k[5:]}" for x in sorted(all_r - spoiled, key=int) for k in main if x not in there[k]] + [f"round {x}, " + ("turned" if solo else "no kilos at all") for x in gone if norm and int(x) < max(norm)]; [missing.append("one more round, for the spoiled one") for _ in range(max(0, len(spoiled) - len(redo)))]
            stick_ = head_(text, STICK); push, kg_, dry = W.push(P.sand), head_(text, "cart and load kg") or 5, head_(text, "dry and loose down to cm"); damp = dry is not None and dry < W.DRY["cart"]; m = {k: st.median([p["kg"] for p in one if p["piece"] == k]) for k in kinds}; G5 = json.load(open(W.F)); wide = re.search(r"wheels cm high and wide:\s*[\d.,]+\D+([\d.,]+)", text); G5 = {"cart locked": G5["cart locked 10 cm" if wide and float(wide[1].strip(".,").replace(",", ".")) > 2.2 else "cart locked printed"][0], "cart free": G5["cart free"][0], "cart turned": G5["cart turned"][0]}
            word = {"cart locked": "Locked wheels", "cart free": "Wheels that roll freely", "cart turned": "Wheels turned by a helper with sticks, only the first 4 cm"}; lim = {k: sum(p["end"] == "limit" for p in one if p["piece"] == k) for k in kinds}
            if n > 6: raise Stop(f"{n} whole rounds with the cart ({runs(int(x) for x in whole)}). Sand morning 1 has six, and nobody adds rounds after a look at the numbers. Another morning or another beach? Then it is a test of its own: leave it out here and tell the chat. A round done again because of a stone? Then the spoiled one ends with \"stone\" or \"broke\". Nothing was changed.")
            if not early: one = [p for p in one if p["round"] in whole]; there = {k: {p["round"] for p in one if p["piece"] == k} for k in kinds}; m = {k: st.median([p["kg"] for p in one if p["piece"] == k]) for k in kinds}; lim = {k: sum(p["end"] == "limit" for p in one if p["piece"] == k) for k in kinds}          # what is left of a spoiled round does not count
            weighed = head_(text, "cart and load kg") is not None; answered = lambda w: re.search(rf"^#[ \t]*{w}[ \t]*[:=][ \t]*\S", text, re.M | re.I)
            ask_ = [w for w, ok_ in (("what the scale showed with 2 litres of water, and its letters", re.search(r"^# (scale checked with 2 litres|the scale showed \w+ \(|two litres showed:[ \t]*\S)", text, re.M)), ("what cart and load weigh", answered("cart and load kg")), ("how many cm deep the sand was dry", answered("dry and loose down to cm")), ("the helper's push, or D and S of the dry run", "cart turned" not in kinds or push is not None or "push was asked for" in text)) if not ok_]; all_ = ([] if re.search(r"^# (scale checked with 2 litres|the scale showed \w+ \()", text, re.M) else ["nobody wrote what the scale showed with 2 litres of water, so nobody knows if it was kg"]) + ([] if dry is not None else ["nobody wrote how deep the sand was dry"])
            jumped = jump([(int(p["round"]), p["piece"], p["kg"]) for p in one if p["piece"] != "cart turned"]); all_ += ["the scale seems to have changed its unit in between"] if jumped else []
            def not_yet(k):
                """why the number of this kind may not go into the letter"""
                o = all_ + ([] if weighed else ["the cart was not weighed"]) + (["half or more of these pulls stopped at the limit, so it is only \"at least\""] if 2 * lim[k] >= len(there[k]) else [])
                return o + (["the helper's push is only guessed (%s kg)" % W.PUSH if push is None else "the helper pushed the cart, practise the dry run and measure again"] if k == "cart turned" and (push is None or push > 1 + 1e-9) else [])
            letter = [(f"NOT READY: {'; '.join(not_yet(k))}. " if not_yet(k) else "") + f"{word[k]}: {r1(m[k])} kg" + (f", {float(r1(m[k])) / kg_:.2f} times its weight" if weighed else "") + f". Measured, {len(there[k])} pulls" + (f", with the helper's own push of {push:g} kg added, which the scale does not see" if k == "cart turned" and push is not None else "") + (f", {lim[k]} of them stopped at the limit" if lim[k] else "") + f". Guessed before: {r1(G5[k])} kg, {G5[k] / 5:.2f} times." for k in kinds]
            floor_ = f" All in {dry:g} cm of dry sand over damp sand, not in deep dry sand." if dry is not None and dry < 18 else ""; cart_ = f"Cart with its load: {kg_:g} kg.{floor_}" if weighed else "NOT READY: the cart was not weighed. Weigh it with the same load."
            t = m.get("cart turned"); half = t is not None and t >= kg_ / 2; near = t is not None and close_call(t, kg_); cut_ = re.search(r"^#[ \t]*every cut ran flat[ \t]*[:=][ \t]*(\S[^\n]*)$", text, re.M | re.I); cut_ = cut_[1].strip().lower() if cut_ else ""; heavy = solo and half and not near and not re.match(r"(yes|y|ja)\b", cut_); near |= heavy; shut = half and not near          # over 2.9 kg is a none only in sand that ran flat before every pull
            base = dict(solo=solo, strip=sand_strip(text, "first"), key="sand1", title="Sand morning 1, the cart", day=when("sand1"), n=f"{len(one)} pulls, {n} whole rounds" + (" of 6, ended early" if five_ else ""), lost=0, bad=[], rules=rules(a, b, c), early=early, damp=damp, words=words)
            guesses_ = (("SAND-two-locked", "Locked wheels, first and last pull"), ("SAND-turned", "Turned wheels"), ("SAND-stick-beside", "The wooden stick, one pull")) if "cart free" not in main else (("SAND-locked_by_free-2", "Locked against free"), ("SAND-turned", "Turned wheels")) if t is not None else (("SAND-locked_by_free-2", "Locked against free"),)
            base["odd"] = strange(W, text, one, kinds, kg_); base["odd"] = [re.sub(r" It stays in\. Without this round .*", " It stays in.", re.sub(r", but the middle one of the others is [\d.]+ kg, [^.]*?([\d.]+ times as much|this one is 0)", ", far from the others", x)) for x in base["odd"]] if early else base["odd"]          # no middle one and no "the answers stay" before round 6
            base["odd"] += [jumped] if jumped else []
            L_ = [p["kg"] for p in one if p["piece"] == "cart locked"]
            if solo and len(L_) < 2: base["odd"].append(f"{'Only one' if L_ else 'No'} locked pull, the page has two boxes, first and last. So nobody sees if the sand changed. Forgotten to type one?")
            if damp: o.append(dict(base, open=True, notyet="a number for dry sand: this sand was dry only on top", out=(f"{n} of 6 rounds" if early else "Middle of the highest pulls: " + ", ".join(f"{k[5:]} {r1(m[k])} kg" for k in kinds)) + ("" if early else f" (turned: {round(t - (W.PUSH if push is None else push), 2):g} kg on the scale and the helper's push of {W.PUSH if push is None else push:g} kg{', which is GUESSED, not measured' if push is None else ''})" if t is not None else "") + f". But the sand was dry only down to {dry:g} cm.", means=f"No answer for dry sand. The wheels stood about 5 cm deep, and below {dry:g} cm it was damp: that is another ground.", later="Our guesses are for dry sand, so I do not compare.", guess=(), next="The same morning again, all six rounds from round 1, in one trench of dry sand, 12 cm deep. The scoop morning waits for that.", three=[f"All {len(one)} pulls are in and safe, {n} of 6 rounds.", f"They do not count for dry sand: below {dry:g} cm it was damp, and that is another ground. That is nobody's fault, and it is good that you wrote it down.", "Next: the same morning once more, all six rounds, in one trench of dry sand, 12 cm deep, filled with the dry top sand from around it."]))
            elif early:
                still = ", ".join(missing[:4]) + (f" and {len(missing) - 4} more" if len(missing) > 4 else ""); look = f"There is nothing in the table for {'; '.join(forgot[:4])}{f' and {len(forgot) - 4} more' if len(forgot) > 4 else ''}. Look at page 12. Forgotten: type it in and send it again." if forgot and not ended else ""; too = (" Look up at the same time: " + "; ".join(ask_) + ".") if ask_ and not ended else ""
                why_ = "The morning was over (10 o'clock, rain, something broke)? Tell me why, then this counts." if n in (4, 5) else "You cannot go again? Then tell me."
                step = "a new morning from round 1, or we write down honestly that there is no answer." if ended else f"{look} Not pulled: {why_[0].lower() + why_[1:]}{too}" if look else (f"why did it end? {why_} Else: {still}." if n in (4, 5) else f"{still}, on another dry morning, in the same sand. {why_}") + too
                o.append(dict(base, open=True, out="Pulls that count: " + ", ".join(f"{len(there[k])} with wheels {k[5:]}" for k in kinds) + ".", means=words, later="No answer, so nothing is compared." if ended else "We compare after round 6, not earlier.", guess=(), next="This morning is closed. A new one starts from round 1." if ended else (look + " " if look else "") + (f"Ask if the morning is over, and why (10 o'clock, rain, something broke). Over: write the line \"# ended: dry sand\" above the table, then it counts. \"It looks clear already\" is no reason. Else still missing: {still}." if n in (4, 5) else f"Still missing: {still}. Do them on another dry morning, in the same sand. That cannot be? Write the line \"# ended: dry sand\" above the table."), three=[f"{len(one)} pulls are in and safe.", words + ("" if ended or n in (4, 5) else " Before that nobody compares, luck is too strong."), ("Next, tonight: " if look else "Next: ") + step]))
            elif ask_:                                                         # all rounds are there, but nobody can say yet what the numbers mean
                o.append(dict(base, open=True, early=True, words="No answer yet. Missing: " + "; ".join(ask_), out="Pulls that count: " + ", ".join(f"{len(there[k])} with wheels {k[5:]}" for k in kinds) + ".", means="No answer yet: nobody wrote " + "; ".join(ask_) + ". Each of them can turn the answer round.", later="We compare when these boxes are filled.", guess=(), next="Ask for these numbers. The scale, the cart and the dry run can still be measured at home, with the same things. Nobody knows how deep it was dry? Write \"not measured\" there: then the numbers count with that remark.", three=[f"{len(one)} pulls are in and safe, {n} whole rounds.", "No answer yet. Missing: " + "; ".join(ask_) + ".", "Next, tonight: look at page 12 and send " + ("this number" if len(ask_) == 1 else "these numbers") + ". The scale, the cart and the dry run can still be measured at home, with the same things."]))
            else:
                door = "" if t is None else f"Turned wheels need {float(r1(t)) / kg_:.2f} times the weight of the cart" + (", with the push only guessed" if push is None else "") + ("" if weighed else ", if it weighed 5 kg, which nobody wrote down") + (". That is over the line, but " + ("not every cut with the ruler ran flat" if re.match(r"no?\b(?! *(t|body))", cut_) else "nobody wrote that every cut with the ruler ran flat") + ". Damp sand makes every pull too heavy, so this is too close to call, no none." if heavy else ". The line is a half, so this is too close to call. Do not add rounds, say so in the text." if near else f", half or more: a light anchor is most likely not worth building for a small rover in sand. Why: they needed {r1(t)} kg, about {t * 9.81:.0f} N. Our best light anchor would hold about 30 N at best (calculated, only when it digs in, nobody has pulled it), and it would have to move itself and its launcher too. That is a real result." if half else ", less than half: the door to a machine for a 3 kg rover stays open. That only means that we go on testing: no anchor has pulled this cart."); scoop = "" if t is None else " no scoop on sand morning 2, do not print it. The ribs stay, if they are printed." if shut else " the scoop on sand morning 2, if its drops said yes."
                o.append(dict(base, open=t is not None and push is None, weighs=kg_, weighed=weighed, cart=cart_, why_not=list(dict.fromkeys(x for k in kinds for x in not_yet(k))), letter=[x + (" Only a hint: pulled at the end, not in the rounds." if extra and x.split("NOT READY: ")[-1].split(". ")[-1 if "NOT READY" in x else 0].startswith("Wheels that roll") else "") + (f" {n} of 6 rounds, ended early." if five_ else "") for x in letter], ratios=[x + (f" {n} of 6 rounds, ended early." if five_ else "") for x in [(f"Round by round, {x} needed {r1(st.median(w))} times as much pull as {y}: more in {sum(z > 1 for z in w)} of {len(w)} rounds. Guessed before: {g} times." if st.median(w) >= 1 else f"Round by round, {y} needed MORE pull than {x} in {sum(z < 1 for z in w)} of {len(w)} rounds, {r1(1 / st.median(w))} times as much. We had guessed the opposite.") for A_, B_, x, y, g in (("cart locked", "cart free", "locked wheels", "free wheels", "1.8"), ("cart free", "cart turned", "free wheels", "wheels turned by a helper", "1.6"), *((("cart locked", "cart turned", "locked wheels", "wheels turned by a helper", "2.9"),) if "cart free" not in main and "cart locked" in main else ())) for w in [W.ratio(one, A_, B_)[0]] if len(w) >= W.CART4 and not (B_ == "cart turned" and push is None)] + ([f"By the rule that was written down before: {door.strip()}"] if door and push is not None else []) + ([MACHINE] if t is None else [])], scoop=scoop.strip(), out="Middle of the highest pulls: " + ", ".join(f"{k[5:]} {r1(m[k])} kg" for k in kinds) + "." + (f" Turned: {round(t - (W.PUSH if push is None else push), 2):g} kg on the scale and the helper's push of {W.PUSH if push is None else push:g} kg{', GUESSED, not measured' if push is None else ''}, together {round(t, 2):g}." + ("" if push is None else " The push is half way between the dry run and our guess of 0.7 kg, because the factor 4 is only known as 1.5 to 5.5 (TURNED_DECIDES.md).") if t is not None else " Turned wheels were not pulled.") + floor_ + ("" if stick_ is None else f" One pull with a plain wooden stick, 2 cm thick, 20 cm deep: {stick_:g} kg. One pull is a hint, no result."), means=short5 + " ".join(x for x in (s(a), s(b), door, "" if t is not None else MACHINE) if x), guess=guesses_, next=((scoop.strip() or "the scoop on sand morning 2, if its drops said yes.")[0].upper() + (scoop.strip() or "the scoop on sand morning 2, if its drops said yes.")[1:]) + " Brought a closed jar of the sand home? Weigh a full litre of it tomorrow, then dry it and weigh it again.",
                    three=["The stuck cart came out with " + ", ".join(f"{r1(m[k])} kg ({dict(locked='wheels locked', free='wheels free', turned="wheels turned, the helper's push is in it already")[k[5:]]})" for k in kinds) + f". " + (f"It weighs {kg_:g} kg." if weighed else "What did cart and load weigh?"), short5 + (s(a) + " " + (re.sub(r" Why: .*?nobody has pulled it\.", "", door) if t is not None else MACHINE)).strip() + (" One thing before it counts: the helper's push. Do the dry run on a smooth floor at home, page 3, with the same cart, sticks and helper." if t is not None and push is None else ""), "Next:" + (scoop or " the scoop on sand morning 2, if its drops said yes.") + " A jar of the sand at home? Weigh a litre of it tomorrow."]))
        if two:
            a = "Sand day: the scoop against the cart with locked wheels"; x = v("one scoop"); m = st.median(x); n = len({p["round"] for p in Z if p["piece"] == "one scoop"} & {p["round"] for p in Z if p["piece"] == "cart locked"}); few = n < 5; text2 = open(P.sand, encoding="utf-8").read(); words = F.A.rounds_words(n, 5, "dry sand" in F.ended_in(text2) and not (first and len(whole) < 6))      # with 5 rounds of the cart the line "ended" belongs to that morning
            lk = [st.median(q) for q in ([p["kg"] for p in Z if p["piece"] == "cart locked" and p["round"] in s_] for s_ in (first, two)) if q]; odd2 = next((w for w, a_, b_ in (("pounds", 1.9, 2.6), ("newtons", 8.5, 11.5)) if len(lk) == 2 and a_ < lk[1] / lk[0] < b_), None) if "sure" not in text2.lower() else None; unit_ = re.search(r"^# (scale checked with 2 litres|the scale showed \w+ \(|two litres showed:[ \t]*\S)", text2, re.M)
            stop2 = "" if few else f"the locked cart needed {lk[1] / lk[0]:.1f} times as much as on the first morning. Did the scale show {odd2} this time? Look at the letters in the film. They really were kilos: write \"sure\" into the note of one pull" if odd2 else "" if unit_ else "nobody wrote what the scale showed with 2 litres of water, so nobody knows if these are kilos"
            if stop2: o.append(dict(key="sand2", title="Sand morning 2, the scoop", day=when("sand2"), n=f"{sum(p['round'] in two for p in Z)} pulls in {len(two)} rounds", lost=0, bad=[], words="No answer yet", out=f"Pulls that count: {len(x)} of the scoop, {n} of the locked cart.", means=f"No answer yet: {stop2}.", later="We compare when that is clear.", guess=(), next="Tonight: " + ("look at the films of this morning, which letters stand beside the number." if odd2 else "hang 2 litres of water on the same scale and write what it shows, with the letters."), rules=rules(a), open=True)); few = None
            if few is not None: o.append(dict(key="sand2", title="Sand morning 2, the scoop", day=when("sand2"), n=f"{sum(p['round'] in two for p in Z)} pulls in {len(two)} rounds", lost=0, bad=[], words=words, out=f"Pulls that count: {len(x)} of the scoop, {sum(p['piece'] == 'cart locked' and p['round'] in two for p in Z)} of the locked cart." if few else f"The scoop held {k1(x)} kg, middle {m:.1f}. The locked cart beside it: {k1([p['kg'] for p in Z if p['piece'] == 'cart locked' and p['round'] in two])} kg.", means=words if few else ("The middle is 4.3 kg or more: the scoop stays in the race for a 3 kg rover." if m >= 4.3 else "The middle is under 4.3 kg: no scoop for a 3 kg rover.") + (" The other question, against the cart: " + s(a) if s(a) else ""), later=few and "We compare after the fifth round, not earlier.", guess=() if few else (("SAND-scoop-coins", "The scoop"), ("SAND-scoop_by_locked-2", "Scoop against locked cart")), next=("This morning is closed. A new one starts from round 1." if words.startswith("Ended") else "Finish the five rounds. Fewer give no answer.") if few else "The same scoop with all its coins, five rounds in sand that was not loosened, laid down by hand. Not thrown." if m >= 4.3 else "No scoop is printed any more. Write down what the film shows: did it dig or slide?", rules=rules(a), open=few))
    done = {"The drill by hand", "The first hour with the small screw"}; rest = [q for q in (M.from_kit(R, rows, T) if R else []) if q["test"] not in done]
    for n, f in paper.items():
        if os.path.exists(f) and n not in ("drill", "first_hour"): rest += M.from_paper(open(f, encoding="utf-8").read(), T)
    for n in OWN:
        if os.path.exists(os.path.join(P.raw, n + ".csv")): rest.append(own_test(n, open(os.path.join(P.raw, n + ".csv"), encoding="utf-8").read()))
    unfinished = lambda q: q.get("few") or bool(re.search(r"rounds are complete|are done: |Not finished|Not decided:|Fewer than three pairs|next row is not finished", q["sentence"]))
    for q in rest:
        if q["test"].startswith("Does the small scoop bite") and q.get("may") and not unfinished(q): q["extra"] = dict(may=q["may"] + ["So by the rule: " + q["sentence"].split(" Only Diamond?")[0]], maynot="", bites="Yes: the big scoop" in q["sentence"])
    for q in rest: o.append(dict(dict(key=q.get("key", "other"), later=q.get("later"), title=q["test"], day=q.get("day") or days_of([r for k in ("S1", "S3", "S4", "S6", "S7", "S8", "S9") for r in use(k)]) or when("other"), n="the numbers of this test", lost=0, bad=[], out=re.sub(r': (\w+): "" is not a number', r": the box \1 is empty", " ".join(q["notes"][:2])) or "The numbers stand in the file.", means=q["sentence"], guess=q.get("guess") or next((g for n, g in GUESSED.items() if q["test"].startswith(n)), ()), next=(f"No result yet. Finish it, then send me a photo of the page again. The rule after that stands in {q['rules'][0].split(':')[0]}." if unfinished(q) else "What the sheet says after this result. Its rule: " + q["rules"][0]), rules=q["rules"], open=unfinished(q)), **q.get("extra", {})))
    for k in sorted(k for k in rows if k[0] == "T" and use(k)): o.append(dict(key="other", title=f"Test {k} of the test kit", day=days_of(use(k)), n=f"{len(use(k))} tries", lost=lost(k), bad=bad(k), out="Its numbers go into table 11.4 of the report, line by line.", means="The test kit's own program judges it: python3 testkit/analyse.py", guess=(), next=f"Look at the sheet {k} in testkit/protocols.", rules=[], open=False))
    none, o = [q for q in o if q["n"].startswith("0 ")], [q for q in o if not q["n"].startswith("0 ")]; why = [b for q in none for b in q["bad"]] or [re.sub(r"^(\w\d) \([^)]*, line (\d+)\)", r"\1, try \2", n) for n in notes]
    if not o: raise Stop("There is no try in this file that I can use." + "".join("\n- " + x for x in why[:5]) + (f"\n- and {len(why) - 5} more" if len(why) > 5 else ""))
    for q in o:
        if not q["title"].startswith("Does the small scoop bite"): continue
        q["job"] = "drops"; q["n"] = f"{sum(int(x) for x in re.findall(r'[0-9]+ of ([0-9]+)', q['out']))} tries"
        if not q["open"]: q["next"] = ("Do not print the big scoop. Sand morning 2 goes without it, the ribs stay." if q["means"].startswith("No") else "Nothing to print today. The big scoop waits until both competitions are handed in.") + " Its rule: " + q["rules"][0]
    for q in o: q["guess"] = q.get("later") or (q.get("own") or "") + guess(P, q["guess"]); q["guess"] = re.sub(r", you measured [\d.]+ in the middle round", "", q["guess"]) if q["key"] == "garden" else q["guess"]
    return o
def five(q, tag=""):
    a = "" if re.match(r"\d+ (sticks|tries|pulls|usable)", q["n"]) else ""
    return [f"{tag}What I got: {q['title'][0].lower() + q['title'][1:]}, {a}{q['n']}" + (f", {q['day']}" if q["day"] else "") + "." + out_of(0, q["lost"]), f"{tag}What came out: {q['out']}", f"{tag}What it means: {q['means']}", f"{tag}What we guessed before: {q['guess']}", f"{tag}What comes next: {q['next']}"]


def names():
    """how the page for the morning calls its jobs, read from there: it is renamed now and then"""
    try: t = open(os.path.join(CODE, "docs/build/today_page/facts.py"), encoding="utf-8").read()
    except OSError: t = ""
    return {k: (re.search(rf'id="{k}", size="[^"]*", t="([^"]*)"', t) or [0, d])[1] for k, d in dict(garden1="First garden morning", garden2="Second garden morning", sand1="First sand morning", sand2="Second sand morning").items()}
DONE = names()
def plain(t):
    """no names of files in the three lines"""
    t = re.sub(r" Its rule: .*$| The rule after that stands in .*$", "", t); t = re.sub(r"PLAN_(YES|HALF|NO)\.pdf", r"the page Plan \1", t); return re.sub(r"\b\w+\.pdf\b", "the sheet", t)
SHEET = dict(drill="EXPECT-", hour="FIRSTHOUR-", garden="GARDEN-", sand1="SAND-", sand2="SAND-scoop", eye="EYE-", slip="SLIP-")
def guessed(P, q):
    """the table "guessed, measured, inside?" for one test, filled by the list of guesses itself. No word about good or bad"""
    if q["key"] not in SHEET or q.get("early") or q.get("damp") or q.get("short"): return []
    old = sys.modules.get("analyse"); sys.modules["analyse"] = T
    try: L = [x for x in N.score(N.Data(P.kit, P.guess)) if x["id"].startswith(SHEET[q["key"]]) and x["value"] is not None and x["judged"] and not (q["key"] == "sand1" and "scoop" in x["id"]) and not (q["key"] == "garden" and not x["id"].endswith(q["soil"].replace(" ", "_")))]
    finally: sys.modules.update(analyse=old) if old else sys.modules.pop("analyse", None)
    if not L: return []
    f = lambda x, u: ("yes" if x else "no") if u == "yes or no" else f"{x:.2f}" if u == "times" else _nr(x); open_ = q["key"] == "sand1" and q["open"]
    return ["", "| What | Guessed before | Measured | Inside? |", "|---|---|---|---|"] + [f"| {re.sub(' 0 = no, 1 = yes|' + ' [(][^)]*[)]', '', x['question'])} | {f(float(x['best']), x['unit'])}" + ("" if x["unit"] == "yes or no" else f" ({f(float(x['low']), x['unit'])} to {f(float(x['high']), x['unit'])}) {x['unit']}") + " | " + ("helper's push not measured | open |" if open_ and "turned" in x["id"] else f"{f(x['value'], x['unit'])} | {('yes' if float(x['low']) <= x['value'] <= float(x['high']) else 'yes, within the reading error') if x['ok'] else 'no'} |") for x in L]
def remarks(P, q):
    """lines "# note: ..." above a table of pulls: what somebody said about the whole morning"""
    f = {"garden": P.garden, "sand1": P.sand}.get(q["key"]); return re.findall(r"^#[ \t]*note:[ \t]*(\S[^\n]*)$", open(f, encoding="utf-8").read(), re.M | re.I) if f and os.path.exists(f) else []
def for_letter(q):
    """the lines that the letter needs, ready to copy, or NOT READY and why"""
    if not q.get("letter"): return ["NOT READY: " + ("the sand was damp, that is another ground" if q.get("damp") else q["words"].rstrip(".")) + ". No number of this morning goes into the letter."]
    a = next((x for x in q["ratios"] if "locked" in x and ("free" in x or "turned" in x)), None); bad = [x for x in q["why_not"] if "sand was dry" in x]
    return [q["cart"]] + q["letter"] + ([] if any("turned" in x for x in q["letter"]) else ["NOT READY: turned wheels were not pulled."]) + [(f"NOT READY: {'; '.join(bad)}. " if bad else "") + a if a else "NOT READY: locked against the other kind, fewer than 4 rounds can be divided."][:None if a or not q.get("solo") else 0]
def three(q, said=()):
    """three lines for the student, in plain words. Nothing in them that the five sentences do not say"""
    job = q["key"] if q["key"] != "garden" else "garden1" if q.get("early") else "garden2"; tap = "" if job in SEES or q["title"].startswith("One hour in the garden") else " Do not tap Done on the morning page yet." if q["key"] == "sand1" and (q.get("early") or q.get("damp") or q.get("three", [""])[0].startswith("0")) or q.get("early") and q["key"] == "garden" and (q["begun"] < 6 or q["look"] or q["words"].startswith("All")) else f" On the morning page tap Done at \"{DONE[job]}\"." if job in DONE else " On the morning page tap what happened." if job == "drill" else " On the morning page tap Done."
    lb = next((" Your scale showed " + dict(lb="pounds (lb)", N="newtons (N)")[m[1]] + ", so I changed all numbers to kg. Switch it to kg before the next time." for x in said for m in [re.match(r"The scale showed (lb|N), not kg", x)] if m and q["key"] in ("garden", "sand1", "sand2")), "") or next((" One question: what did the scale show with 2 litres of water?" for x in said if x.startswith("Nobody wrote what the scale showed") and q["key"] in ("garden", "sand1", "sand2")), "")
    if q.get("three"): return [q["three"][0] + lb, q["three"][1], q["three"][2] + tap]
    if q.get("early"): n = q["rounds"]; return [f"{len(q['ours'])} pulls are in and count." + (f" {q['gone']} {'was' if q['gone'] == 1 else 'were'} left out, the reason stands on the page." if q["gone"] else "") + (f" Only {n} of the {q['begun']} rounds {'is' if n == 1 else 'are'} whole." if n < q["begun"] else "") + lb, (q["words"] + " " + q["fit"]).strip(), (f"Next, tonight: {' '.join(x + '.' for x in q['look'])} Then send it once more." if q["look"] else f"Next: {q['step']}") + tap]
    if q["key"] == "garden": return [f"{len(q['ours'])} pulls count, {q['rounds']}{'' if q['rounds'] == q['begun'] else f" whole"} rounds. The pulling is " + ("finished." if not q["open"] else "not finished."), q["means"] + " " + q["out"], (q["next"].split(". ")[-1] if not q["open"] else "Next: " + q["next"]) + tap]
    return [f"{q['title']}: {q['n']}" + (f", {q['lost']} left out" if q["lost"] else "") + "." + lb, plain(q["means"].replace(" Ask the student.", "").split(f"Plan {q['plan']}.")[0] + f"Plan {q['plan']}." if q["key"] == "drill" and q.get("plan") and f"Plan {q['plan']}." in q["means"] else q["means"].replace(" Ask the student.", "")), "Next: " + plain(q["next"]) + (" Do not tap Done on the morning page yet." if q["open"] else tap)]
def allowed(q):
    """(facts that may be used now, what may not be said yet)"""
    if q.get("may"): return q["may"] + ([] if q.get("early") or q["guess"].startswith("We had written") else [f"What we had guessed before. {re.sub(chr(121)+"ou measured", "we measured", q['guess'])}"]), q["maynot"]
    if q.get("letter"): q["ready"] = [f"A person pulled a cart level out of dry sand with a luggage scale. It was dug in to the axles" + (f" and weighed {q['weighs']:g} kg with its load" if q["weighed"] else "") + ". The numbers are the highest on the scale, the middle one of all pulls of that kind. \"Times its weight\" is worked out from the kilos as they stand here."] + [x for x in q["letter"] if "NOT READY" not in x] + q["ratios"]
    if q.get("letter") and not q["open"]: return q["ready"], "; ".join(q["why_not"])
    if q["key"] == "sand1" and q["open"]: return [f"We measured {q['n'].split(',')[0]} of a stuck cart on {q['day']}."] + q.get("ready", []), q.get("notyet") or ("the number for turned wheels, and what it means for an anchor: the helper's push is only guessed" if q.get("letter") else "what turned wheels need, or any \"times as much\": that comes after round 6")
    if q["open"]: return [], "a result of this test: it is not finished"
    return [f"We measured this on {q['day']}: {q['out']}"], "that the machine works, or how much the screw holds at most: a hand pressed and turned it, in one soil, and 3 kg is only where we stopped" if q["key"] == "hour" else ""
def picture(P, L):
    """all pulls of the garden beside our guess and the pulls of others. No picture before round 12"""
    q = next((q for q in L if q["key"] == "garden"), None); f = os.path.join(P.out, "normal.png")
    if q and q["early"] and os.path.exists(f): os.remove(f)
    if not q or q["early"]: return
    sys.path.insert(0, os.path.join(CODE, "docs/report/is_it_normal")); import picture as X; X.draw(X.mine(P.garden)[0], False, f, rows=1)
    import random; plt = X.plt; g, a = plt.subplots(figsize=(9, 2.9)); lo, hi = q["span"]; r = random.Random(1); soil = {p["soil"] for p in F.clean(open(P.garden, encoding="utf-8").read())[0]}; B = X.bands()["level", "dry sand" if soil == {"dry sand"} else "sticks"]
    if hi: a.barh([1], [hi - lo], left=lo, height=.5, color=X.BOX, edgecolor=X.BLUE)
    if soil in ({"dry sand"}, {"settled soil"}): K = [1 / X.scaled(1, p, *soil) for p in ("thick stick", "middle stick")]; a.barh([0], [B[6] * max(K) - B[2] * min(K)], left=B[2] * min(K), height=.5, color="#dddbd4", edgecolor=X.GREY); a.text(B[2] * min(K), -.42, "others: only a rough hint", fontsize=9, color=X.SOFT, va="top")
    else: a.text(.2, 0, "no fair comparison for this soil", fontsize=10, color=X.SOFT, va="center")
    a.scatter(q["ours"], [2 + r.uniform(-.17, .17) for _ in q["ours"]], s=48, color=X.BLUE, edgecolor="white", zorder=3); a.set_yticks([2, 1, 0], ["your pulls", "our guess", "pulls of others"]); a.set_ylim(-.75, 2.5); a.set_xlim(0, max(q["ours"][-1], hi, 15) * 1.05); a.set_xlabel("kg"); a.spines[["top", "right", "left"]].set_visible(False); a.tick_params(axis="y", length=0); a.set_title("Is it normal? All pulls together, the pieces are not told apart yet", loc="left", fontsize=12, fontweight="bold"); g.tight_layout(); g.savefig(f, dpi=140); plt.close(g)


MAY_NOT = dict(
    garden=("\"The anchor held ... kg\": these were a printed screw and two printed sticks, pulled by hand. The dart was not pulled.", "\"Screws hold more than sticks\": only these three pieces, in our garden, on these days."),
    sand1=("\"The wheels turned\" or \"the rover drives out\": no motor. A helper turned them with sticks.",),
    sand2=("\"The scoop saves a rover\": it was laid down by hand and pulled by hand. Nobody threw it.",),
    drill=("\"The dart drills itself in\": a hand pressed and turned one drill.",),
    hour=("\"The machine sets the screw\": a hand did.",),
    eye=("\"The camera notices when the rover is stuck\": it read a distance on a table.",),
    slip=("\"It saves a rover\" or \"it works on sand\": the table was flat, the light was good, and the program was told how far the wheel turned.",),
    all=("That an anchor of ours pulled out, saved or could pull out a rover.", "\"It works\", \"we proved\", \"it failed\", \"the first\", \"the only\".", "That the launcher, the flying dart, the winch or a motor was tested, as long as it does not stand above. Say drawn, printed or calculated.", "\"We designed\" or \"we calculated\" for a thing that the AI tool did. Say who did what. Only you can answer that."))
QUESTION = "**The question of the whole project:** can a small anchor pull out a rover that is stuck? **We have not answered it, and this page does not either.** So far single parts were tried, by hand. No rover and no anchor of ours has pulled anything out."
WORDS = dict(drill="**Drill:** one of the two pointed screws of the printed plastic dart.", garden="**Long screw, thick stick, middle stick:** printed pieces, 8 cm deep in the ground. The screw and the thick stick are 25 mm wide, the thin stick 18 mm, like the core of the screw.", all="**Middle one:** sort all numbers and take the one in the middle.")
MEANS = dict(YES="One drill got into this soil in a hand, with about the push that the dart could give. It does not mean that the dart does it, or how much it would hold.", HALF="The drill got in only sometimes, with more push or in dug ground. Always say both: where it went in and where not.", NO="One drill, turned by hand, did not get into this soil, not even with 1 kg. So nothing is built on this drill. The dart itself was not tried. One guess was tested and was wrong. That says nothing yet about the whole idea.")


# ---------------------------------------------------------------- writing. Everything is made again from the kept files, so a second run changes nothing
def write(P, L):
    os.makedirs(P.out, exist_ok=True); bar = lambda s: s.replace("|", "/").replace("\n", " ")
    for q in L:
        if q.get("page") and not q["early"]: shutil.copy(q["page"], os.path.join(P.out, "garden.html")); F.into_report(F.table(*q_pulls(P)), q["report"]["may"], q["report"]["out"], P.root)
    s = open(P.report, encoding="utf-8").read(); T114 = kit_lines(P)
    if T114:
        A, a, b = F.table_114(s); old = {l.split("|")[1].strip(): l for l in A[a:b]}; s = "\n".join(A[:a] + [T114.get(k, l) for k, l in old.items()] + A[b:]) + "\n"
    block = OPEN + "\n\nMeasured by the student. One garden, one sand: another place can be different. The guesses were written down before the tests.\n\n| Test | Day | What came out | What the rule on the sheet says | Our guess before |\n|---|---|---|---|---|\n" + "".join(f"| {q['title']} | {q['day']} | {bar(q['out'])} | {bar(q['means'])} | {bar(q['guess'])} |\n" for q in L) + "\n" + CLOSE + "\n\n"
    if OPEN in s: i, j = s.index(OPEN), s.index(CLOSE) + len(CLOSE); s = s[:i] + block.rstrip("\n") + s[j:]
    else:
        at = next((m for m in (F.MARK[0], "## Appendix D.") if s.count("\n" + m) == 1), None)
        if not at: raise Stop("I cannot find the place in the report (before Appendix D).")
        s = s.replace("\n" + at, "\n" + block + at)
    open(P.report, "w", encoding="utf-8").write(s)
    short_table(P, L)
    plan = next((q["plan"] for q in L if q.get("plan")), None); K = [q["key"] for q in L]; o = ["# One page to write from", "", QUESTION, "", "**Facts only: the words, the reasons and the story are yours.** Say **measured** for the numbers on this page, and **calculated** or **guessed** for what was said before the test."] + ["", " ".join(WORDS[k] for k in ("drill", "garden") if k in K) + " " + WORDS["all"]]
    for q in L:
        a, b = allowed(q); no = [x for x in MAY_NOT.get(q["key"], ()) if "helper turned them" not in x or any("turned by a helper" in y for y in q.get("letter", ()))] + (["\"The screw is strong enough for the cart\": the screw was pulled in garden soil, the cart in dry sand."] if q["key"] == "sand1" and "garden" in K else [])
        a = a + [f"Written on the form: {x}" for x in remarks(P, q)] if a else a
        o += ["", f"## {q['title'].rstrip('?')}, {q['day']}" + (" (with the numbers for the letter)" if q.get("letter") and a else ""), ""] + [f"- {x}" for x in a] + [f"- **Look twice:** {x}" for x in q.get("odd", ())] + ([f"- **Not yet:** {b}."] if b else []) + ([f"- **Do not write:** {x}" for x in no] if a else [])
    o += ["", "## Never write", ""] + ["- " + x for x in MAY_NOT["all"]]
    bites = next((q["bites"] for q in L if "bites" in q), None); sc = next((q["scoop"] for q in L if q.get("scoop")), "")
    if sc: sc = sc if sc.startswith("no scoop") else "the scoop on sand morning 2, its drops said yes." if bites else "no scoop on sand morning 2: its drops did not say yes. The ribs stay, if they are printed." if bites is False else sc
    o += ["", "## The plan now", "", f"**Plan {plan}.** {MEANS[plan]} [Open it](../after_the_drill_test/PLAN_{plan}.pdf)" if plan else "No plan yet: the drill by hand decides it."] + (["", f"**Next in the sand:** {sc}"] if sc else []) + ["", "# The details, test by test", "", "The program `scripts/after_a_test.py` makes this page from the kept files."]
    if any(q["key"] == "garden" and not q["early"] for q in L): o += ["", "## Is it normal?", "", "![Your pulls beside our guess and the pulls of other people](normal.png)", "", "Far outside? The list of what it usually is: [Is my number normal?](../is_it_normal/IS_IT_NORMAL.pdf)"]
    for q in L: o += ["", f"## {q['title']}, {q['day']}", ""] + [f"{i}. {x}" for i, x in enumerate(five(q), 1)] + guessed(P, q) + ["", "**Questions for you. Nobody else can answer them:**", ""] + ["- " + x for x in asks(q)] + (["", "*Left out:* " + " ".join(q["bad"][:20])] if q["bad"] else []) + (["", "*Rule:* " + " ".join(q["rules"])] if q["rules"] else [])
    o += ["", "## For the logbook", "", "[LOGBOOK_FACTS.html](LOGBOOK_FACTS.html): one page for each test, only facts from the forms. The boxes for your own words are empty."] + ["", "## What this program never writes", "", NEVER]
    md = "\n".join(o) + "\n"; open(os.path.join(P.out, "FACTS.md"), "w", encoding="utf-8").write(md); E = lambda t: re.sub(r"\*(.+?)\*", r"<i>\1</i>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" style="max-width:100%">', html.escape(t, quote=False).replace("`", "")))))
    md_ = re.sub(r"(?m)(?:^\|.*\n?)+", lambda m: "<table>" + "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{html.escape(c.strip(), quote=False)}</{'th' if i == 0 else 'td'}>" for c in l.strip("|").split("|")) + "</tr>" for i, l in enumerate(x for x in m[0].splitlines() if not x.startswith("|---"))) + "</table>\n", md)
    body = "".join(l if l.startswith("<table>") else f"<h1>{E(l[2:])}</h1>" if l.startswith("# ") else f"<h2>{E(l[3:])}</h2>" if l.startswith("## ") else f"<p class=l>{E(re.sub('^- ', '&#8226; ', l).replace('&#8226;', chr(8226)))}</p>" if l.startswith("- ") or re.match(r"\d\. ", l) else f"<p>{E(l)}</p>" if l else "" for l in md_.splitlines())
    open(os.path.join(P.out, "FACTS.html"), "w", encoding="utf-8").write(f"<!DOCTYPE html><meta charset=utf-8><meta name=viewport content=\"width=device-width\"><title>What we measured so far</title><style>body{{font:17px/1.45 Arial,sans-serif;max-width:46em;margin:1em auto;padding:0 1em;color:#111}}h2{{margin:1.4em 0 .2em}}p{{margin:.4em 0}}.l{{margin-left:1em}}table{{border-collapse:collapse;margin:.6em 0}}td,th{{border:1px solid #888;padding:.15em .5em;text-align:left}}h1~h1{{margin-top:2.5em;border-top:3px solid #111;padding-top:.5em}}@page{{size:A4;margin:11mm 13mm}}@media print{{body{{font-size:10px;line-height:1.24;margin:0;max-width:none}}h1{{font-size:20px;margin:0}}h2{{font-size:12.5px;margin:.6em 0 .1em}}p{{margin:.18em 0}}h1~h1{{break-before:page;border:0}}}}</style>{body}")
    picture(P, L); logbook_facts.write(P, L, guessed)
    aside = [f for k, f in (("garden", P.garden), ("sand1", P.sand)) if any(q["key"] == k and (q.get("early") or q.get("damp")) for q in L)]        # an unfinished test is not compared, there neither
    try: [os.rename(f, f + ".aside") for f in aside]; e = subprocess.run([sys.executable, os.path.join(P.guess, "score.py")], capture_output=True, text=True)
    finally: [os.rename(f + ".aside", f) for f in aside if os.path.exists(f + ".aside")]
    return plan, None if not e.returncode else "The comparison with our guesses did not run: " + (e.stderr.strip().splitlines() or ["no reason given"])[-1]
# ---------------------------------------------------------------- the table of the short report. Only its columns "Measured" and "Date", only numbers that may be written down
ROWS = {"drill": "One drill of the dart", "screw": "The small screw", "stick": "A printed stick", "locked": "A cart of 5 kilograms", "free": "The same cart, wheels free", "turned": "The same cart, a helper", "scoop": "A heavier scoop"}
ROW_TEST = dict(drill="drill", screw="hour", stick="garden", locked="sand1", free="sand1", turned="sand1", scoop="sand2")
def cells(P, L):
    """{row: what stands in "Measured"}. A test without its answer yet gives no number: the box stays empty, as the sheets say"""
    Q = {q["key"]: q for q in L}; o = {}; ready = lambda k: k in Q and not Q[k].get("early") and not Q[k].get("damp")
    A = [r for r in Q.get("drill", {}).get("tries", []) if (r["ground"], float(r["push_g"]), float(r["lean_deg"]), r.get("way") or "right", r.get("part") or "first") == ("ordinary", 150, 45, "right", "first")]
    if A and Q["drill"].get("plan"):
        o["drill"] = f"{sum(max(float(r.get(m) or 0) for m in ('mm10', 'mm20', 'mm40')) > 20 for r in A)} of {len(A)}"
    A = [r for r in Q.get("hour", {}).get("screws", []) if r["press_g"] == 900 and not r["hole"]][:3]
    if len(A) == 3:
        mid = lambda k: sorted(float(r[k]) for r in A)[1]; o["screw"] = f"{mid('depth_cm'):.1f} cm {mid('peak_kg'):.1f} kg"
    if ready("garden"):
        x = [p["kg"] for p in q_pulls(P)[0] if p["piece"] == "thick stick"]
        if x:
            o["stick"] = f"{st.median(x):.1f} kg"
    for k, line in zip(("locked", "free", "turned"), Q.get("sand1", {}).get("letter", ())):          # the letter's own gate: NOT READY stays empty
        m = re.search(r": ([\d.]+) kg", line)
        if m and not line.startswith("NOT READY"):
            o[k] = m[1] + " kg"
    m = re.search(r"middle ([\d.]+)\.", Q.get("sand2", {}).get("out", ""))
    if m and m[1]:
        o["scoop"] = m[1] + " kg"
    return o
def brief(day):
    """"5 January 2027 and 7 January 2027" -> "5, 7 Jan": the date column of the short table is narrow"""
    d = [re.match(r"(\d+) (\w{3})\w* \d{4}", x) for x in day.split(" and ")]
    return day if not all(d) else f"{d[0][1]} {d[0][2]}" if len(d) == 1 else f"{d[0][1]} to {d[-1][1]} {d[-1][2]}" if d[0][2] == d[-1][2] else f"{d[0][1]} {d[0][2]} to {d[-1][1]} {d[-1][2]}"
def short_table(P, L):
    if not os.path.exists(P.short):
        return {}
    got = cells(P, L); days = {q["key"]: q.get("day", "") for q in L}; lines = open(P.short, encoding="utf-8").read().split("\n")
    for i, l in enumerate(lines):
        for row, start in ROWS.items():
            c = l.split("|")
            if len(c) == 6 and c[1].replace("*", "").strip().startswith(start) and row in got:
                c[3], c[4] = f" {got[row]} ", f" {brief(days[ROW_TEST[row]])} "; lines[i] = "|".join(c)
    open(P.short, "w", encoding="utf-8").write("\n".join(lines)); return got
DECIDE = dict(drill="drill", hour="screw", garden="garden", sand1="cart", sand2="scoop")
def to_decide(P, keys):
    """the places in the short report where the student must decide something, for the tests just given"""
    if not os.path.exists(P.short):
        return []
    want = {DECIDE[k] for k in keys if k in DECIDE} | {"any"}
    return [f"line {i}: {m[2]}" for i, l in enumerate(open(P.short, encoding="utf-8").read().split("\n"), 1) for m in [re.match(r"<!-- DECIDE \((\w+)\): (.*?) -->", l)] if m and m[1] in want]
def q_pulls(P):
    text = open(P.garden, encoding="utf-8").read(); F.TWO[0], _ = F.day_two(text, None); good, A, _ = F.clean(text); Q, _, _, good, A, _ = F.decide(good, A); return good, A, Q
def kit_lines(P):
    """lines of table 11.4 that the test kit's program can fill"""
    if not glob.glob(os.path.join(P.kit, "*.txt")) + glob.glob(os.path.join(P.kit, "*.json")) + glob.glob(os.path.join(P.kit, "*.csv")): return {}
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()): T.main(["--data", P.kit, "--out", d, "--no-figures"]); L, a, b = F.table_114(open(os.path.join(d, "RESULTS.md"), encoding="utf-8").read())
    return {k: l for l in L[a + 2:b] for k in [l.split("|")[1].strip()] if l.replace("|", "").strip() != k}


# ---------------------------------------------------------------- taking back
sha = lambda f: hashlib.sha1(open(f, "rb").read()).hexdigest() if os.path.exists(f) else None
def remember(P):
    n = max([int(x) for x in os.listdir(P.undo) if x.isdigit()] or [0]) + 1 if os.path.isdir(P.undo) else 1; d = os.path.join(P.undo, str(n)); os.makedirs(d); B = {}
    for i, f in enumerate(P.watched()):
        B[os.path.relpath(f, P.root)] = [sha(f), str(i)]
        if os.path.exists(f): shutil.copy2(f, os.path.join(d, str(i)))
    json.dump(dict(before=B), open(os.path.join(d, "list.json"), "w")); return d
def close(P, d, names):
    j = json.load(open(d + "/list.json")); after = {os.path.relpath(f, P.root): sha(f) for f in P.watched()}; j["after"] = {f: h for f, h in after.items() if j["before"].get(f, [None])[0] != h} | {f: None for f, (h, _) in j["before"].items() if h and f not in after}; j["names"] = names; json.dump(j, open(d + "/list.json", "w"))
    for f, (_, i) in j["before"].items():
        if f not in j["after"] and os.path.exists(os.path.join(d, i)): os.remove(os.path.join(d, i))
def back(P, d, force=False):
    j = json.load(open(d + "/list.json")); A = j.get("after"); now = {os.path.relpath(f, P.root) for f in P.watched()}
    todo = list(A) if A is not None else sorted(now | set(j["before"])); touched = [f for f in todo if A is not None and sha(os.path.join(P.root, f)) != A[f]]
    if touched and not force: raise Stop("Since the last run somebody has changed " + ", ".join(touched) + ". I do not write over that. Nothing was taken back.")
    for f in todo:
        h, i = j["before"].get(f, [None, None]); p = os.path.join(P.root, f)
        if h and sha(p) != h: os.makedirs(os.path.dirname(p), exist_ok=True); shutil.copy2(os.path.join(d, i), p)
        elif not h and os.path.exists(p): os.remove(p)
    shutil.rmtree(d); [os.rmdir(x) for x in (P.undo, P.raw, os.path.join(P.root, "docs/report/garden"), P.out) if os.path.isdir(x) and not os.listdir(x)]; return j.get("names", [])


def old_morning(P, new, mine):
    """the phone page always sends both sand mornings: the one that is here already, number for number, is not told once more and does not get today's date"""
    if not {"sand1", "sand2"} <= mine or not os.path.exists(P.sand): return set()
    def split(t): L = pulls_of(t); s = {p[1] for p in L if p[2] == "one scoop"}; return [{(p[1], p[2], p[3], p[4]) for p in L if (p[1] in s) == k and (p[3] is not None or p[4])} for k in (False, True)]
    a, b = split(open(P.sand, encoding="utf-8").read()), split("\n".join(t for k, t in new if k == "sand")); same = [k for k, x, y in (("sand1", a[0], b[0]), ("sand2", a[1], b[1])) if x == y]; return set(same) if len(same) == 1 else set()
def settle(P, ground):
    """the answer about two grounds goes into the kept table, so that it is asked once"""
    if not ground: return False
    if not os.path.exists(P.garden): raise Stop("--ground is only for the garden pulls, and there are none.")
    a = open(P.garden, encoding="utf-8").read(); b = F.answer_ground(a, ground); open(P.garden, "w", encoding="utf-8").write(b); return a != b
def run(files, root, look=False, replace=False, day=None, ground=None):
    """does everything, gives back the text for the screen"""
    programs(); P = Places(root); nobody_said = not day; day = day or datetime.date.today().isoformat(); o, new, said, why = [], [], [], None
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", day): raise Stop("Write the day like this: --day 2027-01-03")
    for f in files: name, t = read(f); w = invented(name, t); why = why or w and f"{name}: {w}"; p, s = parts(name, t); new += p; said += s
    if nobody_said and new and all(k == "paper:onehour" for k, _ in new) and (d_ := re.search(r"typed on (\S+)", new[0][1])): day = d_[1]
    if nobody_said and any((k.startswith("paper:") and k not in ("paper:eye", "paper:slip") or k == "sand" or k == "garden" and "typed on" not in t) and not (k == "paper:onehour" and "typed on" in t) for k, t in new): said.insert(0, f"The day is not in the table, so I took today, {nice(day)}. Another day? Start me again with --day 2027-01-03.")
    tests = {"kit": lambda t: {dict(S2="drill", S5="hour").get(k, "other") for k, v in T.pasted(t)["rows"].items() if v}, "garden": lambda t: {"garden"}, "up": lambda t: {"garden"}, "sand": lambda t: ({"sand1"} if re.search(r",\s*cart (free|turned|half)", t, re.I) else set()) | ({"sand2"} if re.search(r",\s*one scoop", t, re.I) else set()), "paper:drill": lambda t: {"drill"}, "paper:eye": lambda t: {"eye"}, "paper:slip": lambda t: {"slip"}, "paper:first_hour": lambda t: {"hour"}}; mine = set().union(*(tests.get(k, lambda t: {"other"})(t) for k, t in new)); mine -= old_morning(P, new, mine); show = lambda L, tag="": [x for q in L if q["key"] in mine for x in ["", q["title"].upper()] + [f"{i}. {s}" for i, s in enumerate(five(q, tag), 1)] + (["   LOOK TWICE (nothing was thrown away):"] + ["   - " + x for x in q["odd"]] if q.get("odd") else []) + (["   I could not use: " + " ".join(q["bad"][:3]) + (f" And {len(q['bad']) - 3} more, they stand on the page." if len(q["bad"]) > 3 else "")] if q["bad"] else [])]
    said += [x for k, t in new if k == "garden" for x in own_numbers(t, open(P.garden, encoding="utf-8").read() if os.path.exists(P.garden) else "")[1]]
    commas = [x for x in said if x.endswith("The comma was a decimal point.")]
    if len(commas) > 3: said = [x for x in said if x not in commas] + [f"{len(commas)} numbers had a comma as decimal point (like {re.search(r'read ([\d.]+)', commas[0])[1]}). Read as points."]
    small = lambda s: ["", "WHAT I DID TO READ IT"] + ["- " + x for x in s[:6]] + ([f"- and {len(s) - 6} more lines like that"] if len(s) > 6 else []) if s else []
    letters = lambda L: [x for q in L if q["key"] in mine and q["key"] == "sand1" for x in ["", "NUMBERS FOR THE LETTER (highest pull, the middle one of its kind; copy only the lines that are ready)"] + ["- " + y for y in for_letter(q)]]; lines3 = lambda L: ["FOR THE STUDENT (three lines, pass them on)"] + [x for q in L if q["key"] in mine for x in ([q["title"] + ":"] if len([1 for y in L if y["key"] in mine]) > 1 else []) + three(q, said)] + [x for q in L if q["key"] in mine for x in tonight(q) + q.get("strip", [])]
    if any(k == "up" for k, _ in new) and not any(k == "garden" for k, _ in new) and not os.path.exists(P.garden): raise Stop("These are only the pulls straight up. Give me the table of the level pulls (my_pulls.csv) as well.")
    def stamp_days(Q):
        d = json.load(open(Q.days)) if os.path.exists(Q.days) else {}; [d.update({k: day if replace or k not in d else d[k] if nobody_said or day in d[k] else " and ".join(sorted(d[k].split(" and ") + [day]))}) for k in sorted(mine | {k.split(":")[1] for k, _ in new if ":" in k})]; os.makedirs(Q.out, exist_ok=True); json.dump(d, open(Q.days, "w"), indent=0)
    if why or look:                                                            # only shown, in a folder that is thrown away
        with tempfile.TemporaryDirectory() as d:
            Q = Places(d); os.makedirs(Q.guess)
            if look and not why:
                for a, b in ((P.garden, Q.garden), (P.sand, Q.sand)):
                    if os.path.exists(a): shutil.copy(a, b)
            for k, t in new: keep(Q, k, t, replace)
            stamp_days(Q)
            try: settle(Q, ground); L = facts(Q, day)
            except F.Ask as e: raise Stop(str(e)) from e
            except (F.Stop, M.Bad, ValueError) as e: raise Stop(f"I could not read these numbers: {e}\nNothing was changed.") from e
            tag = "INVENTED: " if why else ""
        o = ([f"THESE NUMBERS ARE INVENTED ({why}).", "I only show what the sentences would look like. Nothing was kept, nothing was written, and that stays so. Is it a real test, and such a word only stands in one of your notes? Then change that note on the phone page and save once more."] if why else ["Only a look. Nothing was kept, nothing was written.", ""] + lines3(L)) + show(L, tag) + ([] if why else letters(L)) + small(said)
        return "\n".join(o)
    try: d = remember(P)
    except OSError as e: raise Stop(f"I may not write into {P.root} ({e.strerror}). Nothing was changed.")
    try:
        if any([keep(P, k, t, replace) for k, t in new] + [settle(P, ground)]): stamp_days(P); L = facts(P, day); plan, trouble = write(P, L); close(P, d, [os.path.basename(f) for f in files])
        else:
            L = facts(P, day); back(P, d); return "\n".join(["I HAVE THESE NUMBERS ALREADY. Nothing was changed. Here are the sentences again.", ""] + lines3(L) + show(L))
    except BaseException as e:                                                 # half a run is worse than none
        back(P, d, True)
        if isinstance(e, (Stop, KeyboardInterrupt)): raise
        if isinstance(e, F.Ask): raise Stop(f"{e}\nNothing was kept yet.") from e
        if isinstance(e, (F.Stop, M.Bad, ValueError)): raise Stop(f"I could not read these numbers: {e}\nNothing was changed.") from e
        raise Stop(f"Something went wrong in the program, not in your test ({type(e).__name__}: {e}). Nothing was changed. Send this line and your file to the chat.") from e
    M_ = [q for q in L if q["key"] in mine]; about = dict(garden="garden (?:test|pull|morning)|stick", drill="drill", hour="screw", sand1="stuck cart|the cart|wheel test|wheels that turn", sand2="scoop"); word = "|".join(about.get(k, "test") for k in mine); still = [i for i, l in enumerate(open(P.report, encoding="utf-8").read().splitlines(), 1) if set(mine) & set(about) and SAID_BEFORE.search(l) and re.search(word, l, re.I)]
    o = lines3(L) + show(L) + letters(L) + small(said) + ["", "QUESTIONS FOR THE STUDENT. Ask the first one the same evening, it can not be found again in January. One minute, spoken or written into one note on the phone, in their own words"] + ["- " + x for x in list(dict.fromkeys(x for q in M_ for x in asks(q)))[:3]]
    o += ["", "WHAT I WROTE", "- docs/report/measured/FACTS.html: one page to write from, the picture \"Is it normal?\", the plan", "- docs/report/measured/LOGBOOK_FACTS.html: the facts of each test for the logbook, one page each. Not the student's text: the boxes for the own words are empty", f"- Your plan now: {PLANS[plan]}" if plan and "drill" in mine else f"- What changes in the plan: {next(q['scoop'] for q in M_ if q.get('scoop'))}" if any(q.get("scoop") for q in M_) else "- The plan does not change through this test." + (f" It stays {PLANS[plan]}" if plan else " The drill by hand decides it."), "- The report: a table before Appendix D. Its PDF: the same command with --pdf"]
    D = to_decide(P, mine)
    if D: o += ["", "IN THE SHORT REPORT (docs/report/short/SHORT_REPORT.md): its table is filled as far as the numbers allow. The sentences are yours to decide:"] + ["- " + x for x in D]
    if trouble: o.append("- " + trouble)
    elif os.path.exists(os.path.join(P.guess, "RESULT.md")) and not any(q.get("early") or q.get("damp") for q in M_): o.append("- How good our guesses were: docs/report/predictions/RESULT.md")
    if any(q["key"] == "garden" and not q["early"] for q in M_): o.append(f"- The page \"Is my number normal?\" to print, with these pulls: {NORMAL}")
    if still: o.append(f"- FOR THE CHAT: the report still says in line {', '.join(map(str, still[:6]))} that nothing was tested. Read it first: change it only if this test makes it untrue. Then write only: \"{' and '.join(q['title'] for q in M_)}: tried on {M_[0]['day']}, the numbers stand before Appendix D.\"")
    return "\n".join(o + ["- Wrong file? python3 scripts/after_a_test.py --undo", "", "I do not write the competition text. These are facts and questions, the words are the student's."])
NORMAL = "python3 docs/report/is_it_normal/make_page.py"      # only named, not run: it writes beside itself, --undo could not take that back, and it needs a browser program
def undo(root):
    P = Places(root); pulls = sha(P.garden); N_ = sorted(int(x) for x in os.listdir(P.undo) if x.isdigit()) if os.path.isdir(P.undo) else []
    if not N_: raise Stop("There is nothing to take back.")
    n = back(P, os.path.join(P.undo, str(N_[-1]))); return f"Taken back: {', '.join(n) or 'the last run'}. Everything is as it was before. Your own file is untouched." + (" Did you draw the page \"Is my number normal?\" already? Then draw it once more: " + NORMAL + "." if sha(P.garden) != pulls else "") + (f" {len(N_) - 1} older run{'s' if len(N_) > 2 else ''} could be taken back too." if len(N_) > 1 else "")
JOBS = dict(account="the team account for Diamond", mail="mail to the Conrad organiser", drill="drill by hand", screw="small red screw", again="drill again, nail, which door", garden1="garden, first morning", garden2="garden, second morning", drops="ten drops of the small scoop", ends="four drill ends (HALF or NO)", dart="put the plastic dart together", cfilm="film, cut, online after a parent's yes", go="Conrad, go or no go", chand="hand in Conrad", sand1="sand, first morning", film="film, text, hand in Diamond", sand2="sand, second morning")
SAID = "docs/report/measured/SAID.md"
def said(root, text, day=None):
    """a half-told number: kept word for word with its day, never used in a sum. The form or the film decides"""
    import datetime; t = " ".join(text.split()); d = day or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=11))).strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", d): raise Stop(f"--day {d}: write it like 2027-01-03.")
    if not re.search(r"[A-Za-z]{2}", t) or len(t) > 300: raise Stop("One short line, please: which test, what was said, what is not known yet. Nothing was kept.")
    if re.search(r"\S@\S|\b(?:\+61|0[2-478])[ \d]{8,}", t): raise Stop("There is an e-mail address or a phone number in it, and this project is open for everybody. Leave it out. Nothing was kept.")
    f = os.path.join(root, SAID); line = f"- {d}: {t}"; old = open(f, encoding="utf-8").read() if os.path.exists(f) else "# Said in the chat, not on a form\n\nNo results: nothing here goes into a sum, a report or a door. The form or the film decides. The form is here and kept? Delete its line.\n\n"
    if line in old.split("\n"): return "I have this line already. Nothing changed."
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(old.rstrip("\n") + ("\n" if old.rstrip().split("\n")[-1].startswith("- ") else "\n\n") + line + "\n"); return f"Kept in {SAID}, as said, not as a result:\n{line}\nThe page with the numbers is still needed."
def state(root, today=None):
    """what a new chat has to know first. Only what is written down: a job without numbers may be done, nobody told"""
    import datetime, json; now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=11))); d = today or now.strftime("%Y-%m-%d"); f = os.path.join(root, "docs/report/measured/FACTS.md"); o = [f"STATE on {d}, Sydney time", "", "MEASURED"]
    if os.path.exists(f):
        s = open(f, encoding="utf-8").read(); a = s.split("## Never write")[0]; T = [x for x in re.split(r"^## ", a, flags=re.M)[1:]]
        for x in T: L = x.strip().split("\n"); o += ["- " + L[0]] + ["    " + l.replace("**", "") for l in L[1:] if l.startswith("- ") and not l.startswith("- **Do not write")][:4]
        m = re.search(r"## The plan now\n\n(.+)", s); o += ["- " + re.sub(r" ?\[Open it\]\((.*?)\)", "", m.group(1)).replace("**", "")] if m else []; o += ["All of it, with what may be said: docs/report/measured/FACTS.md"]
    else: o += ["- Nothing. No result file has been kept here. A test may be done all the same: ask."]
    f = os.path.join(root, SAID); L = [l for l in open(f, encoding="utf-8").read().split("\n") if l.startswith("- ")] if os.path.exists(f) else []; o += ["", f"SAID IN THE CHAT, no result, the form is still missing ({SAID})"] + L if L else []
    n = os.path.join(root, "docs/build/NEW_CHAT.md"); s = open(n, encoding="utf-8").read() if os.path.exists(n) else ""; H = re.findall(r"^\| (\d\d? \w+ \d{4}) \| (.+?) \|$", s, flags=re.M); o += ["", "HEARD (the list at the end of docs/build/NEW_CHAT.md)"] + [f"- {a}: {b}" for a, b in H]
    D = json.load(open(os.path.join(root, "docs/build/today_page/dates.json"), encoding="utf-8")); P = [p for p in D["plan"] if p.get("way") != "diamond"]; o += ["", "THE PLAN (thin folder, page 1; only Diamond: its own page). Days move. Measured above = done. All others: ask"]
    late = [p for p in P if p["days"][1] < d]; here = [p for p in P if p["days"][0] <= d <= p["days"][1]]; soon = [p for p in P if p["days"][0] > d][:3]; say = lambda L: "; ".join(f"{JOBS.get(p['job'], p['job'])} ({p['days'][0][8:]}.{p['days'][0][5:7]}.)" for p in L) or "nothing"
    o += ["- should be over: " + say(late), "- today: " + say(here), "- next: " + say(soon)] + [f"- {x['t']}: {x['at'][:10]} at {x['at'][11:16]}" + (" (over)" if x["at"][:16] < (d + "T" + now.strftime("%H:%M")) else "") for x in D["dates"]]
    g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True).stdout.strip(); b, n = g("rev-parse", "--abbrev-ref", "HEAD"), g("rev-list", "--count", "HEAD..origin/dart-v1")
    o += ["", f"THIS COPY: branch {b or 'unknown'}" + (f", {n} changes of dart-v1 are missing here: git fetch origin dart-v1 && git merge FETCH_HEAD" if n not in ("", "0") else ", nothing of the last fetched dart-v1 is missing" if n else ", I can not see how old it is: git fetch origin dart-v1 && git merge FETCH_HEAD")]
    return "\n".join(o)
def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("files", nargs="*"); a.add_argument("--undo", action="store_true"); a.add_argument("--look", action="store_true"); a.add_argument("--state", action="store_true"); a.add_argument("--said"); a.add_argument("--replace", action="store_true"); a.add_argument("--pdf", action="store_true"); a.add_argument("--day"); a.add_argument("--ground"); a.add_argument("--empty", choices=sorted(EMPTY)); a.add_argument("--root", default=CODE, help=argparse.SUPPRESS); o = a.parse_args(argv)
    try:
        if o.undo: print(undo(o.root) + ("" if o.pdf else " The PDF of the report was made with --pdf? Then once more: python3 docs/report/make_report.py --pdf-only")); return 0
        if o.said is not None: print(said(os.path.abspath(o.root), o.said, o.day)); return 0
        if o.state: print(state(os.path.abspath(o.root), o.day)); return 0
        if o.empty: print(EMPTY[o.empty], end=""); return 0
        if not o.files: print(__doc__); return 2
        print(run(o.files, os.path.abspath(o.root), o.look, o.replace, o.day, o.ground))
        if o.pdf and not o.look: made = os.path.join(o.root, "docs/report/GrappStar_Report.pdf"); old = os.path.getmtime(made) if os.path.exists(made) else 0; r = subprocess.run([sys.executable, os.path.join(o.root, "docs/report/make_report.py"), "--pdf-only"], capture_output=True, text=True); print("The PDF of the report is new." if not r.returncode else "The PDF of the report is new, but one of the other papers was not made: " if os.path.exists(made) and os.path.getmtime(made) > old else "The PDF could not be made: " + (r.stderr.strip().splitlines() or ["no reason given"])[-1])
        return 0
    except Stop as e: print("STOP. " + str(e)); return 1
if __name__ == "__main__": sys.exit(main())
