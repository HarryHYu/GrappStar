"""Every sentence in the papers that says that something has not been measured stands in docs/report/NOTHING_YET.md, with a mark: what makes it false.

    python3 -m pytest -q docs/build/test_nothing_yet.py
    python3 docs/build/test_nothing_yet.py --write       writes the list again. Marks that are there stay, a new sentence gets ??

Before the first number: red only if a sentence is new or gone, so none slips in unseen.
After it (after_a_test.py has kept a file, docs/report/measured/days.json): red as long as a sentence still stands whose mark is that test. Rewrite it, then --write."""
import json, os, re, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
LIST = os.path.join(ROOT, "docs/report/NOTHING_YET.md")
PAPERS = ["README.md", "docs/README_long.md", "docs/report/GrappStar_Report.md", "docs/report/short/SHORT_REPORT.md", "docs/report/paper/paper/paper.tex", "docs/report/paper/cart_paper/cart_paper.tex",
          "docs/report/paper/garden_pulls/garden_pulls.tex", "docs/next_version/anchor_tests/results/ABSTRACT_POSTER.md", "docs/report/WHAT_WOULD_CHANGE_THE_ANSWER.md", "docs/report/WHAT_THE_TESTS_MUST_ANSWER.md"]
NOT_YET = re.compile(r"(?i)\bnothing\b[^.|]{0,60}\b(tested|measured|tried|built|pulled)\b|\bnobody\b[^.|]{0,40}\b(pulled|tried|measured|tested|weighed)\b|\bnot (yet )?(been )?(tested|measured|pulled|tried|weighed)\b|\bnever (been )?(tested|pulled|measured)\b"
                     r"|\bno (drill|shot|pull|test|result)\b[^.|]{0,50}\b(yet|been)\b|\bbefore field tests\b|\bno result yet\b|\buntested\b|\bcomes from a calculation\b|\babstract is a plan\b|\bthis is the plan\b|\bbefore the first test\b")
# mark -> the tests after which the sentence is false (the names that after_a_test.py writes into days.json)
MARKS = {"any": {"drill", "hour", "garden", "sand1", "sand2"}, "drill": {"drill"}, "screw": {"hour"}, "garden": {"garden"}, "cart": {"sand1"}, "scoop": {"sand2"}, "program": set(), "stays": set()}


def sentences(text):
    """the sentences, table cells and captions of a paper that say that something is not measured"""
    t = re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", "", text, flags=re.S))
    for s in re.split(r"(?<=[.!?])\s+(?=[\"'*\\A-Z0-9\[(])|\s*\|\s*|\\\\ |\\(?:section|caption)\*?\{", t):
        m = NOT_YET.search(s)
        if m:                                                    # a long piece: the words around the place
            yield s.strip() if len(s) <= 160 else "…" + s[max(0, m.start() - 70):m.end() + 70].strip() + "…"


def found():
    return [(f, s) for f in PAPERS if os.path.exists(os.path.join(ROOT, f)) for s in dict.fromkeys(sentences(open(os.path.join(ROOT, f), encoding="utf-8").read()))]


def listed():
    if not os.path.exists(LIST):
        return {}
    return {(f, s): m for m, f, s in re.findall(r"^- \[(\S+)\] `([^`]+)` (.*)$", open(LIST, encoding="utf-8").read(), re.M)}


def still_false(rows, done):
    """the listed sentences that a kept test has made false and that still stand"""
    return [(f, s, m) for (f, s), m in rows.items() if MARKS.get(m, set()) & done]


def write():
    old = listed()
    head = ("# Sentences that say \"not measured yet\"\n\nMade by `python3 docs/build/test_nothing_yet.py --write`. Change only the mark in the brackets. When a test has its first real number, the test stops at every sentence whose mark names it.\n\n"
            "Marks: **any** false after any first number. **drill, screw, garden, cart, scoop** false after that test. **program** the program changes it by itself. **stays** still true after the five January tests.\n\n")
    open(LIST, "w", encoding="utf-8").write(head + "".join(f"- [{old.get((f, s), '??')}] `{f}` {s}\n" for f, s in found()))


def test_every_sentence_is_listed_and_marked():
    now, rows = set(found()), listed()
    new, gone = sorted(now - set(rows)), sorted(set(rows) - now)
    assert not new and not gone, f"run --write and give new lines a mark.\nNew: {new}\nGone: {gone}"
    assert not [k for k, m in rows.items() if m not in MARKS], "give every line one of the marks: " + ", ".join(MARKS)


def test_no_sentence_is_forgotten_when_the_numbers_arrive():
    days = os.path.join(ROOT, "docs/report/measured/days.json")
    done = set(json.load(open(days, encoding="utf-8"))) if os.path.exists(days) else set()
    left = still_false(listed(), done)
    assert not left, "these are not true any more (%s is measured). Rewrite each by hand:\n" % ", ".join(sorted(done)) + "\n".join(f"  {f}: {s}" for f, s, m in left)


def test_it_would_notice():
    s = list(sentences("We are happy. Nothing has been measured. | nobody has tried one drill yet | It flew."))
    assert s == ["Nothing has been measured.", "nobody has tried one drill yet"]
    rows = {("a", s[0]): "any", ("a", s[1]): "drill", ("a", "x"): "stays"}
    assert [m for _, _, m in still_false(rows, {"sand1"})] == ["any"] and len(still_false(rows, {"drill"})) == 2 and not still_false(rows, set())


if __name__ == "__main__":
    if "--write" in sys.argv:
        write(); print(len(found()), "sentences in", os.path.relpath(LIST, ROOT))
