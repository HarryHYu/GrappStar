"""Collects every guess that stands on a test sheet into predictions.csv.

    python collect.py            adds lines that are new.  A line that is already there is NEVER changed
    python collect.py --check    does every sheet still say what its line says?  Has nobody touched a line?

A sheet got a new guess BEFORE the test?  Leave the old line.  Add a new row here with another id, today's date and replaces="old id".  Then run this again."""
import csv, functools, hashlib, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H+"/../../.."); CSV = H+"/predictions.csv"; LOCK = H+"/fixed.txt"; DAY = "2026-12-24"
COLS = "id,fixed,sheet,page,question,measured,unit,best,low,high,chance,good_if,program,range_from,reading,tries,read,replaces,says_file,says".split(",")
N, K = "docs/next_version/", "testkit/protocols/"; X = r"_"
ROWS = []
def add(id, sheet, page, q, m, unit, best, low, high, chance, prog, f, says, good="more", rng="sheet", err=0, tries=3, read="", fixed=DAY, rep=""):
    ROWS.append(dict(id=id.replace(" ", "_"), fixed=fixed, sheet=sheet, page=page, question=q, measured=m, unit=unit, best=best, low=low, high=high, chance=chance, good_if=good, program=prog, range_from=rng, reading=err, tries=tries, read=read, replaces=rep, says_file=f, says=says))
g = lambda x: f"{x:g}"
# ------------------------------------------------ one drill by hand
E, EX = N+"drill_bite/expect/EXPECT.md", "EXPECT"
def drill(gr, code, key, push, vals, chances, snip):
    for s, (b, l, h), c in zip("AB", vals, chances):
        add(f"EXPECT-{code}-{push}-{s}", EX, "1", f"One drill by hand, leaning 45 degrees, {gr}, push {push} g, 40 turns: how deep? Sum {s}", "middle depth of 3 tries, 61 = all the way in", "mm", b, l, h, c, f"drill sum {s}", E, snip[s] if isinstance(snip, dict) else snip, err=3 if l == 61 else 1, read=f"S2|mm40|ground={key};push_g={push};lean_deg=45;turned=right" if key else "")
drill("ordinary garden ground", "ordinary", "ordinary", 150, ((9, 4, 61), (35, 10, 61)), (90, 70), dict(A="| **Ordinary garden ground, not dug** | A | 8 (4 to 15) | 9 (4 to 61) | 9 (4 to 61) |", B="| | B | 15 (10 to 56) | 22 (10 to 61) | 35 (10 to 61) |"))
drill("lawn or dry hard ground", "lawn", "", 150, ((6, 2, 61), (9, 5, 61)), (90, 70), dict(A="| A | 6 (2 to 11) | 6 (2 to 61) | 6 (2 to 61) |", B="| B | 8 (5 to 24) | 9 (5 to 61) | 9 (5 to 61) |"))
drill("bed dug that day", "bed", "bed", 150, ((61, 8, 61), (61, 46, 61)), (85, 50), dict(A="| A | 22 (8 to 61) | 35 (8 to 61) | 61 (8 to 61) |", B="| B | 53 (22 to 61) | 61 (33 to 61) | 61 (46 to 61) |"))
drill("damp sand", "damp", "", 150, ((61, 61, 61), (61, 47, 61)), (50, 70), dict(A="| **Damp sand** | A | 61 (51 to 61) | 61 | 61 |", B="| B | 55 (26 to 61) | 61 (36 to 61) | 61 (47 to 61) |"))
drill("dry sand", "dry", "", 150, ((61, 50, 61), (61, 46, 61)), (60, 65), dict(A="| A | 61 (36 to 61) | 61 (43 to 61) | 61 (50 to 61) |", B="| B | 61 (35 to 61) | 61 (41 to 61) | 61 (46 to 61) |"))
s = "| Ordinary garden ground, not dug | 37 (7 to 61) | 61 (19 to 61) | 61 (41 to 61) | 61 |"; drill("ordinary garden ground", "ordinary", "ordinary", 300, ((37, 7, 61), (61, 19, 61)), (85, 65), s); drill("ordinary garden ground", "ordinary", "ordinary", 1000, ((61, 41, 61), (61, 61, 61)), (60, 45), s)
s = "| Lawn, or dry and hard | 14 (4 to 61) | 13 (8 to 61) | 61 (12 to 61) | 61 (20 to 61) |"; drill("lawn or dry hard ground", "lawn", "", 300, ((14, 4, 61), (13, 8, 61)), (90, 75), s); drill("lawn or dry hard ground", "lawn", "", 1000, ((61, 12, 61), (61, 20, 61)), (75, 65), s)
s = "| Bed, dug that day | 61 (21 to 61) | 61 | 61 | 61 |"; drill("bed dug that day", "bed", "bed", 300, ((61, 21, 61), (61, 61, 61)), (75, 50), s); drill("bed dug that day", "bed", "bed", 1000, ((61, 61, 61),)*2, (70, 70), s)
for s, b, l, h, c in (("A", 5, 3, 8, 45), ("B", 8, 5, 14, 50)): add(f"EXPECT-wrongway-{s}", EX, "1", f"The same drill turned the WRONG way, ordinary ground, 150 g, 40 turns: how deep? Sum {s}", "middle depth of 3 tries", "mm", b, l, h, c, f"drill sum {s}", E, "ordinary ground 5 (3 to 8) mm (A), 8 (5 to 14) mm (B)", "neither", err=1, read="S2|mm40|ground=ordinary;push_g=150;lean_deg=45;turned=wrong")
B = N+"drill_bite/BITE_TEST.md"
for s, v, c in (("A", (11, 7, 61), 75), ("B", (39, 11, 61), 75)): add(f"AGAIN-flat-70-{s}", "BITE_TEST", "3", f"Second drill day, only where 150 g said yes: one drill held flat, 20 degrees, with only 70 g, 40 turns: how deep? Sum {s}", "middle depth of 10 tries, 61 = all the way in", "mm", *v, c, f"drill sum {s}", B, f"{v[0]} mm ({v[1]} to {v[2]}) by the {'first' if s == 'A' else 'second'}" if s == "B" else "11 mm (7 to 61) by the first sum", err=1, tries=10, read="S2|mm40|ground=ordinary;push_g=70;lean_deg=20;turned=right")
add("AGAIN-flat-70-start", "BITE_TEST", "3", "The same ten tries: do 5 or more go in, so that the start is possible? 0 = no, 1 = yes", "ten tries", "yes or no", 0, 0, 0, 58, "mean of both drill sums", B, "So we rather expect a no.", "neither", tries=10)
for id, q, k, b, l, h, c, sn in (("wrongway", "ordinary ground, 150 g, WRONG way", "ground=ordinary;push_g=150;lean_deg=45;turned=wrong", 0, 0, 0, 75, "| | 150 g, **WRONG way** |"), ("ordinary-1000", "ordinary ground, 1 kg", "ground=ordinary;push_g=1000;lean_deg=45;turned=right", 3, 2, 3, 70, "| | 1 kg |"),
                                 ("bed-300", "bed dug that day, 300 g", "ground=bed;push_g=300;lean_deg=45;turned=right", 3, 2, 3, 75, "| | 300 g |"), ("bed-1000", "bed dug that day, 1 kg", "ground=bed;push_g=1000;lean_deg=45;turned=right", 3, 2, 3, 90, "| | 1 kg |")):
    add(f"BITE-{id}", "BITE_TEST", "1", f"One drill by hand, {q}: how many of 3 tries get past 2 cm in 40 turns?", "tries past 20 mm", "of 3", b, l, h, c, "both drill sums", B, f"{sn}~~| {'0 of 3' if h == 0 else '2 to 3 of 3'} |", "neither" if h == 0 else "more", read=f"S2|count mm40>20|{k}")
