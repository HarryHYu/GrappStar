"""The small tests of the first weeks: from the numbers to ONE sentence, what it means and what you do next. Called by from_phone.py, which sees by itself what a file holds.
Every sentence follows a rule that stands on the test's own sheet. RULES holds the words of the sheet; the test looks them up there, so a changed sheet is noticed. No rule is made here: where a sheet has none, the sentence says so.
Tests without a box on a phone page have a table in paper/, to copy and fill in: drill.csv, first_hour.csv, drops.csv, scoop_pulls.csv, wheel.csv."""
import csv, os, re, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.abspath(os.path.join(H, "..", "..")); REPO = os.path.abspath(os.path.join(N, "..", ".."))
sys.path.append(os.path.dirname(H)); import number_limits as limits          # what is possible at all: ../limits.json, the same for paper, phone and laptop
BITE, YES, HALF, NO, HOUR, SET, TABLE, WHEEL, WHEELMD, SCOOP, SAND, WINCH = "docs/next_version/drill_bite/BITE_TEST.md", *(f"docs/report/after_the_drill_test/PLAN_{x}.md" for x in ("YES", "HALF", "NO")), "docs/next_version/set_before/machine/FIRST_HOUR.md", "docs/next_version/set_before/TEST_SHEET.md", "docs/next_version/table_test/TABLE_TEST_SHEET.pdf", "docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf", "docs/next_version/wheel_test/WHEEL_TEST.md", "docs/next_version/one_scoop/TEST_SHEET.pdf", "docs/next_version/which_ground/SAND_DAY.md", "docs/next_version/winch_rescue/WINCH_RESCUE.pdf"
RIBS, DIGS = "docs/next_version/wheels_first/rib_ring/RIB_RING.pdf", "docs/next_version/which_way/DOES_IT_DIG_IN.md"
RULES = dict(
    bite_yes=(YES, "at least 2 of 3 tries were a yes (past 2 cm and still going), and at least 2 of 3 on the \"flat\" line"), bite_way=(BITE, "A yes counts only if the right way got 1 cm deeper than the wrong way."),
    bite_half=(HALF, "neither YES nor NO fits"), bite_no=(NO, "every try stayed under 1 cm after 40 turns, in ordinary ground and in the dug bed"), bite_ten=(YES, "leaning with 150 g, **flat with only 50 g**"), bite_five=(YES, "Under 5 of 10? Plan HALF."), bite_start=(HALF, "The push is missing at the start."),
    hour_yes=(HOUR, "ten more sticks with that push. 8 of 10 hold it: go on. Fewer: a rover of that size cannot set this screw in this soil"), hour_two=(HOUR, "2 of 3 at 0.9 kg hold 2.5 kg (3 kg rover), or 2 of 3 at 0.6 kg hold 1.8 kg (2 kg rover)"), hour_no=(HOUR, "0 or 1 of 3, and most pulls at 0.9 kg under 1.5 kg"), hour_mid=(HOUR, "0 or 1 of 3, but most pulls at 0.9 kg lie between 1.5 and 2.5 kg"),
    hour_hole=(HOUR, "ten more with the hole. 8 of 10: \"hole first\" is worth a drawing"), hour_nohole=(HOUR, "drop the small screw, and this machine with it"), hour_key=(HOUR, "The key sticks or the line winds up more than once in 12"), hour_turn=(HOUR, "It needs more than 200 g to turn"), hour_stone=(HOUR, "A stone counts as it is"),
    set_short=(SET, "2 of 3 hold 2.5 kg: passed, print the slide. That is the mark for a 3 kg rover."), set_long=(SET, "If not: three more with the long point, and now all 3 must hold it, because it is a second chance."), set_push=(SET, "0.6 kg for a 2 kg rover, 0.9 kg for 3 kg, 1.5 kg for 5 kg"), set_five=(SET, "A 5 kg rover would need 4 kg, and only the short point may be pulled that far."),
    cup_digs=(TABLE, "The shape works in loose dry grains."), cup_weak=(TABLE, "60 to 90 g: it works, but weaker than we think."), cup_slides=(TABLE, "Tape a small screw (0.6 g) to the line end and try 5 more"), cup_still=(TABLE, "The ten drops decide, not this line."), cup_dead=(TABLE, "It digs too little to be worth it. A bad sign. The ten drops decide."),
    wheel_yes=(WHEEL, "Turning wheels really help."), wheel_no=(WHEEL, "Not shown. Either it helps little, or the pulls scatter too much."), wheel_two=(WHEEL, "First rule of every rescue."), wheel_low=(WHEEL, "Turning does not help much. We were wrong"), wheel_more=(WHEELMD, "do eight more rounds on another day"), wheel_over=(WHEEL, "Nothing drawn so far is enough."),
    drops_dead=(SCOOP, "5 or fewer: dead."), drops_ten=(SCOOP, "6 or 7: ten more drops, and 15 of all 20 must be a yes. Fewer: dead."), drops_eight=(SCOOP, "8 or more: passed."), drops_ok=(SCOOP, "8 of 10 bite? Then: middle_scoop_sharp_PLA.3mf"), pulls_dead=(SCOOP, "Under 4.3 kg on average: dead"),
    sand_free=(SAND, "over 1 in at least 5 of 6 rounds and 1.5 or more in the middle one"), sand_freeno=(SAND, "Over 1 in 2 rounds or fewer = it does not help, and we were wrong."), sand_slow=(SAND, "Yes = wheels that a motor turns slowly come out easier than wheels that only roll."), sand_scoop=(SAND, "yes = over 1 in all 5 and 1.5 or more in the middle one"), sand_half=(SAND, "over 1 in all 5 and 1.5 or more in the middle one = the wheels must run faster than the line comes in."), sand_turn=(SAND, "Between 2.1 and 2.9 it is too close to call."),
    ribs_yes=(RIBS, "We expect ribs farther in 5 of 5. If so, they help this cart."), ribs_no=(RIBS, "Not farther: we were wrong."), ribs_easy=(RIBS, "too easy, let the cart drag a full half litre bottle and start again."),
    bites_a=(DIGS, "This is a strong yes. Fewer: do B."), bites_b=(DIGS, "It bites, it only does not land well. Fewer: do C."), bites_c=(DIGS, "you may print the big one, but it is a weak yes."), bites_no=(DIGS, "Fewer: do not print it."),
    winch=(WINCH, "It works when it comes out (40 cm) in 4 of 5 tries and the anchor slipped less than 10 cm."))
