"""Is a "draw your own anchor" contest fair, and does thinking pay? 30 invented designs, four rules, unsteady hands.
    python contest_sim.py     -> contest_sim.txt        (needs numpy)
An anchor is squares of 5 mm below the salt line (14 across, 9 deep). The force is the same sum as anchor_sim.py, for a
width that changes with depth: H (e + L) = integral of 3 g Kp z B(z) (L - z) dz, L = the deepest square. Only our sums."""
import os, math, itertools
import numpy as np
from anchor_sim import MEDIA, HANDS, TRICK
HERE = os.path.dirname(os.path.abspath(__file__))
NX, NZ, S = 14, 9, 5.0                       # squares across and down, their size in mm
E = 34.0                                     # the thread hole over the salt, mm
BUDGET = 48                                  # squares
CARD_G = 0.09                                # g per cm2, two layers of cereal card
HANDLE = 1.5 * 6.0                           # cm2 of handle over the salt, the same for all

def force(d, gap=0.5, power=1.0):
    """grams; gap = how much a hole between two parts of a row still counts (salt arches over it: nobody knows how much)"""
    g, phi = MEDIA["salt"]; kp = (1 + math.sin(math.radians(phi))) / (1 - math.sin(math.radians(phi)))
    rows = np.nonzero(d.any(axis=1))[0]; L = (rows[-1] + 1) * S
    total = 0.0
    for r in rows:
        x = np.nonzero(d[r])[0]; B = (len(x) + gap * (x[-1] - x[0] + 1 - len(x))) * S
        z = np.linspace(r * S, (r + 1) * S, 6); zm = (z[:-1] + z[1:]) / 2
        total += float((zm * (L - zm)).sum() * S / 5) * 34.0 * (B / 34.0) ** power
    return 3 * g * 1000 * kp * total * 1e-12 / ((E + L) / 1000) / 9.81 * 1000

def pull_out(d):
    """grams to lift it out by a thread at its top: friction on both faces and the salt lying on every ledge (very rough)"""
    g, phi = MEDIA["salt"]; mu = math.tan(math.radians(phi * 0.7)); P = 0.0
    for r, c in itertools.product(range(NZ), range(NX)):
        if d[r, c]:
            z = (r + 0.5) * S; P += 2 * mu * 0.5 * g * 1000 * (z / 1000) * (S / 1000) ** 2
            if r == 0 or not d[r - 1, c]: P += g * 1000 * (r * S / 1000) * (S / 1000) * 0.005 if r else 0
    return 1.0 + P / 9.81 * 1000                       # 1 g: the anchor itself and the thread

def grow(want, n):
    """a design: start at the top under the handle and add the wanted neighbour until n squares; always one piece"""
    d = np.zeros((NZ, NX), bool); d[0, 6] = d[0, 7] = True
    while d.sum() < n:
        near = [(want(r, c), -r, -abs(c - 6.5), -c, r, c) for r in range(NZ) for c in range(NX) if not d[r, c] and
                ((r and d[r - 1, c]) or (r < NZ - 1 and d[r + 1, c]) or (c and d[r, c - 1]) or (c < NX - 1 and d[r, c + 1]))]
        if not near: break
        r, c = max(near)[4:]; d[r, c] = True
    return d

mid = lambda c: abs(c - 6.5)
def rect(w, h): return lambda r, c: 100 - r if mid(c) < w / 2 and r < h else -100 - r - mid(c)
def shape(half):                                   # half[r] = how many squares to each side of the middle in row r
    d = np.zeros((NZ, NX), bool)
    for r, h in enumerate(half):
        if h: d[r, 7 - h:7 + h] = True
    return d

# 30 designs as a class might draw them: (name, half widths row by row, or squares)
IDEAS = [("thin stick", [1] * 9), ("square", [3, 3, 3, 3, 3, 3]), ("tall plate", [2] * 9), ("wide plate", [5, 5, 5, 5]), ("the widest", [7, 7, 7]),
         ("big everything", [7] * 9), ("shield", [4, 4, 4, 4, 3, 3, 2, 1]), ("spade", [1, 1, 2, 3, 3, 3, 3, 2, 1]), ("arrow down", [1, 1, 1, 1, 4, 3, 2, 1, 1]),
         ("arrow up", [1, 1, 2, 3, 4, 1, 1, 1, 1]), ("point down", [5, 4, 4, 3, 3, 2, 2, 1, 1]), ("point up", [1, 1, 2, 2, 3, 3, 4, 4, 5]),
         ("T on top", [7, 7, 1, 1, 1, 1, 1, 1, 1]), ("T at the bottom", [1, 1, 1, 1, 1, 1, 1, 7, 7]), ("band in the middle", [1, 1, 1, 7, 7, 1, 1, 1, 1]),
         ("band low", [1, 1, 1, 1, 1, 6, 6, 1, 1]), ("diamond", [1, 2, 3, 4, 5, 4, 3, 2, 1]), ("circle", [1, 3, 4, 5, 5, 5, 4, 3]), ("christmas tree", [1, 2, 3, 1, 3, 4, 1, 4, 5]),
         ("two bands", [1, 4, 4, 1, 1, 1, 4, 4, 1]), ("spikes", [1, 4, 1, 4, 1, 4, 1, 4, 1]), ("fish bone", [1, 5, 1, 5, 1, 5, 1, 1, 1]), ("hourglass", [5, 4, 2, 1, 1, 2, 4, 5]),
         ("mushroom", [4, 5, 5, 1, 1, 1, 1]), ("anchor hooks", [1, 1, 1, 1, 1, 1, 5, 6, 3]), ("short and fat", [6, 6, 6]), ("long tail", [5, 5, 5, 1, 1, 1, 1, 1, 1])]
