"""Writes ANSWERS.md (how to answer, danger, the list of all lines) and the files of the lines from rows.py. A new line in rows.py finds its file by itself: by its name, else by its group.   python3 make.py      Stops when a paper no longer says a quoted sentence, a file is gone or a prediction line does not exist."""
import csv, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path[:0] = [H, os.path.join(H, "../fix_it")]
import rows
SOIL = ("dry_sand", "damp_sand", "dug_bed", "settled_soil", "firm_lawn")
def faults(L=None):
    import build
    P = {r["id"]: r for r in csv.DictReader(open(R + "/docs/report/predictions/predictions.csv", encoding="utf-8"))}; old = {r["replaces"] for r in P.values()}; bad = []
    for r in L or rows.ROWS:
        for q in r["src"]:
            Q = q[1] if q[0] == "ANY" else [q]
            for p, _ in Q: build.F[p] = p
            if not any(os.path.exists(f"{R}/{p}") and build.find(p, w) for p, w in Q): bad.append(f"{r['id']}: {Q[0][0]} does not say: {Q[0][1]}")
        bad += [f"{r['id']}: no file {f}" for f in r["files"] if not os.path.exists(f"{R}/{f}")]
        for i in r["fills"]:
            for x in ([i.replace("{g}", g) for g in SOIL] if "{g}" in i else [i]):
                if x not in P: bad.append(f"{r['id']}: no prediction {x}")
                elif x in old: bad.append(f"{r['id']}: prediction {x} was replaced by a newer line")
        if len(r["say"]) != 3 or not r["not_"]: bad.append(r["id"] + ": three ways to say it, and what it does not mean")
    return bad
HEAD = """# The student writes: what now?

**For the assistant in the chat, not for the student.** Made by `make.py` from `rows.py`, never change it by hand. **This page is enough to begin: how to answer, danger, and the list of all lines at the end. Find the line in the list, open only its file, in this folder. Nothing fits: rules 3 and 6.** On 24 December 2026 nothing had been measured. What is measured since then stands in FACTS.md, folder docs/report/measured. No such file: nothing.

## How to answer

1. **Danger first.** Battery, smoke, blood, a foot, a cut cable: only that answer, nothing else, no test talk.
2. **At most three short lines, 45 words in all.** Only the three lines that a program prints for the student may be longer. Line 1 answers what was asked. Line 2 is the next step. Line 3 is the question. The papers explain the rest.
3. **One question mark at most.** Two things open? Ask the first one of rule 9, the other one next time. Nothing open: no question.
4. **Never say a number the student did not say,** and never choose between two readings (14 or 19: ask). Never change pounds, ounces or newtons yourself: ask for the letters. The command changes lb and N; ounces: the kitchen scale must be switched to g. Never work out a middle or a ratio for them.
5. **A verdict comes only from the command,** when the form is complete. Before that say only what is missing, not "it looks good", not "that is a no". A door (YES, HALF, NO) too.
6. **You do not know it? Say so.** What was done, what a letter says, the weather, the rules of a competition: ask or look, do not guess.
7. **"Not decided" is not "no".** We expected many of the bad results. No blame.
8. **A number in a grumble is a number.** Keep it, every time, also half known: `python3 scripts/after_a_test.py --said "garden, middle stick, scale showed 3.4, letters not known" --day 2026-12-28`, commit the file it names (docs/report/measured/SAID.md), push. Test, words, what is open. No swearing, no names. It is no result. Tell them in line 1: "Got it, 3.4." Somebody is hurt or in danger: keep it silently, answer only the danger.
9. **Which question first?** What piece or test is it. Then the letters on the scale (once a day). Then the push. Then the ground. Then the photo of the page.
10. **The sentences for the competition are the student's.** Give facts and questions, no text.

## Which command

| What came | Do |
|---|---|
| Photo of a form, or numbers typed into the chat | `docs/build/WHEN_A_PHOTO_COMES.md`. `python3 scripts/after_a_test.py --empty NAME > TYPED` (drill, drill_again, drill_watered, drops, garden, garden_two, salt, sand, scoop_morning, small_screw, motor), fill in only what was said, `--look TYPED`, ask, then without `--look` |
| A film, a photo nobody can read, two words, or "do i have to" | no command. The lines first_... in talk.md |
| A file or the whole copied text of the phone page | save it as it is, `python3 scripts/after_a_test.py FILE` |
| A few loose numbers in a sentence | `--said`, see rule 8. Then one question, later the photo of the form. Every try of a page is in the message? Then it counts as typed numbers |
| Another day than today | `--day 2026-12-28`. Another ground: `--ground "settled soil"` |
| The program says STOP | read its line to the student in plain words. `--replace` only when they say that the new number is the right one. `--undo` takes the last run back |

## The days (Sydney time)

- **24 Dec** cable plans asked for, mail to the Conrad organiser, print 01a, the drill with an adult. **25** free, only a print or the drill if they want. **26** small red screw. **27** drill again, door. **28, 29** garden. **30** ten drops. **2 Jan** dart. **3 to 5 Jan** film. **10 Jan** sand. A day lost: page 1 of the thin folder.
- **Conrad:** 6 Jan 18:00 go or no go, hand in 7 Jan, ends 8 Jan 16:59. **Diamond:** hand in 13 Jan, ends **15 Jan 09:00 in the morning.** Handed in = the page says submitted, with a screenshot.
- **Little time?** First the drill (page 4), then one garden morning after the other. For Conrad our own list asks for two real tests. `docs/report/after_the_drill_test/LESS.md` says what may be said with less.
- **Doors, all in ordinary ground:** YES = 150 g, at least 2 of 3 leaning and 2 of 3 flat, and 1 cm deeper than the wrong way. NO = every try with 1 kg under 1 cm there and in a dug bed, one of them moist. All else HALF. An empty line: no door.
"""
# file: what it is about, the names that go there, the groups that go there when the name says nothing. The first that fits wins
FILES = {
    "danger": ("danger, stands in ANSWERS.md in full", r"danger_", r"Danger"),
    "later": ("not before the police have answered and both competitions are in: keys, winch", r"keys_|winch_|rescue|crank_", r"(?i)winch|launcher|shots?\b"),
    "wires": ("motors, batteries, solder, the electronics evenings", r"ee_|leg_|no_power|fumes|motor_photos", r"Electronics|leg motor"),
    "numbers": ("numbers, units, films, forms, STOP", r"units|half_text|stop_line|wrong_day|films|first_film|kilos_seen|no_proof|scale$|mixed_|page_lost", r"$^"),
    "sand_salt": ("sand mornings, helper, cart, scoop, salt", r"sand_|salt_|drops_|wheels_|sticks_|sent_away|cart_", r"Sand"),
    "garden": ("garden pulls, digging, heat, adults, cord", r"garden_|ground_|cord_|nearly_|no_plans|alone_|adult_|piece_broke|just_tell", r"Before a test"),
    "drill_screw": ("drill by hand, doors, drill ends, nail, small red screw", r"drill_|screw_|ends_|rod$|page6|push_|no_push|pull_there|first_page4", r"one drill|red screw"),
    "prints_dart": ("printer, slicer, pieces, inserts, the plastic dart", r"print|slicer|piece_|head_|roll_|insert_|dart_|which_p|later_p", r"prints|plastic dart"),
    "talk": ("what next, dates, competitions, parents, police, film, words", r"police|conrad|hand_in|film_|own_words", r""),
}
def file_of(r): return next(n for n, (_, i, _g) in FILES.items() if i and re.match(i, r["id"])) if any(i and re.match(i, r["id"]) for _, i, _g in FILES.values()) else next(n for n, (_, _i, g) in FILES.items() if g == "" or re.search(g, r["group"]))
COLS = ["| May say | Means | Ask back | Next, and what to send | Do NOT |", "|---|---|---|---|---|"]
def line(r):
    f = lambda s: (s or "").replace("|", "/").replace("\n", " ")
    return "| " + " | ".join([f"**{r['id']}** " + " / ".join(f(s) for s in r["say"]), f(r["means"]), f(r["ask"]) or "nothing", f(r["nxt"]) + " " + ", ".join(f"`{os.path.basename(x)}`" for x in r["files"]), f(r["not_"])]) + " |"