class Bad(Exception): pass
def one(name, sentence, *rules, notes=()): return dict(test=name, sentence=sentence, rules=[f"{os.path.basename(RULES[r][0])}: \"{RULES[r][1]}\"" for r in rules], notes=list(notes))
def many(k, n, share=2 / 3): return n > 0 and k >= share * n - 1e-9


# ------------------------------------------------------------------------------------------------ the drill by hand
def bite(rows, T):
    """rows: ground, push_g, lean_deg, way (right, wrong or empty = not asked), mm10, mm20, mm40, going, part"""
    good = [r for r in rows if r.get("way") != "wrong"]; wrong = [r for r in rows if r.get("way") == "wrong" and r["ground"] == "ordinary"]; o = T.do_s2([dict(r, left_out="", turned="right") for r in good] + [dict(part="first", ground="ordinary", push_g=150, lean_deg=45, mm40=0, left_out="", turned="wrong")] * 3); door = o["door"]; notes = []      # the door without the question of the wrong way, that one is asked below
    deep = lambda R: st.median(r["mm40"] for r in R) if len(R) >= 3 and all(r.get("mm40") is not None for r in R) else None
    a = deep([r for r in good if r["ground"] == "ordinary" and r["push_g"] == 150 and r["lean_deg"] == 45 and r.get("part") == "first"]); b = deep(wrong); name = "The drill by hand"
    again = T.do_s2([dict(r, left_out="", turned=r.get("way") or "right") for r in rows]).get("more", ""); notes += [again] if again else []                                    # the second visit, in the words of the test kit
    if door == "yes":
        if b is None: return one(name, "The drill goes in at 150 g, but this yes does not count yet: do the three tries turned the WRONG way, on ordinary ground with 150 g, and read again.", "bite_yes", "bite_way", notes=notes)
        if a is None: return one(name, "The drill goes in at 150 g, but the depth after 40 turns is missing, so I cannot compare it with the wrong way: go on to 40 turns in every try.", "bite_yes", "bite_way", notes=notes)
        if a - b < 10: return one(name, f"Your hand pushed it in, not the thread (right way {a:.0f} mm, wrong way {b:.0f} mm): this is no yes, take Plan HALF.", "bite_way", "bite_half", notes=notes)
        notes.append(f"After 40 turns, middle of three: right way {a:.0f} mm, wrong way {b:.0f} mm.")
    if door == "yes": return one(name, "The drill gets into your ground with 150 g, more than the dart has at the start: Plan YES. " + ("The ten more tries held, go on with the plan." if o["again"] == "held" else "Next, ten more tries at 45 degrees with 150 g and ten flat with only 50 g."), "bite_yes", "bite_way", "bite_ten", notes=notes)
    if o["again"] == "fell" and o.get("start") == "missing": return one(name, "The push is missing at the start: flat with 50 g, the most the dart can have there, with its leg out in front, it went in less than 5 of 10 times. Plan HALF.", "bite_five", "bite_start", notes=notes)
    if o["again"] == "fell": return one(name, "In the ten more tries it went in less than 5 times on one of the two lines: Plan HALF.", "bite_five", notes=notes)
    if door == "half": return one(name, "The thread works, but the push of the dart is not enough here: Plan HALF" + {"A": ", road A.", "B": ", road B.", "open": ". Finish the dug bed, it decides between road A and B." if any(q["ground"] == "bed" for q in o["lines"]) else "."}.get(o["road"], "."), "bite_half", notes=notes)
    if door == "dry": return one(name, "Too dry to say. Water one spot (one can, two evenings before) and try again. 1 kg did not get this drill in, but both grounds were dry, and that is no door NO.", "bite_no", notes=notes)
    if door == "ask": return one(name, "Not decided: 1 kg did not get this drill in, but nobody wrote down if the ground was dry or moist. Ask the student. A NO counts only if the drill was also tried in moist or watered ground.", "bite_no", notes=notes)
    if door == "no": return one(name, "Not even 1 kg of push gets this drill in, also not in the dug bed: Plan NO. First check that you turned the right way and that the point is whole, then try the other drill in a second place.", "bite_no", notes=notes)
    if door == "check": return one(name, "These numbers do not fit together (in at 150 g, never at 1 kg): look at the lines again before you choose a plan.", "bite_yes", "bite_no", notes=notes)
    return one(name, "Not enough tries for a plan yet: finish three tries on every line of ordinary ground. The dug bed only if every try with 1 kg stayed under 1 cm.", "bite_yes", "bite_no", notes=notes)


