"""From which measured number on is "most likely build none of our machines" no longer true?   python what_would_change.py > what_would_change.txt
The sum is docs/next_version/which_way (one_rule.py, 100,000 imagined places, 3 kg rover, fixed seeds), unchanged. Here one measurement at a time is set to a number
and everything else stays our guess. "No machine" counts as turned round when fewer than 50 of 100 imagined places end with none. Nothing here is measured."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../next_version/which_way")); sys.dont_write_bytecode = True
from one_rule import rule; from tree import G


def cart(kg):
    """sand morning 1: the pull on the 5 kg cart, wheels turned, is kg (helper's push added). This IS the test result, so the sum's own door
    (half the weight) judges it as it stands. A cart with free or locked wheels never needs less than with turned ones."""
    def f(w):
        w["o_turned"] = np.full(len(w["o_turned"]), kg / 5); w["o_cart"] = np.maximum(w["o_cart"], kg / 5)
    return f


def scoop(kg):
    """sand morning 2: the middle pull of the 140 g scoop is kg"""
    def f(w):
        w["o_scoop"] = np.full(len(w["o_scoop"]), kg * G)
    return f


def screw(ok):
    """first hour: the small screw passes (2 of the first 3, then 8 of 10 more, 2.5 kg) or fails"""
    def f(w):
        w["o_screw3"][:] = 3 if ok else 0; w["o_screw10"][:] = 10 if ok else 0
    return f


def shares(f=None):
    s, thrown, laid, none = rule(3, f=f)[0]
    return round(s), round(thrown + laid), round(none)


def table():
    """name of the case -> (screw, scoop, none) of 100"""
    T = {"as it is": shares()}
    for k in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0):
        T[f"cart turned {k} kg"] = shares(cart(k))
    for k in (0.0, 4.0, 4.3, 4.5, 6.0, 8.0):
        T[f"scoop {k} kg"] = shares(scoop(k))
    T["screw passes"] = shares(screw(True)); T["screw fails"] = shares(screw(False))
    return T


def mine(sand_text, screw_answer):
    """what the three numbers of 11 January say, by the rules on the page WHAT_WOULD_CHANGE_THE_ANSWER. screw_answer: pass, fail or open"""
    import csv, re, statistics as st
    push = re.search(r"helper_push_kg=([\d.]+)", sand_text); rows = list(csv.DictReader(l for l in sand_text.splitlines() if l.strip() and not l.startswith("#")))
    num = lambda piece, col: [float(q[col]) for q in rows if q["piece"].strip().lower() == piece and q["end"].strip().lower() in ("out", "limit") and q[col].strip()]
    turned, scoop_ = num("cart turned", "kg_first_5cm"), num("one scoop", "kg_60_to_120cm"); o, wait = [], []
    a = st.median(turned) + float(push[1] if push else 0.7) if len(turned) >= 6 else None
    c = st.median(scoop_) if len(scoop_) >= 5 else None
    o.append(f"A cart, turned: {a:.1f} kg" + ("" if push else " (no push in the file, 0.7 taken as on the sheet)") if a is not None else f"A cart, turned: {len(turned)} of 6 pulls")
    o.append(f"B screw: {screw_answer}")
    o.append(f"C scoop: {c:.1f} kg" if c is not None else f"C scoop: {len(scoop_)} of 5 rounds")
    if a is None: wait.append("the cart has not all its pulls")
    elif 2.1 <= round(a, 2) <= 2.9: wait.append("the cart is too close to call (2.1 to 2.9 kg)")
    if screw_answer == "open": wait.append("the screw's test is not finished")
    if c is None: wait.append("the scoop has not all its rounds")
    elif 4.25 <= c < 4.4: wait.append("the scoop is too close to call (about 4.3 kg)")
    if wait: return o + ["NO ANSWER YET: " + "; ".join(wait) + "."]
    good = a < 2.5, screw_answer == "pass", c >= 4.4
    return o + ["ANSWER: " + ("build none" if not good[0] else "the small screw" if good[1] else "the scoop, laid out by hand" if good[2] else "build none") + ". One garden and one sandbox: an answer for these places only."]


def turning(make, lo, hi):
    """the number, to 0.05 kg, at which "none" crosses 50; None if it does not between lo and hi"""
    above = lambda x: shares(make(x))[2] >= 50
    if above(lo) == above(hi):
        return None
    for x in np.arange(lo, hi + .001, .05):
        if above(x) != above(lo):
            return round(float(x), 2)


def together(c, s_, w):
    """several measurements at once"""
    def f(world):
        for g in (c, s_, w):
            g(world)
    return f


def cases():
    """2 x 2 x 2: cart under or over 2.5 kg (shown with 1.5 and 3.0), scoop holds or not (5.5 and 3.0), screw passes or fails"""
    return [(c, h, p, shares(together(cart(c), scoop(h), screw(p)))) for c in (1.5, 3.0) for h in (5.5, 3.0) for p in (True, False)]


if __name__ == "__main__" and "--mine" in sys.argv:
    files = [a for a in sys.argv[sys.argv.index("--mine") + 1:] if not a.startswith("--") and a not in ("pass", "fail", "open")]
    screw_is = sys.argv[sys.argv.index("--screw") + 1] if "--screw" in sys.argv else "open"
    assert files and screw_is in ("pass", "fail", "open"), "python3 what_would_change.py --mine sand_short.csv --screw pass|fail|open"
    print("\n".join(mine("\n".join(open(f, encoding="utf-8-sig").read() for f in files) if len(files) == 1 else "\n".join([open(files[0], encoding="utf-8-sig").read()] + ["\n".join(open(f, encoding="utf-8-sig").read().splitlines()[2:]) for f in files[1:]]), screw_is)))
    sys.exit(0)
if __name__ == "__main__":
    print("3 kg rover, of 100 imagined places: screw set first / scoop / no machine")
    for k, v in table().items():
        print(f"  {k:24s} " + " / ".join(f"{x:3d}" for x in v))
    print(f"none falls under 50 when the turned cart needs less than: {turning(cart, 0.3, 4.0)} kg")
    print(f"none falls under 50 when the scoop holds at least: {turning(scoop, 3.0, 7.0)} kg")
    print("all three measured (cart kg, scoop kg, screw): screw / scoop / no machine")
    for c, h, p, v in cases():
        print(f"  cart {c}, scoop {h}, screw {'passes' if p else 'fails':6s} " + " / ".join(f"{x:3d}" for x in v))
