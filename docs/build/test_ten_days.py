"""Calendar against printer: every piece lies ready the evening before it is needed, and all first pages say the same order.   python3 -m pytest -q docs/build/test_ten_days.py"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, "docs/next_version/faster_print")
sys.path[:0] = [os.path.join(F, "ten_days"), os.path.join(ROOT, "docs/build/today_page")]
import facts  # noqa: E402
import play as T  # noqa: E402
text = lambda f: re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-raw", "-f", "1", "-l", "1", os.path.join(ROOT, f), "-"], capture_output=True, text=True, check=True).stdout)


def test_ready_the_evening_before():
    """also when any one print fails once. Two cases are allowed, both have a way out on the page: 02 when he starts on the 26th, 13b when it fails"""
    for s, v in T.STARTS.items():
        for w, p in T.NEW.items():
            for t in [None] + [t for _, L in p for t in L]:
                bad = {q[0] for q in T.late(T.play(p, v, t))}
                assert bad <= ({"2"} if v[0] == 26 else set()) | ({"13b"} if t == "13b" else set()), (s, w, t, bad)


def test_the_check_sees_the_old_order():
    assert {q[0] for q in T.late(T.play(T.OLD["only Diamond"], (24, 17.25)))} == {"2", "13b"}


def test_never_at_night_and_long_ones_at_seven():
    for v in T.STARTS.values():
        for p in T.NEW.values():
            for t, a, e, _ in T.play(p, v):
                assert a.hour >= 7 and a.date() == e.date() and (e.hour < 22) and (T.minutes(t) <= 240 or a.hour == 7), (t, a, e)


def test_the_first_pages_say_the_same_order():
    thin, od, small, big = map(text, ("docs/build/thin/THIN_FOLDER.pdf", "docs/build/thin/ONLY_DIAMOND.pdf", "docs/next_version/faster_print/FIRST_WEEK.pdf", "docs/next_version/faster_print/PRINT_THESE_NEXT.pdf"))
    day = lambda t, a, b: t[t.index(a):t.index(b, t.index(a))]
    first = lambda t, *w: [t.index(x) for x in w] == sorted(t.index(x) for x in w)
    assert first(day(thin, "Thu 24 Dec", "Sat 26 Dec"), "01a,", "02,") and "01a before 02" in day(thin, "Sat 26 Dec", "Sun 27 Dec") and "01a must lie ready tonight" in day(thin, "Sun 27 Dec", "Mon 28 Dec")
    assert "13c" not in day(thin, "Mon 28 Dec", "Tue 29 Dec") and first(day(thin, "Tue 29 Dec", "Wed 30 Dec"), "13c", "then 12") and "bearing" not in thin and "bearing" not in od
    assert first(day(od, "Tue 29 Dec", "Wed 30 Dec"), "13c", "13a") and "13b" in day(od, "Wed 30 Dec", "Thu 31 Dec")
    assert "01a must lie ready on Sunday evening, 27 December" in small and "Then it goes before 02" in small and first(big, "01a_garden", "02_small", "03_white", "13c_small", "12_four", "13a_cart", "13b_cart", "13d_big") and "13c_small_scoop_sharp.3mf Tuesday 29" in big
    c = {x["id"]: x["start"]["diamond"] for x in facts.CART}
    assert c["cart_deck"] == c["small_scoop_sharp"] == facts.CART[0]["start"]["both"] == "2026-12-29" and facts.CART[0]["id"] == "small_scoop_sharp" and c["cart_wheels"] == "2026-12-30"


def test_how_much_must_be_on_the_roll():
    """the same grams on the first page, on the phone page and in the sums; less on the roll never takes 01a away before another print"""
    small = text("docs/next_version/faster_print/FIRST_WEEK.pdf"); a, b, c, d = T.steps()
    assert a > b > c > d >= T.grams("1a") + T.SPOOL - 1 and T.rule() in small and f"minus {T.EMPTY} g" in small
    phone = re.sub("<[^>]+>", "", " ".join(facts.ROLL[0]))
    assert T.rule() in phone and f"take off {T.EMPTY} g" in phone and f"needs {T.cart()} g more" in phone


def test_the_paper_is_up_to_date():
    assert open(os.path.join(F, "ten_days/TEN_DAYS.md"), encoding="utf-8").read() == T.paper(), "run ten_days/play.py"
