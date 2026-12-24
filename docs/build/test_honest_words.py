"""Nothing on paper for a judge may read as built, measured or tried when it was only calculated or drawn.
   python -m pytest -q docs/build/test_honest_words.py
A sentence with one of CLAIM and none of HEDGE is new? Red. Either say it softer ("should", "in our sums", "others measured"),
or, if it is true that we or others did it, list it:  python docs/build/test_honest_words.py --write  and READ the lines it adds to HONEST_WORDS.md."""
import glob
import os
import re
import sys

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../.."); LIST = H + "/HONEST_WORDS.md"
CLAIM = r"\b(holds?|held|works?|worked|runs?|ran|measured|tested|tried|proven|proved|flies|flew|lands?|pulls itself|stands? up|drills? in|digs? in|reaches|weighs?|costs?|carries|winds?|throws?|turns? (?:itself )?upright|can free|frees)\b"
HEDGE = r"\b(should|would|could|might|may|by (?:our|that|two) sums?|in our sums|our sums|calculat\w*|guess\w*|simulat\w*|others|computer|drawn|meant|is to|are to|not|no|never|nothing|nobody|if|whether|expect\w*)\b|\?"


def files():
    return ["docs/report/short/SHORT_REPORT.md", "docs/report/GrappStar_Report.md"] + sorted(os.path.relpath(f, R) for p in ("docs/business/*.md", "docs/business/src/*.html", "docs/classpack/*.md") for f in glob.glob(f"{R}/{p}") if not f.endswith("README.md"))


def sentences(f):
    s = open(os.path.join(R, f), encoding="utf-8").read()
    if f.endswith("GrappStar_Report.md"): s = s.split("\n## 6.")[0]                      # about the first five pages: what is read
    if f.endswith(".html"): s = re.sub(r"<style.*?</style>|<script.*?</script>", " ", s, flags=re.S); s = re.sub(r"</(li|p|td|th|h\d|div)>", "\n", s); s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"<!--.*?-->|!\[[^\]]*\]\([^)]*\)", " ", s, flags=re.S); s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    for line in s.split("\n"):
        for t in re.split(r"(?<=[.!?])\s+|\s*\|\s*", line.replace("**", "").strip()):
            if t: yield " ".join(t.split())


def claims(): return [(f, t) for f in files() for t in sentences(f) if re.search(CLAIM, t, re.I) and not re.search(HEDGE, t, re.I)]


def allowed():
    if not os.path.exists(LIST): return set()
    return {(f, t) for f, t in re.findall(r"^- `([^`]+)` (.+)$", open(LIST, encoding="utf-8").read(), re.M)}


def test_no_new_sentence_claims_without_saying_how_it_is_known():
    new = [f"{f}: {t}" for f, t in claims() if (f, t) not in allowed()]
    assert not new, "say it softer, or see the first lines of this file:\n" + "\n".join(new)


def test_the_list_holds_no_old_sentence():
    gone = sorted(allowed() - set(claims())); assert not gone, f"no longer there, run --write: {gone}"


def test_a_claim_is_caught():
    assert re.search(CLAIM, "The anchor holds 40 N.") and not re.search(HEDGE, "The anchor holds 40 N.")
    assert re.search(HEDGE, "By our sums the anchor holds 40 N.")


if __name__ == "__main__" and "--write" in sys.argv:
    head = "# Sentences that may stand without \"should\" or \"by our sums\"\n\nRead by `test_honest_words.py`. Each one is true as it stands: a thing somebody did, a fact of the drawing, or an instruction. Add a line only after reading it.\n\n"
    open(LIST, "w", encoding="utf-8").write(head + "".join(f"- `{f}` {t}\n" for f, t in sorted(set(claims()))))
