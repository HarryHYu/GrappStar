#!/usr/bin/env python3
"""The spoken text of both films: NARRATION.md and NARRATION.pdf.   kedge/.venv/bin/python docs/report/rough_cut/narration.py
Every start second is worked out: 140 words a minute, 0.35 s between two sentences. The script stops when a part does not fit into its picture."""
import os
import re
import sys

import rough_cut as r

H = os.path.dirname(os.path.abspath(__file__)); PACE, GAP, HEAD = 140 / 60, 0.35, 0.3
SAY = {"[day]": 3, "[what is different]": 5, "[number]": 2, "[your next test]": 3, "[your words]": 6, "[why, 5 words]": 5, "[names]": 5}      # how many words such a gap needs when it is spoken
LONG = {"1.rover_hero": "Rovers get stuck in soft ground. Nobody can push them.", "1.c_flight2": "Our idea is a small anchor on a rope.", "1.e_drills": "It drills in, a winch pulls. This is simulated.",
        "2.hand": "This is our model, the dart. It is sixteen centimetres long. It is a plain plastic test print from our own printer.",
        "2.k_glass": "This is an animation of the inside: two batteries, a small computer and four motors.",
        "2.leg": "The dart can land on its back. Then this leg turns it over. Here I move it by hand, no motor is running.",
        "2.m_glass_launcher": "This animation shows the launcher. Springs throw the dart, a winch winds in the rope.",
        "2.parts": "These parts are real, filmed on [day]. The rest is still a drawing.",
        "3.drill150": "Does the drill pull itself in? I push with only one hundred and fifty grams.", "3.drill1kg": "Now the same drill [what is different], in a fresh spot.",
        "3.t1": "With the small push: [number] millimetres. The second way: [number] millimetres.",
        "3.setup": "How much does the soil hold? We pulled [number] shapes. We wrote down our guess before the first pull.",
        "3.pull": "I pull slowly until the ground lets go. The highest number on the scale counts. I film every pull, also the bad ones. This one is from [day].",
        "3.t2": "For the long screw we calculated six point one kilos. We measured [number] kilos, on [day].",
        "3.rod": "This rod shows how hard the soil is. The kitchen scale shows the push.",
        "4.fail": "This went wrong. We expected [your words]. What happened was [your words]. We keep this film, because it teaches us the most.",
        "4.t1": "The reason is [your words]. We know it because we measured [number] on [day].",
        "5.next_ways": "These are three ideas for the next version. They are only drawings.", "5.next": "The next test is on [day]. The ground decides, not the computer.",
        "6.print": "We set the goals and made the choices. We printed the parts and put them together.", "6.measure": "We did the tests in the garden. Every number on the form is from us.",
        "6.t1": "An AI tool made most of the drawings, programs and sums. We found mistakes in its work: [your words].",
        "6.talk": "What does not work yet: nothing has been fired. No rover has been pulled free. The whole dart was never tested in soil.",
        "6.t2": "This was GrappStar. Next: [your next test].",
        "3.table": "A small scoop in a tin of salt. We pour salt into the cup until the scoop gives way.",
        "3.x_small": "It took [number] grams. We calculated one hundred and sixty.",
        "3.locked": "This cart is stuck in dry sand. Its wheels are locked. We pull slowly.", "3.free": "The same cart, just as deep. Now the wheels can turn.",
        "3.x_locked": "Locked, it took [number] kilos. Free, it took [number] kilos.", "3.scoop": "This scoop is one idea for the next anchor. Watch if it digs in.",
        "5.what_works": "This map is for dry sand: what works for which rover. It is calculated, not tested."}
LONG["1.g_home3"] = LONG["1.rover_hero"]
SHORT = {"1.rover_hero": "Rovers get stuck. Nobody can push them.", "1.g_home3": "Rovers get stuck. Nobody can push them.", "1.hand": "This is an anchor for stuck rovers.", "1.t1": "A rover is stuck. Who pulls it?",
         "1.c_flight2": "GrappStar throws an anchor on a rope.", "1.e_drills": "It drills in, a winch pulls. This is simulated.", "2.hand": "This is our model, for rovers where nobody can go.", "2.leg": "This leg turns it over. Here I move it by hand.",
         "3.drill150": "Does the drill pull itself in? I push with only one hundred and fifty grams.", "3.pull": "How much does the soil hold? I pull until it lets go.",
         "3.t1": "It held [number] kilos, [day].", "4.fail": "This failed: [why, 5 words].", "5.t1": "Nothing fired yet. Next: [your next test].", "6.t1": "We print and test, an AI tool calculated.", "6.names": "We are [names]."}


def count(t):
    n = 0
    for g, k in SAY.items(): n += k * t.count(g); t = t.replace(g, " ")
    assert "[" not in t, t
    return n + len([w for w in t.split() if re.search(r"\w", w)])