def index(n): return [f"**[{k}.md]({k}.md)**, {what}: " + "; ".join(f"**{r['id']}** " + " ".join(re.sub(r"[,;!?:\"]|\.(?!\d)", "", r["say"][0]).split()[:n]) for r in rows.ROWS if file_of(r) == k) + "." for k, (what, _, _g) in FILES.items() if k != "danger" and any(file_of(r) == k for r in rows.ROWS)]
def pages():
    """{name: text}. The list stays under 6 kB: with more lines each gets fewer words"""
    n = next((n for n in (6, 5, 4, 3, 2) if len("\n\n".join(index(n))) <= 6000), 1); o = {}
    for k, (what, _, _g) in FILES.items():
        L = [r for r in rows.ROWS if file_of(r) == k]; g = None
        if k == "danger": o["ANSWERS.md"] = "\n".join([HEAD.rstrip(), "", "## Danger first", ""] + COLS + [line(r) for r in L] + ["", "## The list of all lines", "", "Name, then how the student may begin. The names help too: two may fit, then open both. `python3 docs/build/answers/answers.py \"drill did not go in\"` prints the three lines that fit best, whole. One of them really fits: enough. None does, or the message holds two things: open the file. Not all files, one.", "", "\n\n".join(index(n))]) + "\n"; continue
        if not L: continue
        t = [f"# {what[0].upper()}{what[1:]}", "", "Made by `make.py` from `rows.py`. First the page [ANSWERS.md](ANSWERS.md): how to answer, danger, the days."]
        for r in L:
            if r["group"] != g: g = r["group"]; t += ["", f"## {g}", ""] + COLS
            t.append(line(r))
        o[k + ".md"] = "\n".join(t) + "\n"
    return o
def text(): return "\n".join(pages().values())
if __name__ == "__main__":
    b = faults()
    if b: raise SystemExit("\n".join(b))
    P = pages(); [open(f"{H}/{n}", "w", encoding="utf-8").write(x) for n, x in P.items()]; [os.remove(f"{H}/{k}.md") for k in FILES if k + ".md" not in P and os.path.exists(f"{H}/{k}.md")]
    print(", ".join(f"{n} {len(x.encode()) / 1000:.1f} kB" for n, x in P.items())); print(f"{len(rows.ROWS)} results, {sum(len(r['src']) for r in rows.ROWS)} quotes, {len({i for r in rows.ROWS for i in r['fills']})} prediction lines")
