"""A locked wheel needs 0.5 to 0.97 of its weight, not 0.84 to 0.97. What moves?   python locked_from_half.py > locked_from_half.txt   (two minutes)
Three laboratories, one wheel each, dry sand or soil like it, NOT dug in. Read off their figures and divided by us: ../../report/pull_to_weight/pull_to_weight.csv, lines 9 to 11.
Until 24 December only the first stood in our sums. Everything about our cart and our rover is CALCULATED from GUESSES. Nobody has pulled."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H, os.path.join(H, "../which_way")]
#      who, wheel height mm, sunk mm, share low / middle / high
LABS = (("Fujiwara 2020, 17 cm wheel", 170, (20, 45), (.84, .90, .97)), ("Ding 2013, 31 cm", 315, (19, 24), (.71, .77, .82)), ("Jia 2024, 25 cm", 250, (28, 28), (.51, .61, .68)))
MID = sum(x[3][1] for x in LABS) / 3; LOW, HIGH = .5, .97; LINE = 2.1; CART = 5.
OLD, NEW = (5.0, 4.0, 11.5), (4.3, 2.5, 11.5)          # locked cart, kg: best, low, high. NEW: the wall of sand as before (sand_short.locked), under it the mean of the three laboratories in place of 0.9; low end 0.5 x 5 kg
SC = (.235, .3, .35)                                    # one pull against the next
phi = lambda z: .5 * math.erfc(-z / math.sqrt(2))
under = lambda true, s: phi(math.log(LINE / true) / s)  # chance that one pull shows less than 2.1 kg
def drawn(g, n=400000, seed=4):
    """true pull of the locked cart, kg: middle = best guess, 1 of 10 under the low end, 1 of 10 over the high end"""
    r = np.random.default_rng(seed); z = r.standard_normal(n); b, l, h = (math.log(x) for x in g); return np.exp(b + z * np.where(z < 0, b - l, h - b) / 1.2816)
def thrown(g, s, seed=5):
    """of 100 mornings with a cart that IS dug in to the axles: one of the two locked pulls (or both) under 2.1 kg"""
    x = drawn(g); r = np.random.default_rng(seed); e = lambda: np.exp(s * r.standard_normal(len(x))); return 100 * np.mean((x * e() < LINE) | (x * e() < LINE))
def shallow(s, seed=6, n=400000):
    """of 100 mornings with a cart that is NOT dug in, locked wheels as deep as in the laboratories: both locked pulls 2.1 kg or more, so the rule says 'it was stuck'"""
    r = np.random.default_rng(seed); x = CART * r.uniform(LOW, HIGH, n); e = lambda: np.exp(s * r.standard_normal(n)); return 100 * np.mean((x * e() >= LINE) & (x * e() >= LINE))
def rover():
    """the sum behind 58 of 100 (one_rule.py), 3 and 5 kg, with the blocked end of the drag drawn anew"""
    from one_rule import rule
    N = 100000; u = np.random.default_rng(77).uniform(LOW, HIGH, N); o = []
    deep, deep0 = (np.maximum(drawn(g, N, 78) / CART, .37) for g in (NEW, OLD))          # never under what turning wheels can push by themselves
    for name, kw, f in (("as it is: blocked end 0.97", {}, None), ("blocked end anywhere from 0.5 to 0.97", dict(drag=(.12, u)), None), ("blocked end 0.5 everywhere (as kind as it can be)", dict(drag=(.12, .5)), None),
                        ("blocked end as we guess for the DUG IN cart, 0.5 to 2.3, middle 0.86", dict(drag=(.12, deep)), None),
                        ("the same with the guess until now, 0.8 to 2.3, middle 1.0", dict(drag=(.12, deep0)), None),
                        ("wheels blocked while we pull, 0.71 to 0.97 (old)", dict(wheels="blocked"), None), ("wheels blocked while we pull, 0.5 to 0.97 (new)", dict(wheels="blocked"), u), ("careful, turning wheels need 0.6", dict(wheels="careful"), None)):
        for kg in (3, 5):
            def put(w):
                if f is None: return
                r = np.random.default_rng(9); z = lambda s: np.exp(s * r.standard_normal(N)); w["free"][:] = f; w["driven"][:] = f; w["o_cart"] = f * z(.2) * z(.3 / 8 ** .5); w["o_turned"] = f * z(.2) * z(.3 / 8 ** .5) + .05 * r.standard_normal(N)
            o.append((name, kg, rule(kg, f=put, **kw)[0]))
    return o
if __name__ == "__main__":
    print("MEASURED by others, one locked wheel, pull / weight on it, and how deep it stood in wheel heights (to the axle = 0.50)")
    for n, d, z, s in LABS: print(f"  {n:28s} {s[0]:.2f} to {s[2]:.2f}, middle {s[1]:.2f}   {z[0]/d:.2f} to {z[1]/d:.2f} deep")
    print(f"  mean of the three middles {MID:.2f} (we took 0.9)")
    print(f"\nLOCKED CART of 5 kg, best (low to high): before {OLD[0]} ({OLD[1]} to {OLD[2]}), now {NEW[0]} ({NEW[1]} to {NEW[2]}) kg.  0.9 -> {MID:.2f} takes {(.9-MID)*CART:.1f} kg off")
    print("\nPAGE 12: 'Both L 2.1 kg or more? Less: the cart was hardly stuck.'  One pull scatters " + " / ".join(f"{100*s:.0f} %" for s in SC))
    for t in (2.5, 3.0, 3.5, 4.3, 5.0): print(f"  cart dug in, truly {t} kg: one locked pull under 2.1 in " + " / ".join(f"{100*under(t, s):.0f}" for s in SC) + " of 100, one of the two in " + " / ".join(f"{100*(1-(1-under(t, s))**2):.0f}" for s in SC))
    print("  GOOD mornings thrown away, cart dug in, all truths we hold possible:  before " + " / ".join(f"{thrown(OLD, s):.0f}" for s in SC) + ", now " + " / ".join(f"{thrown(NEW, s):.0f}" for s in SC) + " of 100")
    print("  BAD mornings let through, cart hardly sunk, wheels locked, as deep as in the laboratories: " + " / ".join(f"{shallow(s):.0f}" for s in SC) + " of 100")
    print("\nWHOLE ROVER, of 100 imagined places: screw / scoop / none")
    for n, kg, y in rover(): print(f"  {kg} kg  {n:70s} {y[0]:3.0f} / {y[1]+y[2]:3.0f} / {y[3]:3.0f}")
    import pull
    print("\nHEAVIEST ROVER with DEAD wheels that a pull frees, level, dug in: best (low end 0.8 of the weight / low end 0.5), kg in all")
    for p in (30, 40, 55, 75, 150): print(f"  {p:3d} N: {pull.frees(p, 1, 0):.0f}  ({pull.frees(p, 0, 0):.0f} / {p/9.81/LOW:.0f})")
    print("\nTHE SCOOP'S 4.3 kg = 1.5 x half the weight of 3 kg and what stands on it. No locked wheel is in it. Scoop 5.5 kg / locked cart: before %.1f, now %.1f" % (5.5 / OLD[0], 5.5 / NEW[0]))
