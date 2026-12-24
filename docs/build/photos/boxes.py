"""Where the boxes for a hand stand on page 12 of the thin folder, read out of the PDF itself: boxes.json   python3 docs/build/photos/boxes.py
Each box has a name after the words beside it. A box that moved is found again by running this. A box or a word that came, went or changed its place in the
line stops it: then look at the page and at NAMES. Needs only pypdf."""
import json
import os
import re
import sys

H = os.path.dirname(os.path.abspath(__file__))
THIN, OUT = os.path.join(H, "..", "thin", "THIN_FOLDER.pdf"), os.path.join(H, "boxes.json")
# the words of the page in reading order, "_" is a blank line to write on: that is how the names are tied to the words
LINE = "Date _ 2 litres showed _ kg / lb (circle it) Cart and load _ kg Dry down to _ cm Wheels _ cm high, _ cm wide"
MACHINE = "T, middle one _ + helper's push _ = _ kg."
TABLE = r"Highest kg, in this order round 1 round 2 round 3 round 4 round 5 round 6 first pull ((?:[LFT] ){6})second pull ((?:[LFT] ){6})Extra, at the end F F F three pulls, FREE wheels"
KIND = dict(L="locked", F="free", T="turned")                                       # the letter printed in front of each line of the table
TOP, BOTTOM = ["date", "litres", "load", "dry", "high", "wide"], ["middle", "push", "sum"]
EXTRA = [f"free.{r}" for r in (1, 2, 3)]                                               # the three pulls at the end
NAMES = TOP + [f"{k}.{r}" for k in ("locked", "turned") for r in range(1, 7)] + EXTRA + BOTTOM


class Moved(Exception):
    pass


def lines_and_words(page):
    """(the blank lines [x0, y0, x1, y1] in points from the top left, all words)"""
    high, found = float(page.mediabox.height), []

    def draw(op, args, cm, tm):
        if op != b"re":
            return
        x, y, w, h = map(float, args)
        P = [(cm[0] * a + cm[2] * b + cm[4], cm[1] * a + cm[3] * b + cm[5]) for a, b in ((x, y), (x + w, y + h))]
        (x0, x1), (y0, y1) = sorted(p[0] for p in P), sorted(high - p[1] for p in P)
        if y1 - y0 < 1.2 and 15 < x1 - x0 < 60:                                     # thin and short: a line to write on. The table's own lines are longer or upright
            found.append([round(v, 1) for v in (x0, y0, x1, y1)])
    words = " ".join((page.extract_text(visitor_operand_before=draw) or "").split())
    return found, words


def boxes(pdf=THIN):
    """{name: [page, x0, y0, x1, y1]}, the line to write on"""
    from pypdf import PdfReader
    pages = PdfReader(pdf).pages
    n = next((i for i, p in enumerate(pages) if (p.extract_text() or "").startswith("Sand morning: a stuck cart")), None)
    if n is None:
        raise Moved("the thin folder has no page \"Sand morning: a stuck cart\" any more")
    found, words = lines_and_words(pages[n])
    for want in (LINE, MACHINE):
        if " ".join(want.replace("_", " ").split()) not in words:
            raise Moved(f"page {n + 1} does not say in this order any more: {want}")
    t = re.search(TABLE, words)
    if not t:
        raise Moved(f"the table on page {n + 1} is not first and second pull with L or T in six rounds, and three F at the end, any more")
    pulls = [g.split() for g in t.groups()]                                        # the order of pulling is another one in each round: read it from the page
    if any(sorted(c) != ["L", "T"] for c in zip(*pulls)):
        raise Moved(f"a round in the table on page {n + 1} does not have L and T once each: {pulls}")
    names = TOP + [f"{KIND[c]}.{i}" for row in pulls for i, c in enumerate(row, 1)] + EXTRA + BOTTOM
    rows = []                                                                      # reading order: lines of the page from top to bottom, each from left to right
    for b in sorted(found, key=lambda b: b[1]):
        if rows and b[1] - rows[-1][0][1] < 5:
            rows[-1].append(b)
        else:
            rows.append([b])
    flat = [b for r in rows for b in sorted(r)]
    if len(flat) != len(NAMES) or [len(r) for r in rows][-4:] != [6, 6, 3, 3]:
        raise Moved(f"page {n + 1} has {len(flat)} blank lines, {len(NAMES)} have a name: {[len(r) for r in rows]}")
    B = dict(zip(names, flat))
    return {"p12." + k: [n + 1] + B[k] for k in NAMES}


if __name__ == "__main__":
    try:
        B = boxes()
    except Moved as e:
        sys.exit(f"STOP. {e}. Nothing was written.")
    with open(OUT, "w") as f:
        f.write("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in B.items()) + "\n}\n")
    print(len(B), "boxes")
