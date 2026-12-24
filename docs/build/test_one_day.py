"""One day, one answer: what the folder, the phone page, the help page, the day plans, the first week's sheets and the parent's page say about the same day.

    python3 -m pytest -q docs/build/test_one_day.py        python3 docs/build/test_one_day.py   prints the table

The folder (docs/build/thin) wins. Red? The message names the paper and both values. Repair the paper, not this list, unless the folder has changed on purpose.
A place is (paper, pattern): the group of the pattern is the value. No pattern found is red too: then the sentence was changed, look at it again."""
import functools
import io
import json
import os
import re
import subprocess
import sys
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N, B = "docs/next_version/", "docs/build/"
FOLDER, DIAMOND, PHONE, HELP = B + "thin/THIN_FOLDER.pdf", B + "thin/ONLY_DIAMOND.pdf", B + "today_page/today.html", B + "fix_it/fix_it.html"
GARDEN, PLAN, SAND, PARENT = N + "test_days/GARDEN_DAY.pdf", N + "test_days/SAND_DAY_PLAN.pdf", N + "which_ground/SAND_DAY.pdf", "docs/safety/FOR_A_PARENT.md"
WEEK, SHORT, LONG = N + "faster_print/First_week.zip!", N + "which_ground/SAND_40_MINUTES.pdf", N + "which_ground/SAND_DAY.md"
FIRST, PULL, SCREW = WEEK + "00_READ_THIS_FIRST.pdf", WEEK + "sheets/Garden_pull.pdf", WEEK + "sheets/Small_screw.pdf"
SALT = N + "which_way/DOES_IT_DIG_IN.pdf"
X = r"(\d+(?:[.:]\d+)?)"
WORDS = {"an hour and a half": "1.5", "1 hour and a half": "1.5", "1.5 hours": "1.5"}

