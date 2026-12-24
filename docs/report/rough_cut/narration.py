#!/usr/bin/env python3
"""What may be said in both films, as facts and questions: NARRATION.md and NARRATION.pdf.   kedge/.venv/bin/python docs/report/rough_cut/narration.py
Every start second and the room for words are worked out: 140 words a minute. No finished sentences: the students say it in their own words."""
import os
import re
import sys

import rough_cut as r

H = os.path.dirname(os.path.abspath(__file__)); PACE, GAP, HEAD = 140 / 60, 0.35, 0.3
# For every picture: what is true, with how we know it, and one question. NO finished sentence to read aloud: the competitions want the student's own words.
LONG = {"1.rover_hero": ("25 public reports of stuck robots read: 3 in loose soil, 9 on hard things, 5 in mud. The picture is made by the computer.", "What is the problem, and for whom?"),
        "1.c_flight2": ("The idea: a small anchor on a rope. The flight is calculated, nothing was thrown.", "What is the idea, in one breath?"),
        "1.e_drills2": ("How it should drill in. Calculated. By the sums the drills mostly stop near the top in settled soil.", "How do you tell people that this is not filmed?"),
        "2.hand": ("Printed: the dart, 16 cm long, a plain plastic test print.", "What is it, and what is it for?"),
        "2.k_glass": ("Drawn: two batteries, a small computer, four motors. They are not in the plastic dart.", "What should go inside, and why?"),
        "2.leg": ("It may land on its back. The leg should turn it over. In the clip a hand moves it, no motor runs.", "What does your hand show here, and what not?"),
        "2.m_glass_launcher": ("Drawn: springs should throw the dart, a winch should wind in the rope. Nothing was fired.", "How should it work?"),
        "2.parts": ("Printed so far: the dart and these test pieces, filmed on [day]. The launcher is a drawing.", "Which piece is it, and what will it tell you?"),
        "3.drill150": ("Push: 150 g. By the sums the dart itself has only 26 g, about 50 g with its leg out in front.", "What do you want to know here?"),
        "3.drill1kg": ("The same drill in a fresh spot. Changed: [what is different].", "What did you change, and why?"),
        "3.t1": ("Measured on [day]: [number] mm with the small push, [number] mm the second way.", "What does the difference tell you?"),
        "3.setup": ("Shapes pulled: [number]. The guess was written down before the first pull.", "Why write the guess first?"),
        "3.pull": ("Pulled slowly until the ground lets go. The highest number on the scale counts, bad pulls too. Filmed on [day].", "How do you measure what the soil holds?"),
        "3.t2": ("Long screw. Guess, calculated: 6.1 kg, from 1.1 to 11. Measured: [number] kg, on [day].", "How far was the guess off?"),
        "3.rod": ("Rod and kitchen scale show how hard the soil is. They do not show what an anchor holds.", "Why does the hardness matter?"),
        "4.fail": ("Your own case: what you expected, what happened, on [day].", "What surprised you?"),
        "4.t1": ("A reason needs a measured number: [number], on [day]. No number? Then it is only what you think.", "Why did it go wrong, and how do you know?"),
        "5.next_ways": ("Three drawings for the next version. None of them is built.", "Which one would you try, and why?"),
        "5.what_works": ("A map for dry sand, which help for which rover. Calculated, not tested.", "What does the map say about your idea?"),
        "5.next": ("The next test, on [day]. Only one you really plan.", "Which question does it answer?"),
        "6.print": ("By hand: printing, cleaning and fitting the parts. Goals and choices came from the student.", "Who of you did what?"),
        "6.measure": ("Every number on the form comes from a pull or a try on film.", "How can others check your numbers?"),
        "6.t1": ("An AI tool made most of the drawings, programs and sums. Mistakes found in its work: [your words].", "Where did you not believe the tool, and who was right?"),
        "6.talk": ("Nothing fired. No rover pulled free. The whole dart not tested in soil.", "What does not work yet, and what do you not know?"),
        "6.t2": ("Name of the project: GrappStar. Next: [your next test].", "What should people remember?"),
        "3.table": ("A small scoop in a tin of salt, pulled by a cup of 50 g.", "When does a try count as a yes?"),
        "3.x_small": ("Held in [number] of 10 tries. Guess before: 6 of 10.", "Was the guess good?"),
        "3.locked": ("A cart of 5 kg, sunk in dry sand, wheels locked.", "What is like a real stuck rover here, and what not?"),
        "3.free": ("The same cart, just as deep, wheels free.", "What do you change, and what stays the same?"),
        "3.x_locked": ("Highest pull, measured on [day]: locked [number] kg, free [number] kg.", "What does that mean for a stuck rover?"),
        "3.scoop": ("One idea for the next anchor. If it digs in is what the clip shows.", "What do you look at first?")}
LONG["1.g_home3"] = LONG["1.rover_hero"]
SHORT = {k: LONG[k] for k in ("1.c_flight2", "1.e_drills2", "2.hand", "2.leg", "3.drill150", "3.pull", "4.fail")}
SHORT.update({"1.rover_hero": ("A computer picture, this rover is not really stuck.", "What is the problem?"), "1.g_home3": ("A computer film, no rover is stuck in it.", "What is the problem?"),
              "1.hand": ("Printed: a plastic model of the anchor.", "What is it for?"), "1.t1": ("Your question to the people who watch.", "Who should help a stuck rover?"),
              "3.t1": ("Measured: [number] kg, on [day].", "What did you measure?"), "5.t1": ("Nothing fired yet. Next: [your next test].", "What comes next?"),
              "6.t1": ("Printed and tested by hand. Drawn and calculated with an AI tool.", "Who did what?"), "6.names": ("[names], as on the card.", "Who are you?")})
