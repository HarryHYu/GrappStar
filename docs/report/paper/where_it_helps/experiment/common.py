"""What all programs of the experiment share. The car: 2 kg, 22 cm between the axles. SHARES are pulls divided by its weight, wheels in to the axles, level sand."""
import math, numpy as np
KG, BASE, RADIUS = 2., .22, .046; HEIGHTS = {"low": .23, "middle": .8, "high": 1.8}        # line over the floor the wheels stand on, in wheelbases. .23 = 5 cm, just over the sand. 1.8 is our launcher (55 cm) on a rover with axles 30 cm apart
CASES = [("low", "turning"), ("middle", "turning"), ("high", "turning"), ("low", "taped")]       # taped and a high line would only tip
DRIVEN = {"set 1, our guesses": (.43, 1.49), "set 2, grain simulation (stretched to 2 kg)": (1.00, 3.22), "set 3, published drag": (.68, 1.49)}      # wheels that push slowly themselves, taped
NEED = {k: (f, DRIVEN[k][1]) for k, f in zip(DRIVEN, (.67, 1.57, 1.00))}                   # wheels that only roll (Table 1 of the paper, set 2 stretched by 1.1), taped. THE EXPERIMENT
def tips(h): return BASE/2/(HEIGHTS[h]*BASE-.4*RADIUS)                                     # a / lever; the car sinks with its wheels


def tail(a, n, b, m):
    """Fisher, one side: chance that the first case frees a or more of n, the second b or fewer of m, if both are alike"""
    k = a+b; c = math.comb; return sum(c(n, i)*c(m, k-i) for i in range(a, min(n, k)+1) if 0 <= k-i <= m)/c(n+m, k)


def span(a, n, b, m, z=1.96):
    """Newcombe: 95 % interval of share a/n minus share b/m"""
    def w(x, n): p = x/n; q = z*z/n; r = z*math.sqrt(p*(1-p)/n+q/n/4); return (p+q/2-r)/(1+q), (p+q/2+r)/(1+q)
    p, q = a/n, b/m; (l1, u1), (l2, u2) = w(a, n), w(b, m); return p-q-math.sqrt((p-l1)**2+(u2-q)**2), p-q+math.sqrt((u1-p)**2+(q-l2)**2)


def shuffled(x, y, r, n=2000):
    """chance that mixing the labels gives as large a difference of the mean logarithms (x smaller than y)"""
    x, y = np.log(x), np.log(y); z = np.concatenate([x, y]); d = y.mean()-x.mean(); i = np.argsort(r.random((n, len(z))), 1); s = z[i]; return (1+np.sum(s[:, len(x):].mean(1)-s[:, :len(x)].mean(1) >= d-1e-12))/(n+1)


LIMIT = .025          # two main questions, 0.05 together
def verdict_height(a, n, b, m):
    """a of n free with the low line, b of m with the high one"""
    if tail(a, n, b, m) <= LIMIT: return "holds"
    return "WRONG" if span(a, n, b, m)[1] < .35 else "open"


def ratio(turn, tape):
    """taped / turning, middle (geometric) and 95 % interval, Welch. At least 3 % error of one reading"""
    x, y = np.log(turn), np.log(tape); a, b = max(np.var(x, ddof=1), .03**2)/len(x), max(np.var(y, ddof=1), .03**2)/len(y); v = (a+b)**2/(a*a/(len(x)-1)+b*b/(len(y)-1)); z = 1.96; t = z+(z**3+z)/4/v+(5*z**5+16*z**3+3*z)/96/v**2+(3*z**7+19*z**5+17*z**3-15*z)/384/v**3
    d, s = y.mean()-x.mean(), t*math.sqrt(a+b); return math.exp(d), math.exp(d-s), math.exp(d+s)


def verdict_wheels(turn, tape, r, tipped=0.):
    """pulls at the low line; tipped: share of tries that tipped, the larger of the two groups; their true pull is higher, so many of them forbid the word WRONG"""
    if len(turn) < 3 or len(tape) < 3: return "open"
    if shuffled(turn, tape, r) <= LIMIT: return "holds"
    return "WRONG" if ratio(turn, tape)[2] < 1.5 and tipped <= .2 else "open"