# ------------------------------------------------------------------------------------------------ the first hour with the small screw, 12 tries and ten more
def first_hour(rows):
    """rows: press_g, hole (yes, no), depth_cm, turning_g, line (loose, wound), key (off, stuck), peak_kg. A stone counts as it is"""
    G = {k: [r for r in rows if (r["press_g"], r["hole"]) == k] for k in ((600, False), (900, False), (1500, False), (900, True))}; hold = lambda k, kg: (sum(r["peak_kg"] >= kg for r in G[k][:3]), len(G[k][:3])); more = lambda k, kg: (sum(r["peak_kg"] >= kg for r in G[k][3:13]), len(G[k][3:13])); name = "The first hour with the small screw"; notes = []
    for k, w in (((600, False), "0.6 kg"), ((900, False), "0.9 kg"), ((1500, False), "1.5 kg"), ((900, True), "0.9 kg, hole first")):
        if G[k]: notes.append(f"Pressed with {w}: " + ", ".join(f"{r['peak_kg']:.1f}" + ("+" if r["peak_kg"] >= 3 else "") for r in G[k]) + " kg.")
    twelve = rows[:12]; stuck = sum(r["key"] == "stuck" for r in twelve), sum(r["line"] == "wound" for r in twelve); hard = [r["turning_g"] for r in rows if r["turning_g"] is not None and r["turning_g"] > 200]; R = []
    if max(stuck) > 1: notes.append(f"The key stuck {stuck[0]} times and the line wound up {stuck[1]} times: the letting go is not good enough yet."); R.append("hour_key")
    if hard: notes.append(f"It needed more than 200 g to turn in {len(hard)} of {len(rows)} tries: the motor is too weak there, a person sets the screw."); R.append("hour_turn")
    if any(len(G[k]) < 3 for k in ((600, False), (900, False), (900, True))): return one(name, "Not all 12 tries are there: finish the row of sticks before you read anything out of it.", "hour_two", "hour_stone", *R, notes=notes)
    hole = hold((900, True), 2.5)
    for k, kg, rover in (((900, False), 2.5, 3), ((600, False), 1.8, 2)):
        if hold(k, kg)[0] >= 2:
            m = more(k, kg); p = f"{k[0] / 1000:.1f} kg"
            if m[1] < 10: return one(name, f"{hold(k, kg)[0]} of 3 held {kg} kg with the push of a {rover} kg rover: " + (f"set ten more sticks and press with {p} again." if not m[1] else f"go on, {m[1]} of the ten more tries are done."), "hour_two", "hour_yes", *R, notes=notes)
            if m[0] >= 8: return one(name, f"{m[0]} of 10 held {kg} kg: a {rover} kg rover can set this screw in this soil, go on.", "hour_yes", *R, notes=notes)
            return one(name, f"Only {m[0]} of 10 held {kg} kg: a {rover} kg rover cannot set this screw in this soil.", "hour_yes", *R, notes=notes)
    if hole[0] >= 2:
        m = more((900, True), 2.5)
        if m[1] < 10: return one(name, f"Without a hole a rover of 2 or 3 kg cannot set it, with a hole {hole[0]} of 3 held 2.5 kg: " + ("do ten more with the hole." if not m[1] else f"go on, {m[1]} of the ten more tries are done."), "hour_two", "hour_hole", *R, notes=notes)
        return one(name, f"{m[0]} of 10 held 2.5 kg with the hole: " + ("\"hole first\" is worth a drawing." if m[0] >= 8 else "that is under 8, so \"hole first\" is not worth a drawing."), "hour_hole", *R, notes=notes)
    v = [r["peak_kg"] for r in G[900, False][:3]]; low, mid = sum(x < 1.5 for x in v), sum(1.5 <= x < 2.5 for x in v)
    first = "A rover of 3 kg cannot set this screw in this soil" if low >= 2 else "At 0.9 kg most pulls lie between 1.5 and 2.5 kg, so do the wheel test first" if mid >= 2 else "At 0.9 kg the three pulls lie in three different classes, and the sheet has no rule for that"
    return one(name, first + ", and with the hole only " + f"{hole[0]} of 3 held: drop the small screw, and this machine with it.", "hour_no" if low >= 2 else "hour_mid", "hour_nohole", *R, notes=notes)
def set_before(a):
    """three small screws by hand. The push and the mark belong to one rover: 0.6 kg and 1.8 for 2 kg, 0.9 and 2.5 for 3 kg, 1.5 and 4 for 5 kg. An older table without a rover was pressed with 1.5 kg"""
    r, push, mark = str(a.get("rover", "5")), a.get("push", 1.5), a.get("mark", 4); t = {q["tip"]: q["x"] for q in a["tips"]}; s, l = t.get("short", []), t.get("long", []); name = f"Three small screws by hand, pressed with {push:g} kg"; R = ("set_five" if r == "5" else "set_short", "set_push")
    k, low = sum(x >= mark for x in s), sum(x >= mark for x in l); notes = [f"{w} point: {', '.join(f'{x:.1f}' for x in v)} kg." for w, v in (("Short", s), ("Long", l)) if v] + (["The long point may only be pulled to 3 kg, so it cannot show the 4 kg of a 5 kg rover."] if l and mark > 3 else [])
    if len(s) < 3: return one(name, "Fewer than 3 screws with the short point: finish the three first.", *R, notes=notes)
    if many(k, len(s)): return one(name, f"{k} of {len(s)} held the {mark:g} kg that a {r} kg rover needs: passed for such a rover, print the slide.", *R, notes=notes)
    no = f"Only {k} of {len(s)} held the {mark:g} kg that a {r} kg rover needs: "
    if mark > 3: return one(name, no + "not passed, stop here.", *R, notes=notes)
    if len(l) < 3: return one(name, no + "three more with the long point, and now all 3 must hold it.", *R, "set_long", notes=notes)
    if low == len(l): return one(name, f"The short point did not pass, but all {low} with the long point held {mark:g} kg: passed for a {r} kg rover, print the slide and use the long point.", *R, "set_long", notes=notes)
    return one(name, no + f"and with the long point {low} of {len(l)}, where all must hold: not passed, stop here.", *R, "set_long", notes=notes)