s = "**Turning helps if the turned one is at least 5 mm deeper in 5 of 5 pairs.**"; s2 = "only pressed 2 to 5 mm"
for x, b, l, h, c in (("A", 2, 2, 3, 55), ("B", 5, 4, 8, 60)): add(f"PRESSONLY-depth-{x}", "BITE_TEST", "3", f"One drill by hand, ordinary ground, 150 g, leaning 45 degrees, only pressed, NOT turned: how deep? Sum {x}", "middle depth of 5 tries", "mm", b, l, h, c, f"drill sum {x}", B, s2, "neither", "today", 1, 5)
add("PRESSONLY-pairs", "BITE_TEST", "3", "The same: in how many of 5 pairs is the turned drill at least 5 mm deeper than the pressed one?", "pairs", "of 5", 5, 3, 5, 65, "both drill sums", B, s, "more", "today", 0, 5)
add("HOLE-pairs", "BITE_TEST", "3", "One drill, flat, 50 g, 40 turns: in how many of 5 pairs does it end at least 5 mm deeper in a pencil hole of 1 cm than beside it?", "pairs", "of 5", 4, 3, 5, 65, "both drill sums", B, "4 of 5 (3 to 5)", "more", tries=5)
TC = N+"drill_bite/TABLE_CHECK.md"
for id, q, b, l, h, sn in (("bag-back", "with a bag of 130 g, leg back", 95, 80, 115, "| With bag, leg back | 95 g (80 to 115) |"), ("bag-out", "with a bag of 130 g, leg out in front", 180, 160, 200, "**180 g (160 to 200)**"),
                           ("back", "without the bag, leg back", 52, 45, 62, "| No bag, leg back | 52 g (45 to 62) |"), ("out", "without the bag, leg out in front", 90, 78, 102, "| No bag, leg out | 90 g (78 to 102) |")):
    add(f"TABLE-{id}", "TABLE_CHECK", "1", f"Plastic dart on the kitchen table, {q}: what does the scale show under both drill points?", "middle of 3 tries", "g", b, l, h, 65, "levers, from the drawing", TC, sn, "neither", err=2)
add("AGAIN-flat-90-start", "BITE_TEST", "3", "Only where the flat tries with 70 g failed: ten more flat with 90 g, do 5 or more go in? 0 = no, 1 = yes", "ten tries", "yes or no", 0, 0, 0, 65, "mean of both drill sums", B, "90 g gets through in 40 or 26 of 100 gardens", "neither", tries=10)
for s, v, c in (("A", (7, 5, 61), 75), ("B", (17, 9, 61), 75)): add(f"AGAIN-flat-50-{s}", "BITE_TEST", "3", f"Second drill day, only where 150 g said yes: one drill held flat, 20 degrees, with only 50 g, 40 turns: how deep? Sum {s}", "middle depth of 10 tries", "mm", *v, c, f"drill sum {s}", B, "7 mm (5 to 61) by the first sum, 17 mm (9 to 61) by the second", tries=10, rep=f"AGAIN-flat-70-{s}")
add("AGAIN-flat-50-start", "BITE_TEST", "3", "The same ten tries with 50 g: do 5 or more go in, so that the start is possible? 0 = no, 1 = yes", "ten tries", "yes or no", 0, 0, 0, 65, "mean of both drill sums", B, "5 of 10 in 17 or 47 of 100 such gardens", "neither", tries=10, rep="AGAIN-flat-70-start")
add("AGAIN-flat-90-second", "BITE_TEST", "3", "Only where the flat tries with 50 g failed: ten more flat with 90 g, do 5 or more go in? 0 = no, 1 = yes", "ten tries", "yes or no", 0, 0, 0, 55, "mean of both drill sums", B, "Where 50 g fails, 90 g gets through in 46 or 42 of 100", "neither", tries=10, rep="AGAIN-flat-90-start")
# ------------------------------------------------ garden pulls
G = N+"anchor_tests/GARDEN_PULL_TEST.md"; txt = open(ROOT+"/"+G, encoding="utf-8").read(); SO = ("dry sand", "damp sand", "dug bed", "settled soil", "firm lawn")
for ln in txt.split("\n"):
    m = re.match(r"\| \*\*(.+?)\*\*( / (.+?))? \|(.+)\|$", ln)
    v = re.findall(r"\*\*([\d.]+)\*\* \(([\d.]+) to ([\d.]+)\)", ln)
    if not m or len(v) != 5: continue
    a, b = m[1], m[3]
    for so, (x, l, h) in zip(SO, v):
        x, l, h = map(float, (x, l, h)); late = "plough" in a; c = 65 if b else 50 if late or a == "plate" else 65 if "stick" in a else 60
        if b: add(f"GARDEN-{a} by {b}-{so}".replace(" ", "_").replace("'", ""), "GARDEN_PULL_TEST", "3", f"{so.capitalize()}: how many times does the {a} hold what the {b} holds?", "one divided by the other, round by round, middle", "times", x, l, h, c, "stick formula", G, " ".join(ln.split()), "neither", err=0, tries=5, read=f"garden|ratio|soil={so};a={a};b={b}")
        else: add(f"GARDEN-{a}-{so}".replace(" ", "_").replace("'", ""), "GARDEN_PULL_TEST", "3", f"{so.capitalize()}: how hard can you pull the {a} sideways "+("after 60 cm of dragging?" if late else "in the first 5 cm?"), "middle of at least 5 pulls", "kg", x, l, h, c, "plough wedge" if late or a == "plate" else "stick formula", G, " ".join(ln.split()), err=.1, tries=5, read=f"garden|{'late' if late else 'first'}|soil={so};piece={a}")
# ------------------------------------------------ small screw
T, F = N+"set_before/TEST_SHEET.md", N+"set_before/machine/FIRST_HOUR.md"
s1, s2, s3, s4 = "| 1 / 4 | 2.6 (2 to 4) / 3.6 (2 to 6) | 0.4 (0 to 1.5) / 0.9 (0.2 to 3+) |", "| 10 / 18 | 3.6 (3 to 10) / 5.2 (4 to 10) | 1.0 (0.2 to 5) / 2.4 (0.6 to 3+) |", "| 7 / 13 | 3.8 (3 to 8) / 5.4 (4 to 10) | 1.2 (0.3 to 5) / 2.8 (0.7 to 3+) |", "| 84 | 10 (5 to 10) | 2.5 (0.8 to 5) |"
for code, how, sn, d1, p1, d2, p2 in (("hand-900", "by hand, 0.9 kg of push", s1, (2.6, 2, 4), (.4, 0, 1.5), (3.6, 2, 6), (.9, .2, 3)), ("hand-1500", "by hand, 1.5 kg of push", s2, (3.6, 3, 10), (1, .2, 5), (5.2, 4, 10), (2.4, .6, 3)), ("motor-1500", "with the motor, 1.5 kg", s3, (3.8, 3, 8), (1.2, .3, 5), (5.4, 4, 10), (2.8, .7, 3))):
    for t, d, p in (("short", d1, p1), ("long", d2, p2)):
        add(f"SCREW-{code}-{t}-depth", "TEST_SHEET small screw", "2", f"Small screw, {t} point, {how}, settled soil: how deep does it go?", "middle depth", "cm", *d, 65, "screw sum", T, sn, err=.2)
        add(f"SCREW-{code}-{t}-pull", "TEST_SHEET small screw", "2", f"The same screw ({t} point, {how}): how hard can you pull it at that depth? 5 or 3 = stopped there", "middle of the highest pulls", "kg", *p, 65, "screw sum", T, sn, err=.1)
