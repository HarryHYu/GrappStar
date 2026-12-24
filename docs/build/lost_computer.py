"""What is lost when the Mac dies, the phone falls into the sea, the chat or the internet is away? Played with INVENTED files in a folder that goes away again.
    python3 docs/build/lost_computer.py            plays the four cases, with the papers as they were and with the habit
    python3 docs/build/lost_computer.py paper      LOST_COMPUTER.pdf, half a sheet
    python3 docs/build/lost_computer.py files      LOST_COMPUTER_FILES.md, every file from 24 December to 15 January and its two copies
The days are those of the thin folder with Conrad and Diamond, sand on 10 January. Nobody has lost anything yet: the cases are thought out, only the copying is real."""
import datetime
import hashlib
import os
import shutil
import sys
import tempfile

PLACES = ("mac", "phone", "helper phone", "chat", "paper", "online", "second place", "adult phone")
SUNDAYS = ("2026-12-27", "2027-01-03", "2027-01-10")


class World:
    def __init__(self, root, habit):
        self.root, self.habit, self.all = root, habit, {}
        for p in PLACES: os.makedirs(os.path.join(root, p))
    def make(self, name, *places):
        """an invented file: its text is its name, so that a copy can be checked"""
        t = ("INVENTED " + name + "\n") * 20; self.all[name] = hashlib.sha256(t.encode()).hexdigest()
        for p in places: open(os.path.join(self.root, p, name), "w").write(t)
    def copy(self, a, b, what=""):
        for f in os.listdir(os.path.join(self.root, a)):
            if f.startswith(what): shutil.copy(os.path.join(self.root, a, f), os.path.join(self.root, b, f))
    def drop(self, place, what=""):
        for f in os.listdir(os.path.join(self.root, place)):
            if f.startswith(what): os.remove(os.path.join(self.root, place, f))
    def where(self, name):
        return [p for p in PLACES if os.path.exists(os.path.join(self.root, p, name)) and hashlib.sha256(open(os.path.join(self.root, p, name), "rb").read()).hexdigest() == self.all[name]]


def live(w, until):
    """the days up to `until` (day, hour). The papers of 24 December: photo of the form into the chat, films in the evening onto the Mac, then room is made on the phone"""
    ev = []
    def at(d, h, f): ev.append(((d, h), f))
    def pulls(d, name, n=18, split=True):
        def morning(i0, i1, phone):
            return lambda: [w.make(f"film {name} slip {i:02d}", phone) for i in range(i0, i1 + 1)]
        at(d, 7, morning(1, 9, "phone")); at(d, 8, morning(10, n, "helper phone" if w.habit and split else "phone"))
        at(d, 8.5, lambda: w.make(f"form {name}", "paper"))
        if w.habit: at(d, 8.6, lambda: shutil.copy(os.path.join(w.root, "paper", f"form {name}"), os.path.join(w.root, "helper phone", f"form {name}")))
        def evening():
            w.make(f"numbers {name}", "mac", "chat"); w.copy("paper", "chat", f"form {name}")
            for p in ("phone", "helper phone"): w.copy(p, "mac", f"film {name}")
            w.drop("phone", f"film {name}")                                                 # the phone was full: the last film opens on the Mac, so they may go
        at(d, 18, evening)
    at("2026-12-26", 18, lambda: (w.make("form drill", "paper", "chat"), w.make("numbers drill", "mac", "chat")))
    pulls("2026-12-28", "garden 1"); pulls("2026-12-29", "garden 2")
    at("2027-01-05", 18, lambda: w.make("Conrad film", "mac", "online"))
    pulls("2027-01-10", "sand 1", 9, False)          # locked first and last, six turned, one stick. The adult's phone stays in the pocket, for 000
    at("2027-01-11", 18, lambda: (w.make("Diamond film", "mac"), w.make("Diamond text", "chat"), w.make("where to hand in, account", "chat")))
    if w.habit:
        for d in SUNDAYS: at(d, 19, lambda: w.copy("mac", "second place"))
        at("2027-01-11", 19, lambda: [(w.copy("mac", p, "Diamond film"), w.copy("chat", "mac", "Diamond text"), w.copy("chat", p, "Diamond text")) for p in ("second place", "adult phone")])
        at("2027-01-11", 20, lambda: (w.copy("chat", "paper", "Diamond text"), w.copy("chat", "paper", "where to hand in")))
    for t, f in sorted(ev, key=lambda x: x[0]):
        if t <= until: f()


