"""How many hours does the plan until 15 January cost the student?   python plan_hours.py   writes the table into PLAN_HOURS.md
Every number is a GUESS: the sheets' own times where they give one, else ours. Without printing time, without the way to the sand. Hours: (both competitions, only Diamond)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
ROWS = [("24 Dec: letter to the organiser, photo, request for cable plans, reading", 1.0, .75), ("24 Dec: drill, first visit (pages 4, 5)", 1.5, 1.5), ("26 Dec: small red screw, clean the dart, water the ground", 2.0, 2.0), ("27 Dec: drill again, ten more tries (page 6). At HALF only if you like: 0", 1.0, 1.0),
        ("Garden, two mornings with the evenings before and after (pages 7, 8)", 9.0, 9.0), ("30 Dec: salt, line B, and ask the owner of the sand (page 9)", 1.25, 1.25), ("31 Dec: four drill ends, only at HALF or NO. Only Diamond: after 15 January", 1.0, 0.), ("Until 2 Jan: write down each result", 1.0, 1.0),
        ("2, 3 Jan: put the plastic dart together (page 10)", 5.0, 5.0), ("2 to 7 Jan: write", 3.0, 3.0), ("3 to 5 Jan: film, cut, online. Only Diamond: the short film", 5.0, 3.0), ("6, 7 Jan: Conrad, go or no go, hand in", 3.0, 0.), ("Sand, the evening before and the morning, a trench of dry sand, 8 pulls (pages 11, 12)", 5.25, 5.25), ("Starting and cleaning about ten prints", 1.5, 1.5), ("Until the end: Diamond, last text and hand in", 4.0, 4.0)]
SECOND = 4.0          # second sand morning, only Diamond, may be left out
both, one = (sum(r[k] for r in ROWS) for k in (1, 2)); GARDEN = 9.0; f = lambda x: f"{x:g}" if x else "0"
def table(): return "| What | Both competitions | Only Diamond |\n|---|---|---|\n" + "".join(f"| {n} | {f(a)} | {f(b)} |\n" for n, a, b in ROWS) + f"| **Together, about** | **{both:.0f}** | **{one:.0f}** |\n| with the second sand morning | not in the plan | {one + SECOND:.0f} |\n| if the garden is left out | {both - GARDEN:.0f} | {one - GARDEN:.0f} |\n"
if __name__ == "__main__":
    p = H + "/PLAN_HOURS.md"; t = open(p, encoding="utf-8").read(); a, b = "<!--table-->\n", "<!--end-->"; i, j = t.index(a) + len(a), t.index(b); open(p, "w", encoding="utf-8").write(t[:i] + table() + t[j:]); print(f"{both:.1f} {one:.1f}")
