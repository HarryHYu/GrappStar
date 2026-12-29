#!/usr/bin/env python3
"""The numbers of the machine, each read from the ONE file it comes from. The numbers of the soil and sand tests stand in TEST_NUMBERS.md, not here.

    python3 docs/build/machine_numbers.py          writes docs/NUMBERS.md, then lists every paper that still says an old number
    python3 docs/build/machine_numbers.py old      only the list

A number has changed in its file? This program stops and says which. Change it in NUMBERS, put the old value into OLD, run it again, and send each owner the lines."""
import os
import re
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = "docs/NUMBERS.md"
C, G, M, L = "calculated", "guessed", "measured by others", "set by us"
RANGE, FIT, SOIL, HOLD, SUMS = "base/out/d51/physics/RANGE_NOTE.md", "docs/rover/ROVER_FIT.md", "kedge/soil/SOIL_CHECK.md", "docs/next_version/drill_bite/hold_there/HOLD_THERE.md", "docs/review/second_sums.md"
D = "23 Dec 2026"

# what | how it stands in the papers | kind | the file | how it stands there | since
NUMBERS = [
    ("Dart, weight", "255 g (round 11: 258 g)", C, "kedge/out37/mass_props.json", r'"folded": \{\s*"mass_g": 255\.1', D),
    ("Dart, length", "160 mm", C, "kedge/V37_PROGRESS.md", r"TPU nose, 160 long", "20 Dec 2026"),
    ("Launcher with its motor", "about 6 kg (5.6 to 6.5)", C + ", the motor's weight is guessed", FIT, r"empty, or reeling \| 6\.04 [\s\S]*5\.6 to 6\.5 kg", D),
    ("Launcher's motor, weight", "1.28 kg, from a shop list", G, FIT, r"motor 1\.28 kg, not weighed", D),
    ("Launcher's floor plate", "239 x 279 mm", C, "base/spec/D51.md", r"239 x 279 mm", "22 Dec 2026"),
    ("Rail stands at", "34 degrees", L, RANGE, r"Rail at 34 deg", "8 Dec 2026"),
    ("Energy in 1, 2, 3 springs", "4.9, 9.9, 14.8 J", C + " from the maker's numbers", RANGE, r"\| 3 \| 14\.78 \|[\s\S]*\| 2 \| 9\.85 \|[\s\S]*\| 1 \| 4\.93 \|", D),
    ("Speed with 1, 2, 3 springs", "3.8, 6.0, 7.2 m/s", C, RANGE, r"\| 3 \| 14\.78 \| 7\.24 \|[\s\S]*\| 9\.85 \| 6\.03 \|[\s\S]*\| 4\.93 \| 3\.82 \|", D),
    ("Throw from the rover, with line, 1, 2, 3 springs", "1.7, 3.5, 4.8 m", C, RANGE, r"7\.24 \| 4\.79 \|[\s\S]*6\.03 \| 3\.50 \|[\s\S]*3\.82 \| 1\.68 \|", D),
    ("The same on the floor, with line", "1.6, 3.4, 4.7 m", C, "base/tools/stages.py", r"RANGE_FLOOR = \{1: \(1\.6, 1\.8\), 2: \(3\.4, 3\.9\), 3: \(4\.7, 5\.4\)\}", D),
    ("The same on the floor, dummy without line", "1.8, 3.9, 5.4 m", C, "base/tools/stages.py", r"RANGE_FLOOR = \{1: \(1\.6, 1\.8\), 2: \(3\.4, 3\.9\), 3: \(4\.7, 5\.4\)\}", D),
    ("The motor held still", "6 N m (4.5 to 12)", G, "base/spec/ASSUMPTIONS.md", r"6 N m at 12 V \(range 4\.5 to 12\) \| guess", "22 Dec 2026"),
    ("Pull limit in the program", "40 N, at most 50 N", L, "base/spec/params.py", r"tow_limit_n=40\.0, tow_limit_max_n=50\.0", "8 Dec 2026"),
    ("The winch without a program", "pulls 149 to 202 N, then pins break or the motor stops", C, RANGE, r"149 N \(full drum\) to 202 N \(empty\)", D),
    ("Rope test of the black dart", "80 N, 5 seconds", L, "kedge/round37.py", r"80 N \(8 kg\) on the PPA-CF frame; hold 5 s", D),
    ("Drills get past 2 cm in settled, moist garden soil", "hardly ever to nearly always, by how hard the top 5 cm are (10 to 30 of 100 with the old guess); all the way in 0 to about 16", C + ", for the leg out in front", "docs/next_version/drill_bite/second_chance/SECOND_CHANCE.md", r"somewhere between hardly ever and nearly always by our sums", "29 Dec 2026"),
    ("Hold in settled, moist soil, drills all the way in", "38 N (20 to 60)", C, SOIL, r"Settled moist loam \| \*\*38 N\*\* \| 20 to 60 N", D),
    ("Hold in a dug bed, all the way in", "17 N (10 to 28)", C, SOIL, r"Freshly dug garden bed \| \*\*17 N\*\* \| 10 to 28 N", D),
    ("Hold in damp sand, all the way in", "14 N (8 to 25)", C, SOIL, r"Damp sand \| \*\*14 N\*\* \| 8 to 25 N", D),
    ("Hold in dry sand, all the way in", "6 N (3 to 14)", C, SOIL, r"Dry sand \| \*\*6 N\*\* \| 3 to 14 N", D),
    ("Hold in settled soil at the depth it really reaches", "2 or 5 N, by two sums", C, HOLD, r"With 800 the second sum gives 5\.4 N", "24 Dec 2026"),
    ("Time to drill in", "9 to 15 seconds", C, SUMS, r"Time to drill in \| 9 to 15 s", D),
    ("Stands up on smooth ground, up to 15 degrees", "1409 or 1410 of 1410 landings", "simulated", "kedge/sim_righting/ground_check/REPORT.md", r"1409 of 1410 simulated landings", D),
    ("Pull that tips a 5 kg rover, wheels 30 cm apart", "about 27 N", C, FIT, r"5 kg rover with 30 cm wheel base tips forward at about 27 N", D),
    ("The rope leaves the rover", "55 cm above the ground", C + ", the rover's height is guessed", FIT, r"The rope pulls 55 cm above the ground", D),
    ("Pull for a rover dug in to its axles, wheels dead", "1.3 times its weight (0.5 to 2.3)", C + " from guesses", "docs/report/HOW_HARD_SOURCES.md", r"Ours is 0\.5 to 2\.3, middle 1\.3 \(5 kg rover", "24 Dec 2026"),
    ("The same, wheels turning slowly", "0.43 times its weight (guess) or 0.9 times (sand grains), 5 kg sunk to the axles", C + " from guesses", "docs/report/paper/where_it_helps/system/RESULT.md", r"\| 5 kg, to the axles \| 1\.30 \| 2\.38 \| x 1\.8 \| 0\.43 \| 0\.90", "29 Dec 2026"),
    ("Thrown scoop, 104 g, dry sand: holds after", "12 to 17 of 100 throws", C, "docs/next_version/scoop_tips/THROWN.md", r"\(104 g\) holds after \*\*12 to 17 of 100 throws\*\*", "24 Dec 2026"),
    ("Scoop laid down by hand, 140 g, dry sand: holds", "10 to 100 of 100, we plan with 85", C, "docs/next_version/scoop_tips/THROWN.md", r"\| 140 g \| \*\*9 to 20\*\* \| \*\*10 to 100, we plan with 85\*\*", "24 Dec 2026"),
    ("Missions with the thrown 104 g scoop, 3 kg rover", "9 to 13 of 100 free it", C + ", two of the four factors guessed", "docs/next_version/scoop_tips/missions.txt", r"0\.3 3 kg 9 to 13;.*0\.5 3 kg 9 to 13", "24 Dec 2026"),
    ("Of 100 imagined places, 3 kg rover", "no machine 58, scoop laid by hand 32, screw 10", C + " from guesses", "docs/next_version/which_way/README.md", r"most likely none: 58 of 100 imagined places\. A scoop comes next with 32[\s\S]*The small screw has 10", "24 Dec 2026"),
    ("Whole missions with all three programs, dart program 5.1", "23 of 23 pass: 22 to the end, 1 stops on purpose", "simulated, a pretend machine", "systest/results/COMPARED.md", r"\*\*Now:\*\* dart program 5\.1, launcher program 3\.0\.8.*\*\*23 of 23 passed\.\*\*[\s\S]*in 22 the mission ran to its end[\s\S]*In 1 the right answer is to stop", "24 Dec 2026"),
    ("Plough of a university team, dry sand", "75 N (58 to 90)", M, "docs/README_long.md", r"\*\*measured\*\* 75 N on average \(five level pulls, 58 to 90 N", "2025"),
]