# ------------------------------------------------------------------------------------------------ table, drops, scoop, wheels, winch, sand
def cup(a):
    t = {(s["shape"], s["extra"]): s for s in a["shapes"]}; s, w = t.get(("scoop", "none")), t.get(("scoop", "screw")); f = dict(salt=1., sand=1.2, sugar=.77, rice=.8)[a["material"]]; name = f"The kitchen table, {a['material']}"; notes = []
    if a["material"] == "rice": notes.append("Rice grains are too big for this test. Do it again with salt if you can.")
    if a.get("plough_over") and a["plough_over"] > 1.3: notes.append(f"The plough held {a['plough_over']:.1f} times as much as the scoop: the rival's shape is better, copy that one.")
    if not s or s["size"]["n"] < 5: return one(name, f"The scoop has {s['size']['n'] if s else 0} of 5 pulls: finish the five rounds before you decide.", "cup_digs", notes=notes)
    g = s["size"]["median"] / f; notes.append(f"Middle pull of the scoop: {s['size']['median']:.0f} g in the cup.")
    if s["verdict"] == "slides":
        if not w or w["size"]["n"] < 5: return one(name, "The scoop slides on top, it is too light to bite: tape the small screw to its line end and try 5 more.", "cup_slides", notes=notes)
        if w["verdict"] == "slides": return one(name, "It still slides with the screw: the big scoop will most likely slide in loose sand too. The ten drops decide, not this test.", "cup_slides", "cup_still", notes=notes)
        return one(name, "With the small screw it does not slide any more: the big scoop has coins there. If it is printed, the ten drops decide.", "cup_slides", notes=notes)
    if g < 60: return one(name, "The scoop is not clearly better than the block: it digs too little to be worth it. A bad sign, but the ten drops decide.", "cup_dead", notes=notes)
    if g < 90: return one(name, "The scoop digs in, but weaker than we thought.", "cup_digs", "cup_weak", notes=notes)
    return one(name, "The scoop digs in: the shape works in loose dry grains" + (f", and by our sum the big one holds about {g / 30:.0f} kg." if a["material"] != "rice" else "."), "cup_digs", notes=notes + (["Over 220 g: more than we thought. The sheet has no rule for that, tell the chat."] if g > 220 else []))
def drops(rows):
    k, n = sum(r["yes"] for r in rows[:10]), len(rows[:10]); name = "The scoop dropped from 1 m"
    if n < 10: return one(name, f"{n} of 10 drops are done: go on to ten.", "drops_dead")
    if k <= 5: return one(name, f"The nose came down first in only {k} of 10: this scoop is dead, do not print the big one.", "drops_dead")
    if k <= 7:
        if len(rows) < 20: return one(name, f"{k} of 10: " + ("do ten more drops, 15 of all 20 must be a yes." if len(rows) == 10 else f"go on, {len(rows) - 10} of the ten more drops are done."), "drops_ten")
        a = sum(r["yes"] for r in rows[:20]); return one(name, f"The nose came down first in {a} of 20: " + ("passed, print the big scoop for the pulls." if a >= 15 else "15 were needed, this scoop is dead, do not print the big one."), "drops_ten", *(["drops_ok"] if a >= 15 else []))
    return one(name, f"The nose came down first in {k} of 10: passed, print the big scoop for the pulls.", "drops_eight", "drops_ok")
def ribs(a):
    """smooth wheels against ribs, the cart turned by hand with sticks. The verdict is the one of testkit/analyse.py"""
    n, k = a["n"], a["wins"]; name = "Ribs on the wheels"; notes = [f"Middle way: smooth {a['smooth']['size']['median']:g} cm, with ribs {a['ribs']['size']['median']:g} cm."] if n else []
    if a["verdict"] == "few": return one(name, f"{n} of 5 pairs, go on, the answer comes after pair 5.", "ribs_yes")
    if a["verdict"] == "easy": return one(name, "Both come 8 cm or more: too easy. Let the cart drag a full half litre bottle and start again.", "ribs_easy", notes=notes)
    if a["verdict"] == "helps": return one(name, f"With ribs the cart came farther in {k} of {n} pairs: they help this cart.", "ribs_yes", notes=notes)
    if a["verdict"] == "wrong": return one(name, f"With ribs the cart came farther in only {k} of {n} pairs: we were wrong.", "ribs_no", notes=notes)
    return one(name, f"With ribs the cart came farther in {k} of {n} pairs, not in all: the sheet has no rule for that, tell the chat.", "ribs_yes", notes=notes)
def bites(a):
    """the small scoop, does it bite: line A (dropped) decides, then B (by hand), then C (by hand, with coins). A line is over at 8 bitten (more tries cannot undo it) or at 3 misses (8 of 10 cannot be reached). The verdict is the one of testkit/analyse.py"""
    L = {q["start"]: q for q in a["lines"]}; name = f"Does the small scoop bite, {a['material']}"; way = dict(air30="dropped from 30 cm", hand="set down by hand", coins="set down by hand with 8 g of coins", coins30="dropped from 30 cm with the coins", air100="dropped from 1 m"); before = dict(hand="air30", coins="hand"); R = dict(air30="bites_a", hand="bites_b", coins="bites_c")[a["row"]]
    of = lambda k: (L[k]["yes"], min(L[k]["n"], 10)); miss = lambda k: (lambda y, n: "1 miss" if n - y == 1 else f"{n - y} misses")(*of(k)); so_far = lambda k: "{} of {}".format(*of(k)) + (" so far, that is enough" if of(k)[1] < 10 else "")
    notes = ["Bitten: " + ", ".join(f"{way[k]} {of(k)[0]} of {of(k)[1]}" for k in way if k in L) + "."] + (["The drops from 1 m decide nothing."] if "air100" in L else []) + ({"yes": ["Weight stops the tipping: the big one gets 120 g of coins, flat on top of the blade, half on each side of the arm."], "no": ["Weight alone does not stop the tipping."]}.get(a.get("tips"), []))
    if a["next"] == "few":
        k = a["row"]; r = dict(air30="bites_a", hand="bites_a", coins="bites_b")[k]
        if k in L: return one(name, f"Not decided: {way[k]}, {of(k)[0]} bitten, {miss(k)}. Go on until 8 bites or 3 misses.", r, notes=notes)
        return one(name, "Not decided: " + (f"{miss(before[k])}, 8 of 10 cannot be reached. Now" if before.get(k) in L else "first") + f" up to ten tries, {way[k]}.", r, notes=notes)
    if a["next"] == "strong": return one(name, f"Dropped it bit in {so_far('air30')}: a strong yes, print the big scoop.", R, notes=notes)
    if a["next"] == "lies": return one(name, f"Set down by hand it bit in {so_far('hand')}: it bites, it only does not land well. Print the big scoop.", R, notes=notes)
    if a["next"] == "weak": return one(name, f"With coins it bit in {so_far('coins')}: a weak yes, you may print the big scoop.", R, notes=notes)
    return one(name, f"Also with coins {miss('coins')}, 8 of 10 cannot be reached: do not print the big scoop.", "bites_no", notes=notes)