add("SCREW-motor-bed-depth", "TEST_SHEET small screw", "2", "Small screw, short point, with the motor, 1.5 kg, bed dug that day: how deep?", "middle depth", "cm", 10, 5, 10, 70, "screw sum", T, s4, err=.2); add("SCREW-motor-bed-pull", "TEST_SHEET small screw", "2", "The same screw in the dug bed: how hard can you pull it?", "middle of the highest pulls", "kg", 2.5, .8, 5, 65, "screw sum", T, s4, err=.1)
s = "0.6 kg goes 2.4 cm deep, 0.9 kg 3.6 cm, 1.5 kg 5.2 cm"; today = "places.txt, 8 of 10 soils"
for p, b, l, h in ((.6, 2.4, 1.6, 3.8), (.9, 3.6, 2.4, 5.6), (1.5, 5.2, 3.6, 10)): add(f"FIRSTHOUR-{g(p*1000)}-depth", "FIRST_HOUR", "1", f"Red screw and hand key, {p} kg of push, settled soil: how deep?", "middle depth of 3 tries", "cm", b, l, h, 60, "screw sum", F, s, rng=today, err=.2)
add("FIRSTHOUR-900-holds", "FIRST_HOUR", "1", "Red screw, 0.9 kg of push: how many of the 3 tries hold 2.5 kg?", "tries that hold 2.5 kg", "of 3", 0, 0, 1, 85, "screw sum", F, "At 0.9 kg only about 1 of 10 holds 2.5 kg", rng="today")
add("FIRSTHOUR-hole-depth", "FIRST_HOUR", "1", "Red screw with a 6 mm hole knocked in first, 0.9 kg: how deep?", "middle depth of 3 tries", "cm", 10, 8, 10, 55, "screw sum", F, "**With the hole:** nearly all the way in", rng="today", err=.2)
add("FIRSTHOUR-hole-holds", "FIRST_HOUR", "1", "The same with the hole: how many of the 3 tries hold 2.5 kg?", "tries that hold 2.5 kg", "of 3", 2, 2, 3, 60, "screw sum", F, "about 7 of 10 hold it", rng="today")
add("FIRSTHOUR-turning", "FIRST_HOUR", "1", "How hard does the red screw turn at the end of the key?", "highest of the tries", "g", 60, 0, 100, 65, "screw sum", F, "**Turning force, our guess:** under 100 g", "less", rng="sheet, best today", err=5)
# ------------------------------------------------ sand test
S = N+"which_ground/SAND_DAY.md"; ss = "SAND_DAY"
def sand(id, page, q, m, u, b, l, h, c, pr, sn, good="less", rd="", rng="sheet", f=S, sh=ss, err=.1, tries=5): add(f"SAND-{id}", sh, page, q, m, u, b, l, h, c, pr, f, sn, good, rng, err, tries, rd)
add("SAND-turned-others", "SAND_DAY", "1", "If the numbers of others fit: stuck 5 kg cart, wheels turned by a helper, helper's push added: highest pull?", "middle of 5 pulls", "kg", 3.0, 2.3, 4.5, 40, "two numbers of others", "docs/report/PULL_TO_WEIGHT.md", "careful: 0.6", "less", "today", .1, 5, read="sand|turned|")
sand("locked", "1", "Stuck 5 kg cart, wheels locked, dry sand: highest pull?", "middle of 5 pulls", "kg", 5, 4, 11.5, 65, "cart sum", "| Wheels **locked**, printed cart (wheels 9.5 cm high, 1.4 cm wide) | **5 (4 to 11.5)** | 4.5 (3.5 to 6) |", rd="sand|first|piece=cart locked")
sand("locked-end", "1", "The same cart, still moving at the end of the way?", "middle of 5 pulls", "kg", 4.5, 3.5, 6, 60, "cart sum", "| Wheels **locked**, printed cart (wheels 9.5 cm high, 1.4 cm wide) | **5 (4 to 11.5)** | 4.5 (3.5 to 6) |", rd="sand|second|piece=cart locked")
sand("free", "1", "Stuck 5 kg cart, wheels free: highest pull?", "middle of 5 pulls", "kg", 2.8, 1.3, 5.5, 70, "judgement", "| Wheels **free** | **2.8 (1.3 to 5.5)** | 2 (0.5 to 4) |", rd="sand|first|piece=cart free")
sand("free-end", "1", "The same with free wheels, at the end of the way?", "middle of 5 pulls", "kg", 2, .5, 4, 70, "judgement", "| Wheels **free** | **2.8 (1.3 to 5.5)** | 2 (0.5 to 4) |", rd="sand|second|piece=cart free")
sand("turned", "1", "Stuck 5 kg cart, wheels turned by a helper, helper's push added: highest pull?", "middle of 5 pulls", "kg", 1.7, .7, 4.2, 60, "judgement", "with the push added **1.7 kg (0.7 to 4.2)**", rd="sand|turned|")
sand("half-4cm", "1", "The same cart at half speed: highest pull up to 4 cm?", "middle of 5 pulls", "kg", 3.5, 2, 7, 60, "judgement", "up to 4 cm **3.5 kg (2 to 7)**", rd="sand|first|piece=cart half speed")
sand("half-10cm", "1", "The same cart at half speed: highest pull up to 10 cm?", "middle of 5 pulls", "kg", 4.5, 2.5, 8, 60, "judgement", "up to 10 cm **4.5 kg (2.5 to 8)**", rd="sand|second|piece=cart half speed")
sand("scoop", "5", "The 140 g scoop laid by hand, dry sand, 60 to 120 cm of pulling: highest pull?", "middle of 5 pulls, stopped at 7", "kg", 5.5, 3, 7, 60, "scoop sums", "| Scoop, 60 to 120 cm | **5.5 (3 to 7)** |", "more", rd="sand|second|piece=one scoop")
sand("scoop-coins", "5", "The 140 g scoop with 120 g of coins on the blade, laid by hand, loosened dry sand, 60 to 120 cm of pulling: highest pull?", "middle of 5 pulls, stopped at 7", "kg", 5.5, 3, 7, 60, "scoop sums", "we guess the same with all coins: **5.5 kg (3 to 7)**", "more", rd="sand|second|piece=one scoop")
ROWS[-1]["replaces"] = "SAND-scoop"          # same kilos, another scoop: coins since 24 December, before any pull
sand("scoop-no-coins", "5", "One extra pull of the same scoop without the 120 g on the blade: highest pull from 60 to 120 cm?", "one pull, stopped at 7", "kg", 5.5, 0, 7, 70, "scoop sums", "We guess **5.5 kg (0 to 7)**", "more", tries=1)
sand("stick", "5", "Wooden stick 2 cm thick, upright, 20 cm deep in loosened dry sand, cord at the ground: highest pull in the first 5 cm?", "one pull, stopped at 6", "kg", 2.4, 1.1, 6.6, 70, "stake sum", "We guess **2.4 kg (1.1 to 6.6)**", "more", tries=1)
sand("half by turned", "1", "How many times more does half speed need than turned wheels?", "round by round, middle, 0.5 kg taken off", "times", 1.8, 1, 4, 65, "judgement", "We expect 1.8, and with that five rounds", "neither", "sand|half by turned|", "today", err=0)
J = N+"which_ground/prediction_sand_short.json"
sand("locked by free", "1", "How many times more do locked wheels need than free ones?", "round by round, middle", "times", 1.8, .7, 8.8, 90, "cart sum", '"locked / free": [ 1.8, 0.7, 8.8 ]', "neither", "sand|ratio|a=cart locked;b=cart free", f=J, err=0)
sand("free by turned", "1", "How many times more do free wheels need than wheels turned by a helper, his push added?", "round by round, middle of 6", "times", 1.6, .8, 3.2, 65, "judgement", "We expect 1.6 (0.8 to 3.2), a judgement", "neither", "sand|free by turned|", err=0)
sand("scoop by locked", "5", "How many times does the scoop hold what the locked cart needs?", "round by round, middle", "times", 1.1, .3, 1.8, 75, "scoop sums", '"scoop / locked": [ 1.1, 0.3, 1.8 ]', "more", "sand|ratio|a=one scoop;b=cart locked", f=J, err=0)
# 24 December, evening, before any pull and before anybody signed: two more laboratories needed less for a locked wheel (which_ground/locked_from_half.py)
sand("locked-2", "1", "Stuck 5 kg cart, wheels locked, dry sand: highest pull? (new guess, three laboratories)", "middle of 5 pulls", "kg", 4.3, 2.5, 11.5, 65, "cart sum", "| Wheels **locked**, printed cart (wheels 9.5 cm high, 1.4 cm wide) | **4.3 (2.5 to 11.5)** | 3.8 (2.5 to 6) |", rd="sand|first|piece=cart locked"); ROWS[-1]["replaces"] = "SAND-locked"
sand("locked-end-2", "1", "The same cart, still moving at the end of the way? (new guess)", "middle of 5 pulls", "kg", 3.8, 2.5, 6, 60, "cart sum", "| Wheels **locked**, printed cart (wheels 9.5 cm high, 1.4 cm wide) | **4.3 (2.5 to 11.5)** | 3.8 (2.5 to 6) |", rd="sand|second|piece=cart locked"); ROWS[-1]["replaces"] = "SAND-locked-end"
sand("locked by free-2", "1", "How many times more do locked wheels need than free ones? (new guess)", "round by round, middle", "times", 1.5, .5, 8.8, 90, "cart sum", '"locked / free": [ 1.5, 0.5, 8.8 ]', "neither", "sand|ratio|a=cart locked;b=cart free", f=J, err=0); ROWS[-1]["replaces"] = "SAND-locked_by_free"
sand("scoop by locked-2", "5", "How many times does the scoop hold what the locked cart needs? (new guess)", "round by round, middle", "times", 1.3, .3, 2.8, 75, "scoop sums", '"scoop / locked": [ 1.3, 0.3, 2.8 ]', "more", "sand|ratio|a=one scoop;b=cart locked", f=J, err=0); ROWS[-1]["replaces"] = "SAND-scoop_by_locked"
W = N+"wheel_test/WHEEL_TEST_SHEET.pdf"
for id, q, b, l, h, c, pr, sn, rd in (("locked", "Second guess: stuck 5 kg cart, wheels locked, highest pull?", 5, 3.5, 9.5, 65, "cart sum, second", "blocked 5.0 (3.5 to 9.5) 4.3 (3 to 6)", "sand|first|piece=cart locked"), ("locked-end", "Second guess: the same at the end of the way?", 4.3, 3, 6, 65, "cart sum, second", "blocked 5.0 (3.5 to 9.5) 4.3 (3 to 6)", "sand|second|piece=cart locked"), ("free-old", "Older guess: stuck 5 kg cart, wheels free, highest pull?", 2.5, 1, 5, 65, "judgement", "turning 2.8 (1.3 to 5.5) 2 (0.5 to 4) 2.5 (1 to 5)", "sand|first|piece=cart free"), ("locked by free", "Second guess: how many times more do locked wheels need than free ones?", 1.8, 1.1, 3.2, 65, "cart sum, second", "blocked divided by turning 1.8 (1.1 to 3.2)", "sand|ratio|a=cart locked;b=cart free")):
    add(f"WHEEL5-{id}", "WHEEL_TEST", "2", q, "middle of 5 pulls", "times" if "by" in id else "kg", b, l, h, c, pr, W, sn, "neither" if "by" in id else "less", err=0 if "by" in id else .1, tries=5, read=rd)
