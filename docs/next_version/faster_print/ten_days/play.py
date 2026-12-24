"""Calendar against printer, 24 December to 3 January: which file runs when, is every piece ready at 6 pm of the day before it is needed, what is left on the roll. Also when one print fails once,
at its very end, and when the first print starts only on 26 December.   python play.py   writes TEN_DAYS.md. Minutes and grams come from the slicer (print_these_next/list.json), hours of the day are GUESSED."""
import datetime as dt
import json
import os
H = os.path.dirname(os.path.abspath(__file__))
P = {p["tag"]: p for p in json.load(open(H + "/../print_these_next/list.json"))["plates"]}
D = lambda d, h=0: dt.datetime(2026, 12, 24) + dt.timedelta(days=d - 24, hours=h)          # day 25 = 25 December, 33 = 2 January
M = lambda m: dt.timedelta(minutes=m)
BED, LAST, PAUSE, AGAIN, SPOOL, FULL, EMPTY = 22, 19, 30, 45, 100, 1000, 300          # asleep from 10 pm; long ones start before 7 pm; minutes between two prints; minutes to clean up after a failed one; grams that must stay; a full roll; the empty spool
AFTER_GARDEN = 10.5          # 28 and 29 December: everybody is in the garden from 6 to 10
NAME = {"1a": "01a", "s": "01a again", "2": "02", "3": "03"}
# needed: the day the piece is used. The spares and the white card: nothing waits for them
NEED = {"1a": 28, "2": 26, "13c": 30, "12": 31, "13a": 31, "13b": 31}
# (day, files in their order). A file that is not finished moves on to the next free hour, before all others
BASE = [(24, ["1a", "2"]), (26, ["s"]), (27, ["3"])]
NEW = {"YES": BASE + [(29, ["13c"])], "HALF": BASE + [(29, ["13c", "12"])], "NO": BASE + [(29, ["13c", "12"])], "only Diamond": BASE + [(29, ["13c", "13a"]), (30, ["13b"])]}
OLD_ = [(24, ["1a"]), (26, ["2"]), (27, ["s"]), (28, ["13c"])]
OLD = {"YES": OLD_, "HALF": OLD_ + [(29, ["12"])], "NO": OLD_ + [(29, ["12"])], "only Diamond": OLD_ + [(30, ["13a"]), (31, ["13b"])]}
# the big zip comes after 28 December (first page of the small one): nothing of it can run before the 29th
BIG_ZIP = 29
STARTS = {"24 December, 5 pm": (24, 17.25), "24 December, 7.30 pm": (24, 19.5), "26 December, 7 am": (26, 7)}
minutes = lambda t: P["1a" if t == "s" else t]["minutes"]
grams = lambda t: P["1a" if t == "s" else t]["grams"]


def fits(t, a):
    """may this print start at this hour?"""
    e = a + M(minutes(t)); h = a.hour + a.minute / 60
    if h < 7 or e.date() != a.date() or e > D(a.day if a.month == 12 else a.day + 31, BED): return False
    return h <= 7.25 if minutes(t) > 240 else h < LAST or minutes(t) < 60


def play(plan, start, fail=None):
    """[(file, start, end, good)] """
    left = [[d if t in NAME else max(d, BIG_ZIP), t] for d, L in plan for t in L]; a = D(*start); o = []; failed = False
    while left:
        day = a.day if a.month == 12 else a.day + 31
        if day > 40: raise SystemExit("never ready: " + str(left))
        if day in (28, 29) and a.hour + a.minute / 60 < AFTER_GARDEN: a = D(day, AFTER_GARDEN)
        due = [x for x in left if x[0] <= day]; now = next((x for x in due if fits(x[1], a)), None)
        if now and due[0][1] == "1a" and now[1] != "1a" and day != start[0]: now = None          # nothing small goes before the garden pieces, but on the first evening it may
        if not now:
            a = D(day + 1, 7); continue
        e = a + M(minutes(now[1])); good = failed or now[1] != fail; o.append((now[1], a, e, good))
        if good: left.remove(now); a = e + M(PAUSE)
        else: failed = True; a = e + M(AGAIN)
    return o


