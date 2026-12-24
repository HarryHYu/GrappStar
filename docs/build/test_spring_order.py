"""BOOK_3 and the first pull of the winch: what protects a person stands before the step that needs it (docs/review/attack_launcher/WORST_TEN_SPRINGS.md)."""
import os
import re
import subprocess

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))


def text(f):
    f = os.path.join(R, f)
    t = subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True, check=True).stdout if f.endswith(".pdf") else open(f, encoding="utf-8").read()
    return " ".join(t.replace("*", "").split())


def order(t, *w):
    at = [t.index(q) for q in w]
    assert at == sorted(at), list(zip(w, at))


def test_springs():
    t = text("base/print_sets/BOOK_3_springs_and_shots.pdf")
    order(t, "an adult is beside you", "Safety glasses on, always", "Before any spring: hang each one", "Before any spring: the pull test", "One is missing: no spring goes on", "The first spring goes on the RIGHT", "Nobody draws yet", "until the red bar is in: into the rear window, from the left",
          "Stand a thick board", "Now use the crank like a ratchet")
    order(t, "Count the pushes", "looks once more: nobody in front", "Red bar out. Call")
    assert "Springs off before you put the launcher away" in t


def test_the_line_in_the_spring_is_longer_than_the_drawn_spring():
    """pins 188 mm apart at rest (MEASURED), the sled goes back 241 mm: 429"""
    cm = int(re.search(r"(\d+) cm from loop to loop", text("base/print_sets/BOOK_3_springs_and_shots.pdf"))[1])
    assert cm * 10 > 188 + 241 + 30


def test_no_spring_at_the_first_pull():
    t = text("firmware/base/CALIBRATION.md")
    t = t[t.index("## 4."):t.index("## 5.")]
    assert "no springs:" in t and "springs fitted" not in t and t.count("yellow plug out") >= 3 and "cord off" in t


def test_the_emergency_card_knows_the_hand_launcher():
    t = text("docs/safety/EMERGENCY_CARD.pdf")
    for w in ("By hand, no motor side on it", "Crank broken or off", "Dummy fell out", "Gears locked"):
        assert w in t, w


def test_the_hang_test_has_the_limits_of_the_sum():
    import sys
    sys.path.insert(0, os.path.join(R, "docs/review/attack_launcher/springs"))
    import springs as S
    b, c = text("base/print_sets/BOOK_3_springs_and_shots.pdf"), text("docs/safety/TEST_DAY_CARD_HAND.pdf")
    assert "Shorter than 36 cm: it is stronger than we counted. Nobody draws" in b and "36 to 42 cm" in c and "nobody draws" in c
    assert 1.10 < S.harder_from(36) < 1.15 and 0.85 < S.harder_from(42) < 0.93 and round(S.length(3 * 9.81) / 10) == 39 and round(S.length(3 * 9.81, 1.5) / 10) == 30


def test_one_job_for_the_adult_and_stop_does_not_mean_let_go():
    c = text("docs/safety/TEST_DAY_CARD_HAND.pdf")
    assert "The adult's job:" in c and "The hand at the crank does not let go" in c and "Three people" in c