for id, q, b, l, h, c, sn, u in (("locked", "Small cart of 185 g in salt, wheels blocked: grams in the cup?", 340, 215, 600, 60, "blocked 340 (215 to 600)", "g"), ("turning", "Small cart in salt, wheels turning: grams in the cup?", 170, 70, 310, 65, "turning 170 (70 to 310)", "g"), ("ratio", "Small cart: blocked divided by turning?", 2, 1.2, 3.5, 65, "blocked divided by turning 2.0 (1.2 to 3.5)", "times")):
    add(f"WHEEL-table-{id}", "WHEEL_TEST", "1", q, "middle of 8 rounds", u, b, l, h, c, "wheel model", W, sn, "neither" if id == "ratio" else "less", err=0 if id == "ratio" else 2, tries=8)
# ------------------------------------------------ winch, table, other small tests
WR = N+"winch_rescue/WINCH_RESCUE.pdf"
add("WINCH-free", "WINCH_RESCUE", "2", "3 kg cart, 2.5 cm in dry sand, wheels free, pulled by the hand winch: highest pull?", "middle of 5 tries", "kg", 1, .3, 2, 65, "judgement", WR, "We expect for 3 kg: 1 kg (0.3 to 2)", "less", err=.1, tries=5, read="S4|peak_kg|kind=free")
add("WINCH-works", "WINCH_RESCUE", "2", "The same: in how many of 5 tries does the cart come out 40 cm?", "tries", "of 5", 5, 4, 5, 60, "judgement", WR, "when it comes out (40 cm) in 4 of 5 tries", rng="today, from the pass mark", tries=5, read="S4|count cart_cm>39.9|kind=free")
TT = N+"table_test/TABLE_TEST_SHEET.pdf"; sn = "our guess, salt 160 (90 to 220) 155 (80 to 210) 240 (120 to 480) 30 (20 to 45) 65 (35 to 120) 110 (70 to 150)"
for nm, k, b, l, h, c in (("middle scoop", "scoop", 160, 90, 220, 45), ("plough", "plough", 155, 80, 210, 45), ("buried plate", "plate", 240, 120, 480, 65), ("block with coins", "block", 30, 20, 45, 75), ("small scoop", "small", 65, 35, 120, 45), ("flat scoop", "flat", 110, 70, 150, 40)):
    add(f"TABLE-{k}", "TABLE_TEST scoops", "1", f"Table salt, {nm}: how many grams in the cup until it has moved 20 cm?", "middle of the tries", "g", b, l, h, c, "table scoop sum", TT, sn, err=2, tries=5, read=f"S1|cup_g|shape={k};material=salt")
add("TABLE-thread", "TABLE_TEST scoops", "1", "Thread over the guide, 50 g in one cup: how heavy must the other be?", "one reading", "g", 85, 65, 110, 70, "judgement", TT, "We guess 85 g. If it is over 110 g", "less", "today, upper end from the sheet", 2, 1, "S1|friction_g|")
M = N+"moon_mars/table_test/TABLE_TEST.md"
add("MOONTABLE-digs", "TABLE_TEST small plough for the Moon", "3", "Small plough in damp fine sand or flour: in how many of 10 pulls does it dig in one width deep?", "pulls", "of 10", 6, 4, 8, 60, "judgement", M, "it digs one width in 6 of 10 pulls", rng="today", tries=10)
sn = "| plough 6 | 89 / 25 / 8 | 148 / 41 / 14 | 222 / 62 / 21 |"; add("MOONTABLE-hold", "TABLE_TEST small plough for the Moon", "3", "Small plough size 6, powder of 1 g for each ml, dug in one width: grams on the scale?", "middle of the pulls that dug in", "g", 41, 21, 82, 50, "plough wedge", M, sn, rng="today, factor 2", err=2, tries=5)
WC, DI = "jetson_smart/WHEEL_CHECK.md", "jetson_smart/DIG_IN.md"
add("WHEELCHECK-wide", "WHEEL_CHECK", "1", "Kitchen table: in how many of 5 rounds does the WIDE wheel come farther than the plain one?", "rounds", "of 5", 5, 4, 5, 65, "wheel rule", WC, "So with your cup M and W should reach the mark", rng="today", tries=5)
add("WHEELCHECK-ribs", "WHEEL_CHECK", "1", "Kitchen table: in how many of 5 rounds does the wheel with MATCHES come farther than the taped one?", "rounds", "of 5", 5, 4, 5, 80, "wheel rule", WC, "T should hardly start", rng="today", tries=5)
add("WHEELCHECK-cup", "WHEEL_CHECK", "1", "Which cup stops the plain wheel after 5 to 12 cm?", "cup with salt", "g", 6, 3, 10, 60, "wheel rule", WC, "T 2 g, P 6 g, M 10 g, W 12 g", rng="today", err=.5, tries=1)
add("DIGIN-cup", "DIG_IN", "1", "With which cup does the wheel just dig itself in?", "cup with salt", "g", 6, 3, 10, 60, "wheel rule", DI, "We guess 6 g, cup included", "neither", "today", .5, 1)
# the sheets were corrected on 24 December, before any try: other wheel rule, so other guesses
add("WHEELCHECK-wide-2", "WHEEL_CHECK", "1", "Kitchen table: in how many of 5 rounds does the WIDE wheel come farther than the plain one?", "rounds", "of 5", 4, 3, 5, 60, "wheel rule", WC, "M and W should come farther than P", rng="today", tries=5, rep="WHEELCHECK-wide")
add("WHEELCHECK-cup-2", "WHEEL_CHECK", "1", "Which cup stops the plain wheel after 5 to 12 cm?", "cup with salt", "g", 10, 5, 16, 60, "wheel rule", WC, "T 4 g, P 10 g, M 15 g, W 14 g", rng="today", err=.5, tries=1, rep="WHEELCHECK-cup")
add("DIGIN-cup-2", "DIG_IN", "1", "With which cup does the wheel just dig itself in?", "cup with salt", "g", 10, 5, 16, 60, "wheel rule", DI, "We guess about 10 g, cup included", "neither", "today", .5, 1, rep="DIGIN-cup")
add("DIGIN-turns", "DIG_IN", "1", "How many turns from the first slip until the wheel is stuck?", "middle of 3 films", "turns", 1.5, .5, 3.5, 65, "digging sums", DI, "Our guess: 0.5 to 3.5 turns", rng="sheet, best today")
WF = N+"wheels_first/WHEELS_FIRST.md"
add("TWOWEIGHTS-ratio", "WHEELS_FIRST", "1", "One small wheel in the tray, 170 g on it and then 47 g: how many times the cup does the heavy one pull?", "heaviest cup, heavy divided by light", "times", 1.7, .6, 2.8, 65, "wheel rule, new", WF, "the heavy wheel pulls 1.7 times the cup of the light one (0.6 to 2.8)", "neither", err=.3, tries=1)
add("TWOWEIGHTS-cup", "WHEELS_FIRST", "1", "The small wheel with 170 g on it: which is the heaviest cup it pulls 20 cm far?", "cup with salt", "g", 10, 3, 18, 60, "wheel rule, new", WF, "about 10 g (3 to 18)", err=1, tries=1)
add("TWOWEIGHTS-cup-2", "WHEELS_FIRST", "1", "The small wheel with 170 g on it: which is the heaviest cup it pulls 20 cm far?", "cup with salt", "g", 16, 5, 28, 60, "wheel rule, new", WF, "about 16 g (5 to 28)", err=1, tries=1, rep="TWOWEIGHTS-cup")
RB = N+"wheels_first/RIBS.md"; s = "P goes farther in 6 of 6 (5 to 6), T comes less than 5 cm (0 to 12)"
add("RIBS-farther", "RIBS", "1", "Small wheel with 170 g on it, in the tray: in how many of 6 rounds does the ribbed one come farther than the taped one?", "rounds", "of 6", 6, 5, 6, 60, "wheel rule, new", RB, s, tries=6)
add("RIBS-taped", "RIBS", "1", "The taped wheel with 170 g on it: how far does it come in 5 seconds?", "middle of 6 runs", "cm", 5, 0, 12, 60, "wheel rule, new", RB, s, "neither", err=.5, tries=6)
DG = N+"which_way/DOES_IT_DIG_IN.md"; s = "6 of 10 from 30 cm (2 to 9), 6 of 10 from 1 m (2 to 9)"
for h, c in (("30cm", "30 cm"), ("1m", "1 m")): add(f"DIGIN-SCOOP-{h}", "DOES_IT_DIG_IN", "1", f"Small scoop dropped from {c} into the tray, then 10 cm of line pulled: how often does it bite?", "bites", "of 10", 6, 2, 9, 65, "judgement, two sums disagree", DG, s, tries=10)
for h, c in (("30cm", "30 cm"), ("1m", "1 m")): add(f"DIGIN-SCOOP-{h}-2", "DOES_IT_DIG_IN", "1", f"Small sharp scoop dropped from {c}, pulled 10 cm, then a cup of 50 g on the thread: how often does it stay for ten seconds?", "bites", "of 10", 6, 2, 9, 65, "judgement, two sums disagree", DG, "For the new rule with the cup we keep the same guess: 6 of 10 (2 to 9)", tries=10, rep=f"DIGIN-SCOOP-{h}")
for h, w, b, l, u, sn in (("A", "without coins", 1, 0, 6, "row A 1 of 10 (0 to 6)"), ("E", "with 8 g of coins on the blade", 10, 7, 10, "row E 10 of 10 (7 to 10)")): add(f"DIGIN-3D-{h}", "DOES_IT_DIG_IN", "1", f"Small sharp scoop {w}, dropped from 30 cm, pulled 10 cm, then a cup of 50 g on the thread: how often does it stay for ten seconds? Sum in 3D", "bites", "of 10", b, l, u, 60, "3D scoop sum", DG, sn, tries=10)
for h, w, b, l, u, sn in (("B", "without coins", 8, 5, 10, "row B 8 of 10 (5 to 10)"), ("C", "with 8 g of coins on the blade", 10, 8, 10, "row C 10 of 10 (8 to 10)")): add(f"DIGIN-3D-{h}", "DOES_IT_DIG_IN", "1", f"Small sharp scoop {w}, set down by hand, nose 5 mm in, pulled 10 cm, then a cup of 50 g on the thread: how often does it stay for ten seconds? Sum in 3D", "bites", "of 10", b, l, u, 60, "3D scoop sum", DG, sn, tries=10)
TU, WO = N+"who_gets_stuck/point_of_no_return/TURN_TEST.pdf", N+"who_gets_stuck/own_wheels/WAY_OUT_TEST.pdf"
for t, a, b in ((0, 1, .2), (.25, 1.5, .3), (.5, 1.5, .3), (1, 1.6, .4), (2, 1.6, .4)):
    for s, v, c in ((1, a, 40), (2, b, 45)): add(f"TURN-{g(t)}-sum{s}", "TURN_TEST", "1", f"2 kg cart, two wheels turned {g(t)} times on the spot, pulled back: highest pull? Sum {s}", "middle of 3 pulls", "kg", v, v/2, v*2, c, f"digging sum {s}", TU, f"{g(t)} {a:.1f} {b:.1f}", "less", "sheet, factor 2", .05)
