"""python3 -m pytest -q test_cart.py      does the cart program judge right? All numbers here are invented."""
import csv, math, os
import numpy as np, pytest
import cart
H = os.path.dirname(os.path.abspath(__file__))

def rows(ratio, scatter, seed=1, carts=("table", "outdoor"), n=8):
    r = np.random.default_rng(seed); out = []
    for c in carts:
        for i in range(n):
            for k in ("blocked", "free"): out.append(dict(cart=c, round=i + 1, place=1 if (k == "blocked") == (cart.ORDER[c][i % 8] == "B") else 2, kind=k, peak=cart.WEIGHT[c] * cart.THREAD[c] * .6 * (ratio if k == "blocked" else 1) * math.exp(r.normal(0, scatter)), end="", weight=cart.WEIGHT[c], thread=cart.THREAD[c], limit=0, left_out="", note=""))
    return out

def test_the_ratio_by_hand():
    t = rows(1, 0); k = 0
    for q in t:
        if q["kind"] == "blocked": q["peak"] *= (2, 2, 2, 2, 8, 8, 8, 8)[k % 8]; k += 1                                     # ln 2 and ln 8: middle ln 4, sd ln 2 x root(8/7)
    m, lo, hi = cart.analyse(t)["table"]["ratio"]; half = 2.3646 * math.log(2) * (8 / 7) ** .5 / 8 ** .5
    assert m == pytest.approx(4) and hi == pytest.approx(4 * math.exp(half), rel=1e-3) and lo == pytest.approx(4 / math.exp(half), rel=1e-3)

def test_false_alarms_and_power():
    a = [cart.analyse(rows(1, .3, s)) for s in range(1500)]; assert np.mean([any(q[c]["verdict"] != "not decided" for c in q) for q in a]) < .065    # at least one wrong name in two carts
    b = [cart.analyse(rows(2, .3, s))["outdoor"]["verdict"] for s in range(600)]; assert np.mean([v == "free wheels needed less" for v in b]) > .9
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

def test_order_is_the_one_on_the_sheet():
    pypdf = pytest.importorskip("pypdf"); import re
    p = pypdf.PdfReader(os.path.join(H, "../../../next_version/wheel_test/WHEEL_TEST_SHEET.pdf")).pages
    for page, c in zip(p, ("table", "outdoor")):
        o = re.findall(r"(?m)^\s*\d\s+(blocked|turning)\b", page.extract_text()); assert "".join("B" if q == "blocked" else "F" for q in o) == cart.ORDER[c]

def test_pretend_is_marked_and_not_in_the_paper():
    assert all("PRETEND" in r["note"] for r in csv.DictReader(open(os.path.join(H, "pretend/PRETEND_pulls.csv"))))
    pypdf = pytest.importorskip("pypdf"); t = " ".join(q.extract_text() for q in pypdf.PdfReader(os.path.join(H, "cart_paper.pdf")).pages); assert "PRETEND" not in t.upper().replace("PRETEND DATA IS NOT", "") and "[MEASURE" in t