CASES = {
    "mac": ("The Mac dies, Tuesday 12 January", ("2027-01-12", 9), ("mac",)),
    "phone": ("The phone falls into the sea after the last round, Sunday 10 January", ("2027-01-10", 9), ("phone",)),
    "garden": ("The same in the first garden morning, 28 December: there the kilos stand only in the films", ("2026-12-28", 9), ("phone",)),
    "chat": ("The chat is away, Thursday 14 January", ("2027-01-14", 9), ("chat",)),
    "net": ("No internet, Wednesday 13 January", ("2027-01-13", 9), ("chat", "online")),
}


def play(case, habit):
    """names of the files that are in no place any more"""
    _, until, gone = CASES[case]
    with tempfile.TemporaryDirectory() as d:
        w = World(d, habit); live(w, until)
        for p in gone: w.drop(p)
        return sorted(n for n in w.all if not w.where(n)), {n: w.where(n) for n in w.all}


def short(L):
    films = {}
    for n in L:
        if n.startswith("film "): k = n.split(" slip ")[0]; films[k] = films.get(k, 0) + 1
    return ", ".join([f"{v} films of {k[5:]}" for k, v in films.items()] + [n for n in L if not n.startswith("film ")]) or "nothing"


# every file: (evening, name, how many, MB each, where it is that evening, opened again on, only if). MB: films 60 to 130 a minute (phone_space.py, others' numbers), a photo 2 to 5 (GUESSED), texts under 0.1
MIN = (60, 130); PHOTO = (2, 5); TEXT = (0, .1)
def m(a, b=None): return tuple(round(x * y) for x, y in zip(MIN, (a, b or a)))
FILES = [
    ("2026-12-24", "Print files, two zips, and the project", 2, (2, 14), ("mac", "online"), "every print", ""),
    ("2026-12-24", "Mail to the organiser of Conrad, and the answer", 1, TEXT, ("online", "adult phone"), "6 January", ""),
    ("2026-12-24", "Photo of page 4, the drill", 1, PHOTO, ("phone", "chat", "paper"), "27 December, 11 January", ""),
    ("2026-12-24", "Films of the drill, first three tries", 3, m(1), ("phone",), "3 and 11 January", ""),
    ("2026-12-26", "Photo of the sheet of the small screw", 1, PHOTO, ("phone", "chat", "paper"), "11 January", "cable plans are there"),
    ("2026-12-27", "Photos of pages 5 and 6", 2, PHOTO, ("phone", "chat", "paper"), "28 December, 11 January", ""),
    ("2026-12-27", "Film of the nail on the scale", 1, m(1), ("phone",), "3 January", ""),
    *[x for d, n in (("2026-12-28", "Garden one"), ("2026-12-29", "Garden two")) for x in (
        (d, f"{n}: 18 films and one practice", 19, m(1, 2), ("phone", "mac"), "the same evening, all. Then three of them, 3 January", "cable plans are there"),
        (d, f"{n}: photos of page 8 and the strip", 2, PHOTO, ("phone", "chat", "paper"), "11 January", "cable plans are there"),
        (d, f"{n}: the kilos as text", 1, TEXT, ("phone", "chat"), "29 December, 11 January", "cable plans are there"))],
    ("2026-12-30", "Photo of page 9, the scoop in salt", 1, PHOTO, ("phone", "chat", "paper"), "11 January", "dry sand in January"),
    ("2026-12-30", "One film of the scoop in salt", 1, m(1), ("phone",), "3 January, or never", "dry sand in January"),
    ("2026-12-31", "Photo of the sheet of the four drill ends", 1, PHOTO, ("phone", "chat", "paper"), "11 January", "the drill said no or only sometimes"),
    ("2027-01-02", "Films of the plastic dart: supports out, leg over the nose", 5, m(.5), ("phone",), "3 January", ""),
    ("2027-01-03", "Clips for the films: you speak, pieces in a row", 12, m(.5, 1), ("phone",), "4 and 11 January", ""),
    ("2027-01-05", "The Conrad film, finished", 1, (100, 800), ("mac", "online"), "7 January", "a parent said yes"),
    ("2027-01-07", "Photo of the page that says Conrad is handed in", 1, PHOTO, ("phone", "chat"), "only when somebody asks", "Conrad is a go"),
    ("2027-01-10", "Sand: 9 films", 9, m(1, 2), ("phone", "mac"), "three of them, 11 January", "dry sand, a car, an adult"),
    ("2027-01-10", "Sand: photos of pages 11 and 12, the kilos as text", 3, PHOTO, ("phone", "chat", "paper"), "11 January", "dry sand, a car, an adult"),
    ("2027-01-11", "The Diamond film, finished", 1, (20, 130), ("mac", "online"), "12 and 13 January", ""),
    ("2027-01-11", "Diamond: text, link, whose account, where to hand in", 1, TEXT, ("chat",), "12 and 13 January", ""),
    ("2027-01-13", "Photo of the line SUBMITTED", 1, PHOTO, ("phone", "chat"), "only when somebody asks", ""),
]
FILM = ("ilms", "Film", "film", "Clips")


