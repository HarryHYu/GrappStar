"""24 December to 10 January: do the prints fit on a roll that is full, 600 g or 350 g, and does the plan carry one failed print in every week?   python three_weeks.py   writes THREE_WEEKS.md, half a page.
Minutes and grams: print_these_next/list.json (the real slicer). Hours of the day, pauses and 100 g that stay on the roll: play.py. A failed print fails at its very end, the worst case. Nothing has been printed."""
import itertools, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import play as Y
D, M, SPOOL = Y.D, Y.M, Y.SPOOL; g = Y.grams
ROLLS = (1000, 600, 350)
# way: (day from which it may run, file). Days: 32 = 1 January, 38 = 7 January. The white card comes from a white roll and is left out
B = [(24, "1a"), (24, "2"), (26, "s"), (29, "13c")]; WAYS = {"Conrad, door HALF or NO, a toy with wheels": B + [(29, "12")], "Conrad, HALF or NO, no toy": B + [(29, "12"), (38, "13a"), (39, "13b")],
        "only Diamond, a toy": B + [(35, "13d")], "only Diamond, no toy": B + [(29, "13a"), (30, "13b"), (35, "13d")]}
# the morning it is used: it must lie ready at 6 pm of the day before. Conrad: sand on 10 January. Only Diamond: sand on 2 January, the scoop on the 9th
USE = lambda way: {"1a": 28, "2": 29, "13c": 30, "12": 31, "13a": 33 if "Diamond" in way else 41, "13b": 33 if "Diamond" in way else 41, "13d": 40}
WEEK = lambda day: (day - 24) // 7          # Thursday to Wednesday: 24 to 30 December, 31 to 6, 7 to 13 January
day = lambda a: a.day if a.month == 12 else a.day + 31
def room(way, roll):
    """(files that fit, does one failed print fit too). First the rule of the first page: under 540 g no spares, under 430 also no 02 and 12. Then the cart, then the big scoop. The cart needs both files, the scoop needs a cart or a toy"""
    p = [t for _, t in WAYS[way]]; a, b, *_ = Y.steps(); out = [t for t in p if t[:2] != "13" or t == "13c"]
    if roll < b: out = [t for t in out if t not in ("2", "12")]
    if roll < a: out = [t for t in out if t != "s"]
    fits = lambda L: sum(map(g, L)) + SPOOL <= roll
    if "13a" in p:
        for no in ([], ["s"]):
            L = [t for t in out if t not in no] + ["13a", "13b"]
            if fits(L): out = L; break
    if "13d" in p and ("13a" in out or "13a" not in p) and fits(out + ["13d"]): out.append("13d")
    assert fits(out); return out, fits(out + [max(out, key=g)])
def run(way, fail=()):
    """[(file, start, end, good)]. fail: files whose first try fails"""
    left = [list(x) for x in WAYS[way]]; a = D(24, 17.25); o = []; fail = list(fail)
    while left:
        d = day(a)
        if d > 45: raise SystemExit("never ready")
        if d in (28, 29) and a.hour + a.minute / 60 < Y.AFTER_GARDEN: a = D(d, Y.AFTER_GARDEN)
        x = next((x for x in left if x[0] <= d and Y.fits(x[1], a) and not (x[1] == "13b" and any(q[1] == "13a" for q in left))), None)
        if not x: a = D(d + 1, 7); continue
        e = a + M(Y.minutes(x[1])); bad = x[1] in fail; o.append((x[1], a, e, not bad))
        if bad: fail.remove(x[1]); a = e + M(Y.AGAIN)
        else: left.remove(x); a = e + M(Y.PAUSE)
    return o
def late(way, o): return [(t, e) for t, _, e, ok in o if ok and t in USE(way) and e > D(USE(way)[t] - 1, 18)]
def weeks(way):
    w = {}
    for t, a, _, _ in run(way): w.setdefault(WEEK(day(a)), []).append(t)
    return w
def bad_luck(way):
    """every choice of one failed print in every week: (choices, those with something late, most grams, spare day of each file)"""
    n, L, most, days = 0, {}, 0, {}
    for f in itertools.product(*weeks(way).values()):
        o = run(way, f); n += 1; l = late(way, o); most = max(most, sum(g(t) for t, *_ in o))
        for t, e in l: L[t] = e
        for t in f: days[t] = max(days.get(t, D(24)), next(a for q, a, _, ok in o if q == t and ok))
    return n, L, most, days
