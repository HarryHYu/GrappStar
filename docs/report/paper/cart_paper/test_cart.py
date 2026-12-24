"""python3 -m pytest -q test_cart.py      does the cart program judge right? All numbers here are invented."""
import csv, math, os
import numpy as np, pytest
import cart
H = os.path.dirname(os.path.abspath(__file__))

def rows(ratio, scatter, seed=1, carts=("table", "outdoor"), n=None):
    r = np.random.default_rng(seed); out = []
    for c in carts:
        for i in range(n or cart.ROUNDS[c]):
            for k in ("blocked", "free"): out.append(dict(cart=c, round=i + 1, place=1 if (k == "blocked") == ((cart.ORDER[c] or "BFBBFF")[i % 8] == "B") else 2, kind=k, peak=cart.WEIGHT[c] * cart.THREAD[c] * .6 * (ratio if k == "blocked" else 1) * math.exp(r.normal(0, scatter)), end="", weight=cart.WEIGHT[c], thread=cart.THREAD[c], limit=0, left_out="", note=""))
    return out

def test_the_ratio_by_hand():
    t = rows(1, 0); k = 0
    for q in t:
        if q["kind"] == "blocked": q["peak"] *= (2, 2, 2, 2, 8, 8, 8, 8)[k % 8]; k += 1                                     # ln 2 and ln 8: middle ln 4, sd ln 2 x root(8/7)
    m, lo, hi = cart.analyse(t)["table"]["ratio"]; half = 2.3646 * math.log(2) * (8 / 7) ** .5 / 8 ** .5
    assert m == pytest.approx(4) and hi == pytest.approx(4 * math.exp(half), rel=1e-3) and lo == pytest.approx(4 / math.exp(half), rel=1e-3)

def test_false_alarms_and_power():
    a = [cart.analyse(rows(1, .3, s)) for s in range(1500)]; assert np.mean([any(q[c]["verdict"] != "not decided" for c in q) for q in a]) < .065    # at least one wrong name in two carts
    b = [cart.analyse(rows(2, .3, s)) for s in range(600)]; seen = lambda c: np.mean([q[c]["verdict"] == "free wheels needed less" for q in b]); assert seen("table") > .9 and .82 < seen("outdoor") < .94     # six rounds see less than eight
    assert "free wheels needed more" in {cart.analyse(rows(.4, .2, s))["table"]["verdict"] for s in range(5)}

def test_the_range_catches_the_truth():
    hit = [q[0][1] < 1.6 < q[0][2] for q in ((cart.analyse(rows(1.6, .3, s, ("table",)))["table"]["ratio"],) for s in range(1500))]; assert .93 < np.mean(hit) < .97

def test_spoiled_and_limit():
    t = rows(2, .1); t[0]["left_out"] = "thread off"; assert cart.analyse(t)["table"]["n"] == 7                             # half a round does not count
    t = rows(2, .1); t.append(dict(t[0]))
    with pytest.raises(SystemExit): cart.analyse(t)
    t = rows(2, .05); [q.update(limit=1) for q in t if q["kind"] == "blocked"]; assert cart.analyse(t)["table"]["verdict"] == "free wheels needed less"   # 8 of 8 is enough
    k = [q for q in t if q["cart"] == "table"]; k[0]["peak"], k[1]["peak"] = k[1]["peak"], k[0]["peak"]; assert cart.analyse(t)["table"]["verdict"] == "not decided"     # 7 of 8, two sided, two carts
    assert "ratio" not in cart.analyse(rows(2, .1, n=4))["table"]

def test_the_range_of_six_rounds_by_hand():
    t = rows(1, 0, carts=("outdoor",)); k = 0
    for q in t:
        if q["kind"] == "blocked": q["peak"] *= (1, 4, 4, 4, 4, 16)[k]; k += 1                                                # ln 4 in the middle, sd ln 4 x root(2/5)
    m, lo, hi = cart.analyse(t)["outdoor"]["ratio"]; assert m == pytest.approx(4) and hi == pytest.approx(4 * math.exp(1.0494 * math.log(4) * .4 ** .5), rel=1e-3)