def evenings(habit, until="2027-01-15"):
    """plays every evening. habit False: the half sheet as it was first: the films of a morning leave the phone when they open on the Mac, the small ones stay only on the phone, Sunday the Mac goes to the second place. True: Sunday first phone to Mac, then Mac to the second place, only then the phone is emptied.
    -> {evening: {file: places}}, days of 24 hours, the state at 21:00"""
    out = {}; d = datetime.date(2026, 12, 24); end = datetime.date.fromisoformat(until)
    with tempfile.TemporaryDirectory() as root:
        w = World(root, habit); clip = lambda n: any(k in n for k in FILM)
        while d <= end:
            day = d.isoformat()
            for e, n, _, _, places, _, _ in FILES:
                if e == day:
                    w.make(n, *places)
                    if not habit and "mac" in places and "phone" in places: w.drop("phone", n)
                    if "Diamond" in n or "Conrad film" in n: w.make(n, "mac", "second place", "adult phone", *places, *(["paper"] if "text" in n else []))
            if d.weekday() == 6:
                if habit: w.copy("phone", "mac")
                w.copy("mac", "second place")
                for _, n, *_ in FILES:
                    if habit and clip(n): w.drop("phone", n)
            out[day] = {n: w.where(n) for n in w.all}; d += datetime.timedelta(1)
    return out


def alone(ev):
    """{file: the evenings on which it was in one place only}"""
    o = {}
    for day, F in ev.items():
        for n, p in F.items():
            if len(p) < 2: o.setdefault(n, []).append(day)
    return o


def gb(names): return [sum(f[2] * f[3][i] for f in FILES if f[1] in names) / 1000 for i in (0, 1)]
def nice(day): d = datetime.date.fromisoformat(day); return f"{d:%a} {d.day} {d:%b}"
def size(n, mb): lo, hi = (n * x for x in mb); f = lambda x: f"{x / 1000:.1f} GB" if x >= 1000 else f"{x:.0f} MB"; return "under 1 MB" if hi < 1 else f"{f(lo)} to {f(hi)}"


