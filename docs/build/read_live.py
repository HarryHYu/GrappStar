"""A kilo that the helper reads live, against the same kilo read from the film. INVENTED pulls (testkit/film_reader/made_films.py), no person, no real scale.
    python3 docs/build/read_live.py          needs numpy and cv2
GUESSED: a look at the display every 0.4 to 0.9 s, the highest one is kept in the head; one number in 20 is remembered wrong (two digits swapped, or one kilo off); 30 % scatter from pull to pull.
The film's number is the highest in the first 5 cm. The helper cannot look at the ruler too, so takes the highest of the whole pull."""
import math
import os
import sys

import numpy as np

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..")
sys.path[:0] = [os.path.join(R, "testkit", "film_reader"), os.path.join(R, "docs", "next_version", "anchor_tests")]
WRONG, SCATTER, LOOK = .05, .30, (.4, .9)


def one(r, wrong=WRONG):
    """(film's number, helper's number) of one invented pull"""
    import made_films as M
    t, _, shown, film = M.pull(r, "clean"); at = np.cumsum(r.uniform(*LOOK, 200)); at = at[at < t[-1]]
    kg = max((shown[int(a * M.FPS)] for a in at), default=0)
    if r.random() < wrong:
        a, b = int(kg), int(round(kg * 10)) % 10; kg = b + a / 10 if r.random() < .5 and a < 10 and a != b and b else max(kg + r.choice([-1, 1]), .1)
    return film, round(float(kg), 2)


def pulls(n=20000, seed=1, wrong=WRONG):
    r = np.random.default_rng(seed); return np.array([one(r, wrong) for _ in range(n)])


def rounds(P, true, live, games=2000, seed=2):
    """12 rounds, two pieces, one holds `true` times the other. How often says the 97 % range that the better one is better? live: how many of the 12 rounds stand only on the back of the slips"""
    r = np.random.default_rng(seed); e = np.log(P[:, 1] / P[:, 0]); s = math.sqrt(math.log(1 + SCATTER ** 2)); T = 2.4907          # t, 11 degrees of freedom, 97 %
    d = math.log(true) + r.normal(0, s, (games, 12)) - r.normal(0, s, (games, 12)); d[:, :live] += (r.choice(e, (games, 12)) - r.choice(e, (games, 12)))[:, :live]
    m, se = d.mean(1), d.std(1, ddof=1) / math.sqrt(12); return float((m - T * se > 0).mean())


if __name__ == "__main__":
    for w in (0, WRONG):
        P = pulls(wrong=w); q = P[:, 1] / P[:, 0]
        print(f"remembered wrong {w:.0%}: the helper's number is within 5 % of the film's in {np.mean(abs(q - 1) <= .05):.0%}, within 10 % in {np.mean(abs(q - 1) <= .1):.0%}, middle {np.median(q):.3f}, 5 to 95 of 100: {np.quantile(q, .05):.2f} to {np.quantile(q, .95):.2f}")
    for true in (1, 1.3, 1.5): print(f"one piece holds {true} times the other: found in {', '.join(f'{rounds(P, true, k):.0%} ({k} of 12 rounds from the slips)' for k in (0, 3, 6, 12))}")