for k, nm, a, b in (("A", "straight back", 1.0, .6), ("B", "weight moved away", .8, .5), ("C", "swung gently first", .9, .4), ("D", "sideways", 1.5, 1.5)):
    for s, v, c in ((1, a, 50), (2, b, 45)): add(f"WAYOUT-{k}-sum{s}", "WAY_OUT_TEST", "1", f"2 kg cart, two wheels 27.5 mm deep, {nm}: highest pull? Sum {s}", "middle of 4 pulls", "kg", v, v/2, v*2, c, f"digging sum {s}", WO, f"{a:.1f} {b:.1f}", "less", "sheet, factor 2", .05, 4)
add("GARDEN-half_way-middle", "garden_pulls", "README", "Garden, after round 12: long screw through middle stick, the ratio times the low end of its 97 % range? 1 or more = at least half way", "one number from the program", "times", .92, .66, 1.24, 70, "invented gardens", "docs/report/paper/garden_pulls/README.md", "we expect a product of **0.92 (0.66 to 1.24)**", "more", err=0, tries=1)
DT = N+"drop_test/DROP_TEST.md"
for so, i, c in (("dug bed", 0, 55), ("settled soil", 1, 55), ("under grass", 2, 50)): b, l, h = ((85, 75, 85), (62, 48, 70), (45, 36, 50))[i]; add(f"DROP-10mm-{so}".replace(" ", "_"), "DROP_TEST", "form", f"10 mm spike dropped upright, {so}: how deep?", "middle of 5 drops", "mm", b, l, h, c, "drop sum", DT, "| 10 mm | **85** (75 to 85) | **62** (48 to 70) | **45** (36 to 50) | **85** |", err=2, tries=5)
for p, b, l, h, sn in (("barbs", 13, 7, 19, "| 10 mm, barbs | **5** (3 to 12) | **13** (7 to 19) |"), ("blade", 11, 6, 17, "| blade | **5** (3 to 11) | **11** (6 to 17) |")): add(f"DROP-bank-{p}", "DROP_TEST", "form", f"Spike with {p} on the bank, settled soil: how hard can you pull?", "middle of 5 pulls", "N", b, l, h, 50, "drop sum", DT, sn, err=1, tries=5)
add("SCOOPDROP-nose", "TEST_SHEET one scoop", "1", "Small scoop dropped from 1 m: how many of 10 land nose down?", "drops", "of 10", 7, 5, 9, 65, "landing simulation", N+"one_scoop/TEST_SHEET.pdf", "Our guess: 7 of 10", rng="today", tries=10)
add("HOOK-hits", "ROPE_HOOK", "1", "Hook on a 2 m stick, hung on the bar by a person: how many of 10 tries hit?", "tries", "of 10", 8, 5, 9, 70, "judgement", N+"rope_hook/README.md", "| Person, stick 2 m | 8 (5 to 9) |", tries=10)
# ------------------------------------------------ bucket day
BD = N+"test_days/BUCKET_DAY.md"; s = "| **Our guess** | **1.3** (0.7 to 2.3) | **1.7** (0.8 to 2.7) | **0.9** (0.5 to 1.7) | 1.2 times (0.9 to 1.9) | 1.7 times (1.2 to 2.6) |"
for n, b, l, h, c in (("thick stick", 1.3, .7, 2.3, 60), ("long screw", 1.7, .8, 2.7, 60), ("middle stick", .9, .5, 1.7, 60)): add(f"BUCKET-{n}".replace(" ", "_"), "BUCKET_DAY", "1", f"Planter with filled and tamped garden soil: how hard can you pull the {n} straight up?", "middle of 6 pulls", "kg", b, l, h, c, "sticking sum", BD, s, err=.1, tries=6)
BL = "docs/report/is_it_normal/BLOCK_PULL.pdf"
for n, b, l, h, c in (("damp sand", .8, .4, 1.2, 45), ("dug bed", 1.2, .7, 1.7, 55), ("settled soil", 2.9, 1.7, 4.2, 50), ("firm lawn", 5, 4.2, 5, 60)): add(f"BLOCK-{n}".replace(" ", "_"), "BLOCK_PULL", "1", f"{n.capitalize()}: how hard can you pull a block of soil 7 x 7 x 3 cm sideways off the ground?" + (" 5 = we stopped" if h == 5 else ""), "middle of 3 good blocks", "kg", b, l, h, c, "stickiness of the class", BL, f"{n} {b:g} ({l:g} to {h:g}", "neither", err=.1, tries=3)
for n, b, l, h, c in (("thick stick", 1.2, .9, 1.9, 55), ("middle stick", 1.7, 1.2, 2.6, 60)): add(f"BUCKET-long_screw_by_{n}".replace(" ", "_"), "BUCKET_DAY", "1", f"The same, straight up: how many times does the long screw hold what the {n} holds?", "one divided by the other, round by round, middle", "times", b, l, h, c, "sticking sum", BD, s, "neither", err=0, tries=6)
# ------------------------------------------------ one motor
O = "docs/build/one_motor/ONE_MOTOR.pdf"; p = "dart motor sum"
add("ONEMOTOR-82g", "ONE_MOTOR", "1", "Leg motor lifts 82 g at 10 cm past level: how many of 3 tries?", "tries", "of 3", 3, 3, 3, 65, p, O, "GO: 82 g goes past level in 3 of 3 tries", rng="today, from the pass mark")
add("ONEMOTOR-214g", "ONE_MOTOR", "1", "Leg motor and 214 g, one try: does it go up? 0 = no, 1 = yes", "one try", "yes or no", 0, 0, 0, 65, p, O, "We expect that it just does not go up", "neither", tries=1)
add("ONEMOTOR-60g-mA", "ONE_MOTOR", "1", "Highest current with 60 g?", "highest of 3 tries", "mA", 67, 60, 115, 55, p, O, "67, weak motor 115", "less", "sheet, lower end today", 3)
add("ONEMOTOR-82g-mA", "ONE_MOTOR", "1", "Highest current with 82 g?", "highest of 3 tries", "mA", 83, 75, 149, 55, p, O, "83, weak motor 149", "less", "sheet, lower end today", 3)
add("ONEMOTOR-seconds", "ONE_MOTOR", "2", "Plastic dart on its back, one motor: seconds until it lies on its belly?", "middle of the tries that worked", "s", 4, 3, 8, 60, p, O, "We expect 3 to 8 seconds", "less", "sheet, best from the same sheet", .5)
add("ONEMOTOR-seconds-2", "ONE_MOTOR", "2", "Plastic dart on its back, one motor: seconds until it lies on its belly? (new guess of 24 December, before the test)", "middle of the tries that worked", "s", 4.3, 4, 5, 45, p, O, "We expect 4 to 5 seconds (over 6: a weak motor)", "less", "sheet, best from flip.txt", .3, rep="ONEMOTOR-seconds")
add("ONEMOTOR-belly", "ONE_MOTOR", "2", "The same on floor and short grass: how many of 6 tries end on the belly?", "tries", "of 6", 6, 5, 6, 60, p, O, "a yes every time on floor, carpet and short grass", rng="today", tries=6)
# ------------------------------------------------ the dart and the launcher
R = "testkit/README.md"
for so, k, b, l, h, c, sn in (("dug bed", "bed_dug", 17, 10, 28, 35, "17 N, likely 10 to 28 N"), ("settled soil", "loam_settled", 38, 20, 60, 20, "38 N, likely 20 to 60 N"), ("dry sand", "sand_dry", 6, 3, 14, 60, "6 N, likely 3 to 14 N"), ("damp sand", "sand_damp", 14, 8, 25, 55, "14 N, likely 8 to 25 N"), ("hard lawn", "lawn_hard", "", 10, 60, 25, "no single number, 10 to 60 N")):
    add(f"DART-{so}-kit".replace(" ", "_"), "T2_pull_out", "1", f"The dart, {so}: how hard can you pull before it has moved 5 cm? Guess of the test kit", "middle of at least 5 pulls", "N", b, l, h, c, "dart sum, 5 cm deep", R, sn, err=1, tries=5, read=f"T2|peak5_kg*9.81|anchor=dart;soil_kind={k}")