# old words | what counts today
OLD = [
    (r"\b6\.85 ?m/s", "7.2 m/s with three springs, 6.0 with two"), (r"\b(?:8\.2|8\.16|6\.83|4\.24) ?m/s", "7.2, 6.0, 3.8 m/s"),
    (r"\b(?:18\.1|12\.1) ?J\b", "14.8 J in three springs"), (r"\b(?:5\.8|5\.95) ?m\b(?!/| wide| long)", "4.8 m from the rover, 5.4 m the dummy on the floor without line"),
    (r"stalls? (?:at|with) (?:about )?75", "only the program keeps the pull low: without it 149 to 202 N"),
    (r"(?<!kg \()(?<!kilograms \()(?<!kg, )\b49 N\b", "38 N in settled soil"), (r"\b(?:all )?170 (?:runs|landings)\b|\b125 landings\b", "1409 or 1410 of 1410 landings on smooth ground up to 15 degrees"),
    (r"150 N[^.|]{0,40}rope test|rope test[^.|]{0,40}150 N", "rope test 80 N"), (r"strong (?:black )?dart[^.|]{0,40}\b8 kg|\b8 kg[^.|]{0,20}strong (?:black )?(?:dart|one)\b", "4 kg with the drills in the ground; 8 kg only for the rope's post, a hand holding the body"), (r"\b04_wheels_and_scoops\b|\bprint 04\b", "the salt cart left the plan on 24 December"),
    (r"\b[Aa]ll together about half\b|half of (?:them|it) (?:only laid out by hand|may be thrown)|\b78 of 100 in a simulation on hard ground", "a thrown scoop holds after 12 to 17 of 100 throws, a mission works in 9 to 13, and all 32 places are for a scoop laid by hand"),
    (r"\b86 (?:to|and) 100 of 100\b|[Ll]aid (?:down )?by hand[^.|]{0,60}\b86 (?:to|and) 100\b", "laid down by hand it holds in 10 to 100 of 100, we plan with 85"),
    (r"\b9 (?:to|and) 21 of 100\b|past 2 cm in (?:only )?(?:15 to 2[456]|40 to 81)\b", "past 2 cm somewhere between hardly ever and nearly always in settled, moist garden soil, by how hard the first 5 cm are"),
    (r"\bfive by five pulls\b|\b5 x 5 pulls\b", "6 rounds of 3 pulls, 18 a morning"),
]
# the same digits, but another thing: file | words that must stand in the line
OTHER = [("scripts/reproduce/", r"\b49 N\b"), ("docs/next_version/", r"\b49 N\b|5\.8 m\b"), ("docs/classpack/", r"49 N"), ("docs/build/", r"5\.8 m\b.*(?:pull|cord|string)"), ("docs/rover/", r"\b49 N\b"), ("kedge/soil/", r"\b49 N\b"),
         ("docs/safety/HAZARD_ANALYSIS.md", r"18\.1 J \(6\.0 J each\)|4\.2, 6\.8, 8\.2 m/s"),      # too strong on purpose, the page says so above its table
         ("docs/report/GrappStar_Report.md", r"It turns upright in all 170 runs")]                 # the column "We said"