PACK = .70          # GUESS: how much of the space between the walls is plastic. Round thread side by side fills 0.785, wound a little untidily less
def left(out, core, width):
    """grams on a roll: across the plastic, across the core, between the walls, all in cm"""
    return PACK * 1.24 * math.pi / 4 * (out ** 2 - core ** 2) * width
NAME = {**Y.NAME, "s": "spares"}; nm = lambda t: NAME.get(t, t)
def words(way, roll):
    x, again = room(way, roll); no = [nm(t) if t != "13a" else "13a, 13b" for _, t in WAYS[way] if t not in x and t != "13b"]
    return ("without " + ", ".join(no) if no else "all") + ("" if again else ". Nothing may fail")
def paper():
    r = {w: bad_luck(w) for w in WAYS}; assert not any(late(w, run(w)) for w in WAYS) and not any(r[w][1] for w in WAYS)
    T = ["# Three weeks at the printer: is the roll enough?", "", "Made by `three_weeks.py`. CALCULATED, nothing printed. **No print runs at night:** somebody is awake until it ends. 100 g stay on the roll. The white card is extra: 23 g, white roll.", "",
         "| Your way | All prints | 1000 g | 600 g | 350 g |", "|---|---|---|---|---|"]
    for w in WAYS: T.append(f"| {w} | {sum(g(t) for _, t in WAYS[w]):.0f} g | " + " | ".join(words(w, R) for R in ROLLS) + " |")
    worst = max(r[w][2] for w in WAYS); c = [round(left(8 + 2 * h, 8, 6), -1) for h in (1, 2, 3, 4)]
    T += ["", f"**One failed print every week:** all {sum(r[w][0] for w in WAYS)} ways played, with enough on the roll every piece still lies ready at 6 pm of the day before. It saves you: until 30 December the same day, the next morning or Wed 30. The cart: Thu 31 (only Diamond) or Sat 9 January, 7 am (Conrad, the last chance). 13d: 5 to 7 January. Worst case {worst:.0f} g: then even a full roll is short, leave the spares out. **A toy or pram with four smooth wheels saves {g('13a') + g('13b'):.0f} g and 8 hours.**", "",
          f"**How much is left, without a scale?** Ruler to the side of the roll: how thick is the plastic on the core? 1 cm is about {c[0]:.0f} g, 2 cm {c[1]:.0f}, 3 cm {c[2]:.0f}, 4 cm {c[3]:.0f} (core 8 cm across, 6 cm between the walls). Another roll: three lengths into the chat. A careful guess, never tried. **01a needs 2 cm.**", "",
          "**Ten seconds, glasses on, when it comes off.** These faults are easy to miss:", "",
          "- **12, drill ends:** turn each by its knob, the point must not wobble. No line around the thin shaft. The wire goes through its small hole.",
          "- **13a, deck:** on the table, smooth side down, touch each corner: it must not rock. Light through all holes.",
          "- **13b, wheels:** an axle slides through each wheel by hand, the wheel spins. Press the rim softly between two spokes: no crackle, no white line.",
          "- **13c, 13d, scoops:** front edge against the light, no finger along it: one straight line, no gap, no blob. 13d: no line around the arm, and it sinks in water (it floats: nearly hollow).", "",
          "Grams in Bambu Studio, right / nearly hollow: " + ", ".join(f"{t}: {a} / {b}" for t, (a, b) in HOLLOW.items()) + ". 13c: 5 g both ways, no sign there.", ""]
    return "\n".join(T)
HOLLOW = {"12": (56, 24), "13a": (137, 93), "13b": (167, 102), "13d": (118, 57)}          # "Import geometry only" with the program's own 0.20 mm preset, as in ../what_did_he_change/slice.py
if __name__ == "__main__":
    if len(sys.argv) == 4: print(f"about {left(*map(float, sys.argv[1:])):.0f} g, a careful guess"); sys.exit()
    for w in WAYS: print(w, bad_luck(w), [(t, a.strftime("%d %H:%M")) for t, a, *_ in run(w)])
    t = paper(); open(H + "/THREE_WEEKS.md", "w", encoding="utf-8").write(t); print(t)