def designs():
    out = [(n, shape(h)) for n, h in IDEAS]
    out.append(("low diamond", shape([1, 1, 1, 2, 3, 4, 5, 3, 1])))
    out.append(("two steps", shape([2, 2, 3, 3, 4, 4, 5, 5])))
    out.append(("waist high", shape([1, 1, 3, 6, 6, 3, 1, 1, 1])))
    assert all((np.diff(np.nonzero(row)[0]) == 1).all() for _, d in out for row in d)        # no holes, no slots
    return out

def trim(d, n):
    """the same idea redrawn with at most n squares: keep its squares, the ones near the middle and the bottom row first"""
    if d.sum() <= n: return d
    deep = np.nonzero(d.any(axis=1))[0][-1]
    out = np.zeros_like(d); out[: deep + 1, 6:8] = d[: deep + 1, 6:8]
    left = [(abs(c - 6.5) / 7.0, r, c) for r, c in zip(*np.nonzero(d)) if not out[r, c]]
    for _, r, c in sorted(left):
        if out.sum() >= n: break
        out[r, c] = True
    return out

def best_possible(n):
    """search for the strongest one-piece design of n squares"""
    best, bf = None, 0.0
    for w0, w1, w2 in itertools.product(range(0, 9), repeat=3):                  # a neck, a band, a tail
        for top in range(0, 8):
            for high in range(1, 6):
                half = [1] * 9
                for r in range(top, min(9, top + high)): half[r] = max(1, min(7, w0 + 1 + (w1 - w0) * (r - top) // max(1, high - 1))) if w2 < 5 else max(1, min(7, w1 - 1))
                d = shape(half)
                if d.sum() <= n:
                    f = force(d)
                    if f > bf: best, bf = d, f
    return best, bf

def contest(true, rng, hands, reference, n=20000, k=3):
    """each design measured k times by its group, divided by the group's own middle of the plain anchor; returns the winners"""
    def read(F, shape_):
        x = F * np.exp(rng.normal(0, hands["fill"], shape_) + rng.normal(0, hands["stop"], shape_)) * (1 - np.abs(rng.normal(0, hands["speed"], shape_)))
        L = 45 + rng.normal(0, hands["depth"], shape_); x = x * (L / 45) ** 3
        up = np.radians(rng.normal(0, hands["direction"], shape_)); x = x * np.clip(1 - 0.8 * np.tan(up), 0.5, 1.5)
        return np.maximum(x + rng.normal(0, 1.0, shape_), 0.1)
    N = len(true)
    own = np.median(read(np.array(true)[None, :, None], (n, N, k)), axis=2)
    ref = np.median(read(reference, (n, N, k)), axis=2)
    return np.argmax(own / ref, axis=1)

def main():
    rng = np.random.default_rng(5); out = []
    def say(t): out.append(t); print(t, flush=True)
    D = designs(); assert len(D) == 30
    ref = shape([3] * 8); Fref = force(ref); assert ref.sum() == BUDGET
    after = {k: (TRICK[k] if k in ("depth", "fill", "stop", "speed") else v) for k, v in HANDS.items()}
    widest = lambda d: int(d.sum(axis=1).max())
    def rule(name, ds, score):
        true = np.array([score(d) for _, d in ds]); W = np.array([widest(d) for _, d in ds])
        order = np.argsort(-true); best = order[0]
        win = contest(true, rng, after, float(score(ref)))
        six, near, five = [], [], []                         # the class of six groups: one design each
        for _ in range(400):
            pick = rng.choice(len(ds), 6, replace=False); w = contest(true[pick], rng, after, float(score(ref)), n=50)
            six.append(float((true[pick][w] >= 0.999 * true[pick].max()).mean()))
            near.append(float((true[pick][w] >= 0.9 * true[pick].max()).mean()))
            five.append(float((true[pick][contest(true[pick], rng, after, float(score(ref)), n=50, k=5)] >= 0.9 * true[pick].max()).mean()))
        ranks = lambda v: np.argsort(np.argsort(v))
        corr = float(np.corrcoef(ranks(W), ranks(true))[0, 1])
        return dict(name=name, best=ds[best][0], win=float((win == best).mean()), top3=float(np.isin(win, order[:3]).mean()),
                    six=float(np.mean(six)), near=float(np.mean(near)), five=float(np.mean(five)), wide=float((W[win] == W.max()).mean()), corr=corr, lead=float(true[order[0]] / true[order[1]] - 1))
    trimmed = [(n, trim(d, BUDGET)) for n, d in D]
    grams = lambda d: (HANDLE + d.sum() * 0.25) * CARD_G
    rows = [rule("A  most grams held", D, force), rule("B  held per gram of anchor", D, lambda d: force(d) / grams(d)),
            rule("C  at most 48 squares", trimmed, force), rule("D  held / pull to get it out", D, lambda d: force(d) / pull_out(d))]
    say("rule | truly best design | it wins, 30 entries | a top-3 wins | 6 entries: best wins | 6: winner within 10 % of best (3 tries / 5 tries) | a widest wins | width against score (rank corr.)")
    for r in rows:
        say(f"{r['name']} | {r['best']} | {100 * r['win']:.0f} % | {100 * r['top3']:.0f} % | {100 * r['six']:.0f} % | {100 * r['near']:.0f} % / {100 * r['five']:.0f} % | {100 * r['wide']:.0f} % | {r['corr']:.2f}")
    d, f = best_possible(BUDGET)
    say(f"\nrule C: the plain anchor (30 x 40 mm) holds {Fref:.0f} g; the best we found with 48 squares holds {f:.0f} g = {f / Fref:.2f} times; its width row by row, in squares: {[int(v) for v in d.sum(axis=1)]}")
    scores = sorted(((force(x) / Fref, n) for n, x in trimmed), reverse=True)
    say("rule C, true score (yours / plain) of the 30: " + ", ".join(f"{n} {s:.2f}" for s, n in scores))
    say(f"of the 30, {sum(s > 1.0 for s, _ in scores)} beat the plain anchor")
    say("\nif width counts less than in the sum (narrow things may do better than we think), rule C")
    for gap, power in ((0.5, 0.7), (0.5, 0.5)):
        r = rule("C", trimmed, lambda x: force(x, gap, power))
        say(f"  force grows with width^{power}: best = {r['best']}, best of 6 wins {100 * r['six']:.0f} %, within 10 % {100 * r['near']:.0f} %, width corr. {r['corr']:.2f}")
    open(os.path.join(HERE, "contest_sim.txt"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__": main()

def final_round(n=4000):
    """the sheet's way: six entries, three tries; the top two get three more tries each. And how far apart a score may be by hands alone."""
    rng = np.random.default_rng(9); D = [trim(d, BUDGET) for _, d in designs()]; true = np.array([force(d) for d in D]); Fref = force(shape([3] * 8))
    after = {k: (TRICK[k] if k in ("depth", "fill", "stop", "speed") else v) for k, v in HANDS.items()}
    def read(F, k):
        x = F * np.exp(rng.normal(0, after["fill"], k) + rng.normal(0, after["stop"], k)) * (1 - np.abs(rng.normal(0, after["speed"], k)))
        x = x * ((45 + rng.normal(0, after["depth"], k)) / 45) ** 3 * np.clip(1 - 0.8 * np.tan(np.radians(rng.normal(0, after["direction"], k))), 0.5, 1.5)
        return x + rng.normal(0, 1.0, k)
    near = best = 0; spread = []
    for _ in range(n):
        t = true[rng.choice(len(true), 6, replace=False)]
        ref = [np.median(read(Fref, 3)) for _ in t]; tries = [read(f, 3) for f in t]
        score = np.array([np.median(x) / r for x, r in zip(tries, ref)]); spread.append(np.std(score * Fref / t - 1))
        a, b = np.argsort(-score)[:2]
        s2 = {i: np.median(np.concatenate([tries[i], read(t[i], 3)])) / ref[i] for i in (a, b)}
        w = max(s2, key=s2.get); near += t[w] >= 0.9 * t.max(); best += t[w] >= 0.999 * t.max()
    return (f"with a final (the top two get three more tries): the best wins {100 * best / n:.0f} %, the winner is within 10 % of the best {100 * near / n:.0f} %\n"
            f"by hands alone one group's score moves by about {float(np.mean(spread)):.2f} of itself: scores closer than 0.2 are a draw")

if __name__ == "__main__":
    t = final_round(); print(t); open(os.path.join(HERE, "contest_sim.txt"), "a").write("\n" + t + "\n")
