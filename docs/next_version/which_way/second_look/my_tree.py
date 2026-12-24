"""The decision sum built again, from the inputs only.   python my_tree.py > my_tree.txt
Written BEFORE reading RULES.md, tree.py, one_rule.py or second_program.py. The old answer (58 / 32 / 10) and its table of inputs were known, so it is a second look, not a blind one.
Everything is CALCULATED from GUESSES. Nobody has pulled anything."""
import statistics, numpy as np
G, N = 9.81, 400000; K = lambda sure: statistics.NormalDist().inv_cdf(.5+sure/200)
def drawn(r, best, low, high, sure):
    z = r.standard_normal(N); b, l, h = map(np.log, (best, low, high)); return np.exp(b+z*np.where(z < 0, b-l, h-b)/K(sure))
# input: best, low, high, how sure. Source
OWN = (.34, .14, .84, 60)       # pull / weight, wheels turned slowly, cart dug in: SAND_DAY.md, 1.7 (0.7 to 4.2) kg for 5 kg. JUDGEMENT
OTHERS = (.60, .46, .90, 40)    # the same, "if the numbers of others fit": 3.0 (2.3 to 4.5) kg. One jerk on a car, one army rule for tracks
SCOOP = (55, 30, 90, 80)        # N, 140 g scoop laid by hand, once it digs: SYSTEM_SUM.md. CALCULATED
LIGHT = (30, 22, 38, 60)        # N, 104 g scoop after 66 cm: two sums. CALCULATED
DIGS = .85                      # it digs in at all (10 to 100 of 100): THROWN.md. CALCULATED
SCREW = (.9, .2, 3, 65)         # kg, long point pressed by hand with 0.9 kg, at the depth it reaches: TEST_SHEET.md. CALCULATED, high sum
TOP, WINCH, RESERVE = .45, 21, 1.5      # kg of machine, N of the small winch, how much more the anchor must hold
def run(kg=3, share=OWN, mix=None, scoop=SCOOP, digs=DIGS, screw=SCREW, low=0., reserve=RESERVE, winch=WINCH, seed=3):
    """mix: part of the places in which the others' number is the truth. low: part of the places in which the screw does not hold at all (the low sum)"""
    r = np.random.default_rng(seed); a, b = drawn(r, *share), drawn(r, *OTHERS); u = r.random(N); s = np.where(u < (mix or 0), b, a); need = s*(kg+TOP)*G
    h1 = drawn(r, *scoop)*(r.random(N) < digs); push = min(kg*.3, 1.5)/.9; h2 = drawn(r, *screw)*G*push*(r.random(N) >= low); ok = need <= winch
    A = ok & (h2 >= reserve*need); B = ok & ~A & (h1 >= reserve*need); f = lambda x: 100*x.mean(); return f(~A & ~B), f(B), f(A), float(np.median(need))
def show(name, **k): n, s, c, p = run(**k); print(f"{name:72s} none {n:3.0f}   scoop by hand {s:3.0f}   screw {c:3.0f}   pull needed, middle {p:4.0f} N")
if __name__ == "__main__":
    print("3 kg rover, level sand, of 100 imagined places. A machine counts when its anchor holds 1.5 times the need and the small winch gives the need\n")
    show("OUR guess for turning wheels, 140 g scoop"); show("the same, light 104 g scoop", scoop=LIGHT); show("half of the places: the numbers of others", mix=.5); show("half others, light scoop", mix=.5, scoop=LIGHT); show("only the numbers of others", mix=1.); show("low sum of the screw in half of the places", low=.5); show("low sum everywhere", low=1.); show("no reserve", reserve=1.)
    print("\nOther rovers"); [show(f"{kg} kg", kg=kg) for kg in (2, 3, 4, 5)]
    print("\nOne input at a time, low end / high end")
    for name, a, b in (("turning wheels need 0.2 / 0.6 of the weight in the middle", dict(share=(.2, .08, .5, 60)), dict(share=(.6, .25, 1.5, 60))), ("scoop digs in in 100 / 10 of 100", dict(digs=1.), dict(digs=.1)), ("scoop holds 90 / 30 N in the middle", dict(scoop=(90, 49, 147, 80)), dict(scoop=(30, 16, 49, 80))),
                       ("screw holds 3 / 0.2 kg in the middle", dict(screw=(3, .7, 10, 65)), dict(screw=(.2, .04, .7, 65))), ("winch 40 / 14 N", dict(winch=40), dict(winch=14)), ("reserve 1 / 2 times", dict(reserve=1.), dict(reserve=2.))): show(name+", low", **a); show(name+", high", **b)
