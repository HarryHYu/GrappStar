"""The page THREE_DOORS and the program (testkit/analyse.py, do_s2) must send the same table through the same door.   python -m pytest -q docs/build/test_doors.py"""
import os
import sys

import pytest
from pypdf import PdfReader

H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../report/after_the_drill_test"); sys.path.insert(0, os.path.join(H, "../../../testkit")); sys.dont_write_bytecode = True
import analyse as A                                    # noqa: E402

L = dict(o150=("ordinary", 150, 45, "right"), wrong=("ordinary", 150, 45, "wrong"), o1000=("ordinary", 1000, 45, "right"), flat=("ordinary", 150, 20, "right"), b150=("bed", 150, 45, "right"), b300=("bed", 300, 45, "right"), b1000=("bed", 1000, 45, "right"), bflat=("bed", 150, 20, "right"))
FULL, LOW, MID, IN, STOP = (12, 25, 41), (2, 3, 4), (6, 11, 14), (20, 38, 55), (8, 19, 23)
# five made-up tables: line -> three tries (mm after 10, 20, 40 turns), and the door of the page
TABLES = dict(
    yes=(dict(o150=[FULL, IN, MID], wrong=[LOW, LOW, LOW], o1000=[IN, IN, IN], flat=[FULL, FULL, LOW]), "yes"),
    only_dug=(dict(o150=[LOW, LOW, LOW], wrong=[LOW, LOW, LOW], o1000=[LOW, LOW, LOW], flat=[LOW, LOW, LOW], b150=[FULL, FULL, IN], b300=[IN, IN, IN], b1000=[IN, IN, IN], bflat=[FULL, FULL, MID]), "half"),
    not_flat=(dict(o150=[FULL, FULL, IN], wrong=[LOW, LOW, LOW], o1000=[IN, IN, IN], flat=[LOW, MID, FULL]), "half"),
    no=(dict(o150=[LOW, LOW, LOW], wrong=[LOW, LOW, LOW], o1000=[LOW, (4, 7, 9), LOW], flat=[LOW, LOW, LOW], b150=[LOW, LOW, LOW], b300=[LOW, LOW, LOW], b1000=[LOW, (3, 6, 8), LOW], bflat=[LOW, LOW, LOW]), "no"),
    bed_open=(dict(o150=[LOW, LOW, LOW], wrong=[LOW, LOW, LOW], o1000=[LOW, LOW, (5, 8, 9)], flat=[LOW, LOW, LOW]), "few"),
    hand=(dict(o150=[FULL, FULL, FULL], wrong=[(11, 22, 36), (9, 20, 34), (12, 24, 38)], o1000=[IN, IN, IN], flat=[FULL, FULL, FULL]), "hand"),      # the page: HALF
    between=(dict(o150=[LOW, LOW, LOW], wrong=[LOW, LOW, LOW], o1000=[MID, MID, LOW], flat=[LOW, LOW, LOW]), "half"))


@pytest.mark.parametrize("n", TABLES)
def test_program_takes_the_door_of_the_page(n):
    t, door = TABLES[n]; rows = []
    for k, tries in t.items():
        g, push, lean, way = L[k]
        for a, b, c in tries: rows.append(dict(part="first", wet="moist", ground=g, push_g=push, lean_deg=lean, turned=way, mm10=a, mm20=b, mm40=c, going="yes" if c > b + 2 else "no", left_out=""))
    assert A.do_s2(rows)["door"] == door


def test_page_says_the_rule():
    t = " ".join(PdfReader(H + "/THREE_DOORS.pdf").pages[0].extract_text().split())
    for w in ("past 2 cm and still going", "under 1 cm after 40 turns", "at least 2 of 3 are a yes, AND flat at least 2 of 3 are a yes", "at least 1 cm deeper than the WRONG way", "all 3 tries in ordinary ground AND all 3 in the dug bed", "Fewer than 5 of 10", "no door yet", "HALF until it is done"): assert w in t, w
    S = A.SMALL; assert (S["bite_yes_mm"], S["bite_no_mm"], S["wrong_mm"], S["again_n"], S["again_share"]) == (20, 10, 10, 10, 0.5) and 1 / 3 < S["bite_share"] <= 2 / 3
