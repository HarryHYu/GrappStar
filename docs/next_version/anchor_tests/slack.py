"""What does slack between the two sticks cost?   python slack.py > slack.txt      (writes slack.json, seconds)   CALCULATED from GUESSED curves, nothing of ours has been pulled
free_tricks.py GUESSED one number: two sticks give 0.85 of their sum, because they never pull at their best at the same moment. Here that number is worked out from the way both sticks move.
One stick, 25 mm thick, 8 cm deep, stiff, turns about a point below the ground. At every depth the soil pushes back with the project's own largest pressure (stick.py) times a curve of the way: up with the
square root until PEAK mm, then down to REST of it at four times that way. Leaning stick: hold falls with the square of its cosine. The back stick starts when slack and stretch of the cord are used up.
PEAK for soils that stick together: 2.5 to 10 mm = 8 y50, y50 = 2.5 x strain x thickness, strain 0.005 (stiff) to 0.02 (soft), the usual rule for piles in clay (Matlock 1970), quoted from memory.
PEAK for sand and every REST: GUESSED. STRETCH: the guide's own limit for the cord, 2 m get 2 cm longer at 5 kg."""
import json, math, os, numpy as np, predict as P
ST, Q, G = P.ST, P.Q, 9.81; L, E, N = .08, P.E, 24; STRETCH = .02 / 5 * .25 / 2           # m per kg for 25 cm of cord
PEAK = dict(sand_dry=(1, 5), sand_damp=(1, 5), bed_dug=(5, 10), loam_settled=(2.5, 8), lawn_hard=(2.5, 5)); REST = dict(sand_dry=(.8, 1), sand_damp=(.5, 1), bed_dug=(.8, 1), loam_settled=(.5, 1), lawn_hard=(.3, 1))
Z = (np.arange(N) + .5) * L / N; O = Q.outline("thick_stick"); W = np.array([2e-3 * O(z * 1e3) for z in Z]); X = np.linspace(0, .06, 241)


def g(y, yp, rest): a = np.abs(y) / yp; return np.sign(y) * np.where(a < 1, np.sqrt(a), np.clip(1 - (1 - rest) * (a - 1) / 3, rest, 1))


def curve(soil, yp, rest, k):
    """hold in kg at the way X of the cord"""
    c, ph, ga = soil; p = np.array([ST.press(z, w, c, ph, ga, "hansen") for z, w in zip(Z, W)]) * L / N * ST.BEST.get(k, 1) / G; z0 = np.linspace(.03, .08, 101)[:, None]; T = [0.]
    for x in X[1:]: q = p * g(x * (1 - (Z + E) / (z0 + E)), yp, rest); i = int(np.argmin(np.abs((q * (Z + E)).sum(1)))); T.append(q[i].sum() * math.cos(math.atan(x / (z0[i, 0] + E))) ** 2)
    return np.array(T)


def share(F, B, slack):
    """best moment of both together / sum of the two best holds"""
    x = X + slack + STRETCH * B; x = np.maximum.accumulate(x); b = np.interp(X, x, B, left=0.); b[X < slack] = 0; return float((F + b).max() / (F.max() + B.max()))


def cases(k, n=60, seed=3, none=False):
    r = np.random.default_rng(seed); o = []
    for s in ST.soils(k, n): v = [curve(s, r.uniform(*PEAK[k]) / 1e3, (0 if none else 1) * r.uniform(*REST[k]), k) for _ in (1, 2)]; m = np.exp(P_SC * r.standard_normal(2)); o.append((v[0] * m[0], v[1] * m[1]))
    return o


import howmany; P_SC = howmany.scatter()
def sag(s, l=.25): return 8 * s * s / (3 * l)                          # cord 25 cm long that hangs or bows s in the middle: so much slack


