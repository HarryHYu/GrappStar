"""What is lost when the Mac dies, the phone falls into the sea, the chat or the internet is away? Played with INVENTED files in a folder that goes away again.
    python3 docs/build/lost_computer.py            plays the four cases, with the papers as they were and with the habit
    python3 docs/build/lost_computer.py paper      LOST_COMPUTER.pdf, half a sheet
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
    def pulls(d, name, n=18):
        def morning(i0, i1, phone):
            return lambda: [w.make(f"film {name} slip {i:02d}", phone) for i in range(i0, i1 + 1)]
        at(d, 7, morning(1, 9, "phone")); at(d, 8, morning(10, n, "helper phone" if w.habit else "phone"))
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
    pulls("2027-01-10", "sand 1")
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


HALF = [
    ("The Mac dies", "All films, when you made room on the phone, and the hand-in film.", "Take the second place. It is at most a week old, the hand-in film is on it."),
    ("The phone falls into the sea", "The films of that morning. The kilos stand on the page. <b>In the garden they do not:</b> there they are gone too.", "Half of the films are on the helper's phone. Dry the page, photo, go on. Fewer whole rounds? The page says what counts."),
    ("The chat does not answer", "The text and the notes where to hand in, if they stand only there.", "Hand in without it. The printed page has all you need. Nothing new on the last day."),
    ("No internet for a day", "Nothing. But the texts in the chat are out of reach, no page opens, and nobody can hand in from home.", "Papers count. An adult's phone as hotspot, a neighbour, the library: the film is on the adult's phone."),
]


def paper():
    from reportlab.lib.pagesizes import A5, landscape
    from reportlab.lib.styles import ParagraphStyle as St
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table
    here = os.path.dirname(os.path.abspath(__file__)); b = St("b", fontName="Helvetica", fontSize=9.3, leading=11.4); t = St("t", parent=b, fontName="Helvetica-Bold", fontSize=15, leading=19); s = St("s", parent=b, fontSize=7.4, leading=9, spaceBefore=4); P = Paragraph
    story = [P("If the computer dies, or the phone drowns", t), P("Three habits. No new tool, no account, nothing to buy.", b),
             Table([[P("<b>1</b>", b), P("<b>Sunday evening, 10 minutes: 27 December, 3 and 10 January.</b> Copy the whole project folder of the Mac (films, photos, texts) to a second place: a USB stick you have, or a parent's computer. It sleeps in another room. Open the newest film there. Too full? The numbers, the texts and the three best films of each morning.", b)],
                    [P("<b>2</b>", b), P("<b>In a morning with pulls:</b> after round 3 the helper's phone films, and it takes a photo of the page before you go home. Only one phone? Bag it and send the films as soon as you are home.", b)],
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
    for k, (t, _, _) in CASES.items():
        print(t); [print(f"   {w}: lost: {short(play(k, h)[0])}") for h, w in ((False, "papers as they were"), (True, "with the habit"))]