def kit_guesses(R):
    """S8 and S9 of the phone page for the list of guesses: {id: (value, tries)}. Only whole tests: five pairs, ten tries. A line that stopped early at 8 bites or 3 misses has no "of 10", so it is not compared"""
    a, o = R.get("S8", {}), {}
    if a.get("n", 0) >= 5: o = {"RIBS-smooth": (a["smooth"]["size"]["median"], a["n"]), "RIBS-ring": (a["ribs"]["size"]["median"], a["n"]), "RIBS-pairs": (a["wins"], a["n"])}
    L = {q["start"]: q for q in next((b["lines"] for b in R.get("S9", [])), [])}
    return o | {i: (L[k]["yes"], 10) for k, i in (("air30", "DIGIN-SCOOP-30cm-2"), ("air100", "DIGIN-SCOOP-1m-2")) if L.get(k, {}).get("n", 0) >= 10}
def scoop_pulls(rows):
    v = [r["late"] for r in rows]; name = "The big scoop pulled in dry sand"
    if len(v) < 5: return one(name, f"{len(v)} of 5 pulls are done: go on to five.", "pulls_dead")
    m = st.mean(v); lim = sum(r["end"] == "limit" for r in rows); notes = ["Pulls from 60 to 120 cm: " + ", ".join(f"{x:.1f}" for x in v) + " kg."] + ([f"{lim} stopped at 7 kg, so the true average is higher."] if lim else [])
    if m < 4.3 and not lim: return one(name, f"On average {m:.1f} kg, under 4.3: this scoop is dead, the best plough we know holds more for each gram.", "pulls_dead", notes=notes)
    if m < 4.3: return one(name, f"On average at least {m:.1f} kg, but {lim} of the pulls were stopped at the limit: the sheet has no rule for that, send the numbers to the chat.", "pulls_dead", notes=notes)
    return one(name, f"On average {m:.1f} kg, not under 4.3: the scoop stays in the race.", "pulls_dead", notes=notes)
def wheel(rows, where, again=False):
    """rows: blocked, turning in g of the full cup (table) or kg (outside); weight = what the cart weighs (table: 240 with a thread of 85 g)"""
    n = len(rows); name = "The wheel test " + ("at the table" if where == "table" else "outside")
    out = where == "outside"; plan = 6 if out else 8                                                                            # outside the sand day counts: 6 rounds, its own mark
    if n < plan: return one(name, f"{n} of {plan} rounds are complete: do all {'six' if out else 'eight'} before you read them.", "sand_free" if out else "wheel_yes")
    q = [r["blocked"] / r["turning"] for r in rows if r["turning"]]; k = sum(r["blocked"] > r["turning"] for r in rows); m = st.median(q); share = st.median(r["turning"] / r["weight"] for r in rows); notes = [f"Blocked was higher in {k} of {n} rounds, the middle of \"blocked divided by turning\" is {m:.1f}.", f"Wheel share, turning: {share:.2f}. " + ("The light launcher as drawn is enough, in our sums, for 2, 3 and 5 kg on level sand." if share < .35 else "Enough for 2 and 3 kg." if share <= .5 else "Enough only for 2 kg." if share <= .7 else "Nothing drawn so far is enough: do not draw on, first test wheels that a motor turns.")]
    over = ["wheel_over"] * (share > .7)
    if n != plan: return one(name, f"You have {n} rounds, and the sheet only has a rule for {plan}: send all numbers to the chat.", *(["sand_free"] if out else ["wheel_yes", "wheel_more"]), notes=notes)
    if out:
        if k >= 5 and m >= 1.5: return one(name, "Turning wheels really help" + (", as much as an anchor twice as strong" if m >= 2 else ", as much as an anchor half as strong again") + ": \"let the wheels turn\" becomes the first rule of every rescue.", "sand_free", *over, notes=notes)
        if k <= 2: return one(name, "Turning the wheels does not help, and we were wrong.", "sand_freeno", *over, notes=notes)
        return one(name, "In between: six rounds can show a factor of about 2, not a small one. No rounds are added.", "sand_free", "sand_freeno", *over, notes=notes)
    if m < 1.2: return one(name, "Turning the wheels does not help much: we were wrong, and our page about the whole machine gets new numbers.", "wheel_low", *(["wheel_no"] if k < 7 else []), *over, notes=notes)
    if k >= 7: return one(name, "Turning wheels really help" + (", as much as an anchor twice as strong: \"let the wheels turn\" becomes the first rule of every rescue." if m >= 2 else "."), "wheel_yes", *(["wheel_two"] if m >= 2 else []), *over, notes=notes)
    if m <= 1.6 and not again: return one(name, "Not shown yet: do eight more rounds on another day.", "wheel_no", "wheel_more", *over, notes=notes)
    return one(name, "Not shown: either it helps little, or the pulls scatter too much.", "wheel_no", *over, notes=notes)
def winch(a):
    f = next((q for q in a["kinds"] if q["kind"] == "free"), None); k, n = (f["good"]["k"], f["good"]["n"]) if f else (0, 0); name = "The hand winch and the stuck cart"
    if a["verdict"] == "cure": return one(name, "The cart moved although the line was tied to the cart itself: your hand pushes it. Change how you hold it, then start again with pull 0.", "winch")
    if n < 5: return one(name, f"{n} of 5 pulls with free wheels are done: go on to five.", "winch")
    if a["verdict"] == "works": return one(name, f"The winch pulled the cart out in {k} of {n} tries with free wheels: it works.", "winch")
    return one(name, f"The cart came out in only {k} of {n} tries with free wheels: that is under 4 of 5, so it does not count as working.", "winch")