def table(to=None):
    new, old = evenings(True), evenings(False); a, b = alone(old), alone(new); pull = [f[1] for f in FILES if "18 films" in f[1] or "9 films" in f[1]]; allgb, pullgb = gb([f[1] for f in FILES]), gb(pull); words = {"mac": "Mac", "adult phone": "adult's phone"}; w = lambda p: ", ".join(words.get(x, x) for x in p)
    span = lambda L: "none" if not L else nice(L[0]) if len(L) == 1 else f"{nice(L[0])} to {nice(L[-1])}, {len(L)} evenings"
    o = ["# Every file from 24 December to 15 January, and its two copies", "", "Made by `python3 docs/build/lost_computer.py files`. Played with invented files, 24 December 2026. Nobody has filmed anything yet: counts are the plan, sizes are CALCULATED from other people's megabytes a minute, photos are GUESSED.", "",
         "## The answer", "",
         f"- **{len(FILES)} kinds of files, {sum(f[2] for f in FILES)} files, {allgb[0]:.0f} to {allgb[1]:.0f} GB.** The films of the three pull mornings are {pullgb[0]:.0f} to {pullgb[1]:.0f} GB of it. All the rest is {allgb[0] - pullgb[0]:.0f} to {allgb[1] - pullgb[1]:.0f} GB.",
         f"- **With the first half sheet {len(a)} kinds stood in one place only, for an evening or for weeks.** The films of the first garden morning stood only on the Mac for {len(a[pull[0]])} evenings, because the phone page allowed to delete them that night. The films of the drill, the nail, the salt and the dart, and the clips where you speak, stood only on the phone: the film page says to copy every evening, but nothing reminds you.",
         f"- **Repaired in one sentence for Sunday:** first the films and photos of the week from the phone to the computer, then the copy, only then delete on the phone. Now {len(b)} kinds still stand alone, at most until the next Sunday: {'; '.join(n[0].lower() + n[1:] + ' (' + span(L) + ')' for n, L in b.items())}. One good try of the drill sent into the chat has two places the same day.",
         f"- **The phone must hold two garden mornings until that Sunday,** {gb(pull[:2])[0]:.0f} to {gb(pull[:2])[1]:.0f} GB. Too full? Copy to the second place the same evening, then delete.",
         f"- **Nobody opens again:** {sum(f[2] - 3 for f in FILES if f[1] in pull)} of the {sum(f[2] for f in FILES if f[1] in pull)} films of the pull mornings, once the strip is read and two people have checked the kilos. Also old today pages, the photos that prove a hand-in, and the salt film. Keep them until both answers are there, but when the stick is full they are the first to stay away. The kilos, the pages and three films a morning are what counts.", "",
         "## The list", "", "Places in the evening with the habit. Later: what the Sunday adds. In the last column the evenings on which the file stood in one place only, with the first half sheet.", "",
         "| Evening | File | How many | How big, all | Places that evening | Later also | Opened again | Alone before |", "|---|---|---|---|---|---|---|---|"]
    last = new[max(new)]
    for d, n, k, mb, _, again, only in FILES:
        o.append(f"| {nice(d)} | {n}{' (only if: ' + only + ')' if only else ''} | {k} | {size(k, mb)} | {w(new[d][n])} | {w([p for p in last[n] if p not in new[d][n]]) or '-'} | {again} | {span(a.get(n, []))} |")
    o += ["", "## The garden kilos stood only in the films", "",
          "The helper writes the highest kg seen on the **back of the slip**, not aloud. Each slip is used once. Its front, which the film sees, carries only the number; the back also has the letter of the piece, so the slips never go to the reader of the films. Page 8 stays empty in the garden as before. The film counts. The back is a reserve.", "",
          "**How good is a number read live?** There was no earlier number for it. CALCULATED with 20,000 invented pulls ([read_live.py](read_live.py)); the helper's eyes are GUESSED (a look every 0.4 to 0.9 seconds, 1 number in 20 kept wrong): within 5 % of the film's number in 87 of 100 pulls, within 10 % in 94. Not shifted up or down in the middle, 90 of 100 lie between 0.93 and 1.05 times. Not known: if one kind of piece has its highest pull after the 5 cm that count for the film, its live number is too high. Pulls themselves scatter by 20 to 40 %. All 12 rounds only from the backs would find a piece that holds 1.5 times the other in 76 of 100 tries, with films in 81.", "",
          "**What it costs:** about 5 seconds a pull (GUESSED), 1.5 minutes a morning, while the student wipes the piece.", "",
          "**Rules, from the team of the garden test:** the slips never go to the reader of the films. The back counts only when a film is lost and fewer than 8 rounds are whole, then for the whole round, all three pieces. Never for a jerk, a stone or a slipped cord. The word \"back\" goes into the note of each of these pulls. The helper knows the piece, the reader of the films does not: so it is the weaker number.",
          "", "**Not in the list:** the filled pages themselves (paper, never thrown away before both answers), the ticks of the today page (under What have I done, copy the code into the chat), and in the garden the back of the slips.", ""]
    open(to or os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOST_COMPUTER_FILES.md"), "w", encoding="utf-8").write("\n".join(o))


HALF = [
    ("The Mac dies", "All films, when you made room on the phone, and the hand-in film.", "Take the second place. It is at most a week old, the hand-in film is on it."),
    ("The phone falls into the sea", "The films of that morning. The kilos stand on the page. <b>In the garden they do not:</b> there they are gone too.", "Garden: half of the films are on the helper's phone. Sand: the kilos stand on the page. Dry it, photo, go on."),
    ("The chat does not answer", "The text and the notes where to hand in, if they stand only there.", "Hand in without it. The printed page has all you need. Nothing new on the last day."),
    ("No internet for a day", "Nothing. But the texts in the chat are out of reach, no page opens, and nobody can hand in from home.", "Papers count. An adult's phone as hotspot, a neighbour, the library: the film is on the adult's phone."),
]


def paper():
    from reportlab.lib.pagesizes import A5, landscape
    from reportlab.lib.styles import ParagraphStyle as St
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table
    here = os.path.dirname(os.path.abspath(__file__)); b = St("b", fontName="Helvetica", fontSize=9.3, leading=11.4); t = St("t", parent=b, fontName="Helvetica-Bold", fontSize=15, leading=19); s = St("s", parent=b, fontSize=7.4, leading=9, spaceBefore=4); P = Paragraph
    story = [P("If the computer dies, or the phone drowns", t), P("Three habits. No new tool, no account, nothing to buy.", b),
             Table([[P("<b>1</b>", b), P("<b>Sunday evening, 10 minutes: 27 December, 3 and 10 January.</b> First the films and photos of the week from the phone to the Mac. Then its whole project folder to a second place: a USB stick you have, or a parent's computer. It sleeps in another room. Open the newest film there, only then delete films on the phone. Stick too full? The numbers, the texts and the three best films of each morning.", b)],
                    [P("<b>2</b>", b), P("<b>In the garden:</b> after round 3 the helper's phone films. Garden and sand: a photo of the page before you go home. In the sand the adult's phone stays in the pocket, for 000..", b)],
                    [P("<b>3</b>", b), P("<b>The evening when the hand-in film is finished:</b> it goes to the second place and to the phone of the adult who hands in. The same evening print, or write by hand: the text, where to hand in, whose account, the link of the film, the names.", b)]],
                   colWidths=[16, 505], style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5), ("LEFTPADDING", (0, 0), (0, -1), 0)]),
             Table([[P("<b>" + x + "</b>", b) for x in ("It happens", "Lost without the habits", "With them, and what you do")]] + [[P("<b>" + a + "</b>", b), P(l, b), P(g, b)] for a, l, g in HALF], colWidths=[108, 190, 223],
                   style=[("GRID", (0, 0), (-1, -1), .5, "#888888"), ("BACKGROUND", (0, 0), (-1, 0), "#eeeeee"), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]),
             Table([[P("<b>Write it here by hand, by 11 January.</b> It stays at home, no photo of it into the chat.", b)], [P("Where to hand in: " + "_" * 40 + " Whose account: " + "_" * 21, b)], [P("Link of the film: " + "_" * 42 + " The text lies printed in: " + "_" * 14, b)]], colWidths=[521],
                   style=[("BOX", (0, 0), (-1, -1), 1, "#000000"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)], spaceBefore=6),
             P("<b>On paper anyway:</b> the thin folder, every page you wrote on, the logbook. Do not throw them away before both answers are there. Thought out and played with invented files, 24 December 2026. Nobody has lost anything yet.", s)]
    SimpleDocTemplate(here + "/LOST_COMPUTER.pdf", pagesize=landscape(A5), leftMargin=36, rightMargin=36, topMargin=20, bottomMargin=16, title="If the computer dies", invariant=1).build(story)


if __name__ == "__main__":
    if "paper" in sys.argv: sys.exit(paper())
    if "files" in sys.argv: sys.exit(table())
    for k, (t, _, _) in CASES.items():
        print(t); [print(f"   {w}: lost: {short(play(k, h)[0])}") for h, w in ((False, "papers as they were"), (True, "with the habit"))]