if __name__ == "__main__":
    J = {}; print("best moment of both / sum of both best holds: middle (unlucky 10 of 100 to lucky 10 of 100). 0.85 was guessed. One stick alone is about 0.5 to 0.6 here (the better of the two)")
    print(f"   {'':14s}" + "".join(f"{f'{s} cm':>22s}" for s in (0, .1, .5, 1, 2)) + f"{'one alone':>14s}   way of the cord at the best hold of one, mm")
    for k in P.SOILS:
        C = cases(k); t = ""; J[k] = {}
        for s in (0, .1, .5, 1, 2): v = [share(F, B, s / 100) for F, B in C]; q = [float(x) for x in np.percentile(v, (50, 10, 90))]; J[k][str(s)] = q; t += f"{q[0]:10.2f} ({q[1]:.2f} to {q[2]:.2f})"[-22:].rjust(22)
        a = float(np.median([F.max() / (F.max() + B.max()) for F, B in C])); w = [float(x) for x in np.percentile([1e3 * X[int(F.argmax())] for F, _ in C], (10, 50, 90))]; J[k]["front"], J[k]["way"] = a, w; print(f"   {P.SOILS[k]:14s}{t}{a:14.2f}   {w[1]:.0f} ({w[0]:.0f} to {w[2]:.0f})")
    J["none_left"] = {}; print("\nthe hardest case: a stick that has given way soon holds nothing at all (rest 0), 10 of 100 unlucky: " )
    for k in P.SOILS: C = cases(k, none=True); J["none_left"][k] = {str(s): float(np.percentile([share(F, B, s / 100) for F, B in C], 10)) for s in (0, .1, .5, 1, 2)}; print(f"   {P.SOILS[k]:14s}" + ", ".join(f"{s} cm {v:.2f}" for s, v in J["none_left"][k].items()))
    print("\nslack hidden in a cord 25 cm long that bows in the middle by: " + ", ".join(f"{b} cm = {1e3*sag(b/100):.1f} mm" for b in (.5, 1, 2, 3))); J["sag_mm"] = {str(b): 1e3 * sag(b / 100) for b in (.5, 1, 2, 3)}
    J["one"] = {k: float(np.median([c.max() for f in cases(k) for c in f])) for k in P.SOILS}; J["low"] = {k: float(np.percentile([c.max() for f in cases(k) for c in f], 10)) for k in P.SOILS}
    print("best hold of one, kg, middle and unlucky: " + ", ".join(f"{P.SOILS[k]} {J['one'][k]:.1f} / {J['low'][k]:.1f}" for k in P.SOILS) + "   -> a pull of 2 kg before the test tears one stick out where that is under 2")
    J["pre"] = {k: 100 * float(np.mean([min(F.max(), B.max()) < 2 for F, B in cases(k)])) for k in P.SOILS}; print("a stick is lost by 2 kg on it alone, of 100: " + ", ".join(f"{P.SOILS[k]} {v:.0f}" for k, v in J["pre"].items()))
    J["high_groove_mm"] = 1e3 * (math.hypot(.25, .05) - .25); print(f"cord tied while the front stick still stands 5 cm too high: {J['high_groove_mm']:.0f} mm of slack once it is in")
    f = lambda x: .5 * (1 + math.erf(x / 2 ** .5)); w = f(math.log(1.7) / (P_SC * 2 ** .5)); J["wins"] = dict(luck6=100 * 8 / 128, luck7=100 / 128, true6=100 * (w ** 7 + 7 * w ** 6 * (1 - w)), low=1.7 / math.exp(2.447 * P_SC * 2 ** .5 / 7 ** .5), high=1.7 * math.exp(2.447 * P_SC * 2 ** .5 / 7 ** .5))
    print("seven rounds: two win 6 or 7 by pure luck in %.0f of 100, 7 in %.0f; if two really hold 1.7 times one, they win 6 or 7 in %.0f of 100, and the range for the ratio is about %.1f to %.1f" % tuple(J["wins"][a] for a in ("luck6", "luck7", "true6", "low", "high")))
    J["scoops"] = dict(side_deg=math.degrees(math.atan(.175 / 2)), side40_deg=math.degrees(math.atan(.2 / 2)), stick_adds=100 * J["one"]["sand_dry"] / 5.5, one_of_two=100 * (1 - .15 ** 2), both=100 * .85 ** 2)
    print("two scoops 35 cm apart on two cords of 2 m: each is pulled %.1f degrees sideways (40 cm: %.1f). A stick beside a scoop adds at most %.0f %%. If one scoop holds in 85 of 100 and the two are independent: at least one %.0f, both %.0f" % tuple(J["scoops"].values()))
    json.dump(J, open(os.path.join(P.HERE, "slack.json"), "w"), indent=1)