DAYS = {
    "today, print 01a: hours and minutes": [(FOLDER, r"01a, garden pieces, (\d h \d+)"), (PHONE, r"Print 01a, three garden pieces\..{0,6}?(\d h \d+)"), (HELP, r"Garden file 01a \(three pieces\): (\d h \d+)"), (FIRST, r"172 minutes \((\d h \d+)\)")],
    "26 Dec, the small red screw: hours": [(FOLDER, r"small red screw, (an hour and a half)"), (PHONE, r"how deep, how hard\?.{0,80}?(an hour and a half)"), (PARENT, r"small red screw, (1\.5 hours)"), (FIRST, r"by hand, (an hour and a half)"), (SCREW, r"for each try: about (an hour and a half)")],
    "26 Dec, the small red screw: stop, kg": [(FOLDER, rf"Small red screw {X} kg"), (PHONE, rf"Stop at {X} kg, the plastic can snap"), (HELP, rf"Never pull more than {X} kg: the plastic"), (SCREW, rf"Stop at {X} kg\. The plastic can snap")],
    "water, two evenings before the garden: litres a square metre": [(FOLDER, rf"dry ground\? {X} litres a square metre"), (PHONE, rf"{X} litres on each square metre, in three goes"), (GARDEN, rf"two evenings before: {X} litres a square metre"), (PULL, rf"two evenings before: {X} litres a square metre")],
    "water for one garden day: cans of 10 litres": [(FOLDER, rf"{X} cans of 10"), (GARDEN, rf"{X} cans of 10"), (PULL, rf"{X} cans of 10"), (PARENT, rf"\({X} cans each\)")],
    "the evening before the garden: the hole must be moist down to, cm": [(FOLDER, rf"evening before.{{0,160}}?moist down to {X} cm"), (GARDEN, rf"The evening before cut one hole.{{0,80}}?moist down to {X} cm"), (PULL, rf"The evening before cut one hole.{{0,80}}?moist down to {X} cm")],
    "28 and 29 Dec, garden: pulls a morning": [(FOLDER, rf"stays\. {X} pulls a morning"), (PHONE, rf"{X} pulls: thick stick"), (GARDEN, rf"rounds 1 to 6, {X} pulls"), (PULL, rf"rounds 1 to 6, {X} pulls"), (PARENT, rf"Garden: {X} pulls a morning")],
    "garden: stop one pull, kg": [(FOLDER, rf"or shows {X} kg"), (PHONE, rf"One pull: at {X} kg, or where"), (GARDEN, rf"One pull: at {X} kg"), (PULL, rf"One pull: at {X} kg"), (PARENT, rf"a morning up to {X} kg")],
    "garden: no new round after": [(FOLDER, rf"After {X} no new round"), (PHONE, rf"After {X} no new round"), (HELP, rf"After {X} no new round"), (GARDEN, rf"It is {X}\? Start no new round"), (PULL, rf"It is {X}\? Start no new round")],
    "garden, the evening: minutes for the films": [(FOLDER, rf"The evening, about {X} minutes"), (FOLDER, rf"one more person, {X} minutes, reads"), (GARDEN, rf"The evening, about {X} minutes"), (PARENT, rf"Evening: films, {X} minutes")],
    "garden: the answer comes after rounds": [(FOLDER, rf"answer comes after {X} rounds"), (GARDEN, rf"answer comes after {X} rounds"), (PULL, rf"answer comes after {X} rounds")],
    "30 Dec, salt: Y in line B for the big scoop": [(FOLDER, rf"{X} or more Y"), (PHONE, rf"{X} Y in line B: you are done"), (HELP, rf"{X} or more Y: print the big scoop"), (SALT, rf"B: {X} or more: print the big one, after both competitions")],
    "sand, the evening before: hours": [(FOLDER, rf"About {X} hours with packing"), (FOLDER, rf"the evening before, about {X} hours"), (SAND, rf"practise with the sticks, with packing about {X} hours"), (PARENT, rf"and {X} the evening before")],
    "sand morning: hours": [(FOLDER, rf"up there all the time, about {X} hours|there all the time, about {X} hours\. And"), (PHONE, rf"about {X} hours, start at 6:00, at 10"), (PLAN, rf"about {X} hours on morning 1"), (SAND, rf"About {X} hours \(a guess\), be there"), (PARENT, rf"there all the time, {X} hours, as the helper"), (LONG, rf"about {X} hours, no new round after")],
    "sand: no new round after": [(FOLDER, rf"No new round after {X}"), (PHONE, rf"after round 6, good or bad\. No new round after {X}"), (PLAN, rf"no new round after {X}"), (SAND, rf"no new round after {X}"), (LONG, rf"no new round after {X}")],
    "sand, the cart: the trench is deep, cm": [(FOLDER, rf"120 x 50 cm, {X} cm deep"), (PHONE, rf"One trench, {X} cm deep"), (HELP, rf"120 x 50 cm, {X} cm deep"), (PLAN, rf"120 x 50 cm, {X} cm deep"), (SAND, rf"trench of dry sand, {X} cm deep"), (SHORT, rf"120 x 50 cm, {X} cm deep")],
    "sand, the scoop: dry down to, cm": [(DIAMOND, rf"dry sand {X} cm deep"), (HELP, rf"it needs dry sand {X} cm deep"), (PLAN, rf"sand dry {X} cm deep"), (SAND, rf"Dry sand {X} cm deep")],
    "sand: a helper turns the wheels, stop, kg": [(FOLDER, rf"a helper turns the wheels {X} kg"), (PHONE, rf"Turned wheels: at {X} kg"), (HELP, rf"turned with sticks {X} kg"), (PLAN, rf"but {X} kg with turned wheels"), (SAND, rf"turned wheels {X}\b"), (SHORT, rf"turned at {X} kg")],
    "sand: cart with locked wheels, stop, kg": [(FOLDER, rf"wheels locked {X} kg"), (HELP, rf"5 kg cart {X} kg, 2 kg cart"), (PLAN, rf"cart at {X} kg, but"), (SHORT, rf"locked at {X} kg"), (DIAMOND, rf"in to the axles\. Stop at {X} kg")],
    "sand: the scoop, stop, kg": [(FOLDER, rf"Sand: scoop {X} kg"), (HELP, rf"scoop {X} kg, wheels turned"), (PLAN, rf"scoop at {X} kg"), (DIAMOND, rf"It only slides on top: 0\. Stop at {X} kg")],
    "Diamond, hand in on": [(FOLDER, rf"Wed {X} Jan Hand in Diamond"), (DIAMOND, rf"Wed {X} Jan Hand in Diamond"), (PHONE, rf"Hand in on {X} January"), (PARENT, rf"Diamond is handed in on {X} January")],
}
# the cable plans come before the first hole, also in the sand: the word of the owner is not enough
PLANS = r"[Nn]o pipe, no cable where we dig: the plans \(byda\.com\.au\) say so"
SAY = [(FOLDER, PLANS), (FOLDER, r"the owner's yes, cable plans seen"), (PLAN, PLANS), (SAND, PLANS), (SHORT, PLANS), (LONG, PLANS), (PHONE, r"the cable plans \(byda\.com\.au\) say: no pipe, no cable"), (HELP, r"the cable plans \(byda\.com\.au\) say: no pipe, no cable"), (PARENT, r"the owner's yes and the cable plans")]
NEVER = r"the owner or byda|its owner says yes and says: no pipe"


