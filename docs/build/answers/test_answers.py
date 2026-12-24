"""Every quoted sentence is still in its paper, ANSWERS.md is new, and sentences written by somebody else still find their line."""
import json, os, shutil, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
if not shutil.which("pdftotext"): pytest.skip("needs poppler-utils", allow_module_level=True)
pytest.importorskip("PIL")
import importlib.util
def load(n):
    s = importlib.util.spec_from_file_location("answers_" + n, f"{H}/{n}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m          # another folder has a make.py too
make, answers = load("make"), load("answers"); ROWS = answers.ROWS
CASES = json.load(open(H + "/cases.json", encoding="utf-8"))

def test_quotes_files_and_prediction_lines():
    b = make.faults(); assert not b, "\n".join(b)
def test_the_pages_are_new():
    P = make.pages(); assert all(os.path.exists(f"{H}/{n}") and open(f"{H}/{n}", encoding="utf-8").read() == x for n, x in P.items()), "run python3 make.py"; assert {f for f in os.listdir(H) if f.endswith(".md")} == set(P) | {"README.md"}
def test_one_short_page_first():
    """danger stands in the first page in full, every line is in its list and in one file only, and the list stays short"""
    P = make.pages(); first = P["ANSWERS.md"]; assert len(first.encode()) < 16000 and len("\n\n".join(make.index(1))) < 6000
    for r in ROWS: assert first.count(f"**{r['id']}** ") == 1 and sum(f"| **{r['id']}** " in x for x in P.values()) == 1, r["id"]; assert not r["id"].startswith("danger") or f"| **{r['id']}** " in first
    new = dict(ROWS[-1], id="brand_new", group="A group nobody knows yet"); assert make.file_of(new) == "talk" and make.file_of(dict(new, id="garden_new")) == "garden"
def test_a_changed_paper_is_noticed():
    r = dict(ROWS[0], src=[(ROWS[0]["src"][0][0], "Do touch it.")]); assert any("does not say" in x for x in make.faults([r]))
@pytest.mark.parametrize("k", [k for k in CASES if k != "note"])
def test_sentences(k):
    ids = {r["id"] for r in ROWS}; miss = [t for t, w in CASES[k] if not set(w) & {r["id"] for _, r in answers.find(t)}]
    assert all(set(w) <= ids for _, w in CASES[k]) and len(miss) <= .05 * len(CASES[k]), miss
def test_its_own_words_come_first():
    for r in ROWS:
        for s in r["say"]: assert r["id"] in [x["id"] for _, x in answers.find(s)], (r["id"], s)
def test_danger_on_top():
    for t in ("battery is smoking", "the lipo is swollen", "it burns!! fire", "i am bleeding", "cut my hand bad", "somebody got hurt"): assert answers.find(t)[0][1]["id"].startswith("danger"), t
def test_nothing_for_nonsense(): assert answers.find("qwxz vvk") == [] and answers.find("") == []
def test_command_line():
    o = subprocess.run([sys.executable, H + "/answers.py", "leg", "stands", "still", "at", "60", "g"], capture_output=True, text=True, check=True).stdout; assert o.startswith("[leg_stop]") and "ASK BACK" in o
def test_words_for_the_student_side():
    t = make.text().lower()
    for w in ("harry", "@", "\u2014", "\u2013", "https:"): assert w not in t, w