HT = N+"drill_bite/hold_there/HOLD_THERE.md"
for so, k, a, b, sn, cs in (("settled soil", "loam_settled", (2, 2, 26), (10, 1, 36), "**2 (2 to 26) / 10 (1 to 36)**", (65, 70)), ("dug bed", "bed_dug", (2, 2, 29), (18, 3, 44), "**2 (2 to 29) / 18 (3 to 44)**", (65, 75)), ("damp sand", "sand_damp", (14, 9, 36), (14, 9, 38), "**14 (9 to 36) / 14 (9 to 38)**", (60, 60)), ("dry sand", "sand_dry", (5, 3, 7), (8, 7, 9), "**5 (3 to 7) / 8 (7 to 9)**", (45, 25))):
    for s, v, c in zip("AB", (a, b), cs): add(f"DART-{so}-there-{s}".replace(" ", "_"), "T2_pull_out", "HOLD_THERE", f"The dart, {so}, at the depth it really reaches: how hard can you pull? Sum {s}", "middle of at least 5 pulls", "N", *v, c, f"dart sum {s}, depth reached", HT, sn, err=1, tries=5, read=f"T2|peak5_kg*9.81|anchor=dart;soil_kind={k}")
for so, k, b, l, h, sn in (("dug bed", "bed_dug", 31, 9, 55, "31 N, likely 9 to 55 N"), ("settled soil", "loam_settled", 90, 21, 165, "90 N, likely 21 to 165 N"), ("dry sand", "sand_dry", 7, 3, 16, "7 N, likely 3 to 16 N"), ("damp sand", "sand_damp", 33, 9, 63, "33 N, likely 9 to 63 N"), ("hard lawn", "lawn_hard", 230, 45, 420, "230 N, likely 45 to 420 N")):
    add(f"STICK-{so}".replace(" ", "_"), "T9_stick", "1", f"Wooden stick 2 cm thick, 10 cm deep, {so}: how hard can you pull it sideways?", "middle of at least 5 pulls", "N", b, l, h, 70, "stick formula", R, sn, err=1, tries=5, read=f"T9|peak_kg*9.81|soil_kind={k}")
A = "testkit/analyse.py"; sp = "speed={1: 3.82, 2: 6.03, 3: 7.24}"; rr = "range_rope={1: 1.6, 2: 3.4, 3: 4.7}, range_free={1: 1.8, 2: 3.9, 3: 5.4}"
for n, v in ((1, 3.82), (2, 6.03), (3, 7.24)): add(f"SHOT-speed-{n}", "T5_speed", "1", f"Launcher with {n} spring{'s' if n > 1 else ''}, line on: how fast is the dart when it leaves?", "middle of 10 shots", "m/s", v, round(v*.85, 2), round(v*1.1, 2), 50, "launcher sum", A, sp, "neither", "today, 15 % less to 10 % more", .1, 5, f"T5|speed|springs={n};line=yes")
for w, y, vs in (("line on", "yes", (1.6, 3.4, 4.7)), ("no line", "no", (1.8, 3.9, 5.4))):
    for n, v in zip((1, 2, 3), vs): add(f"SHOT-far-{n}-{y}", "T4_distance", "1", f"{n} spring{'s' if n > 1 else ''}, {w}: how far does it fly?", "middle of 10 shots", "m", v, round(v*.75, 2), round(v*1.15, 2), 50, "launcher sum", A, rr, "neither", "today, 25 % less to 15 % more", .1, 5, f"T4|distance_cm*0.01+0.0534|springs={n};line={y}")
add("DART-upright", "T3_righting", "1", "Dart lying on its back on level soft ground: how many of 10 tries end upright?", "tries", "of 10", 10, 8, 10, 45, "righting simulation", "README.md", "after 1409 of 1410 landings", rng="today", tries=10, read="T3|count upright=yes|start=back")
add("DART-upright-seconds", "T3_righting", "1", "The same: seconds until it is upright?", "middle of the tries that worked", "s", 8.8, 8.8, 17.8, 40, "righting simulation", A, "right_s=(8.8, 17.8)", "less", err=1, tries=5, read="T3|upright_s|start=back;upright=yes")
add("WINCH-speed", "T6_winch", "B", "Launcher's winch: how fast does the line come in without a load?", "one metre of line, film", "cm/s", 6, 5.1, 6.9, 45, "launcher sum", A, "winch_cm_s=(5.1, 6.9)", "neither", "sheet, best = middle", .2)
SP = "k_n_mm=0.114, f0_n=4.0, free_mm=165.1"
add("SPRING-stiff", "T8_springs", "1", "Launcher spring: how many N for each mm longer?", "middle of the springs", "N/mm", .114, .103, .125, 75, "maker's list", A, SP, "neither", "today, 10 %", 0, 3); add("SPRING-long", "T8_springs", "1", "Launcher spring: how long without a load?", "middle of the springs", "mm", 165.1, 162, 168, 85, "maker's list", A, SP, "neither", "today, 3 mm", .5, 3)
RR = N+"wheels_first/rib_ring/RIB_RING.md"; s = "smooth 0 to 4 cm, ribs 6 to 10"
for id, q, b, l, h, c in (("smooth", "smooth wheels", 2, 0, 4, 50), ("ring", "with the printed ribs", 8, 6, 10, 45)): add(f"RIBS-{id}", "RIB_RING", "1", f"Test cart, 3 kg, on loose dry sand, its wheels turned by sticks from 10 to 2 o'clock, {q}: how far does it come?", "middle of 5 drives", "cm", b, l, h, c, "wheel rule, new", RR, s, "neither" if id == "smooth" else "more", "sheet, best = middle", .3, 5)
add("RIBS-pairs", "RIB_RING", "1", "The same cart, smooth against ribs: in how many of 5 pairs do the ribs bring it farther?", "pairs", "of 5", 5, 5, 5, 70, "wheel rule, new", RR, "We expect ribs farther in 5 of 5", "more", "sheet", 0, 5)
# ------------------------------------------------ the webcam as a ruler
ET, ES = "docs/build/EYE_TEST.pdf", "EYE_TEST"; W3 = "jetson_smart/tools/ruler_sim.py, made wider"
for id, q, m, u, b, l, h, c, sn, good, err, n in (
    ("30cm", "Webcam pushed exactly 30 cm in 5 s over a pattern: how far does the program say?", "middle of 5 pushes", "cm", 32, 27, 37, 65, "middle 32 cm (27 to 37), highest", "neither", .1, 5),
    ("spread", "The same five pushes: highest minus lowest?", "highest minus lowest", "cm", 2.5, .5, 6, 65, "lowest 2.5 cm (0.5 to 6)", "less", .1, 5),
    ("10s", "The same 30 cm in 10 s: how far does the program say?", "middle of 3 pushes", "cm", 32, 26, 39, 60, "middle 32 cm (26 to 39)", "neither", .1, 3),
    ("10s-stuck", "The same in 10 s: in how many of 3 pushes does it think STUCK although the camera moves?", "pushes", "of 3", 0, 0, 1, 60, "STUCK in 0 of 3 (0 to 1)", "less", 0, 3),
    ("20s", "The same 30 cm in 20 s: how far does the program say?", "middle of 3 pushes", "cm", 32, 22, 42, 60, "middle 32 cm (22 to 42)", "neither", .1, 3),
    ("20s-stuck", "The same in 20 s: in how many of 3 pushes does it think STUCK although the camera moves?", "pushes", "of 3", 3, 2, 3, 70, "STUCK in 3 of 3 (2 to 3)", "less", 0, 3),
    ("cloth", "Plain cloth: how many of 3 pushes come out as good as on the pattern (to 3 cm)?", "pushes", "of 3", 3, 2, 3, 45, "3 of 3 (2 to 3)", "more", 0, 3),
    ("table", "Bare table: how many of 3 pushes come out as good as on the pattern?", "pushes", "of 3", 1, 0, 2, 60, "1 of 3 (0 to 2)", "more", 0, 3),
    ("carpet", "Carpet or door mat: how many of 3 pushes come out as good as on the pattern?", "pushes", "of 3", 3, 2, 3, 55, "3 of 3 (2 to 3)", "more", 0, 3),
    ("dark", "Only the monitor gives light: how many of 3 pushes come out as good as with the lamp?", "pushes", "of 3", 0, 0, 1, 65, "0 of 3 (0 to 1)", "more", 0, 3),
    ("still", "Webcam not touched for 10 s: how far does the program say?", "bigger one of 2", "cm", .3, 0, 1, 70, "not more than 0.3 cm (0 to 1)", "less", .1, 2)):
    add(f"EYE-{id}", ES, "1", q, m, u, b, l, h, c, "drawn pushes" if id not in ("cloth", "table", "carpet", "dark") else "judgement, drawn floors are too easy", ET, sn, good, "sheet", err, n)