def cart_words(n, stopped):
    """the cart in the sand has 6 planned rounds. 4 or 5 count (4 since 24 December 2026, before any pull: which_ground/four_rounds.py), and only when somebody wrote that the morning is over (the line "# ended: dry sand"), never because it looks good. "" = there may be an answer"""
    from garden_analyse import rounds_words
    return "" if n >= 6 or n >= 4 and stopped else f"{n} of 6 rounds. Is the morning over (10 o'clock, rain, something broke)? Then this counts. Not over: go on to round 6." if n >= 4 else rounds_words(n, 6, stopped)
def sand(fn, wheel_cm="printed"):
    sys.path.insert(0, os.path.join(N, "which_ground")); import sand_short as W
    try: rows = W.read(fn)
    except ValueError as e: raise Bad(f"The sand table: {e}")
    sys.path.insert(0, os.path.join(N, "anchor_tests")); from garden_analyse import rounds_words, ended
    o, stopped = [], "dry sand" in ended(fn); wait = lambda n, planned: cart_words(n, stopped) if planned == 6 else rounds_words(n, planned, stopped)      # before the planned number only this sentence: no middle, no list of ratios
    there = {}; [there.setdefault(p["piece"], set()).add(p["round"]) for p in rows if int(p["round"]) < 7 or p["piece"] != "cart locked"]; extra = "cart free" in there and "cart free" not in W.plan(there)          # three free pulls at the end are no part of the rounds
    for a, b, name, need in (("cart locked", "cart free", "Sand day: free wheels", 1.5), ("cart free", "cart turned", "Sand day: turned against free wheels", 1.5), ("one scoop", "cart free", "Sand day: the scoop against the cart with free wheels", 1.5), ("one scoop", "cart locked", "Sand day: the scoop against the cart with locked wheels", 1.5)):
        v, lost = W.ratio(rows, a, b); w = sum(x > 1 for x in v); m = st.median(v) if v else 0; notes = [f"{a} / {b}, round by round: {', '.join(f'{x:.1f}' for x in v)}."] * bool(v) + [f"{lost} rounds ended at a limit and are not in here."] * bool(lost); wheels = a == "cart locked"; slow = b == "cart turned"; R = ("sand_free", "sand_freeno") if wheels else ("sand_slow", "sand_free") if slow else ("sand_scoop",)
        if not v and not lost: continue
        if extra and b == "cart free":
            if wheels: o.append(one(name, f"{len(there['cart free'])} pulls with free wheels at the end: a hint for the report, no yes and no no.", *R, notes=notes))
            continue
        if extra and a == "cart free": continue
        if e := wait(len(v) + lost, 5 if a == "one scoop" else 6): o.append(one(name, e, *R)); continue
        least = 5 if a == "one scoop" else W.CART4; s = f"Only {len(v)} usable rounds of {least}: no answer yet." if len(v) < least else (f"Wheels that turn help as much as an anchor {'twice as strong' if m >= 2 else 'half as strong again'}: \"let the wheels turn\" becomes the first rule of every rescue." if wheels else "Wheels that are turned slowly come out easier than wheels that only roll." if slow else f"Yes: the scoop holds clearly more than this cart needs.") if w >= W.enough(len(v)) and m >= need else ("Free wheels do not help, and we were wrong." if wheels else "Turning the wheels slowly does not help more than letting them roll." if slow else "No: the scoop does not hold more than this cart needs.") if w <= 2 else "In between: a little better, not enough to rely on."
        o.append(one(name, s, *R, notes=notes))
    t = [p["kg"] for p in rows if p["piece"] == "cart turned"]
    if t and wait(len(t), 6): o.append(one("Sand day: wheels turned by a helper", wait(len(t), 6), "sand_turn"))
    elif t: m = st.median(t); o.append(one("Sand day: wheels turned by a helper", f"Middle {m:.1f} kg, between 2.1 and 2.9: too close to call." if 2.1 <= m <= 2.9 else f"Middle {m:.1f} kg, under 2.5: the door to a machine for a 3 kg rover stays open." if m < 2.5 else f"Middle {m:.1f} kg, over 2.5: that door is closed.", "sand_turn", notes=["The helper's own push is added."]))
    A, B = ({p["round"]: p for p in rows if p["piece"] == n} for n in ("cart half speed", "cart turned")); v = [max(A[r]["kg"] - W.HOLD, 0) / B[r]["kg"] for r in A if r in B and B[r]["end"] == "out" and B[r]["kg"] > 0]
    if v and len(v) < 5: o.append(one("Sand day: wheels turned too slowly", wait(len(v), 5), "sand_half"))
    elif v: w = sum(x > 1 for x in v); m = st.median(v); o.append(one("Sand day: wheels turned too slowly", "The wheels must run faster than the line comes in." if w == len(v) and m >= 1.5 else "It does not matter if the wheels run slower than the line comes in." if w <= 2 else "In between: a little better, not enough to rely on.", "sand_half", notes=[f"Half speed divided by turned, up to 4 cm, {W.HOLD} kg taken off for the hands: {', '.join(f'{x:.1f}' for x in v)}."]))
    if not rows: raise Bad("The sand table holds no pull that can be used.")
    if not o: o = [one("Sand day", "No round is complete yet: finish the rounds before you read anything out of them.", "sand_free")]
    return o


# ------------------------------------------------------------------------------------------------ the tables from paper
HEADS = dict(drill=("ground", "push_g", "lean_deg", "way", "mm10", "mm20", "mm40", "going"), first_hour=("try", "press_kg", "hole", "depth_cm", "turning_g", "line", "key", "peak_kg"), drops=("drop", "nose_down"), scoop_pulls=("pull", "dry_sand_kg_60_to_120cm", "end"), wheel=("where", "round", "blocked", "turning", "cart_weight"))
def kind(text):
    l = next((x for x in text.replace("\ufeff", "").splitlines() if x.strip() and not x.startswith("#")), "").lower(); h = [x.strip().strip('"') for x in re.split("[,;\t]", l)]
    return next((k for k, c in HEADS.items() if all(x in h for x in c)), None)