def test_rounds_are_the_ones_on_the_sheets():
    S = open(os.path.join(H, "../../../next_version/which_ground/SAND_DAY.md"), encoding="utf-8").read(); P = open(os.path.join(H, "../CART_PAPER_PROTOCOL.md"), encoding="utf-8").read(); assert "| **Morning 1** | only the cart: turned | 6 rounds of 1 = 6, and locked as the first and the last pull |" in S and "the outside part is on no calendar any more" in P and "locked first in rounds 1, 4 and 5, free first in rounds 2, 3 and 6" in P          # the sand day no longer gives the outside part: it needs a morning of its own
    X = " ".join(open(os.path.join(H, "cart_paper.tex"), encoding="utf-8").read().split()); assert "eight rounds at the table and six outside" in X and "28 pulls in all" in X and "2.571" in X and cart.ROUNDS == {"table": 8, "outdoor": 6}
    t = rows(3, .05); [q.update(limit=1) for q in t if q["kind"] == "blocked"]; assert cart.analyse(t)["outdoor"]["verdict"] == "not decided"      # six rounds, all at the limit, and two carts: counting alone is not enough

def test_order_is_the_one_on_the_sheet():
    pypdf = pytest.importorskip("pypdf"); import re
    p = pypdf.PdfReader(os.path.join(H, "../../../next_version/wheel_test/WHEEL_TEST_SHEET.pdf")).pages
    o = re.findall(r"(?m)^\s*\d\s+(blocked|turning)\b", p[0].extract_text()); assert "".join("B" if q == "blocked" else "F" for q in o) == cart.ORDER["table"]

def test_pretend_is_marked_and_not_in_the_paper():
    assert all("PRETEND" in r["note"] for r in csv.DictReader(open(os.path.join(H, "pretend/PRETEND_pulls.csv"))))
    pypdf = pytest.importorskip("pypdf"); t = " ".join(q.extract_text() for q in pypdf.PdfReader(os.path.join(H, "cart_paper.pdf")).pages); assert "PRETEND" not in t.upper().replace("PRETEND DATA IS NOT", "") and "[MEASURE" in t

def test_the_sand_file_becomes_the_table_of_the_paper():
    t = "# helper_push_kg=0.7\nsoil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "".join(f"dry sand,{r},cart locked,5.0,4.0,out,INVENTED\ndry sand,{r},cart free,2.5,1.8,out,INVENTED\ndry sand,{r},cart turned,1.0,,out,INVENTED\n" for r in range(1, 7))
    q = cart.from_sand(t, 5.0); assert len(q) == 12 and {r["note"] for r in q} == {"PRETEND"} and [r["place"] for r in q[:2]] == [1, 2] and [r["place"] for r in q[2:4]] == [3, 2]
    r = cart.analyse(q)["outdoor"]; assert r["n"] == 6 and r["ratio"][0] == pytest.approx(2) and r["blocked"][0] == pytest.approx(1)

def test_too_few_rounds_still_gives_figures_and_says_so(tmp_path):
    """rain after three rounds: the figures show what was pulled, not which was more, and the paper gets no number to compare"""
    R = cart.analyse(rows(2, .1, carts=("outdoor",), n=3)); assert R["outdoor"]["n"] == 3 and len(R["outdoor"]["had"]) == 6 and "ratio" not in R["outdoor"]
    f = tmp_path / "PRETEND_rain.csv"; cart.save(str(f), rows(2, .1, carts=("outdoor",), n=3)); cart.main(["analyse", str(f), str(tmp_path / "out")])
    assert "noresult" in (tmp_path / "out" / "numbers.tex").read_text() and all((tmp_path / "out" / f"{n}.pdf").exists() for n in ("fig_pulls", "fig_ratio", "fig_end"))