SV, SS = "docs/build/SLIP_EVENING.pdf", "SLIP_EVENING"; ds = "drawn runs, made wider"
add("SLIP-free", SS, "1", "Broomstick turns 8 times, the cart may roll: how much slip does the webcam program say?", "middle of 3 runs", "%", 0, -12, 12, 60, ds, SV, "middle slip 0 % (-12 to 12)", "neither", "sheet", 1, 3)
add("SLIP-held", SS, "1", "The stick turns, the cart is held by a stop: in how many of 3 runs does it say STUCK?", "runs", "of 3", 3, 2, 3, 80, ds, SV, "says STUCK in 3 of 3 (2 to 3)", "more", "sheet", 0, 3)
add("SLIP-turns", SS, "1", "The cart bumps into the stop on the way: how many turns until the word STUCK?", "middle of 3 runs, from the film", "turns", 1.5, 1, 2.5, 60, ds, SV, "STUCK 1.5 turns after the bump (1 to 2.5)", "less", "sheet", .25, 3)
add("SLIP-ruler", SS, "1", "Way of the cart by webcam and by ruler: biggest difference in six runs, rounds 1 and 3?", "biggest of 6", "cm", 3, 1, 6, 55, ds, SV, "at most 3 cm (1 to 6)", "less", "sheet", .1, 6)
for k, nm, b, l, h, c in (("carpet", "carpet", 208, 180, 240, 55), ("lawn", "short lawn, no wind", 210, 160, 260, 50), ("sand", "sand", 210, 170, 250, 50)):
    add(f"EYECART-{k}", "EYE_MEANS", "1", f"Webcam on a small cart, pulled 200 cm over {nm}: how far does the program say?", "middle of 3 pulls", "cm", b, l, h, c, "judgement: real videos of another robot read 4 to 19 % too much", "docs/build/EYE_MEANS.pdf", f"middle {b} cm ({l} to {h})", "neither", "sheet", 1, 3)
# ================================================================================================
@functools.lru_cache(None)
def text(f):
    p = os.path.join(ROOT, f)
    if f.endswith(".pdf"): import pypdf; t = " ".join(q.extract_text() for q in pypdf.PdfReader(p).pages)
    else: t = open(p, encoding="utf-8").read()
    return re.sub(r"\s+", " ", t.replace("\u00a0", " "))
def there(r):
    """says: the very words that stand on the sheet.  a~~b: a, and later in the same line b"""
    a, *b = r["says"].split("~~")
    if not b: return re.sub(r"\s+", " ", a) in text(r["says_file"])
    return any(a in l and b[0] in l for l in open(os.path.join(ROOT, r["says_file"]), encoding="utf-8").read().replace("|  |", "| |").split("\n"))
add("DIGIN-3D-B-2", "DOES_IT_DIG_IN", "1", "Small sharp scoop without coins, laid down by hand, held at the line end until the thread is tight, pulled 10 cm, then a cup of 50 g on the thread: how often does it stay for ten seconds? Sum in 3D", "bites", "of 10", 9, 6, 10, 60, "3D scoop sum", "docs/next_version/which_way/DOES_IT_DIG_IN.md", "row B 9 of 10 (6 to 10)", tries=10, rep="DIGIN-3D-B")
# ------------------------------------------------ the last guesses before the signature: tests that stand on the pages of these weeks and had no line (LAST_GUESSES.md, last_guesses.py)
LG, NOW_ = "docs/report/predictions/LAST_GUESSES.md", "2026-12-24 evening"; last = lambda *a, **k: add(*a, **{"fixed": NOW_, "rng": "today", **k})
for gr, key, name, v, c in (("ordinary", "ordinary", "ordinary garden ground", ((9, 4, 61), (43, 10, 61)), (80, 80)), ("bed", "bed", "bed dug that day", ((61, 9, 61), (61, 52, 61)), (80, 50))):
    for s, w, k in zip("AB", v, c): last(f"FLAT-{gr}-150-{s}", "BITE_TEST", "1", f"One drill by hand, held flat, 20 degrees, {name}, push 150 g, 40 turns: how deep? Sum {s}", "middle depth of 3 tries, 61 = all the way in", "mm", *w, k, f"drill sum {s}", LG, f"| Flat, 150 g, {name} | {w[0]} ({w[1]} to {w[2]}) mm, sum {s} | {k} |", err=1, read=f"S2|mm40|ground={key};push_g=150;lean_deg=20;turned=right")
