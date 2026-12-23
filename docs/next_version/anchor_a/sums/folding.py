"""The rejected idea: a flat folding anchor with two blades on a hinge (works on both sides). It lies flat and the blades must open by themselves.
Heel plate = small cross plate at the hinge that should lift the back and push the points down. python folding.py part"""
import sys; from heads import *
def fold(hp, wp, m=.075): return Anchor("folding", .12, .11, .0024, .18, .010, .005, 32, m, .1, .08, .6e-3, .35, .2, hp, wp)
J = [("no heel plate", fold(0, 0)), ("heel plate 12 x 50 mm", fold(.012, .05)), ("heel plate 18 x 60 mm", fold(.018, .06)), ("heel plate 18 x 60 mm, 150 g", fold(.018, .06, .15))]
if __name__ == "__main__":
    n, a = J[int(sys.argv[1])]; o = {}
    for k, L in S.items(): f = np.array([run(a, s, .6, .002, line0=3.5, closed=True)[:, 1].max() for s in L]); o[k] = (np.mean(f >= NEED.get(k, 75)), np.median(f), np.quantile(f, .1), np.quantile(f, .9))
    print(f"{n:30}", txt(o))