def plan(cut, words, ids=None):
    """-> rows (second, seconds, sentence, what is seen); stops when a part is too long"""
    out, t, i = [], 0.0, 0; ids = ids or r.sid(cut)
    for title, p in cut:
        for s in p:
            if ids[i] in words:
                at = t + HEAD; seen = dict(card=lambda: "your shot " + chr(65 + [*r.SHOT, *r.EXTRA].index(s[1])), film=lambda: "computer animation", picture=lambda: "computer picture", text=lambda: "text on the screen")[s[0]]()
                for q in re.split(r"(?<=[.?!]) ", words[ids[i]]): d = count(q) / PACE; out.append((at, d, q, seen, title)); at += d + GAP
                assert at - GAP <= t + r.dur(s) + 0.01, (words[ids[i]], f"needs {at - GAP - t:.1f} s, has {r.dur(s)} s")
            else: assert ids[i].endswith(".title"), ("a picture without words", ids[i])
            t += r.dur(s); i += 1
    return out


def clock(a): return f"{int(a // 60)}:{a % 60:04.1f}"


def say(cut, nm, ids=None):
    """the spoken text for exactly this film, as plain text"""
    return "The student rewrites this in their own words. Start each sentence at its second.\n\n" + "\n".join(f"{clock(a)}  {q}" for a, _, q, _, _ in plan(cut, LONG if nm == "long" else SHORT, ids)) + "\n"


def main():
    md = ["# What you say in the two films", "", "**The student rewrites this in their own words.** The competitions want the student's own work. This text only shows what fits and what may be said.", "",
          "Speak slowly, about 140 words a minute. Start each sentence at its second. A gap like [day] gets a number or a day from your own form. No number yet? Leave the sentence out.", "",
          "**The last words are yours.** Ask yourself: What do we not know yet? Which test answers it, and what will we see if we are wrong? Only a test you really plan. Your door (YES, HALF or NO) names it: a drill that did not bite is not followed by \"the whole anchor in soil\".", "",
          "**What is true behind your door.** YES: \"One drill, turned by hand, went in __ of 10 times.\" Not: \"The anchor works.\" HALF: \"It went in here, __ of __ times, and not there, __ of __.\" Always both. Not: \"It goes in\", not: \"It does not go in.\" NO: \"It did not go in, 0 of __ times.\" Not: \"We changed it.\"", "",
          "These seconds are for the rough films. With your clips in it a film can get longer: then take the seconds from SAY_long.txt and SAY_short.txt, they come with every new film.", "",
          "**Only what is proved:** \"calculated\" for a sum, \"simulated\" or \"animation\" for a computer film, \"filmed on [day]\" for your own shot. Is one of these sentences no longer true on the day? Change it: nothing has been fired, no rover was pulled free, the whole dart was never tested in soil.", ""]
    for name, cut, words in (("The long film, {}", r.long_cut(), LONG), ("The short film, {}", r.short_cut(), SHORT)):
        rows = plan(cut, words); total = sum(r.dur(s) for _, p in cut for s in p); n = sum(count(q[2]) for q in rows); name = name.format(f"{total // 60}:{total % 60:02d}"); md += [f"## {name}", "", f"{n} words, {sum(q[1] for q in rows):.0f} of {total} seconds are spoken.", "", "| Start | What you say | What is seen |", "|---|---|---|"]
        md += [f"| {clock(a)} | {q} | {seen} |" for a, _, q, seen, _ in rows] + [""]; print(name, n, "words fit")
    for c in (r.long_cut(r.EXTRA), *map(r.short_cut, r.OPENING)): plan(c, LONG if len(c) and c[0][1][0][2] == 5 else SHORT)      # every other film we can build fits too
    t = "\n".join(md); assert "\u2014" not in t; open(H + "/NARRATION.md", "w", encoding="utf-8").write(t)
    sys.dont_write_bytecode = True; sys.path.insert(0, r.R + "/testkit/sled/cad"); os.environ["SLED_FS"] = "9.6"; import make_pdf as M
    from pypdf import PdfReader
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table
    M.fonts(); W = M.A4[0] - 24 * M.mm; st = []
    for part in re.split(r"\n(?=## )", t):
        h, *b = part.split("\n"); big = h.startswith("# "); st.append(Paragraph(M.inline(h.lstrip("# ")), M.style("h", fontName="Sans-Bold", fontSize=15 if big else 12, leading=18 if big else 15, spaceBefore=6, spaceAfter=3, keepWithNext=1))); q = M.blocks(b, W)
        for x in q:
            if isinstance(x, Table): x._argW = x._colWidths = [44, W - 44 - 120, 120]; x.splitByRow = x.repeatRows = 1
        st += q
    out = H + "/NARRATION.pdf"; SimpleDocTemplate(out, pagesize=M.A4, leftMargin=12 * M.mm, rightMargin=12 * M.mm, topMargin=9 * M.mm, bottomMargin=9 * M.mm, title="What you say", author="", invariant=1).build(st); print("NARRATION.pdf", len(PdfReader(out).pages), "pages")


if __name__ == "__main__": main()
