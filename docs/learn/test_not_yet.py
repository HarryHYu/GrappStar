import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import not_yet


def test_the_page_says_what_the_newest_run_says(): assert not not_yet.wrong()


def test_at_most_ten_lines():
    lines = [l for l in open(os.path.join(not_yet.HERE, "NOT_YET.md"), encoding="utf-8").read().split("\n") if l.strip() and not l.startswith(("#", "!"))]
    assert len(lines) <= 10