last("DRILLPULL-150", "PULL_IT_THERE", "1", "One drill, ordinary ground, turned in with 150 g, pulled level where it stopped: how hard? 3 = we stopped", "middle of 3 pulls", "kg", .2, 0, 1.4, 75, "stick formula", LG, "| Pulled where it stopped, 150 g | 0.2 (0 to 1.4) kg | 75 |", err=.1, read="S2|pull_kg|ground=ordinary;push_g=150;lean_deg=45;turned=right")
last("DRILLPULL-1000", "PULL_IT_THERE", "1", "One drill, ordinary ground, turned in with 1 kg, pulled level where it stopped: how hard? 3 = we stopped", "middle of 3 pulls", "kg", 1.6, .6, 3, 60, "stick formula", LG, "| Pulled where it stopped, 1 kg | 1.6 (0.6 to 3) kg | 60 |", err=.1, read="S2|pull_kg|ground=ordinary;push_g=1000;lean_deg=45;turned=right")
last("DOOR-yes", "BITE_TEST", "2", "The drill test, page 5: does it say door YES? 0 = no, 1 = yes", "one answer", "yes or no", 0, 0, 0, 63, "both drill sums", LG, "| Door YES | no | 63 |", "neither", tries=1)
last("DOOR-no", "BITE_TEST", "2", "The drill test, page 5: does it say door NO? 0 = no, 1 = yes", "one answer", "yes or no", 0, 0, 0, 90, "both drill sums", LG, "| Door NO | no | 90 |", "neither", tries=1)
last("AGAIN-lean-150", "BITE_TEST", "3", "Second drill day, only behind door YES: do 5 or more of 10 go in, leaning, 150 g? 0 = no, 1 = yes", "ten tries", "yes or no", 1, 1, 1, 80, "both drill sums", LG, "| Ten more behind door YES, 5 or more go in | yes | 80 |", "neither", tries=10)
for so, b, l, h in (("dug bed", 1.1, .4, 3.8), ("settled soil", 3.2, .9, 11), ("firm lawn", 8, 1.8, 29)): last(f"HOLE2-stick-{so.replace(' ', '_')}", "GARDEN_PULL_TEST", "3", f"{so.capitalize()}: how hard can you pull the stick in the screw's hole sideways in the first 5 cm?", "the two pulls of day two, halved", "kg", b, l, h, 60, "stick formula", LG, f"| Stick in the screw's hole, {so} | {g(b)} ({g(l)} to {g(h)}) kg | 60 |", err=.1, tries=2, read=f"garden|first|soil={so};piece=stick in screw hole")
last("SCOOP-B-yes", "DOES_IT_DIG_IN", "1", "Kitchen table, line B: does it reach 8 bites before 3 misses? 0 = no, 1 = yes", "one line", "yes or no", 1, 1, 1, 60, "3D scoop sum", LG, "| Scoop, line B: 8 bites before 3 misses | yes | 60 |", "neither", tries=1)
for id, q, m, u, b, l, h, c, pr, sn, good, rd, tr in (
    ("two-locked", "Sand morning 1, stuck 5 kg cart, wheels locked, only the first and the last pull: how hard?", "the two pulls, halved", "kg", 4.3, 2.5, 11.5, 60, "cart sum", "| Locked, first and last pull | 4.3 (2.5 to 11.5) kg | 60 |", "less", "two", 2),
    ("two-locked_by_turned", "Sand morning 1: how many times more do locked wheels need than turned ones, helper's push added?", "first and last locked pull, halved, divided by the middle turned one", "times", 2.5, 1.5, 5, 40, "cart sum and judgement", "| Locked divided by turned | 2.5 (1.5 to 5) times | 40 |", "neither", "locked by turned", 2),
    ("last_by_first", "Sand morning 1: the last locked pull divided by the first. Is it still the same sand?", "one division", "times", 1, .65, 1.5, 75, "scatter of a pull", "| Last locked pull divided by the first | 1.0 (0.65 to 1.5) times | 75 |", "neither", "last by first", 2),
    ("push", "The evening before the sand: which push of the helper does the table on the page give?", "one number from the dry run", "kg", .7, .5, .9, 65, "judgement", "| Helper's push, from the table | 0.7 (0.5 to 0.9) kg | 65 |", "neither", "push", 1),
    ("under-A", "Sand morning 1: is the middle turned pull with the push under 2.1 kg? 0 = no, 1 = yes", "one answer", "yes or no", 1, 1, 1, 58, "judgement", "| Turned, under 2.1 kg, our own guess | yes | 58 |", "neither", "under", 4),
    ("under-B", "The same, if the numbers of others fit: under 2.1 kg? 0 = no, 1 = yes", "one answer", "yes or no", 0, 0, 0, 75, "two numbers of others", "| Turned, under 2.1 kg, if the numbers of others fit | no | 75 |", "neither", "under", 4)):
    last("SAND-"+id, "SAND_DAY", "1", q, m, u, b, l, h, c, pr, LG, sn, good, err=.1 if u == "kg" and id != "push" else 0, tries=tr, read=f"sand|{rd}|")
last("SAND-stick-beside", "SAND_DAY", "5", "Wooden stick 2 cm thick, upright, hammered 20 cm deep beside the trench, dry sand on top and damp below: highest pull in the first 5 cm? 6 = we stopped", "one pull, stopped at 6", "kg", 6, 2.5, 6, 65, "stake sum", LG, "| Wooden stick beside the trench, dry on top, damp below | 6, that is where we stop (2.5 to 6) kg | 65 |", "more", err=.1, tries=1)
# Which lines a test of the weeks until 15 January can answer, and on which page of the thin folder. Everything else: not tested in these weeks. It belongs to the mark of the list: nobody can say afterwards "that one did not count"
PAGE = {4: "EXPECT-(ordinary-(150|1000)|bed-(150|1000)|wrongway)-|BITE-(wrongway|ordinary-1000|bed-1000)$|FLAT-|DRILLPULL-", 5: "DOOR-", 6: "PRESSONLY-|AGAIN-(flat-50|lean-150)", 8: "GARDEN-(thick_stick|long_screw|middle_stick|long_screw_by_thick_stick|long_screw_by_middle_stick|thick_stick_by_middle_stick)-(dug_bed|settled_soil|firm_lawn)$|GARDEN-half_way-middle|HOLE2-",
        9: "SCOOP-B-yes|DIGIN-SCOOP-30cm-2|DIGIN-3D-[AC]$", 11: "SAND-push$", 12: "SAND-(turned|turned-others|two-locked|two-locked_by_turned|last_by_first|stick-beside|under-[AB])$", "red screw": "FIRSTHOUR-"}
def page(r):
    """page of the thin folder where this line is tested before 15 January, or "" = not tested in these weeks"""
    return next((str(k) for k, v in PAGE.items() if re.match(v, r["id"])), "") if r["id"] not in OLD_() else ""
def OLD_(): return {r["replaces"] for r in ROWS if r["replaces"]}
finger = lambda r: hashlib.sha256("|".join(str(r[c]) for c in COLS).encode()).hexdigest()[:12]
def lines(): return list(csv.DictReader(open(CSV, encoding="utf-8"))) if os.path.exists(CSV) else []
def whole(rows=None): return hashlib.sha256("".join(finger(r)+page(r) for r in (rows or lines())).encode()).hexdigest()[:10]
def wrong(rows=None, sheet=there):
    """What is not as it was when the guesses were fixed: a list of plain sentences, empty = all well"""
    rows = lines() if rows is None else rows; o = []; old = {r["replaces"] for r in rows if r["replaces"]}; ids = [r["id"] for r in rows]; lock = dict(l.split() [::-1] for l in open(LOCK) if l.strip() and not l.startswith("#"))
    o += [f"{i}: stands there twice" for i in sorted({i for i in ids if ids.count(i) > 1})]+[f"{i}: a line was taken out. Lines stay, also wrong ones" for i in lock if i not in ids]
    for r in rows:
        if r["id"] not in lock: o.append(f"{r['id']}: new line without its mark. Run collect.py")
        elif lock[r["id"]] != finger(r): o.append(f"{r['id']}: this line was changed after {r['fixed']}. Put the old one back and add a new line")
        if r["replaces"] and r["replaces"] not in ids: o.append(f"{r['id']}: replaces {r['replaces']}, which is not there")
        if r["id"] not in old and not sheet(r): o.append(f"{r['id']}: {r['says_file']} does not say it any more ({r['says'][:70]}). A new guess needs a new line with its own date")
    return o
def main():
    if "--check" in sys.argv: w = wrong(); print("\n".join(w) or f"{len(lines())} guesses, all as they were fixed. Mark of the whole list: {whole()}"); sys.exit(bool(w))
    have = lines(); ids = {r["id"] for r in have}; new = [{k: str(v) for k, v in r.items()} for r in ROWS if r["id"] not in ids]
    bad = [r["id"] for r in new if not there(r)]
    if bad: sys.exit("These words do not stand on their sheet: "+", ".join(bad))
    with open(CSV, "w", encoding="utf-8", newline="") as f: w = csv.DictWriter(f, COLS, lineterminator="\n"); w.writeheader(); w.writerows(have+new)
    with open(LOCK, "a") as f: f.writelines(f"{finger(r)} {r['id'].replace(' ', '_')}\n" for r in new)
    open(H+"/WHAT_IS_TESTED.md", "w", encoding="utf-8").write(table())
    print(f"{len(new)} new lines, {len(have)+len(new)} in all. Mark of the whole list: {whole()}")
def table():
    """WHAT_IS_TESTED.md: every line that counts, with the page that can answer it"""
    now = [r for r in lines() if r["id"] not in OLD_()]; yes = [r for r in now if page(r)]; no = [r for r in now if not page(r)]; sh = {}; [sh.setdefault(r["sheet"], []).append(r) for r in no]
    a = "\n".join(f"| {'red screw' if page(r) == 'red screw' else 'page '+page(r)} | {r['question']} | {r['best']} ({r['low']} to {r['high']}) {r['unit']} | {r['chance']} |" for r in sorted(yes, key=lambda r: (page(r) == "red screw", int(page(r)) if page(r).isdigit() else 0)))
    b = "\n".join(f"| {k} | {len(v)} | {', '.join(r['id'] for r in v)} |" for k, v in sh.items())
    return f"# Which guesses can be answered before 15 January?\n\nMade by collect.py. Mark of the whole list: **{whole()}**. Nothing has been tested.\n\n**{len(yes)} of {len(now)} guesses stand on a page of the thin folder or on the sheet of the small red screw.** In the garden only one ground counts, so there it is a third of them.\n\n| Where | Question | Guess | Sure, % |\n|---|---|---|---|\n{a}\n\n## Not tested in these weeks\n\nThey stay in the list for a later test. Until then they are neither right nor wrong.\n\n| Sheet | Lines | Names in predictions.csv |\n|---|---|---|\n{b}\n"
if __name__ == "__main__": main()