# still old, told to their owners on 24 December 2026; take the line out when it is repaired
KNOWN = set()
MARK = re.compile(r"\bold\b|older|\bwas\b|\bwere\b|before|\bnot\b|instead|said|stood|say|corrected|withdrawn|until|weaker|too strong|on purpose|wrong|became|came|trap|echo|error|counted|no longer|left the plan", re.I)
HISTORY = re.compile(r"^(docs/(LOG|README_|review/|test_runs/|report/logbook/|report/WHAT_THE_TESTS|student/)|docs/build/(REPORT|README_draft|REPO_SIZE|machine_numbers|test_)|review/|knowledge/|originals/|render/|kedge/(dist_|out|pack_|pub|gs/|site/|round10/|reports/|review/|CLAUDE|HANDOVER|proto/|DART_|V3[0-9]_|calc|phys|sim_|fw/|kedge_v)"
                     r"|base/(out|site|pack|cad|physics)/|base/spec/(DECISIONS|BASE_|REVIEW|panel|proposals|ref)|firmware/.*(REPORT|PROTOCOL)\.md|docs/NUMBERS\.md|base/tools/(mechanisms|explainer))")
OWNERS = [("docs/safety/", "safety texts"), ("docs/next_version/", "next version"), ("docs/report/", "report"), ("docs/learn/", "report"), ("docs/build/", "building papers"), ("docs/classpack/", "class pack"), ("docs/rover/", "launcher"),
          ("kedge/", "dart"), ("base/", "launcher"), ("firmware/dart/", "dart"), ("firmware/", "launcher"), ("jetson", "Jetson"), ("site/", "website"), ("testkit/", "test kit"), ("systest/", "programs")]


def read(f): return open(os.path.join(ROOT, f), encoding="utf-8", errors="replace").read()