def table(text):
    """(kind, rows, what was left out). A line with a wrong word stops the reading of that line only, and is named"""
    k = kind(text); L = [(i, x) for i, x in enumerate(text.replace("\ufeff", "").splitlines(), 1) if x.strip() and not x.startswith("#")]; d = max(",;\t", key=L[0][1].count); head = [x.strip().lower() for x in next(csv.reader([L[0][1]], delimiter=d))]; out, said = [], []
    def num(r, c, empty=False, lo=0, hi=1e9, key=None):
        t = r.get(c, "").strip().rstrip("+"); v = limits.number(t)
        if not t and empty: return None
        if not t: raise Bad(f"{c}: \"\" is not a number")
        if key and (w := limits.why(key, t)): raise Bad(f"{c}: {w}")
        if v is None: raise Bad(f"{c}: \"{r.get(c, '')}\" is not a number")
        if not lo <= v <= hi: raise Bad(f"{c}: {t} cannot be")
        return v
    def word(r, c, *w):
        t = r.get(c, "").strip().lower()
        if t not in w: raise Bad(f"{c}: \"{t}\" is not one of: {', '.join(x or 'empty' for x in w)}")
        return t
    for i, x in L[1:]:
        c = [y.strip() for y in next(csv.reader([x], delimiter=d))]
        r = dict(zip(head, c + [""] * len(head))); note = r.get("note", "").lower(); lead = dict(drill=4, first_hour=3, drops=1, scoop_pulls=1, wheel=2)[k]
        if not any(r.get(h) for h in HEADS[k][lead:] if h != "cart_weight"): continue                                  # a line of the form that was not used
        try:
            if len(c) > len(head) and any(c[len(head):]): raise Bad("too many commas, perhaps a comma as decimal point. Write points")
            if "left out" in note or (k == "drill" and "stone" in note): said.append(f"Line {i}: left out, as the note says ({r['note']})."); continue      # the drill sheet: "Stone hit? Do that try again."
            if k == "drill":
                q = dict(ground=word(r, "ground", "ordinary", "bed"), push_g=num(r, "push_g", key="drill_push_g"), lean_deg=num(r, "lean_deg", key="drill_lean"), way=word(r, "way", "right", "wrong", ""), part=word(r, "part", "first", "repeat", "") or "first", going=word(r, "going", "yes", "no", ""), wet={"wet": "soaked"}.get(r.get("wet", "").strip().lower(), "") or word(r, "wet", "dry", "moist", "soaked", "watered", ""))
                if q["push_g"] not in (50, 70, 90, 150, 300, 1000) or q["lean_deg"] not in (20, 45): said.append(f"Line {i}: {q['push_g']:g} g at {q['lean_deg']:g} degrees is not a line of the sheet (50, 70, 90, 150, 300 or 1000 g, 45 or 20 degrees). It is kept, but no door uses it.")
                q.update({m: v for m in ("mm10", "mm20", "mm40") for v in [num(r, m, True, key="drill_mm")] if v is not None}); m = [q[a] for a in ("mm10", "mm20", "mm40") if a in q]
                if not m or m != sorted(m): raise Bad("the depths are missing, or it got less deep")
                if max(m) > 20 and not q["going"]: raise Bad("past 2 cm, but it does not say if it was still going")
            elif k == "first_hour":
                p = num(r, "press_kg", key="hour_push_kg"); q = {"press_g": round(p * 1000), "hole": word(r, "hole", "yes", "no", "") == "yes", "depth_cm": num(r, "depth_cm", True, key="hour_depth_cm"), "turning_g": num(r, "turning_g", True, key="hour_turn_g"), "line": word(r, "line", "loose", "wound", ""), "key": word(r, "key", "off", "stuck", ""), "peak_kg": num(r, "peak_kg", key="hour_kg")}
                if (q["press_g"], q["hole"]) not in ((600, False), (900, False), (1500, False), (900, True)): said.append(f"Line {i}: {p:g} kg{' with the hole' if q['hole'] else ''} is not a line of the sheet (0.6, 0.9 or 1.5 kg, and the hole only with 0.9). It is kept, but no rule uses it.")
            elif k == "drops": q = dict(yes=word(r, "nose_down", "yes", "no") == "yes")
            elif k == "scoop_pulls":
                e = word(r, "end", "out", "limit", "broke", "stone"); q = dict(end=e, late=None if e in ("broke", "stone") else num(r, "dry_sand_kg_60_to_120cm", key="scoop_kg"))
                if q["late"] is None: said.append(f"Line {i}: left out, {'something broke' if e == 'broke' else 'a stone'}."); continue
            else:
                w = word(r, "where", "table", "outside"); key = "wheel_cup_g" if w == "table" else "sand_kg"; lim = w == "table" and any("over" in r.get(a, "").lower() for a in ("blocked", "turning"))
                if lim: said.append(f"Line {i}: over 650 g in one of the two. The round is left out of the division, please tell the chat."); continue
                q = dict(where=w, blocked=num(r, "blocked", key=key), turning=num(r, "turning", lo=.001, key=key), weight=num(r, "cart_weight", True, lo=.1) or (240 if w == "table" else None))
                if q["weight"] is None: raise Bad("outside the weight of the cart with its load is needed")
            out.append(q)
        except Bad as e: said.append(f"Line {i}: {e}. Left out.")
    return k, out, said
