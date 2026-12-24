#!/usr/bin/env python3
"""How much paper until 15 January, before and after the thin folder.   python docs/build/thin/measure.py
Pages and words are counted. Minutes are words divided by 130 a minute: a GUESS for instructions read with care by a tired person. The day of each sheet comes from the project's calendar page (read on 24 December 2026), door HALF."""
import collections, glob, os, re, subprocess, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path.insert(0, H)
SPEED = 130; SET = R + "/docs/student/"; X = R + "/docs/next_version/"
# day: (sheets the calendar or the sheet itself sends you to, pages of the thin folder)
DAYS = [("24 Dec", ["1/00", "1/02", "1/03", "1/04", "1/05", "1/06", "1/09"], [1, 2, 4, 10]), ("26 Dec", ["1/04", "1/05", "3/1_", "3/2_"], [4, 10]), ("27 Dec", ["1/05", "2/00", "2/01", "2/03", "2/05", "1/03", "2/08", "2/07"], [5, 6, 7]), ("28 Dec", ["2/08", "2/06", "2/07", "1/03", "2/09", "1/07"], [7, 8, 10]),
        ("29 Dec", ["2/08", "2/06", "2/07", "2/09"], [7, 8]), ("30 Dec", [X + "wheel_test/WHEEL_TEST_SHEET.pdf", "2/11"], [9]), ("31 Dec", ["2/10"], [11]), ("2 Jan", ["3/0_", "3/1_"], [10]), ("3 to 5 Jan", [R + "/docs/report/rough_cut/SHOT_LIST.pdf", R + "/docs/report/rough_cut/NARRATION.pdf"], [1]),
        ("9, 10 Jan", ["3/8_", "3/9_", "1/03", X + "test_cart/BUILD_SHEET.pdf"], [12, 2]), ("for an adult", ["1/01", "1/08"], [3])]


def path(s):
    if s.startswith("/"): return s
    e, n = s.split("/"); g = glob.glob(f"{SET}{e}_*/{n}*"); assert len(g) == 1, (s, g); return g[0]


def size(f, page=None):
    a = ["pdftotext"] + (["-f", str(page), "-l", str(page)] if page else []) + [f, "-"]; t = subprocess.check_output(a, text=True); return (1 if page else int(re.search(r"Pages:\s+(\d+)", subprocess.check_output(["pdfinfo", f], text=True))[1])), len([w for w in t.split() if re.search(r"[A-Za-z]{2}", w)]), t


def main():
    thin = H + "/THIN_FOLDER.pdf"; seen, sn, tot, said = {}, {}, [0] * 4, collections.Counter(); print("| Day | Long: pages, minutes | Thin: pages, minutes |\n|---|---|---|")
    for d, long, short in DAYS:
        a = [size(path(s)) for s in long]; b = [size(thin, p) for p in short]; m = lambda q: round(sum(x[1] for x in q) / SPEED); print(f"| {d} | {sum(x[0] for x in a)}, {m(a)} | {len(b)}, {m(b)} |")
        seen.update(zip(map(path, long), a)); sn.update(zip(short, b))
    A, B = list(seen.values()), list(sn.values()); print(f"| **each sheet once** | **{sum(x[0] for x in A)}, {round(sum(x[1] for x in A) / SPEED)}** | **{len(B)}, {round(sum(x[1] for x in B) / SPEED)}** |\n")
    print("The same thing said in how many of the", len(A), "long sheets, and on how many thin pages:\n")
    for n, rx in {"glasses on": r"[Gg]lasses", "nobody in line with the cord": r"in line with", "cables, pipes, byda": r"byda|cables?\b.{0,30}pipes?|pipes?.{0,30}cables?", "scale: the number must fall, hold function": r"hold function|Switch hold", "stop kilos of the garden, 15 kg": r"\b15 kg", "150 g, 40 turns, 45 degrees": r"40 turns", "only outside early or late": r"6 to 10|before 10 or after 4", "nothing was tried yet": r"[Nn]obody has|never tried|not tested|Nothing here was"}.items():
        print(f"- {n}: {sum(bool(re.search(rx, ' '.join(x[2].split()))) for x in A)} and {sum(bool(re.search(rx, ' '.join(x[2].split()))) for x in B)}")


if __name__ == "__main__": main()