@functools.lru_cache(None)
def read(f):
    """as the student sees it, one line, without marks"""
    if "!" in f:
        z, n = f.split("!")
        with zipfile.ZipFile(os.path.join(ROOT, z)) as q:
            a = [x for x in q.namelist() if x.endswith("/" + n)]
            assert len(a) == 1, (f, a)
            t = subprocess.run(["pdftotext", "-raw", "-", "-"], input=q.read(a[0]), capture_output=True, check=True).stdout.decode()
    elif f.endswith(".pdf"):
        t = subprocess.run(["pdftotext", "-raw", os.path.join(ROOT, f), "-"], capture_output=True, text=True, check=True).stdout
    else:
        t = open(os.path.join(ROOT, f), encoding="utf-8").read()
        for i in ("data", "tree"):          # the words of the two phone pages
            m = re.search(rf'<script type="application/json" id="{i}">(.*?)</script>', t, re.S)
            if m:
                t = m[1].replace("<\\/", "</")
                break
        t = re.sub(r"</?[a-z][^>]*>", "", t).replace("**", "").replace('","', " ")
    return re.sub(r"\s+", " ", re.sub(r"(?<=[a-z])-\s*\n(?=[a-z])", "", t))


def value(f, rx, text=None):
    m = re.search(rx, read(f) if text is None else text)
    v = m and next((g for g in m.groups() if g), None)
    return v and WORDS.get(v, v)


def wrong(what, text=lambda f: None):
    P = DAYS[what]
    V = [(f, value(f, rx, text(f))) for f, rx in P]
    return [f"{what}: the folder says {V[0][1]}, {f} says {v or 'nothing (sentence changed?)'}" for f, v in V if v != V[0][1] or v is None]


@pytest.mark.parametrize("what", DAYS)
def test_every_paper_says_the_same(what):
    bad = wrong(what)
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("f,rx", SAY)
def test_cable_plans_before_the_sand(f, rx):
    assert re.search(rx, read(f)), f


def test_nobody_takes_the_owners_word_for_the_plans():
    F = {f for P in DAYS.values() for f, _ in P} | {f for f, _ in SAY} | {B + "started_late/STARTED_LATE.pdf", N + "one_scoop/TEST_SHEET.pdf", N + "winch_rescue/WINCH_RESCUE.pdf", WEEK + "sheets/Drill_test.pdf"}
    assert [f for f in sorted(F) if re.search(NEVER, read(f))] == []


@pytest.mark.parametrize("what", DAYS)
def test_another_number_in_one_paper_is_found(what):
    """each value once wrong in its last paper"""
    f, rx = DAYS[what][-1]
    m = re.search(rx, read(f)); k = next(i for i, g in enumerate(m.groups(), 1) if g); t = read(f)[:m.start(k)] + "99" + read(f)[m.end(k):] if m[k][0].isdigit() else None
    if t:
        assert len(wrong(what, lambda g: t if g == f else None)) == 1


if __name__ == "__main__":
    for w, P in DAYS.items():
        print(f"{w}: {value(*P[0])}\n    " + ", ".join(f"{os.path.basename(f)} {value(f, rx)}" for f, rx in P))
