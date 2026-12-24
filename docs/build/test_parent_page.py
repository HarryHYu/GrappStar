#!/usr/bin/env python3
"""Does the page for a parent (docs/safety/FOR_A_PARENT.md) still follow the safety papers? Two checks.
1. Numbers and days that stand in both places are the same.
2. The sentences about adults, kilos, police, batteries and "never" in the safety papers are the ones the page was last read against (docs/safety/parent_page.json).

Red? It names the paper and the sentence. Read the parent page against it, change the page if it must follow (one page, 3 minutes), then say so:
    python3 docs/build/test_parent_page.py --read-again
Never run that line without reading: it only writes down that somebody has read."""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
PAGE, SEEN = "docs/safety/FOR_A_PARENT.md", "docs/safety/parent_page.json"
S, T = "docs/safety/", "docs/next_version/test_days/"
WORDS = r"\badults?\b|\bparents?\b|\bpolice\b|\balone\b|\bawake\b|\bnever\b|\b000\b|\bunder 18\b"
# paper -> what in it touches a parent
PAPERS = {S + "SAFE_THIS_WEEK.md": r".", S + "SMALL_TESTS_CARD.md": WORDS + r"|\*\*[\d.]+ kg", S + "BATTERY_CARD.md": WORDS, S + "EMERGENCY_CARD.md": r"\badult|\bparent|swells",
          S + "EVERY_BATTERY_MOMENT.md": r"\badult|\bparent|\broom\b", "docs/report/FILMING_PLAN_2.md": r"\badult|\bparent|\bpolice\b|hand-in \d",
          T + "GARDEN_DAY.md": r"\badult|Start at|\b15 kg", T + "SAND_DAY_PLAN.md": r"\badult|start at|\b15 kg"}
# what, paper, words with the number, words with the number on the parent page
SAME = [("the highest pull, kg", S + "SMALL_TESTS_CARD.md", r"both big screws, plate, ploughs \| (\d+) kg", r"up to (\d+) kg"),
        ("an adult is there from, kg", S + "SMALL_TESTS_CARD.md", r"An adult is there for pulls over (\d+) kg", r"No pull over (\d+) kg without an adult"),
        ("garden starts at", T + "GARDEN_DAY.md", r"Start at (\d+:\d\d)", r"from (\d+:\d\d) \| Garden"), ("sand starts at", T + "SAND_DAY_PLAN.md", r"start at (\d+:\d\d)", r"from (\d+:\d\d) \| Sand"),
        ("pulls on a garden morning", T + "GARDEN_DAY.md", r"Day one: rounds 1 to 6, (\d+) pulls", r"Garden: (\d+) pulls"), ("pulls on the first sand morning", T + "SAND_DAY_PLAN.md", r"locked as first and last pull, (\d+) pulls", r"a stuck cart, (\d+) pulls"),
        ("big prints start at", S + "SAFE_THIS_WEEK.md", r"Big plates start at (\d+)", r"Big prints start at (\d+)"), ("the drill test goes down, cm", S + "SAFE_THIS_WEEK.md", r"The drill test \((\d+) cm\)", r"turned (\d+) cm deep"),
        ("Conrad ends", "docs/report/FILMING_PLAN_2.md", r"Conrad, hand-in (\d+) January", r"pay on (\d+) January", 1), ("Diamond ends", "docs/report/FILMING_PLAN_2.md", r"Diamond, written round, (\d+) January", r"Diamond[^.|]*? on (\d+) January", 2)]
NEVER = [r"no spring and no shot\. Later only if the police have allowed it in writing", r"at home and awake until it ends", r"only with you in the room", r"call 000", r"byda\.com\.au"]


def text(f):
    t = re.sub(r"<!--.*?-->", " ", open(os.path.join(ROOT, f), encoding="utf-8").read(), flags=re.S)
    return re.sub(r"[ \t]+", " ", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t).replace("**", "").replace("*", ""))


def sentences(f, about):
    """The pieces of a paper that touch a parent: whole table rows, else single sentences."""
    out = []
    for line in text(f).splitlines():
        for s in [line] if line.startswith("|") else re.split(r"(?<=[.!?:]) ", line):
            s = re.sub(r"\s+", " ", re.sub(r"^[-#\d.! ]*(\[ \])?", "", s)).strip(" |")
            raw = s if about != "." else s if re.search(r"[a-z]", s) else ""
            if raw and "phone number of an adult" not in raw and re.search(about.replace(r"\*\*", ""), raw, re.I):
                out.append(raw)
    return sorted(set(out))


def test_the_same_numbers_and_days():
    page = text(PAGE)
    for what, f, there, here, *early in SAME:
        a, b = re.search(there, text(f), re.I), re.search(here, page, re.I)
        assert a, f"{what}: {f} does not say it any more ({there})"
        assert b, f"{what}: the parent page does not say it any more ({here})"
        if early:                                            # handed in one or two days before the end
            assert int(b[1]) == int(a[1]) - early[0], f"{what}: {f} says {a[1]}, the parent page hands in on {b[1]}"
        else:
            assert a[1] == b[1], f"{what}: {f} says {a[1]}, the parent page says {b[1]}"
    for w in NEVER:
        assert re.search(w, page, re.I), f"the parent page does not say it any more: {w}"


def test_the_page_was_read_against_the_newest_safety_papers():
    seen, bad = json.load(open(os.path.join(ROOT, SEEN), encoding="utf-8")), []
    for f, about in PAPERS.items():
        new, old = sentences(f, about), seen.get(f, [])
        assert new, f"{f}: nothing for a parent found"
        bad += [f"{f}\n   NEW:  {s}" for s in new if s not in old] + [f"{f}\n   GONE: {s}" for s in old if s not in new]
    assert not bad, f"a safety paper has changed. Read {PAGE} against it, then: python3 docs/build/test_parent_page.py --read-again\n" + "\n".join(bad)


if __name__ == "__main__":
    if sys.argv[1:] != ["--read-again"]:
        sys.exit(__doc__)
    test_the_same_numbers_and_days()
    json.dump({f: sentences(f, a) for f, a in PAPERS.items()}, open(os.path.join(ROOT, SEEN), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("written:", SEEN)
