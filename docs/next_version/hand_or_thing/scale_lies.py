"""Ways a luggage scale lies, and how many verdicts of our pages each of them turns round.   python scale_lies.py > scale_lies.txt     CALCULATED, the lies and the scatter are GUESSED where no manual says them
Every imagined place is read twice: by a true scale and by the lying one. Small screw: gardens of others.py. Sand: the machine line of page 12, truth 1.7 kg (0.7 to 4.2). Scoop: mark 4.3 kg, truth 5.5 (3 to 7). Garden: which piece holds more, only ratios inside a round."""
import os; from others import *
R0 = lambda s: np.random.default_rng(s)
LIES = {"shows pounds, nobody sees it": lambda x, r: x * 2.205, "locks on the first steady number, 60 to 95 % of the highest": lambda x, r: x * r.uniform(.6, .95, np.shape(x)), "switched on with a tight cord: 0.3 to 1 kg too low": lambda x, r: np.maximum(0, x - r.uniform(.3, 1.)), "cord 20 degrees upwards (reads the cord, not the level part)": lambda x, r: x / math.cos(math.radians(20)), "scale 5 % off": lambda x, r: x * 1.05, "last digit rounded to 0.1": lambda x, r: np.round(x, 1), "shown zero is 0.1 kg off": lambda x, r: x + .1}
def screw_(T, f):
    r = R0(4); q = R0(9); bad = []; door = lambda h6, h9: "go" if (h9 >= 2.5).sum() >= 2 or (h6 >= 1.8).sum() >= 2 else "wheels" if (h9 >= 1.5).sum() >= 2 else "no"
    for w in (0, 1):
        for k in range(T.shape[2]):
            for _ in range(6): s = np.exp(r.normal(0, .25, (2, 3))); a, b = (np.interp(p, P, T[w, :, k]) * s[i] for i, p in enumerate((.6, .9))); bad.append(door(a, b) != door(f(a, q), f(b, q)))
    return 100 * np.mean(bad)
def sand_(f):
    r = R0(5); q = R0(9); bad = []; say = lambda x: "possible" if x < 2.1 else "close" if x <= 2.9 else "none"
    for _ in range(N): t = np.maximum(0, 1.7 * math.exp(r.normal(0, .7)) - .7) * np.exp(r.normal(0, .235, 6)); bad.append(say(np.median(t) + .7) != say(np.median(f(t, q)) + .7))
    return 100 * np.mean(bad)
def scoop_(f):
    r = R0(6); q = R0(9); bad = []
    for _ in range(N): t = max(.5, r.normal(5.1, 1.55)) * np.exp(r.normal(0, .2, 5)); bad.append((np.median(t) >= 4.3) != (np.median(f(t, q)) >= 4.3))
    return 100 * np.mean(bad)
def garden_(f):
    r = R0(7); q = R0(9); bad = []
    for _ in range(N // 2): m = math.exp(r.normal(.1, .3)); a = 6 * np.exp(r.normal(0, .3, 12)); b = 6 * m * np.exp(r.normal(0, .3, 12)); w = lambda x, y: (y > x).sum() >= 10; bad.append(w(a, b) != w(f(a, q), f(b, q)))
    return 100 * np.mean(bad)
if __name__ == "__main__":
    with Pool(4) as p: T = np.array(p.map(grid, [(q, w) for w in (0, 1) for q in P], chunksize=1)).reshape(2, len(P), -1) / 9.81
    print("another verdict, of 100: small screw | sand, turned wheels | scoop | garden, which piece holds more (10 of 12 rounds)")
    for n, f in LIES.items(): print(f"{n:62s} {screw_(T, f):4.0f} | {sand_(f):4.0f} | {scoop_(f):4.0f} | {garden_(f):4.0f}", flush=True)