def late(o):
    """[(file, ready, used on day)]: not ready at 6 pm of the day before"""
    return [(t, e, NEED[t]) for t, _, e, good in o if good and t in NEED and e > D(NEED[t] - 1, 18)]


def table(o, roll=FULL):
    L = ["| Day | File | Starts | Ends | Used | Left of a full roll |", "|---|---|---|---|---|---|"]
    for t, a, e, good in o:
        w = P[t]["plastic"] if t in P else "PLA"
        if t != "3": roll -= grams(t)
        L.append(f"| {a:%a} {a.day} | {NAME.get(t, t)}{'' if good else ', fails'} | {a:%H:%M} | {e:%H:%M} | {grams(t):.0f} g | {f'{roll:.0f} g' if t != '3' else 'white roll'} |")
    return "\n".join(L)


def up(g): return int(-(-g // 10) * 10)
TEN = 20          # 10, the four pieces for the bearing, left these days on 24 December (it waits for the police). First_week.zip was out by then with 540 and 430 g: these two numbers stay, 20 g on the careful side
def steps():
    """grams that must be on the roll: for all, without the spares, without 02 and 12 as well, for one 01a. The first three with the heaviest print twice, all with SPOOL left. The way with the most prints counts"""
    f = lambda out, more=0: up(more + max(sum(g) + max(g) for g in ([grams(t) for _, L in p for t in L if t not in out] for w, p in NEW.items() if w != "only Diamond")) + SPOOL)
    return f(["3"], TEN), f(["3", "s"], TEN), f(["3", "s", "2", "12"]), int(grams("1a") + SPOOL) // 10 * 10
def cart(): return up(grams("13a") + grams("13b"))
def rule():
    """the line of the first page and of the phone page, without the way to weigh"""
    a, b, _, d = steps(); return f"Under {a} g: no spares. Under {b} g: also no 02 and 12. Under {d} g: another roll, any colour of PLA."
def words(x): return ", ".join(f"{NAME.get(t, t)} ({e:%a} {e.day} at {e:%H:%M}, used on the {n if n < 32 else n - 31}.)" for t, e, n in x) or "nothing"


def paper():
    T = ["# Ten days at the printer: played on paper", "",
         "Made by `play.py`, change nothing here by hand. 24 December 2026 to 3 January 2027. CALCULATED: minutes and grams, from the slicer. GUESSED: awake until 10 pm, 30 minutes between two prints, 45 to clean up after a failed one, garden from 6 to 10 on the 28th and 29th. A failed print fails at its very end: the worst case. Nothing has been printed.", "",
         "**The question:** does every piece lie ready at 6 pm of the day before it is used?", "", "## The old order", "",
         "| Start | Way | Late, no print fails |", "|---|---|---|"]
    T += [f"| {s} | {w} | {words(late(play(p, v)))} |" for s, v in STARTS.items() for w, p in OLD.items()]
    T += ["", "The old Saturday also said \"first 02\". Who had not printed 01a yet would have put the garden behind a print that can wait. And 13c stood on Monday 28, but its zip comes only after that day.", "", "## The new order", "",
          "Thu 24: 01a, then 02 (after 7 pm: 02 tonight, 01a on Friday). Sat 26, 7 am: what is missing, 01a before 02, else 01a again. Sun 27: spares, white card. Tue 29: 13c, then 12 (only Diamond: 13a). Wed 30: free for a repeat (only Diamond: 13b, 7 am). Nothing of the launcher, also not 10: it waits until the police have answered.", "",
          "| Start | Way | Late, no print fails | Late when this one print fails once |", "|---|---|---|---|"]
    for s, v in STARTS.items():
        for w, p in NEW.items():
            b = late(play(p, v)); F = []
            for t in [t for _, L in p for t in L]:
                x = [q for q in late(play(p, v, t)) if q[0] not in {r[0] for r in b}]
                if x: F.append(f"{NAME.get(t, t)} fails: {words(x)}")
            T.append(f"| {s} | {w} | {words(b)} | {'; '.join(F) or 'nothing more'} |")
    T += ["", "**02 on the 26th:** whoever starts on the 26th has the small screw only that day. Then its hour in the garden moves to Tuesday 29 after 4, as it does without cable plans. Nothing waits for it.",
          "", "**13b fails (only Diamond):** it is over 4 hours, so it runs again on Thursday at 7 and is ready at 11:25. The sticks and the dry run are an evening job: still in time for the sand on Saturday.", "", "## Hour by hour", "", "Start on 26 December, door HALF, and the garden pieces fail once:", "", table(play(NEW["HALF"], STARTS["26 December, 7 am"], "1a")), "",
          "Start on 24 December at 5 pm, only Diamond:", "", table(play(NEW["only Diamond"], STARTS["24 December, 5 pm"]))]
    T += ["", "## Sand before garden?", "", "Since 24 December the sand goes first on every morning on which it is allowed, also on the 28th or 29th. **For the printer nothing changes:** a toy or pram with four smooth wheels needs no print, and the garden pieces are then used later, never earlier. A printed cart (13a, 13b) can not be ready for the 28th or 29th: its zip comes after the 28th. No toy: garden first. Chances and price: docs/report/SAND_FIRST.md."]
    T += ["", "## Is one roll enough?", "", "| Way | All prints, normal colour | and the heaviest one twice | The roll must hold at the start (100 g more) |", "|---|---|---|---|"]
    for w, p in NEW.items():
        g = [grams(t) for _, L in p for t in L if t != "3"]; T.append(f"| {w} | {sum(g):.0f} g | {sum(g) + max(g):.0f} g | {sum(g) + max(g) + SPOOL:.0f} g |")
    a, b, c, d = steps()
    T += ["", "The white card needs 23 g from a white roll. How much is on the rolls nobody has told us.", "", "## How many grams are left?", "",
          f"**Weigh the roll with its spool on the kitchen scale, take off {EMPTY} g. The rest is plastic.** Nothing is unwound. No kitchen scale: hang it in a light bag on the luggage scale.", "",
          f"- {EMPTY} g is a careful GUESS for the empty spool: too much rather than too little, so there is more on the roll than you think. One maker writes 154 g, 10 more or less, for its 1 kg spool ([Elegoo](https://www.elegoo.com/products/pla-filament-1-75mm-colored-1kg), opened 24 December 2026). We found no number of Bambu Lab that we could open. **An empty spool of the same kind in the house? Weigh that one instead.**",
          "- The number that the printer shows is a guess, and only for Bambu Lab's own rolls in the filament box (AMS). Its program says: \"AMS will attempt to estimate the remaining capacity of the Bambu Lab filaments.\" Another roll, or a roll outside the box: no number.",
          "- Two half rolls are fine. Each print needs one roll with its own grams and 100 more.", "", "**Not enough? This falls away first:**", "", "| On the roll | Print |", "|---|---|",
          f"| {a} g or more | all, and one print may fail |", f"| {b} to {a} g | no spares of 01a. You may go into the garden without: one crack ends the day |", f"| {c} to {b} g | also no 02 and 12. 01a and 13c stay, and 01a may fail once. Nothing that is handed in waits for the others. |",
          f"| {d} to {c} g | the same, but a second try of 01a needs another roll |", f"| under {d} g | not even 01a: another roll, any colour of PLA |", "",
          f"Only Diamond, and the cart must be printed (13a, 13b): {cart()} g more, from the same or another roll. Not there? A toy or pram with four wheels does the same job. The big scoop 13d is another {up(grams('13d'))} g, later.", "", "## Heat", "",
          "30 to 38 degrees outside. Prints over 4 hours start at 7 and end before noon. On the 29th everybody is outside until 10, so the prints of that day run through the hot hours: over 30 degrees in the room the front door stays open and the top glass off, as the first page says. Printed pieces wait in the shade, never in a car.", ""]
    return "\n".join(T)


if __name__ == "__main__":
    t = paper(); open(H + "/TEN_DAYS.md", "w", encoding="utf-8").write(t); print(t)