def wrong_sources(numbers=NUMBERS, read=read): return [f"{what}: {f} does not say it any more ({rx})" for what, _, _, f, rx, _ in numbers if not re.search(rx, read(f))]


def papers():
    fs = subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    return [f for f in fs if f.endswith((".md", ".html", ".py", ".txt", ".js")) and not HISTORY.match(f) and "vendor" not in f and os.path.isfile(os.path.join(ROOT, f)) and os.path.getsize(os.path.join(ROOT, f)) < 1_500_000]


def old_in(f, text):
    """(line number, words, what counts today) of every old number that its line, or the line before, does not call old"""
    out, lines = [], text.splitlines()
    for i, l in enumerate(lines):
        for rx, now in OLD:
            for m in re.finditer(rx, l):
                near = l[max(0, m.start() - 260):m.end() + 260]
                if (MARK.search(near) and "the present base (D55) shoots at" not in near) or (i and MARK.search(lines[i - 1][-200:]) and not l.startswith("|")) or any(f.startswith(a) and re.search(b, l) for a, b in OTHER): continue
                out.append((i + 1, m[0], now, near.strip()))
    return out


def owner(f): return next((o for a, o in OWNERS if f.startswith(a)), "front page")


def table():
    o = ["# The numbers of the machine, in one list", "",
         "Made by `docs/build/machine_numbers.py`. **Change nothing here by hand.** Each number is read from the one file named beside it, and a test stops when that file says something else.",
         "", "**None of them was measured on our machine.** Nothing has been thrown, drilled or pulled yet. A plastic test build of the dart is printed, the launcher is only drawn. \"Calculated\" means a sum, \"simulated\" a computer playing it, \"guessed\" that nobody knows yet. The numbers of the soil and sand tests stand in [TEST_NUMBERS.md](build/TEST_NUMBERS.md), more numbers of the dart in [DART_NUMBERS.md](build/DART_NUMBERS.md).", "",
         "| What | Number | How we know it | Comes from | Since |", "|---|---|---|---|---|"]
    o += [f"| {what} | **{val}** | {kind} | [{os.path.basename(f)}]({os.path.relpath(f, 'docs')}) | {since} |" for what, val, kind, f, _, since in NUMBERS]
    o += ["", "\"Since\" is the day the number came into that file in this form.", "", "## Old numbers", "", "You find one of these in a paper, and it does not say \"old\"? Then the paper is behind.", "", "| Old | Today |", "|---|---|",
          "| 18.1 J, 8.2 m/s, 5.8 m with three springs | 14.8 J, 7.2 m/s, 4.8 m |", "| 12.1 J, 6.85 m/s (the launcher of November) | that launcher is gone |", "| slowly turning wheels need 0.3 times the weight (0 to 0.8) | 0.43 by a newer guess, 0.9 by sand grains, for 5 kg sunk to the axles |", "| holds 49 N in settled soil, 17 N in dry sand | 38 N and 6 N, only with the drills all the way in |",
          "| \"the winch stalls at about 75 N\" | only the program keeps the pull low |", "| rope test 150 N | 80 N |", "| strong dart, drills in the ground: stop at 8 kg | 4 kg. Only the test of the rope's post still goes to 8 kg: a hand holds the body, the drills carry nothing |", "| stands up in all 170, or all 125 landings | 1409 or 1410 of 1410 on smooth ground, less on rough ground |", "| the small cart in salt, print 04 | left the plan |",
          "| a thrown scoop frees the rover in about half of the missions, 54 of 100 | 9 to 13 of 100 with today's light scoop |", "| of the scoop's 32 places 16 are for throwing | none, all 32 are laid down by hand |", "| a scoop laid down by hand holds in 86 to 100 of 100 | 10 to 100 of 100, we plan with 85 |", "| the drills get past 2 cm in 9 to 21 of 100 settled garden soils | hardly ever to nearly always, settled and moist, by how hard the first 5 cm are |"]
    return "\n".join(o) + "\n"


def listing():
    rows = [(owner(f), f, n, w, now, near) for f in papers() for n, w, now, near in old_in(f, read(f))]
    return sorted(rows)


if __name__ == "__main__":
    if sys.argv[1:] != ["old"]:
        bad = wrong_sources()
        if bad: sys.exit("\n".join(bad))
        open(os.path.join(ROOT, OUT), "w", encoding="utf-8").write(table()); print("written:", OUT, len(NUMBERS), "numbers")
    r = listing()
    for o, f, n, w, now, near in r: print(f"[{o}] {f}:{n}: '{w}', today: {now}\n      {near[:230]}")
    print(len(r), "old numbers in", len(papers()), "papers that count today")