def from_paper(text, T):
    k, rows, said = table(text)
    if not rows: raise Bad("The table is empty, or no line can be used." + "".join("\n- " + x for x in said))
    o = [bite(rows, T)] if k == "drill" else [first_hour(rows)] if k == "first_hour" else [drops(rows)] if k == "drops" else [scoop_pulls(rows)] if k == "scoop_pulls" else [wheel([r for r in rows if r["where"] == w], w) for w in ("table", "outside") if any(r["where"] == w for r in rows)]
    if k == "wheel" and len(o) == 2:
        s = [st.median(r["turning"] / r["weight"] for r in rows if r["where"] == w) for w in ("table", "outside")]
        if not .5 <= s[0] / s[1] <= 2: o[1]["notes"].append(f"The share of the weight is {s[0]:.2f} at the table and {s[1]:.2f} outside, more than 2 times apart: the small one may not be calculated up, believe the big one.")
    o[0]["notes"] += said; return o
def from_kit(R, rows, T, drill=()):
    """R, rows: results and good lines of testkit/analyse.py. drill: more tries from paper, for example the ones turned the wrong way"""
    o = [cup(a) for a in R["S1"]]; r2 = [r for r in rows.get("S2", []) if r.get("left_out") != "yes"]
    if r2: o.append(bite([dict(r, way=r.get("turned", "right")) for r in r2] + list(drill), T))
    good = lambda k: sorted((r for r in rows.get(k, []) if r.get("left_out") != "yes"), key=lambda r: r.get("nr", 0))
    for a in R.get("S5", []):                                                   # the kilos of the kit are already put right with the scale check: they stand in its lines, in the order of nr
        x = {q["key"]: list(q["x"]) for q in a["lines"]}; mine = [r for r in good("S5") if r["soil_no"] == a["soil_no"] and r["soil_kind"] == a["soil"]]
        o.append(first_hour([dict(press_g=round(float(r["press_kg"]) * 1000), hole=r["hole"] == "yes", depth_cm=r["depth_cm"], turning_g=r.get("turning_g"), line=r["line"], key=r["key"], peak_kg=x[f"{float(r['press_kg']):g}|{r['hole']}"].pop(0)) for r in mine]))
    if R.get("S6", {}).get("n"): o.append(drops([dict(yes=r["nose"] == "yes") for r in good("S6")]))
    for a in R.get("S7", []):
        by = {}; [by.setdefault(r["round"], {}).update({r["wheels"]: r["cup_g"], "f": r.get("friction_g", 85)}) for r in good("S7") if r["material"] == a["material"]]
        bad = {r.get("round") for r in rows["S7"] if r.get("left_out") == "yes" and r.get("material") == a["material"]}; full = [by[k] for k in sorted(by) if k not in bad and "blocked" in by[k] and "turning" in by[k]]; use = [r for r in full if max(r["blocked"], r["turning"]) < 650 and r["turning"] > 0]; q = wheel([dict(blocked=r["blocked"], turning=r["turning"], weight=185 * (use[0]["f"] / 50) ** .5) for r in use[:8]], "table", len(full) >= 16); q["test"] += f", {a['material']}"
        if len(use) < len(full): q["notes"].append(f"{len(full) - len(use)} rounds with 650 g or more are left out of the division, please tell the chat.")
        if len(use) > 8: q["notes"].append(f"Only the first 8 of {len(use)} whole rounds are read here: the sheet has no rule for all of them together.")
        o.append(q)
    if R.get("S8", {}).get("n"): o.append(ribs(R["S8"]))                       # S8 and S9: only once the test kit knows them
    o += [bites(a) for a in R.get("S9", [])]
    return o + [set_before(a) for a in R["S3"]] + [winch(a) for a in R["S4"]]
def write_paper():
    P = lambda n: open(os.path.join(H, "paper", n + ".csv"), "w", encoding="utf-8")
    with P("drill") as f:
        f.write("# way: right or wrong. going: yes or no, was it still going deeper after 2 cm? part: first or repeat (the ten more: leaning with 150 g, flat with 50 g). A stone: write it in the note, then do that try again. wet, 8 cm deep: dry, moist, soaked (= wet) or watered. A NO needs moist, soaked or watered in one of the two grounds.\npart,ground,push_g,lean_deg,way,mm10,mm20,mm40,going,note,wet\n")
        for g, p, l, w in (("ordinary", 150, 45, "right"), ("ordinary", 150, 45, "wrong"), ("ordinary", 1000, 45, "right"), ("ordinary", 150, 20, "right"), ("bed", 150, 45, "right"), ("bed", 300, 45, "right"), ("bed", 1000, 45, "right"), ("bed", 150, 20, "right")): f.write(f"first,{g},{p},{l},{w},,,,,,\n" * 3)
    with P("first_hour") as f: f.write("# line: loose or wound. key: off or stuck. 3+ = stopped at 3 kg. A stone counts as it is. Ten more tries: write them below, with the same push.\ntry,press_kg,hole,depth_cm,turning_g,line,key,peak_kg,note\n" + "".join(f"{i},{(.6, .9, 1.5)[(i - 1) % 3] if i < 10 else .9},{'yes' if i > 9 else 'no'},,,,,,\n" for i in range(1, 13)))
    with P("drops") as f: f.write("# yes = the nose touched the ground with the screws on the nose looking up or sideways\ndrop,nose_down,note\n" + "".join(f"{i},,\n" for i in range(1, 11)))
    with P("scoop_pulls") as f: f.write("# end: out, limit (7 kg), broke or stone\npull,first_5cm_kg,dry_sand_kg_60_to_120cm,end,note\n" + "".join(f"{i},,,,\n" for i in range(1, 6)))
    with P("wheel") as f: f.write("# table: grams of the full cup; cart_weight 240, or 219 / 262 when the other cup of the thread check was 70 / 100 g. outside: highest kg; cart_weight = kg of the cart with its load\nwhere,round,blocked,turning,cart_weight,note\n" + "".join(f"table,{i},,,240,\n" for i in range(1, 9)) + "".join(f"outside,{i},,,5,\n" for i in range(1, 7)))
if __name__ == "__main__": write_paper(); print("paper/*.csv written")