READY = re.compile(r"\b(?:I|[Ww]e|[Oo]ur|[Mm]y) ")                # a sentence that somebody could simply read aloud


def plan(cut, words, ids=None):
    """-> rows (second, seconds, what is true, the question, room for so many words, what is seen); stops when a picture has no facts or when a finished sentence comes back"""
    out, t, i = [], 0.0, 0; ids = ids or r.sid(cut)
    for title, p in cut:
        for s in p:
            if ids[i] in words:
                seen = dict(card=lambda: "your shot " + chr(65 + [*r.SHOT, *r.EXTRA].index(s[1])), film=lambda: "computer animation", picture=lambda: "computer picture", text=lambda: "text on the screen")[s[0]]()
                fact, ask = words[ids[i]]; assert not READY.search(fact + ask), ("facts only, no sentence to read aloud", fact, ask); assert ask.endswith("?"), ask
                out.append((t + HEAD, r.dur(s) - HEAD - GAP, fact, ask, int((r.dur(s) - HEAD - GAP) * PACE), seen))
            else: assert ids[i].endswith(".title"), ("a picture without facts", ids[i])
            t += r.dur(s); i += 1
    return out


def clock(a): return f"{int(a // 60)}:{a % 60:04.1f}"


def say(cut, nm, ids=None):
    """facts and questions for exactly this film, as plain text"""
    return "Facts and questions, no text to read aloud. Answer each question in your own words.\n\n" + "\n".join(f"{clock(a)}  room for {n} words, {seen}\n        true: {f}\n        {q}" for a, _, f, q, n, seen in plan(cut, LONG if nm == "long" else SHORT, ids)) + "\n"


def main():
    md = ["# What you say in the two films", "", "**Here are facts and questions, no text to read aloud.** The competitions want the student's own work. Read a line, put the paper away, answer the question in your own words.", "",
          "Speak slowly, about 140 words a minute. \"Room\" is how many words fit. Fewer is better. A gap like [day] gets a number or a day from your own form. No number yet? Leave that part out.", "",
          "**The last words are yours.** Ask yourself: What do we not know yet? Which test answers it, and what will we see if we are wrong? Only a test you really plan. A drill that did not bite is not followed by a test of the whole anchor in soil.", "",
          "**What is true after the drill test.** YES: one drill, turned by hand, went in so many of 10 times. It does not mean that the anchor works. HALF: say both grounds and both counts, never only the good one. NO: say the count, 0 of so many. \"Changed\" only when it is changed.", "",
          "These seconds are for the rough films. With your clips in it a film can get longer: then take SAY_long.txt and SAY_short.txt, they come with every new film.", "",
          "**Say how each thing is known:** calculated, drawn, printed, or measured on [day]. A computer film was not filmed. Nothing has been fired, no rover was pulled free, the whole dart was never tested in soil. Is one of these no longer true on the day? Then change it.", ""]
    for name, cut, words in (("The long film, {}", r.long_cut(), LONG), ("The short film, {}", r.short_cut(), SHORT)):
        rows = plan(cut, words); total = sum(r.dur(s) for _, p in cut for s in p); name = name.format(f"{total // 60}:{total % 60:02d}"); md += [f"## {name}", "", "| Start | Room | What is true | The question for you | What is seen |", "|---|---|---|---|---|"]
        md += [f"| {clock(a)} | {n} words | {f} | {q} | {seen} |" for a, _, f, q, n, seen in rows] + [""]; print(name, len(rows), "parts")
    for c in (r.long_cut(r.EXTRA), *map(r.short_cut, r.OPENING)): plan(c, LONG if len(c) and c[0][1][0][2] == 5 else SHORT)      # every other film we can build has its facts too
    t = "\n".join(md); assert "\u2014" not in t; open(H + "/NARRATION.md", "w", encoding="utf-8").write(t)
    sys.dont_write_bytecode = True; sys.path.insert(0, r.R + "/testkit/sled/cad"); os.environ["SLED_FS"] = "9.6"; import make_pdf as M
    from pypdf import PdfReader
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table
    M.fonts(); W = M.A4[0] - 24 * M.mm; st = []
    for part in re.split(r"\n(?=## )", t):
        h, *b = part.split("\n"); big = h.startswith("# "); st.append(Paragraph(M.inline(h.lstrip("# ")), M.style("h", fontName="Sans-Bold", fontSize=15 if big else 12, leading=18 if big else 15, spaceBefore=6, spaceAfter=3, keepWithNext=0))); q = M.blocks(b, W)
        for x in q:
            if isinstance(x, Table): x._argW = x._colWidths = [40, 48, W - 40 - 48 - 150 - 90, 150, 90]; x.splitByRow = x.repeatRows = 1
        st += q
    out = H + "/NARRATION.pdf"; SimpleDocTemplate(out, pagesize=M.A4, leftMargin=12 * M.mm, rightMargin=12 * M.mm, topMargin=9 * M.mm, bottomMargin=9 * M.mm, title="What you say", author="", invariant=1).build(st); print("NARRATION.pdf", len(PdfReader(out).pages), "pages")


if __name__ == "__main__": main()
