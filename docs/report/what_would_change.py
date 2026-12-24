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


if __name__ == "__main__":
    print("3 kg rover, of 100 imagined places: screw set first / scoop / no machine")
    for k, v in table().items():
        print(f"  {k:24s} " + " / ".join(f"{x:3d}" for x in v))
    print(f"none falls under 50 when the turned cart needs less than: {turning(cart, 0.3, 4.0)} kg")
    print(f"none falls under 50 when the scoop holds at least: {turning(scoop, 3.0, 7.0)} kg")
    print("all three measured (cart kg, scoop kg, screw): screw / scoop / no machine")
    for c, h, p, v in cases():
        print(f"  cart {c}, scoop {h}, screw {'passes' if p else 'fails':6s} " + " / ".join(f"{x:3d}" for x in v))
