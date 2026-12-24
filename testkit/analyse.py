#!/usr/bin/env python3
"""Reads the numbers of the garden tests and does the sums.

    python3 testkit/analyse.py                      reads testkit/data, writes testkit/results
    python3 testkit/analyse.py --data A --out B     other folders
    kedge/.venv/bin/python testkit/analyse.py       the same, with figures (needs matplotlib)

Reads every CSV whose name contains T0 to T9 or S1 to S4 (made from templates/ or saved by enter.html) and every JSON file of enter.html,
also when its text was pasted from a chat into a .txt file.
Point or comma, comma or semicolon: all work. Nothing is ever changed in the data folder.

Writes RESULTS.md (the tables 11.4 and 11.5 of the report, filled, and the sums behind them), results.json and, with matplotlib,
one figure for each test. It needs numpy.

What the sums are
    size of something   mean, standard deviation, 95 % interval of the mean with the t value, smallest
    how often           the count with the Wilson 95 % interval (the exact one, Clopper Pearson, stands beside it)
    pulls that reached the limit are "at least" values: they go into the Weibull fit as such and never into a plain mean
    dart against plough a rank test (Mann-Whitney), once for each of the two numbers of T2: the highest pull before the anchor had moved
                        5 cm, and the highest pull until it had moved 120 cm. It only asks which pull is higher, so a pull that ended at the
                        limit needs no guess: all of them share the top place. All tries that never went in share the last place, 0
"""
import argparse
import csv
import datetime
import glob
import json
import math
import os
import re
import sys
import zlib
from statistics import NormalDist, median_high, median_low

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
G = 9.81

# ---- what the models say. Every number is worked out, none is measured. Where it stands in the project:
MODEL = dict(
    # the soil check of 23 December 2026: best estimate (None: no single value), low, high, in N. The older 49 and 17 N were inputs, not results
    pull_n=dict(loam_settled=(38.0, 20.0, 60.0), bed_dug=(17.0, 10.0, 28.0), sand_damp=(14.0, 8.0, 25.0), sand_dry=(6.0, 3.0, 14.0), lawn_hard=(None, 10.0, 60.0)),
    # stick 20 mm, 100 mm deep: kedge/soil/stick.py. Widened on 24 December 2026, before any pull: the formulas differ by 4 times
    stick_n=dict(loam_settled=(90.0, 21.0, 165.0), bed_dug=(31.0, 9.0, 55.0), sand_damp=(33.0, 9.0, 63.0), sand_dry=(7.0, 3.0, 16.0), lawn_hard=(230.0, 45.0, 420.0)),
    dart_per_stick=dict(loam_settled=(0.42, 0.25, 1.5), bed_dug=(0.55, 0.25, 1.5), sand_damp=(0.42, 0.25, 1.5), sand_dry=(0.9, 0.25, 1.5)),      # wide on purpose: it does not predict the dart, SOIL_CHECK.md section 7
    k_n_mm=0.114, f0_n=4.0, free_mm=165.1,                          # base/spec/params.py SPRING, from the maker's list (D61)
    pre_mm=23.8, stroke_mm=240.9,                                   # base/physics/d51.py SPRING_PRE, STROKE
    sled_kg=0.1473, drum_kg=0.02934, line_n=0.423, spring_kg=0.0530, mu=0.30, dart_kg=0.2547,    # base/physics/d51.py hand_check, stroke_load
    couple_m={1: 0.058, 2: 0.011, 3: 0.03267},                      # base/physics/d51.py: spring line below the dart's axis
    release_x_m=0.0760, deck_edge_m=0.0534,                          # middle of the dart when it leaves, against the main shaft; front edge of the deck
    speed={1: 3.82, 2: 6.03, 3: 7.24},                              # base/out/d51/physics/d51_physics.json (rope on). Corrected on 24 December 2026 after a new soft stop in the launcher, before any shot (was 3.85, 6.07, 7.28)
    range_rope={1: 1.6, 2: 3.4, 3: 4.7}, range_free={1: 1.8, 2: 3.9, 3: 5.4},      # base/spec/D51.md section 3, from the floor
    winch_n_a=16.6, winch_off_n=-1.5, winch_cm_s=(5.1, 6.9),        # base/spec/D51.md section 4, d51_physics.json
    right_s=(8.8, 17.8), dart_g=255.0)
R_CORE, R_FULL, LINE_MM2 = 20.0, 27.0, 1.15                         # drum: core and full radius (mm), packed area of the rope (base/physics/d51.py)
SOIL = dict(bed_dug="dug bed", loam_settled="settled moist soil", sand_dry="dry sand", sand_damp="damp sand", lawn_hard="hard lawn", ground_dry="dry hard ground", other="other soil")
WRONG = dict(bed_dug=(None, 35.0), loam_settled=(20.0, None), sand_dry=(None, 16.0))        # what was fixed before the first pull: a mean below or above this says the sums are wrong
STICK_WRONG = dict(bed_dug=(None, 70.0), loam_settled=(20.0, None))
# one drill in the hand, about 45 degrees, and the whole dart: share of tries that bite, low and high, by soil and push. Same soil check, section 7 and 4.3
# T1, share of tries that should bite. Changed on 24 December 2026, before the first try: two teams of sums disagree (soil_hardness/HARDNESS.md, attack_dart/SOIL_SECOND_OPINION.md), the range holds both.
BITE = {("bed_dug", 20): (0, 0.6), ("bed_dug", 150): (0, 1), ("bed_dug", 300): (0, 1), ("lawn_hard", 20): (0, 0.2), ("lawn_hard", 150): (0, 0.6), ("lawn_hard", 300): (0, 1),
        ("loam_settled", 20): (0, 0.4), ("loam_settled", 150): (0, 0.85), ("loam_settled", 300): (0, 1),
        ("ground_dry", 20): (0, 0.1), ("ground_dry", 150): (0, 0.1), ("ground_dry", 300): (0, 0.1),
        ("bed_dug", "slack"): (0, 0.6), ("bed_dug", "gentle"): (0, 1), ("loam_settled", "slack"): (0, 0.4), ("loam_settled", "gentle"): (0, 0.85), ("lawn_hard", "slack"): (0, 0.2), ("lawn_hard", "gentle"): (0, 0.6),
        ("ground_dry", "slack"): (0, 0.1), ("ground_dry", "gentle"): (0, 0.1)}
FIRST_MM = 50.0                                                     # number 1 of T2 is the highest pull before the anchor has moved this far, number 2 goes on to 120 cm
LONG_MM = 1200.0                                                    # 60 cm to dig in and 60 cm to hold, as the 2025 team measured its plough. Changed on 24 December 2026, before the first pull: 60 cm stopped where they began
# The small tests. All fixed on 23 December 2026 (UTC), before anybody pulled, turned or pressed anything.
# cup: grams of the full cup in table salt: best, low, high (docs/next_version/table_test/prediction_table.json). grains: the same in other grains, times this.
# slide, dig: under slide it only slides, under dig it digs too little (the sheet's 25 and 60 g; for the small scoop the same, smaller by length cubed). GUESSED limits.
# bite: how many of 3 tries go in, low and high, by ground, push in g, degrees (docs/next_version/drill_bite/BITE_TEST.md). screw: pull in kg and depth in cm (docs/next_version/set_before/TEST_SHEET.md)
SMALL = dict(cup=dict(scoop=(160, 90, 220), plough=(155, 80, 210), plate=(240, 120, 480), block=(30, 20, 45), small=(65, 35, 120), flat=(110, 70, 150)),
             grains=dict(salt=1.0, sand=1.2, sugar=0.77, rice=0.8), slide=dict(scoop=25, plough=25, flat=25, small=9), dig=dict(scoop=60, plough=60, flat=60, small=22),
             g_per_kg=30.0, few=3, plough_over=1.3, cubed=(1.9, 2.0, 3.2), cup_stop_g=1000,
             bite={"bed|150|45": (0, 3), "bed|300|45": (2, 3), "bed|1000|45": (2, 3), "bed|150|20": (0, 3), "ordinary|150|45": (0, 3), "ordinary|300|45": (0, 3), "ordinary|1000|45": (2, 3), "ordinary|150|20": (0, 3)},
             bite_yes_mm=20, bite_no_mm=10, wrong_mm=10, bite_share=0.66, again_n=10, again_share=0.5,
             # the small screw: a rover presses as hard as its weight allows, and has to be held as hard as its weight needs: push in kg, mark in kg. Pull we expect, low and high, by rover and point
             screw_rover={"2": (0.6, 1.8), "3": (0.9, 2.5), "5": (1.5, 4)}, screw={"3|short": (0, 1.5), "3|long": (0.2, 3), "5|short": (0.2, 5), "5|long": (0.6, 3)}, screw_stop_kg=dict(short=5, long=3),
             # the first hour, twelve tries (docs/next_version/set_before/machine/FIRST_HOUR.md): how deep we expect it, by push and hole. first: tries of each kind, more: the ten more, pass: 8 of them
             hour_depth_cm={"0.6|no": 2.4, "0.9|no": 3.6, "1.5|no": 5.2, "0.9|yes": None}, hour_stop_kg=3, hour_low_kg=1.5, hour_first=3, hour_more=10, hour_pass=8, hour_turn_g=200,
             # ten drops of the small scoop (docs/next_version/one_scoop/TEST_SHEET.md) and the wheel test at the table (docs/next_version/wheel_test/WHEEL_TEST_SHEET.pdf): grams best, low, high in salt
             drop_n=10, drop_guess=7, drop_dead=5, drop_pass=8, drop_all=15, wheel=dict(blocked=(340, 215, 600), turning=(170, 70, 310)), rib_cm=dict(smooth=(2, 0, 4), ribs=(8, 6, 10)), rib_n=5, rib_sign=3, rib_easy_cm=8, bite_n=10, bite_pass=8, bite_guess=(6, 2, 9), wheel_n=8, wheel_clear=7, wheel_two=2.0, wheel_low=1.2, wheel_more=1.6, wheel_stop_g=650, wheel_g=185, wheel_thread_g=85, wheel_share=(0.35, 0.5, 0.7),
             # the hand winch and the stuck cart, highest pull in kg: best, low, high (docs/next_version/winch_rescue/WINCH_RESCUE.pdf). floor: a guess
             winch=dict(tied=None, floor=(0.5, 0, 0.5), free=(1, 0.3, 2), locked=(2.7, 2, 4.5), other=(1, 0.3, 2)), winch_out_cm=40, winch_slip_cm=10, winch_tied_cm=1, winch_n=5, winch_yes=0.8, winch_no=0.4,
             winch_stop_kg=dict(tied=2.5, floor=5, free=5, locked=5, other=5))
CLEAR = 0.05                                                         # below this p a difference counts as clear
# The main questions, both about number 2, the highest pull of the whole film. The first: settled moist soil, dart against plough.
# The second was added on 24 December 2026, before the first pull: loose dry sand, because that is where the rovers in our cases from space and dunes sat (docs/next_version/which_ground).
# The first one stays as it was. Both are reported, whatever comes out.
MAIN = {("loam_settled", "low rope", "plough", 2): 1, ("sand_dry", "low rope", "plough", 2): 2, ("sand_dry", "low rope", "scoop", 2): 2}
# The first one was number 1 until 24 December 2026, before the first pull (number 1 ends before 5 cm: a plough cannot have dug in by then). All other comparisons are side results
ANCHOR = dict(dart="dart", plough="printed plough", scoop="one scoop", plain="plain anchor")
THUMB = dict(fist="under 12 kPa", thumb_easy="12 to 25 kPa", thumb_push="25 to 50 kPa", thumb_dent="50 to 100 kPa", nail="100 to 200 kPa", hard="over 200 kPa",
             loose="loose, does not stick")                         # usual field words for soils that stick (soft, firm, stiff clay); rough


# ================================================================================================ sums
def _betacf(a, b, x):
    qab, qap, qam, c = a + b, a + 1, a - 1, 1.0
    d = 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, 500):
        for aa in (m * (b - m) * x / ((qam + 2 * m) * (a + 2 * m)), -(a + m) * (qab + m) * x / ((a + 2 * m) * (qap + 2 * m))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1.0 + aa / c
            c = c if abs(c) > 1e-300 else 1e-300
            h *= d * c
        if abs(d * c - 1.0) < 1e-14:
            break
    return h


def beta_cdf(x, a, b):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    f = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    return f * _betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1.0 - f * _betacf(b, a, 1 - x) / b


def _solve(f, lo, hi, n=200):
    """f rises from below 0 to above 0 between lo and hi."""
    for _ in range(n):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return 0.5 * (lo + hi)


def t_cdf(t, v):
    p = 0.5 * beta_cdf(v / (v + t * t), v / 2, 0.5)
    return 1 - p if t > 0 else p


def t_value(v, p=0.975):
    return _solve(lambda t: t_cdf(t, v) - p, 0.0, 1000.0)


def size(x):
    """n, mean, standard deviation, 95 % interval of the mean, smallest, largest."""
    x = np.asarray(list(x), float)
    n = len(x)
    if not n:
        return None
    sd = float(x.std(ddof=1)) if n > 1 else None
    h = t_value(n - 1) * sd / math.sqrt(n) if n > 1 else None
    m = float(x.mean())
    return dict(n=n, mean=m, sd=sd, ci=[m - h, m + h] if n > 1 else None, min=float(x.min()), max=float(x.max()), median=float(np.median(x)))


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def exact(k, n, a=0.05):
    """Clopper Pearson."""
    if not n:
        return None
    lo = 0.0 if k == 0 else _solve(lambda x: beta_cdf(x, k, n - k + 1) - a / 2, 0, 1)
    hi = 1.0 if k == n else _solve(lambda x: beta_cdf(x, k + 1, n - k) - (1 - a / 2), 0, 1)
    return [lo, hi]


def count(k, n):
    return dict(k=int(k), n=int(n), wilson=wilson(k, n), exact=exact(k, n))


def welch(a, b):
    """The difference of the means, a - b, with its 95 % interval after Welch (the two groups may scatter differently)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    d, s = float(a.mean() - b.mean()), math.sqrt(va + vb)
    if s == 0:
        return None
    v = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    h = t_value(v) * s
    return dict(diff=d, ci=[d - h, d + h], dof=v)


def rank_test(a, b, exact_up_to=50):
    """Mann-Whitney test, two sided: do the values of a tend to be higher than those of b? Equal values share the middle of their places.
    Exact, also with equal values: it goes through every way to deal the same places out to the two groups. With more than
    exact_up_to values together: the normal curve, corrected for equal values and for steps of a half.
    more    share of all pairs (one of a, one of b) in which a is higher, a tie counts half. 0.5 means no difference
    p       chance of a difference at least this big if only luck dealt out the places
    best_p  the smallest p that these places could give at all: is it not small, then there are too few tries"""
    a, b = list(a), list(b)
    n, m = len(a), len(b)
    if not n or not m:
        return None
    N, every, place, i = n + m, sorted(a + b), {}, 0
    ties = 0
    while i < N:                                                        # places i + 1 to j are equal. Counted double, so that the middle is a whole number
        j = i + every.count(every[i])
        place[every[i]] = i + 1 + j
        ties += (j - i) ** 3 - (j - i)
        i = j
    w = sum(place[v] for v in a)
    more = (w / 2 - n * (n + 1) / 2) / (n * m)
    if N <= exact_up_to:
        k = min(n, m)
        ways = [{0: 1}] + [{} for _ in range(k)]                        # ways[c][t]: so many choices of c values have the (double) sum of places t
        for v in every:
            for c in range(k - 1, -1, -1):
                for t, q in ways[c].items():
                    ways[c + 1][t + place[v]] = ways[c + 1].get(t + place[v], 0) + q
        mid = k * (N + 1)                                               # the smaller group may be b: both lie equally far from their middle
        far, most = abs(w - n * (N + 1)), max(abs(t - mid) for t in ways[k])
        tail = lambda d: sum(q for t, q in ways[k].items() if abs(t - mid) >= d) / math.comb(N, k)
        return dict(more=more, p=tail(far), best_p=tail(most), exact=True, n=n, m=m)
    sd = math.sqrt(n * m / 12 * (N + 1 - ties / (N * (N - 1))))
    two = lambda d: math.erfc(max(0.0, d - 0.5) / sd / math.sqrt(2)) if sd else 1.0
    return dict(more=more, p=two(abs(more - 0.5) * n * m), best_p=two(n * m / 2), exact=False, n=n, m=m)


def fisher(a, b, c, d):
    """Two sided p for the table [[a, b], [c, d]]."""
    n, r, k = a + b + c + d, a + b, a + c
    p = lambda x: math.comb(r, x) * math.comb(n - r, k - x) / math.comb(n, k)
    p0 = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, k - (n - r)), min(r, k) + 1) if p(x) <= p0 * (1 + 1e-9)))


def line(x, y):
    """Least squares y = a + b x. Returns a, b, their standard errors and the largest distance of a point from the line."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    if n < 2 or np.ptp(x) == 0:
        return None
    sxx = float(((x - x.mean()) ** 2).sum())
    b = float(((x - x.mean()) * (y - y.mean())).sum()) / sxx
    a = float(y.mean() - b * x.mean())
    r = y - a - b * x
    s = math.sqrt(float((r ** 2).sum()) / (n - 2)) if n > 2 else None
    return dict(a=a, b=b, n=n, s=s, se_b=s / math.sqrt(sxx) if s is not None else None, worst=float(np.abs(r).max()))


def tolerance_k(n, share=0.90, sure=0.95):
    """One sided factor k for a normal sample: with the certainty `sure`, at least `share` of all values lie above mean - k sd."""
    v, nd = n - 1, NormalDist()
    delta = nd.inv_cdf(share) * math.sqrt(n)
    u = np.linspace(1e-6, math.sqrt((v + 12 * math.sqrt(2 * v) + 60) / v), 4001)          # u = sqrt(chi2 / v)
    lp = math.log(2) + (v / 2) * math.log(v / 2) - math.lgamma(v / 2) + (v - 1) * np.log(u) - v * u * u / 2
    w = np.exp(lp) * (u[1] - u[0])
    phi = np.vectorize(nd.cdf)
    return _solve(lambda t: float((phi(t * u - delta) * w).sum()) - sure, 0, 200, 60) / math.sqrt(n)


def weibull(x, held, boot=2000, seed=1):
    """Two number Weibull fit by greatest likelihood. held: True where the pull stopped at the limit ("at least x").
    Returns shape, scale, the pull that 90 % hold, and its lower 95 % bound from a bootstrap with fixed seed."""
    x, held = np.asarray(x, float), np.asarray(held, bool)
    if (~held).sum() < 5 or np.ptp(x[~held]) == 0 or x.min() <= 0:
        return None

    def fit(x, held):                       # x, held: one sample a row
        top = x.max(1, keepdims=True)
        lx = np.log(x / top)
        r = (~held).sum(1)
        mean_l = np.where(held, 0, lx).sum(1) / r
        lo, hi = np.full(len(x), 0.05), np.full(len(x), 200.0)
        for _ in range(60):
            k = np.sqrt(lo * hi)
            p = np.exp(k[:, None] * lx)
            g = (p * lx).sum(1) / p.sum(1) - 1 / k - mean_l
            hi, lo = np.where(g > 0, k, hi), np.where(g > 0, lo, k)
        k = np.sqrt(lo * hi)
        return k, top[:, 0] * (np.exp(k[:, None] * lx).sum(1) / r) ** (1 / k)
    k, s = (float(v[0]) for v in fit(x[None], held[None]))
    b10 = s * (-math.log(0.9)) ** (1 / k)
    lim = x[held].min() if held.any() else np.inf
    y = s * np.random.default_rng(seed).weibull(k, (boot, len(x)))
    h = y > lim
    y = np.minimum(y, lim)
    ok = ((~h).sum(1) >= 2)
    if ok.sum() < boot / 10:                                            # one pull that broke at a low force hides nearly every other one: no honest bound
        return None
    kb, sb = fit(y[ok], h[ok])
    b = sb * (-math.log(0.9)) ** (1 / kb)
    low = b10 * math.exp(-float(np.quantile(kb * np.log(b / b10), 0.95)) / k)       # this ratio does not depend on the true shape and scale
    return dict(shape=k, scale=s, b10=b10, b10_low=low, median=s * math.log(2) ** (1 / k), n=len(x), held=int(held.sum()))


# ================================================================================================ reading
def schema():
    return json.load(open(os.path.join(HERE, "schema.json"), encoding="utf-8"))


def check_code(rows):
    """The same code that enter.html shows under its results: CRC-32 over all filled cells. One changed number gives another code."""
    l = [t + "|" + "|".join(f"{k}={r[k]}" for k in sorted(r) if r[k] not in ("", None)) for t, rs in rows.items() for r in rs]
    h = f"{zlib.crc32(chr(10).join(sorted(l, key=lambda x: x.encode('utf-16-be', 'surrogatepass'))).encode('utf-8', 'replace')):08X}"
    return h[:4] + " " + h[4:]


def number(s):
    s = s.strip().replace("\u2212", "-").replace(",", ".")
    return float(s) if re.fullmatch(r"[+-]?(\d+(\.\d*)?|\.\d+)", s) else None


def cell(c, v):
    """(number, what is wrong with it). gap: a number between 0 and this can only be the wrong unit, 0.35 kg where grams are asked"""
    x = number(v)
    if x is None:
        return None, f"is not a number: {v}"
    if 0 < x < c.get("gap", 0):
        return None, f"= {x:g} is not possible: it is asked in {c['unit']}, " + (f"{x:g} kg are {x * 1000:g} g" if c["unit"] == "g" else f"{x:g} cm are {x * 10:g} mm")
    if not c.get("min", -1e99) <= x <= c.get("max", 1e99):
        return None, f"= {x:g} is not possible ({c['min']:g} to {c['max']:g})"
    return x, ""


def read_csv(path):
    raw = open(path, encoding="utf-8-sig", errors="replace", newline="").read()
    first = raw.split("\n", 1)[0]
    sep = max(",;\t", key=first.count)
    return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if k is not None and not isinstance(v, list)} for r in csv.DictReader(raw.splitlines(), delimiter=sep)]


def pasted(text):
    """The text of "Everything" from enter.html, also when it came through a chat or a mail: with words round it, or in a box of ```."""
    dec, i = json.JSONDecoder(), text.find("{")
    while i >= 0:
        try:
            d, end = dec.raw_decode(text, i)
            if isinstance(d, dict) and d.get("kit") == "grappstar_testkit" and isinstance(d.get("rows"), dict) and all(isinstance(v, list) and all(isinstance(r, dict) for r in v) for v in d["rows"].values()):
                return d
            i = text.find("{", end)
        except (ValueError, RecursionError):
            i = text.find("{", i + 1)
    return None


def read_all(folder):
    """{test: [rows]}, notes. A row is a dict of the good cells: numbers as float, words as they are."""
    sc, raw, notes = schema(), {}, []
    for p in sorted(glob.glob(os.path.join(folder, "*"))):
        name = os.path.basename(p)
        if name.lower().endswith(".csv"):
            m = re.search(r"T([0-9])(?!\d)|(?<![A-Za-z])S([1-9])(?!\d)", name)
            if not m:
                notes.append(f"{name}: no test number T0 to T9 or S1 to S{sum(x['id'][0] == 'S' for x in sc['tests'])} in the name, not read.")
                continue
            raw.setdefault("T" + m.group(1) if m.group(1) else "S" + m.group(2), []).extend((name, i + 2, r) for i, r in enumerate(read_csv(p)))
        elif name.lower().endswith((".json", ".txt", ".md")):
            d = pasted(open(p, encoding="utf-8-sig", errors="replace").read())
            if d is None:
                if name.lower().endswith(".json"):
                    notes.append(f"{name}: not a file of enter.html, not read.")
                continue
            if d.get("check") and d["check"] != check_code(d["rows"]):
                notes.append(f"{name}: the check code in the file is {d['check']}, but these numbers give {check_code(d['rows'])}. Somebody changed the file after it was copied.")
            for t, rs in d["rows"].items():
                raw.setdefault(t, []).extend((name, i + 1, {k: str(v) for k, v in r.items()}) for i, r in enumerate(rs))
    known = [t["id"] for t in sc["tests"]]
    notes += [f"{t}: {len(raw[t])} tries of a test that this program does not know. NOT READ. Take the newest analyse.py." for t in sorted(raw) if t not in known]
    out, made_up = {}, False
    for t in sc["tests"]:
        cols, seen, good = {c["name"]: c for c in t["columns"]}, set(), []
        parts = [p[0] for p in t["parts"]]
        for name, no, r in raw.get(t["id"], []):
            where = f"{t['id']} ({name}, line {no})"
            if not any(v for v in r.values()):
                continue
            if r.get("row_id"):
                if r["row_id"] in seen:
                    continue
                seen.add(r["row_id"])
            if "MADE UP" in " ".join(r.values()).upper():
                made_up = True
            bad, q = [], {}
            if parts:
                q["part"] = r.get("part", "").lower()
                if q["part"] not in parts:
                    bad.append(f"part has to be one of {', '.join(parts)}")
            for k in r:
                if r[k] and k not in cols and k != "part":
                    notes.append(f"{where}: unknown column {k}, not read.")
            for k, c in cols.items():
                v = r.get(k, "").strip()
                if c.get("parts") and q.get("part") not in c["parts"]:
                    continue
                if not v:
                    if c["scope"] == "try" and r.get("left_out", "").strip().lower() == "yes":
                        if (c.get("required") or (c.get("required_unless") and r.get(c["required_unless"][0], "").strip().lower() not in c["required_unless"][1:])) and k not in ("nr", "date") and "may_miss" not in c:
                            q["incomplete"] = True                      # spoiled before there was a number: it stays in the list, no sum can use it
                        continue
                    need = c.get("required") or (c.get("required_unless") and r.get("left_out", "").strip().lower() != "yes" and r.get(c["required_unless"][0], "").strip().lower() not in c["required_unless"][1:])
                    if need and c["type"] != "hidden" and "may_miss" not in c and k not in ("nr", "date"):
                        bad.append(f"{k} is empty")
                elif c["type"] in ("number", "whole"):
                    x, wrong = cell(c, v)
                    if wrong:
                        bad.append(f"{k} {wrong}")
                    else:
                        q[k] = x
                        if not c.get("usual_min", -1e99) <= x <= c.get("usual_max", 1e99) and not r.get("odd_ok"):
                            notes.append(f"{where}: {k} = {x:g} is unusual ({c.get('usual_min', 0):g} to {c.get('usual_max', 0):g} expected). Used all the same.")
                elif c["type"] == "pick":
                    hit = [a for a, b in c["choices"] if v.lower() in (a.lower(), b.lower(), b.lower().split(":")[0], b.lower().split(",")[0])]
                    if hit:
                        q[k] = hit[0]
                    else:
                        bad.append(f"{k} has to be one of {', '.join(a for a, _ in c['choices'])}, not {v}")
                else:
                    q[k] = v
            if t["id"] == "T2" and "peak5_kg" in q and "peak_kg" in q:
                if q["peak5_kg"] > q["peak_kg"]:
                    bad.append(f"number 1 (peak5_kg = {q['peak5_kg']:g}) is higher than number 2 (peak_kg = {q['peak_kg']:g}), that cannot be")
                elif q["peak5_kg"] < q["peak_kg"] and q.get("slide_mm", 1e9) <= FIRST_MM:
                    bad.append(f"it moved only {q['slide_mm']:g} mm, so both numbers have to be the same")
            q["left_out"] = q.get("left_out", "no")
            q["where"] = where
            if bad:
                notes.append(f"{where}: NOT USED, " + "; ".join(bad) + ".")
                continue
            if q.get("changed"):
                notes.append(f"{where}: put right after it was saved, {q['changed']}.")
            if q["left_out"] == "yes" and not q.get("why_left_out"):
                notes.append(f"{where}: left out without a reason. A reader will ask why.")
            good.append(q)
        out[t["id"]] = good
    return out, notes, made_up


def use(rows, **want):
    return [r for r in rows if r["left_out"] != "yes" and all(r.get(k) == v for k, v in want.items())]


def groups(rows, *keys):
    g = {}
    for r in rows:
        g.setdefault(tuple(r.get(k) for k in keys), []).append(r)
    return dict(sorted(g.items(), key=lambda kv: tuple((0, x, "") if isinstance(x, float) else (1, 0, str(x)) for x in kv[0])))


def fits(s, low, high):
    """A mean with its interval against a range that was fixed before."""
    lo, hi = s["ci"] or [s["mean"]] * 2
    if hi < low or lo > high:
        return "outside the predicted range"
    if low <= lo and hi <= high:
        return "inside the predicted range"
    return ("inside" if low <= s["mean"] <= high else "outside") + ", but the interval crosses its edge: more tries"


def share_fits(c, want):
    lo, hi = c["wilson"]
    if hi < want[0] or lo > want[1]:
        return "outside"
    return "fits" if want[0] <= c["k"] / c["n"] <= want[1] else "not clear, more tries"


def dates(rows):
    d = sorted({r.get("date", "") for r in rows} - {""})
    return "" if not d else d[0] if len(d) == 1 else f"{d[0]} to {d[-1]}"


# ================================================================================================ the tests
def do_t0(rows):
    out, r = {}, use(rows)
    for (which,), g in groups([q for q in r if q["part"] == "scale"], "which_scale").items():
        t, s = np.array([q["true_kg"] for q in g]), np.array([q["shown_kg"] for q in g])
        f = line(t, s) if len(g) >= 4 else None
        out[which] = dict(n=len(g), worst_kg=float(np.abs(s - t).max()), fit=f, used=bool(which == "luggage" and f and 0.8 < f["b"] < 1.2))
    for (fps,), g in groups([q for q in r if q["part"] == "phone"], "fps").items():
        x = [q["frames"] / (math.sqrt(2 * q["start_cm"] / 100 / G) - math.sqrt(2 * (q["start_cm"] - q["mark_cm"]) / 100 / G)) for q in g if q["start_cm"] > q["mark_cm"]]
        z = size(x)
        if z and z["ci"]:
            z["use"] = z["mean"] if abs(z["mean"] / fps - 1) > 0.02 and not z["ci"][0] <= fps <= z["ci"][1] else fps
            out.setdefault("phone", {})[fps] = z
    for (item,), g in groups([q for q in r if q["part"] == "mass"], "item").items():
        out.setdefault("mass", {})[item] = dict(size([q["mass_g"] for q in g]), date=dates(g))
    return out


def right_kg(t0, kg):
    f = t0.get("luggage")
    return max(0.0, (kg - f["fit"]["a"]) / f["fit"]["b"]) if f and f["used"] else kg


def do_t1(rows):
    out = dict(hand=[], dart=[])
    near = lambda p: min((20, 150, 300), key=lambda q: abs(math.log(max(p, 1) / q)))
    for (no, kind, lean, push), g in groups(use(rows, part="hand"), "soil_no", "soil_kind", "lean_deg", "push_g").items():
        s = [q["seconds"] for q in g if q["went_in"] == "yes" and "seconds" in q]
        out["hand"].append(dict(soil_no=no, soil=kind, lean=lean, push=push, went=count(sum(q["went_in"] == "yes" for q in g), len(g)), s=size(s), depth=size([q["depth_mm"] for q in g if "depth_mm" in q]),
                                want=BITE.get((kind, near(push))) if 35 <= lean <= 55 else None))
    for q in use(rows, part="dart"):
        q["how"] = "slack" if q["pull_g"] < 50 else "gentle" if 150 <= q["pull_g"] <= 350 else "other pull"
    for (kind, how), g in groups(use(rows, part="dart"), "soil_kind", "how").items():
        ok = [q for q in g if q["went_in"] == "yes"]
        out["dart"].append(dict(soil=kind, how=how, went=count(len(ok), len(g)), s=size([q["seconds"] for q in ok if "seconds" in q]), depth=size([q["depth_mm"] for q in ok if "depth_mm" in q]), date=dates(g), want=BITE.get((kind, how))))
    for kind in {d["soil"] for d in out["dart"]}:
        a, b = (next((d["went"] for d in out["dart"] if d["soil"] == kind and d["how"] == h), None) for h in ("slack", "gentle"))
        if a and b:
            out.setdefault("slack_or_gentle", {})[kind] = fisher(a["k"], a["n"] - a["k"], b["k"], b["n"] - b["k"])
    return out


def do_s1(rows):
    """The kitchen table. One entry for each kind of grain. Fewer than three pulls give no verdict."""
    S, out = SMALL, []
    for (mat,), g in groups(use(rows), "material").items():
        f, o = S["grains"][mat], dict(material=mat, date=dates(g), shapes=[])
        for (shape, extra), h in groups(g, "shape", "extra").items():
            z, slid, v = size([q["cup_g"] for q in h]), sum(q.get("how") == "slid" for q in h), "few"
            if z["n"] >= S["few"]:
                v = "held" if shape not in S["slide"] else "slides" if 2 * slid > z["n"] or z["median"] < f * S["slide"][shape] else "weak" if z["median"] < f * S["dig"][shape] else "digs"
            want = [f * w for w in S["cup"][shape]] if extra == "none" else None
            o["shapes"].append(dict(shape=shape, extra=extra, size=z, slid=slid, verdict=v, want=want, fits=fits(z, *want[1:]) if want else "", guess=next((q["guess"] for q in h if "guess" in q), None)))
        by = {a["shape"]: a for a in o["shapes"] if a["extra"] == "none" and a["verdict"] != "few"}
        a, b, c = by.get("scoop"), by.get("plough"), by.get("small")
        o["big_kg"] = a["size"]["median"] / f / S["g_per_kg"] if a and a["verdict"] == "digs" and mat != "rice" else None
        o["plough_over"] = b["size"]["median"] / a["size"]["median"] if a and b and a["size"]["median"] else None
        o["cubed"] = a["size"]["median"] / c["size"]["median"] if a and c and c["size"]["median"] and "slides" not in (a["verdict"], c["verdict"]) else None
        out.append(o)
    return out


def bite_of(q):
    """yes: past 2 cm and still going. no: under 1 cm after 40 turns. between: everything else."""
    deep = max(q.get(k, 0) for k in ("mm10", "mm20", "mm40"))
    return "yes" if deep > SMALL["bite_yes_mm"] and q.get("going") == "yes" else "no" if "mm40" in q and deep < SMALL["bite_no_mm"] else "between"


def second_visit(door, L):
    """The drill again (thin folder pages 5 and 6): which lines the door of the first tries asks for, and one sentence about what they said. [ground, push, lean, turned, how many]"""
    S = SMALL
    ten, five, half = S["again_n"], S["again_n"] // 2, S["again_share"]
    got = lambda g, p, l, w="": L.get(("repeat", f"{g}|{p}|{l}{w}"))
    where = lambda g, p, l: ("ordinary ground" if g == "ordinary" else "dug bed") + ", " + ("1 kg" if p == 1000 else f"{p} g") + (", flat" if l == 20 else "")
    if door == "yes":
        need = [["ordinary", 150, 45, "right", ten], ["ordinary", 50, 20, "right", ten]]
        q, r = got("ordinary", 50, 20), got("ordinary", 90, 20)
        if q and q["n"] >= ten and q["yes"] / q["n"] < half:
            need.append(["ordinary", 90, 20, "right", ten])
        if not r:
            return need, ""
        return need, f"Flat with 90 g it went in {r['yes']} of {r['n']} times" + ("." if r["n"] < ten else ": a springy rope could be enough at the start." if r["yes"] / r["n"] >= half else ": a springy rope would not be enough either.")
    if door == "hand":
        need = [["ordinary", 150, 45, "right", five], ["ordinary", 150, 45, "wrong", five]]
        q, r = got("ordinary", 150, 45), got("ordinary", 150, 45, "|wrong")
        if not q or not r or min(q["n"], r["n"]) < five:
            return need, ""
        a, b = q["deep"]["median"], r["deep"]["median"]
        return need, f"Right way {a:.0f} mm, wrong way {b:.0f} mm, the middle of five: " + ("this time the thread does it." if a - b >= S["wrong_mm"] else "again your hand does it, not the thread.") + " It stays door HALF."
    if door == "no":
        need = [["ordinary", 1000, 45, "right", five], ["bed", 1000, 45, "right", five]]
        q = [x for x in (got("ordinary", 1000, 45), got("bed", 1000, 45)) if x]
        n, up = sum(x["n"] for x in q), sum(x["n"] - x["no"] for x in q)
        return need, "" if not q else f"The other drill got to 1 cm in {up} of {n} tries." + (" So it is door HALF." if up else " It stays door NO." if len(q) == 2 and min(x["n"] for x in q) >= five else "")
    if door == "half":                                                             # the lowest push that said yes, in the ground where it said yes. No yes at all: 1 kg in the bed
        g, p, l = next((k for k in LOWEST if L.get(("first", f"{k[0]}|{k[1]}|{k[2]}"), {}).get("yes")), ("bed", 1000, 45))
        q = got(g, p, l)
        return [[g, p, l, "right", ten]], "" if not q else f"The lowest push again, {where(g, p, l)}: it went in {q['yes']} of {q['n']} times." + (" It stays door HALF." if q["n"] >= ten else "")
    return [], ""


MOIST = ("moist", "soaked", "watered")
LOWEST = [("ordinary", 150, 45), ("ordinary", 150, 20), ("bed", 150, 45), ("bed", 150, 20), ("ordinary", 300, 45), ("bed", 300, 45), ("ordinary", 1000, 45), ("bed", 1000, 45)]


def do_s2(rows):
    """One drill, turned by hand. The door is the one of docs/report/after_the_drill_test."""
    S, out = SMALL, dict(lines=[], door="few", road="", again="", start="", thread="", need=[], more="")
    if not use(rows):
        return out
    L = {}
    rows = [dict(q, turned=q.get("turned", "right")) for q in rows]
    for (part, ground, push, lean, turned), g in groups(use(rows), "part", "ground", "push_g", "lean_deg", "turned").items():
        b, key = [bite_of(q) for q in g], f"{ground}|{push:.0f}|{lean:.0f}" + ("|wrong" if turned == "wrong" else "")
        w = S["bite"].get(key)
        L[part, key] = dict(part=part, ground=ground, push=push, lean=lean, turned=turned, n=len(g), yes=b.count("yes"), no=b.count("no"), moist=sum(q.get("wet") in MOIST for q in g), dry=sum(q.get("wet") == "dry" for q in g), deep=size([max(q.get(k, 0) for k in ("mm10", "mm20", "mm40")) for q in g]), pull=[q["pull_kg"] for q in g if "pull_kg" in q], want=w,
                            guess=next((q["guess"] for q in g if "guess" in q), None))
        out["lines"].append(L[part, key])
    done = lambda k: k in L and L[k]["n"] >= S["few"]
    good = lambda k: done(k) and L[k]["yes"] / L[k]["n"] >= S["bite_share"]
    a, b, c, d, e, f = (("first", k) for k in ("ordinary|150|45", "ordinary|150|20", "ordinary|1000|45", "bed|1000|45", "bed|150|45", "bed|150|20"))
    yes, missed = good(a) and good(b), any(done(k) and not good(k) for k in (a, b))
    never, some = all(done(k) and L[k]["no"] == L[k]["n"] for k in (c, d)), any(k in L and L[k]["no"] < L[k]["n"] for k in (c, d))
    out["door"] = "check" if yes and never else "yes" if yes else "no" if never else "half" if missed and some else "few"
    # no door NO from dry ground alone: on one of the two grounds the tries with 1 kg have to be in moist or watered ground. Nobody wrote it down: ask
    if out["door"] == "no" and not any(L[k]["moist"] >= S["few"] for k in (c, d)):
        out["door"] = "dry" if all(L[k]["dry"] >= S["few"] for k in (c, d)) else "ask"
    # a yes counts only if the thread did it: turned the right way the drill has to get 1 cm deeper than turned the wrong way (docs/next_version/proof_holes)
    w = ("first", "ordinary|150|45|wrong")
    if done(a) and done(w):
        out["thread"] = "pulls" if L[a]["deep"]["median"] - L[w]["deep"]["median"] >= S["wrong_mm"] else "hand"
    if out["door"] == "yes" and out["thread"] != "pulls":
        out["door"] = "hand" if out["thread"] == "hand" else "few"
    # page 5 of the thin folder asks in this order: YES, NO, "a line of ordinary ground still empty: no door yet, do it first", else HALF. All four lines, three tries each
    if out["door"] in ("half", "hand") and not all(done(k) for k in (a, b, c, w)):
        out["door"] = "few"
    # behind door YES: leaning with 150 g, flat with 50 g, which is what the dart has at the start with its leg out (drill_bite/MORE_PUSH.md). Ten flat ones with 70 or 150 g, the older sheets, can still say no, but no longer yes
    x = [L.get(("repeat", k)) for k in ("ordinary|150|45", "ordinary|50|20", "ordinary|70|20", "ordinary|150|20")]
    full = [q for q in x if q and q["n"] >= S["again_n"]]
    if x[1] in full:
        out["start"] = "possible" if x[1]["yes"] / x[1]["n"] >= S["again_share"] else "missing"
    elif x[2] in full and x[2]["yes"] / x[2]["n"] < S["again_share"]:
        out["start"] = "missing"
    if any(q["yes"] / q["n"] < S["again_share"] for q in full):
        out["again"] = "fell"
    elif x[0] in full and x[1] in full:
        out["again"] = "held"
    out["need"], out["more"] = second_visit(out["door"], L)
    # door NO: the other drill. One try that gets to 1 cm makes it HALF
    if out["door"] == "no" and any(L[k]["no"] < L[k]["n"] for k in (("repeat", "ordinary|1000|45"), ("repeat", "bed|1000|45")) if k in L):
        out["door"] = "half"
    if out["door"] == "yes" and out["again"] == "fell":
        out["door"] = "half"
    if out["door"] == "half":
        out["road"] = "A" if good(e) and good(f) else "B" if any(done(k) and not good(k) for k in (e, f)) else "open"
    return out


def do_s3(rows, t0):
    """The small screw, turned in by hand with the push of one rover. 2 of 3 have to hold what that rover needs. With the long point all of them: it is a second chance.
    The long point may only be pulled to 3 kg, so it cannot show the 4 kg of a 5 kg rover. A line without a rover was pressed with 1.5 kg (the older page), that is a 5 kg rover."""
    S, out = SMALL, []
    for (no, kind, rover), g in groups([dict(q, rover_kg=q.get("rover_kg", "5")) for q in use(rows)], "soil_no", "soil_kind", "rover_kg").items():
        push, mark = S["screw_rover"][rover]
        o = dict(soil_no=no, soil=kind, rover=rover, push=push, mark=mark, date=dates(g), tips=[], next="few")
        for (tip,), h in groups(g, "tip").items():
            x = [right_kg(t0, q["peak_kg"]) for q in h]
            k = sum(v >= mark for v in x)
            o["tips"].append(dict(tip=tip, x=x, size=size(x), depth=size([q["depth_cm"] for q in h]), held=count(k, len(x)), limit=sum(q["ended"] == "limit" for q in h), snapped=sum(q["ended"] == "snapped" for q in h), want=S["screw"].get(f"{rover}|{tip}") if kind == "loam_settled" else None,
                                  verdict="few" if len(x) < S["few"] else "open" if S["screw_stop_kg"][tip] < mark else "passed" if k / len(x) >= (S["bite_share"] if tip == "short" else 1) else "failed", guess=next((q["guess"] for q in h if "guess" in q), None)))
        v = {a["tip"]: a["verdict"] for a in o["tips"]}
        o["next"] = "slide" if v.get("short") == "passed" else "slide_long" if v.get("long") == "passed" else "stop" if v.get("short") == "failed" and (v.get("long") == "failed" or S["screw_stop_kg"]["long"] < mark) else "long" if v.get("short") == "failed" else "few"
        out.append(o)
    return out


def do_s4(rows, t0):
    """The hand winch and the stuck cart. Only the pulls with free wheels and the stick get a verdict. They wait while the hand pushes the cart (kind tied, the last one counts)."""
    S, out = SMALL, []
    for (no, kind), g in groups(use(rows), "soil_no", "soil_kind").items():
        o = dict(soil_no=no, soil=kind, date=dates(g), kinds=[])
        for (k,), h in groups(g, "kind").items():
            good = sum(q["cart_cm"] >= S["winch_out_cm"] and q["slip_cm"] < S["winch_slip_cm"] for q in h)
            o["kinds"].append(dict(kind=k, x=[right_kg(t0, q["peak_kg"]) for q in h], size=size([right_kg(t0, q["peak_kg"]) for q in h]), good=count(good, len(h)), want=S["winch"][k], guess=next((q["guess"] for q in h if "guess" in q), None)))
        tied, free = [q for q in g if q["kind"] == "tied"], next((a["good"] for a in o["kinds"] if a["kind"] == "free"), None)
        o["hand"] = "" if not tied else "pushes" if tied[-1]["cart_cm"] > S["winch_tied_cm"] else "still"
        o["verdict"] = "cure" if o["hand"] == "pushes" else "few" if not free or free["n"] < S["winch_n"] else "works" if free["k"] / free["n"] >= S["winch_yes"] else "fails" if free["k"] / free["n"] <= S["winch_no"] else "open"
        out.append(o)
    return out


def do_s5(rows, t0):
    """The first hour with the small screw. Every rule stands on the sheet FIRST_HOUR. next: few, ten (go on to ten more with the push in more), go, cannot, hole, nohole, drop, wheel, mixed."""
    S, out = SMALL, []
    for (no, kind), g in groups(use(rows), "soil_no", "soil_kind").items():
        o, L = dict(soil_no=no, soil=kind, date=dates(g), lines=[], next="few", more="", key=""), {}
        for (hole, press), h in groups(g, "hole", "press_kg").items():
            h = sorted(h, key=lambda q: q.get("nr", 0))
            k, x = f"{press:g}|{hole}", [right_kg(t0, q["peak_kg"]) for q in h]
            L[k] = x
            o["lines"].append(dict(key=k, x=x, size=size(x), depth=size([q["depth_cm"] for q in h]), limit=sum(q["ended"] == "limit" for q in h), want=S["hour_depth_cm"].get(k) if kind == "loam_settled" else None, guess=next((q["guess"] for q in h if "guess" in q), None)))
        o["hard"], o["stuck"], o["wound"] = sum(q.get("turning_g", 0) > S["hour_turn_g"] for q in g), sum(q["key"] == "stuck" for q in g), sum(q["line"] == "wound" for q in g)
        a, b, c = "0.6|no", "0.9|no", "0.9|yes"
        first = lambda k, kg: sum(v >= kg for v in L[k][:S["hour_first"]])
        if all(len(L.get(k, [])) >= S["hour_first"] for k in (a, b, c)):
            for k, kg, yes, no_ in ((b, S["screw_rover"]["3"][1], "go", "cannot"), (a, S["screw_rover"]["2"][1], "go", "cannot"), (c, S["screw_rover"]["3"][1], "hole", "nohole")):
                if first(k, kg) >= 2:
                    ten = L[k][S["hour_first"]:S["hour_first"] + S["hour_more"]]
                    o["key"], o["more"] = k, k
                    o["ten"] = count(sum(v >= kg for v in ten), len(ten)) if ten else None
                    o["next"] = "ten" if len(ten) < S["hour_more"] else yes if o["ten"]["k"] >= S["hour_pass"] else no_
                    break
            else:
                v = L[b][:S["hour_first"]]
                o["next"] = "drop" if sum(x < S["hour_low_kg"] for x in v) >= 2 else "wheel" if sum(S["hour_low_kg"] <= x < S["screw_rover"]["3"][1] for x in v) >= 2 else "mixed"
        out.append(o)
    return out


def do_s6(rows):
    """Ten drops of the small scoop. 8 or more: passed. 5 or fewer: dead. 6 or 7: ten more, and 15 of all 20 must be a yes (rule of 24 December 2026, before any drop)."""
    S, g = SMALL, sorted(use(rows), key=lambda q: q.get("nr", 0))
    x = [q["nose"] == "yes" for q in g]
    k, n = sum(x[:S["drop_n"]]), len(x)
    return dict(n=n, k=sum(x), first=k, guess=next((q["guess"] for q in g if "guess" in q), None), date=dates(g) if g else "",
                verdict="few" if n < S["drop_n"] else "dead" if k <= S["drop_dead"] else "passed" if k >= S["drop_pass"] else "again" if n < 2 * S["drop_n"] else "passed" if sum(x[:2 * S["drop_n"]]) >= S["drop_all"] else "dead")


def do_s7(rows):
    """The wheel test at the table: the same cart, wheels blocked and turning, round by round. Only the first eight whole rounds count."""
    S, out = SMALL, []
    spoiled = {(q.get("material"), q.get("round")) for q in rows if q["left_out"] == "yes"}
    for (mat,), g in groups(use(rows), "material").items():
        by, w = {}, {}
        for q in g:
            by.setdefault(q["round"], {})[q["wheels"]] = q["cup_g"]
        full = [r for r in sorted(by) if len(by[r]) == 2 and (mat, r) not in spoiled]
        over = [r for r in full if max(by[r].values()) >= S["wheel_stop_g"] or by[r]["turning"] <= 0]
        r8 = [r for r in full if r not in over][:S["wheel_n"]]
        for k in ("blocked", "turning"):
            v = [by[r][k] for r in r8]
            w[k] = dict(size=size(v) if v else None, guess=next((q["guess"] for q in g if q["wheels"] == k and "guess" in q), None))
        ratio, f = [by[r]["blocked"] / by[r]["turning"] for r in r8], next((q["friction_g"] for q in g if "friction_g" in q), S["wheel_thread_g"])
        o = dict(material=mat, date=dates(g), rounds=len(full), over=len(over), used=len(r8), ratio=ratio, wins=sum(x > 1 for x in ratio), blocked=w["blocked"], turning=w["turning"], middle=float(np.median(ratio)) if ratio else None)
        o["share"] = w["turning"]["size"]["median"] / (S["wheel_g"] * math.sqrt(f / 50)) if ratio else None
        m = o["middle"]
        o["verdict"] = ("over" if len(over) and len(full) >= S["wheel_n"] else "few") if len(r8) < S["wheel_n"] else "low" if m < S["wheel_low"] else ("two" if m >= S["wheel_two"] else "helps") if o["wins"] >= S["wheel_clear"] else "more" if m <= S["wheel_more"] and len(full) < 2 * S["wheel_n"] else "open"
        out.append(o)
    return out


def whole_rounds(g, rows, key, kinds):
    """{round: {kind: number}} of the rounds in which both kinds are there and nothing was spoiled"""
    spoiled, by = {q.get("round") for q in rows if q["left_out"] == "yes"}, {}
    for q in g:
        by.setdefault(q["round"], {})[q["wheels"]] = q[key]
    return {r: by[r] for r in sorted(by) if len(by[r]) == len(kinds) and r not in spoiled}


def do_s8(rows):
    """The same cart, wheels turned by hand with sticks: how far does it come, smooth and with ribs? Pair by pair, the first five pairs count."""
    S, g = SMALL, use(rows)
    w = whole_rounds(g, rows, "way_cm", ("smooth", "ribs"))
    five = [w[r] for r in list(w)[:S["rib_n"]]]
    n, wins = len(five), sum(p["ribs"] > p["smooth"] for p in five)
    o = dict(n=n, wins=wins, date=dates(g) if g else "", **{k: dict(size=size([p[k] for p in five]) if five else None, guess=next((q["guess"] for q in g if q["wheels"] == k and "guess" in q), None)) for k in ("smooth", "ribs")})
    o["verdict"] = "few" if n < S["rib_sign"] else "easy" if min(o[k]["size"]["median"] for k in ("smooth", "ribs")) >= S["rib_easy_cm"] else "few" if n < S["rib_n"] else "helps" if wins == n else "wrong" if 2 * wins <= n else "open"
    return o


def bite_words(start, yes, no):
    """one line of the drops in words. enter_sums.js says the same"""
    n, goal, ten = yes + no, SMALL["bite_pass"], SMALL["bite_n"]
    if start == "air100" or n >= ten and yes >= goal:
        return f"{yes} of {n} bitten"
    if yes >= goal:
        return f"{yes} of {n} bitten so far, that is enough"
    if no > ten - goal:
        return f"{yes} of {n} bitten. {no} misses, {goal} of {ten} cannot be reached"
    return f"{yes} of {n} bitten so far, still open"


def do_s9(rows):
    """Does the small scoop bite? Line A decides, then B, then C (docs/next_version/which_way/DOES_IT_DIG_IN, thin folder page 9). A line is over as soon as
    8 have bitten (more tries cannot undo it) or 3 have not (8 of 10 cannot be reached any more). D, from 1 m, is not asked any more and decides nothing.
    E, dropped with the coins, only if A failed: does weight stop the tipping? It does not decide the print."""
    S, out = SMALL, []
    for (mat,), g in groups(use(rows), "material").items():
        L = {}
        for (k,), h in groups(g, "start").items():
            h = sorted(h, key=lambda q: q.get("nr", 0))
            yes = sum(q["bite"] == "yes" for q in h[:S["bite_n"]])
            no = min(len(h), S["bite_n"]) - yes
            L[k] = dict(start=k, n=len(h), yes=yes, no=no, over=yes >= S["bite_pass"] or no > S["bite_n"] - S["bite_pass"], say=bite_words(k, yes, no), upside=sum(q["bite"] == "upside" for q in h[:S["bite_n"]]), guess=next((q["guess"] for q in h if "guess" in q), None))
        o = dict(material=mat, date=dates(g), lines=[L[k] for k in sorted(L)], next="few", row="air30", tips="")
        if "coins30" in L and L["coins30"]["over"]:
            o["tips"] = "yes" if L["coins30"]["yes"] >= S["bite_pass"] else "no"
        for k, yes in (("air30", "strong"), ("hand", "lies"), ("coins", "weak")):
            o["row"] = k
            if k not in L or not L[k]["over"]:
                o["next"] = "few"
                break
            o["next"] = yes if L[k]["yes"] >= S["bite_pass"] else "no"
            if o["next"] != "no":
                break
        out.append(o)
    return out


def do_t9(rows, t0):
    """The stick, turned into what a stick of 20 mm, 100 mm deep would give in the same soil."""
    out = []
    for (no, kind), g in groups(use(rows), "soil_no", "soil_kind").items():
        x, held = [], []
        for q in g:
            n, w, d = right_kg(t0, q["peak_kg"]) * G, q["stick_mm"], q["deep_mm"]
            q["ok"] = 15 <= w <= 32 and 70 <= d <= 130                     # further away the turning into 20 x 100 mm is only a guess
            x.append(n * (20 / w) ** 0.6 * (100 / d) ** (2.25 if kind == "sand_dry" else 1.5))       # powers read off the formula that made the prediction (kedge/soil/stick.py)
            held.append(q["stopped_by"] == "limit")
        o = dict(soil_no=no, soil=kind, x=x, held=held, size=size(x), raw=size([right_kg(t0, q["peak_kg"]) * G for q in g]), usable=all(q["ok"] for q in g), date=dates(g),
                 stick=f"{np.mean([q['stick_mm'] for q in g]):.0f} mm thick, {np.mean([q['deep_mm'] for q in g]):.0f} mm deep")
        want, ratio = MODEL["stick_n"].get(kind), MODEL["dart_per_stick"].get(kind)
        if want and o["usable"]:
            o["want"] = want
            o["verdict"] = fits(o["size"], *want[1:]) if not any(held) else "some pulls held to the limit" + (", so at least inside" if o["size"]["mean"] >= want[1] else "")
            lo, hi = STICK_WRONG.get(kind, (None, None))
            o["soil_wrong"] = bool((lo and not any(held) and o["size"]["mean"] < lo) or (hi and o["size"]["mean"] > hi))
        if ratio and o["usable"] and not any(held):
            o["dart"] = [o["size"]["mean"] * k for k in ratio]
        out.append(o)
    return out


NO_PULL = ("not_in", "arms_short")                                   # it never held anything: place 0


def two_numbers(q, t0):
    """n1, n2: the two numbers of one pull in newtons. open1, open2: the pull was stopped there by the limit or by something that broke, so "at least".
    A line of the old sheet has one number. It is number 2. It is number 1 as well when the anchor never moved more than 5 cm, else number 1 is not known."""
    if q["stopped_by"] in NO_PULL or "peak_kg" not in q:
        return
    q["n2"], q["open2"] = right_kg(t0, q["peak_kg"]) * G, q["stopped_by"] in ("limit", "broke")
    short = q["slide_mm"] <= FIRST_MM if "slide_mm" in q else None
    if "peak5_kg" in q:
        q["n1"] = right_kg(t0, q["peak5_kg"]) * G
        q["open1"] = q["open2"] and (short if short is not None else q["peak5_kg"] >= q["peak_kg"])
    elif short:
        q["n1"], q["open1"] = q["n2"], q["open2"]


def pulls(g, k):
    """The numbers k (1 or 2) of the pulls g."""
    x, held = np.array([q[f"n{k}"] for q in g]), np.array([q[f"open{k}"] for q in g], bool)
    o = dict(x=[round(float(v), 2) for v in x], held=[bool(h) for h in held])
    if len(x):
        o["size"] = size(x)                                           # with held pulls this is a lower bound, said so in the text
        o["at_limit"] = count(sum(q["stopped_by"] == "limit" and h for q, h in zip(g, held)), len(g))
    return o


def against(d, p, k):
    """Number k of the dart (group d) against the same number of the other anchor (group p), by rank."""
    a, b = d["places"][k], p["places"][k]
    c = dict(number=k, n=[len(a), len(b)], not_known=[sum(v is None for v, _ in g) for g in (a, b)])
    if any(c["not_known"]) or min(c["n"]) < 3:                        # leaving out only the not known ones would cheat: they are the ones that moved far
        return c
    top = min((v for v, h in a + b if h), default=None)               # above the lowest pull that was stopped nobody can say which of two is higher
    cut = lambda g: [top if top is not None and v >= top else v for v, _ in g]
    a, b = cut(a), cut(b)
    c.update(top=top, at_top=[sum(v == top for v in g) for g in (a, b)], zeros=[sum(v == 0 for v in g) for g in (a, b)], middle=[(median_low(g), median_high(g)) for g in (a, b)], test=rank_test(a, b))
    if top is None and not sum(c["zeros"]):
        c["more_n"] = welch(a, b)                                     # how much more, only when every try gave a real number
    t = c["test"]
    c["winner"] = "too few" if t["best_p"] >= CLEAR and len(set(a + b)) > 1 else "none" if t["p"] >= CLEAR else "dart" if t["more"] > 0.5 else "other"
    return c


def do_t2(rows, t0, stick):
    out = []
    for q in use(rows):
        q["deg"] = math.degrees(math.atan2(q["rope_height_cm"], q["rope_dist_cm"]))
        q["rope"] = "low rope" if q["deg"] < 13 else "steep rope"
        two_numbers(q, t0)
    for (no, kind, anchor, leg, rope), g in groups(use(rows), "soil_no", "soil_kind", "anchor", "leg", "rope").items():
        pulled = [q for q in g if "n2" in q]
        both = all("n1" in q for q in pulled)                         # number 1 only when every pull has it, never a mix
        parts = {1: pulls(pulled, 1) if both else None, 2: pulls(pulled, 2)}
        o = dict(soil_no=no, soil=kind, anchor=anchor, leg=leg, rope=rope, deg=float(np.mean([q["deg"] for q in g])), n=len(g), date=dates(g), days=sorted({q.get("date", "") for q in g} - {""}),
                 number=1 if both else 2, **parts[1 if both else 2], whole=parts[2],
                 two=both and any("peak5_kg" in q for q in pulled), one_number=sum("peak5_kg" not in q for q in pulled), stopped_early=sum("peak5_kg" not in q and not q["open2"] and q.get("slide_mm", 0) < LONG_MM - 50 for q in pulled),
                 places={k: [(0.0, False) if q["stopped_by"] in NO_PULL else (q.get(f"n{k}"), q["stopped_by"] == "limit" and q.get(f"open{k}", False)) for q in g] for k in (1, 2)},      # broke: counts with what it held
                 fail=count(sum(q["stopped_by"] in NO_PULL + ("broke",) for q in g), len(g)), short=sum(q["stopped_by"] == "arms_short" for q in g),
                 nose=count(sum(q["stopped_by"] == "nose_up" for q in pulled), sum(q["stopped_by"] in ("nose_up", "slid", "moved_120") for q in pulled)),
                 free=count(sum(q.get("came_free") == "yes" for q in g), sum(q.get("came_free") in ("yes", "no") for q in g)) if anchor == "dart" else None)
        x, held = np.array([q[f"n{o['number']}"] for q in pulled]), np.array(o["held"], bool)
        if len(x):
            o["weibull"] = weibull(x, held) if len(x) >= 8 else None
            if not held.any() and len(x) >= 5 and np.ptp(x) > 0 and x.min() > 0:
                l = np.log(x)
                o["tolerance"] = float(math.exp(l.mean() - tolerance_k(len(x)) * l.std(ddof=1)))
            o["share_above_min"] = 0.05 ** (1 / len(x))               # with 95 % certainty at least this share of all pulls is above the smallest one
        w = MODEL["pull_n"].get(kind) if anchor == "dart" else None
        if w and len(x):
            best, low, high = w
            m, some = o["size"]["mean"], bool(held.any())
            lo, hi = WRONG.get(kind, (None, None))
            p = o["want"] = dict(best=best, low=low, high=high, reach=float(min(x[held])) if some else None)
            if not some:
                p["verdict"] = fits(o["size"], low, high)
                p["wrong"] = bool((lo and m < lo) or (hi and m > hi))
            else:                                                     # the middle pull is known as long as less than half of them ended at the limit
                p["middle"] = float(np.sort(x)[(len(x) - 1) // 2]) if held.sum() < len(x) / 2 else None
                p["verdict"] = "outside the predicted range, above it" if m > high else "inside the predicted range as far as this dart may be pulled" if (p["middle"] or p["reach"]) >= low else "outside the predicted range, below it"
                p["wrong"] = bool((hi and m > hi) or (lo and p["middle"] and p["middle"] < lo))
            st = next((q for q in stick if q["soil_no"] == no and q["soil"] == kind and "dart" in q), None)
            if st and leg == "on" and rope == "low rope":
                p["from_stick"] = st["dart"]
        out.append(o)
    cmp_, mass = [], {k: v["mean"] for k, v in t0.get("mass", {}).items()}
    for d in out:
        for p in out:
            if d["anchor"] == "dart" and p["anchor"] != "dart" and all(d[k] == p[k] for k in ("soil_no", "soil", "rope")) and d["leg"] == "on":
                cmp_.append(dict(soil_no=d["soil_no"], soil=d["soil"], rope=d["rope"], other=p["anchor"], same_days=d["days"] == p["days"], mass=[mass.get("dart"), mass.get(p["anchor"])],
                                 stopped_early=p["stopped_early"], numbers=[against(d, p, k) for k in (1, 2)]))
    main = [d for d in out if d["anchor"] == "dart" and d["leg"] == "on" and d["rope"] == "low rope" and d["x"]]
    winch = [dict(soil_no=d["soil_no"], soil=d["soil"], n=min(40.0, 0.8 * min(d["x"])), pulls=len(d["x"])) for d in main]
    return dict(groups=out, compare=cmp_, winch=winch)


def do_t3(rows):
    out = []
    for (how,), g in groups(use(rows), "how").items():
        ok = [q for q in g if q["upright"] == "yes"]
        dr = [q for q in ok if q.get("anchored") in ("yes", "no")]
        out.append(dict(how=how, upright=count(len(ok), len(g)), s=size([q["upright_s"] for q in ok if "upright_s" in q]), moves=size([q["moves"] for q in ok if "moves" in q]),
                        anchored=count(sum(q["anchored"] == "yes" for q in dr), len(dr)), date=dates(g),
                        pos={k[0]: count(sum(q["upright"] == "yes" for q in h), len(h)) for k, h in groups(g, "start").items()},
                        soils={k[0]: dict(count(sum(q["upright"] == "yes" for q in h), len(h)), date=dates(h)) for k, h in groups(g, "soil_kind").items()},
                        points=[(q["start"], q["upright_s"]) for q in ok if "upright_s" in q]))
    return out


def free_flight(v, deg, h):
    """Distance from the main shaft without air and without a rope: middle of the dart starts h above the ground."""
    a = math.radians(deg)
    return MODEL["release_x_m"] + v * math.cos(a) * (v * math.sin(a) + math.sqrt((v * math.sin(a)) ** 2 + 2 * G * h)) / G


def hand_speed(k, f0, springs, rope=True, kg=None, deg=34.0):
    """Speed from the springs' energy by hand, the same sum as base/physics/d51.py hand_check."""
    m, s = MODEL, MODEL["stroke_mm"]
    hi, lo = springs * (f0 + k * (m["pre_mm"] + s)), springs * (f0 + k * m["pre_mm"])
    mass, a = m["sled_kg"] + (kg or m["dart_kg"]), math.radians(deg)
    lost = (mass * G * (math.sin(a) + m["mu"] * math.cos(a)) + m["mu"] * (hi + lo) * m["couple_m"][springs] / 0.23 + (m["line_n"] if rope else 0)) * s / 1000
    e = 0.5 * (hi + lo) * s / 1000
    return math.sqrt(2 * max(0.0, e - lost) / (mass + (m["drum_kg"] if rope else 0) + springs * m["spring_kg"] / 3)), e


def do_t5(rows, t0):
    out = []
    for q in use(rows):
        p = [(q[f"f{c}"], c / 100) for c in (0, 10, 20, 30, 40, 50) if f"f{c}" in q]
        fr = [a for a, _ in p]
        if any(b <= a for a, b in zip(fr, fr[1:])):
            q["bad"] = True
            continue
        fps = t0.get("phone", {}).get(q["fps"], {}).get("use", q["fps"])
        q["v"] = line(fr, [b for _, b in p])["b"] * fps / math.cos(math.radians(q["rail_deg"]))
    bad = [q["where"] for q in use(rows) if q.get("bad")]
    kg = t0.get("mass", {}).get("dummy", {}).get("mean", 1000 * MODEL["dart_kg"]) / 1000
    for (sp, rope, body), g in groups([q for q in use(rows) if "v" in q], "springs", "line", "body").items():
        s = size([q["v"] for q in g])
        out.append(dict(springs=int(sp), rope=rope, body=body, size=s, date=dates(g), x=[q["v"] for q in g], energy_j=0.5 * kg * s["mean"] ** 2, model=MODEL["speed"][int(sp)]))
    return dict(groups=out, bad=bad)


def do_t4(rows, t5):
    out = []
    for (sp, rope, body), g in groups(use(rows), "springs", "line", "body").items():
        x = np.array([q["distance_cm"] / 100 + MODEL["deck_edge_m"] for q in g])
        y = np.array([q["side_cm"] / 100 for q in g])
        r = np.hypot(x - x.mean(), y - y.mean())
        seen = [q for q in g if q.get("nose_first") in ("yes", "no")]
        o = dict(springs=int(sp), rope=rope, body=body, size=size(x), side=size(y), half_in_m=float(np.median(r)), all_in_m=float(r.max()), date=dates(g),
                 nose=count(sum(q["nose_first"] == "yes" for q in seen), len(seen)), damage=count(sum(q.get("damage") == "yes" for q in g), len(g)),
                 xy=[(float(a), float(b)) for a, b in zip(x, y)], model=MODEL["range_rope" if rope == "yes" else "range_free"][int(sp)])
        v = next((f for f in t5["groups"] if f["springs"] == o["springs"] and f["rope"] == rope and f["body"] == body), None)
        deg, h = (float(np.mean([q[k] for q in g])) for k in ("rail_deg", "start_height_cm"))
        h = h / 100
        o["free_model_m"] = free_flight(MODEL["speed"][o["springs"]], deg, h)
        if v:
            o["free_own_m"] = free_flight(v["size"]["mean"], deg, h)
            o["lost"] = 1 - o["size"]["mean"] / o["free_own_m"]
        out.append(o)
    return out


def pack_mm(rope_m):
    """Radius of the rope on the drum."""
    return math.sqrt(R_CORE ** 2 + rope_m * 1000 * LINE_MM2 / (math.pi * 10.0))


def do_t6(rows, t0):
    out = {}
    lift = use(rows, part="lift")
    if lift:
        out["lift"] = [dict(kg=k[0], ok=count(sum(q["lifted"] == "yes" for q in g), len(g))) for k, g in groups(lift, "load_kg").items()]
    sp = use(rows, part="speed")
    if sp:
        kg, v = [right_kg(t0, q["load_kg"]) if q["load_kg"] else 0.0 for q in sp], [q["distance_cm"] / q["seconds"] for q in sp]
        out["speed"] = dict(kg=kg, cm_s=v, size=size(v), fit=line(kg, v), date=dates(sp))
    pu = [q for q in use(rows, part="pull") if q["amps"] > q["free_a"]]
    if len(pu) >= 5:
        x = np.array([(q["amps"] - q["free_a"]) * R_FULL / pack_mm(q["rope_on_drum_m"]) for q in pu])
        y = np.array([right_kg(t0, q["scale_kg"]) * G for q in pu])
        k = float((x * (y - MODEL["winch_off_n"])).sum() / (x * x).sum())
        res = y - k * x - MODEL["winch_off_n"]
        se = math.sqrt(float((res ** 2).sum()) / (len(x) - 1) / float((x * x).sum()))
        t = t_value(len(x) - 1)
        out["pull"] = dict(x=x.tolist(), y=y.tolist(), k=k, ci=[k - t * se, k + t * se], sd=float(res.std(ddof=1)), worst=float(np.abs(res).max()), free=line(x, y), date=dates(pu), n=len(x),
                           screen=size([q["shown_n"] - right_kg(t0, q["scale_kg"]) * G for q in pu if "shown_n" in q]))
    return out


def texture(sand, silt, clay):
    """Name in the USDA triangle, from percent."""
    if silt + 1.5 * clay < 15:
        return "sand"
    if silt + 2 * clay < 30:
        return "loamy sand"
    if (7 <= clay < 20 and sand > 52) or (clay < 7 and silt < 50):
        return "sandy loam"
    if 7 <= clay < 27 and 28 <= silt < 50 and sand <= 52:
        return "loam"
    if (silt >= 50 and 12 <= clay < 27) or (50 <= silt < 80 and clay < 12):
        return "silt loam"
    if silt >= 80 and clay < 12:
        return "silt"
    if 20 <= clay < 35 and silt < 28 and sand > 45:
        return "sandy clay loam"
    if 27 <= clay < 40 and 20 < sand <= 45:
        return "clay loam"
    if 27 <= clay < 40 and sand <= 20:
        return "silty clay loam"
    if clay >= 35 and sand > 45:
        return "sandy clay"
    return "silty clay" if clay >= 40 and silt >= 40 else "clay"


def do_t7(rows):
    out = []
    for q in sorted(use(rows), key=lambda q: (q["soil_no"], q.get("date", ""), q.get("nr", 0))):
        o = dict(soil_no=int(q["soil_no"]), soil=q["soil_kind"], date=q.get("date", ""), place=q.get("place", ""), weather=q.get("weather", ""), thumb=q.get("thumb"), ribbon_mm=q.get("ribbon_mm"))
        tin, wet, dry, ml = (q.get(k) for k in ("tin_g", "wet_g", "dry_g", "tin_ml"))
        if None not in (tin, wet, dry) and tin < dry <= wet:
            o.update(wet_g=wet - tin, dry_g=dry - tin, water=(wet - dry) / (dry - tin) * 100)
        if None not in (tin, wet, ml) and wet > tin:
            o.update(ml=ml, wet_g=wet - tin, density=(wet - tin) / ml)
            if "dry_g" in o:
                o["dry_density"] = o["dry_g"] / ml
        a, b, c = (q.get(k) for k in ("jar_sand_mm", "jar_silt_mm", "jar_total_mm"))
        if None not in (a, b, c) and 0 <= a <= b <= c and c > 0:
            o["sand"], o["silt"], o["clay"] = 100 * a / c, 100 * (b - a) / c, 100 * (c - b) / c
            o["texture"] = texture(o["sand"], o["silt"], o["clay"])
        d = [q[f"rod{i}_mm"] for i in range(1, 6) if q.get(f"rod{i}_mm")]
        if d:
            o["rod"] = size(d)
            if None not in (q.get("rod_mm"), q.get("rod_g"), q.get("drop_cm")):
                area = math.pi * (q["rod_mm"] / 2000) ** 2
                o["rod_kpa"] = size([q["rod_g"] / 1000 * G * (q["drop_cm"] / 100 + x / 1000) / (x / 1000) / area / 1000 for x in d])
                o["rod_text"] = f"rod {q['rod_mm']:g} mm, {q['rod_g']:g} g, from {q['drop_cm']:g} cm: {o['rod']['mean']:.0f} mm deep"
        out.append(o)
    return out


def do_t8(rows):
    m, per = MODEL, []
    for (sp,), g in groups(use(rows), "spring").items():
        runs, px, py = [], [], []
        for q in sorted(g, key=lambda q: q.get("nr", 0)):
            p = [(q[f"mm{i}"] - q["free_mm"], q[f"kg{i}"] * G) for i in range(1, 7) if f"mm{i}" in q and f"kg{i}" in q]
            p = [(x, f) for x, f in p if x > 0.5]                       # the spring stays closed until its own first tension is overcome
            if len(p) >= 2:
                f = line([x for x, _ in p], [y for _, y in p])
                runs.append(dict(k=f["b"], f0=f["a"], e=energy(f["b"], f["a"])))
                px += [x for x, _ in p]
                py += [y for _, y in p]
        if not runs:
            continue
        f = line(px, py)
        free = [q["free_mm"] for q in g]
        per.append(dict(spring=int(sp), runs=runs, k=f["b"], f0=f["a"], worst_n=f["worst"], e=energy(f["b"], f["a"]), full_n=f["a"] + f["b"] * (m["pre_mm"] + m["stroke_mm"]),
                        grown_mm=max(free) - min(free), x=px, y=py, date=dates(g)))
    if not per:
        return {}
    two = per[:2] if len(per) > 1 else per * 2
    pairs = [a["e"] + b["e"] for a, b in zip(two[0]["runs"], two[1]["runs"])]
    k, f0 = float(np.mean([p["k"] for p in per])), float(np.mean([p["f0"] for p in per]))
    speeds = {n: hand_speed(k, f0, n)[0] for n in (1, 2, 3)}
    return dict(springs=per, two=size(pairs), k=k, f0=f0, speeds=speeds, one_only=len(per) == 1, model_two=2 * energy(m["k_n_mm"], m["f0_n"]), date=dates(use(rows)))


def energy(k, f0):
    a, b = MODEL["pre_mm"], MODEL["pre_mm"] + MODEL["stroke_mm"]
    return (f0 * (b - a) + 0.5 * k * (b * b - a * a)) / 1000


# ================================================================================================ words
def f3(x, digits=3):
    """A number with about three digits that count."""
    if x is None:
        return ""
    if x == 0:
        return "0"
    d = max(0, digits - 1 - int(math.floor(math.log10(abs(x)))))
    return f"{x:.{min(d, 4)}f}"


def ci(s, unit=""):
    return f"{f3(s['ci'][0])} to {f3(s['ci'][1])}{unit}" if s and s.get("ci") else "one value only"


def pct(w):
    return f"{100 * w[0]:.0f} to {100 * w[1]:.0f} %"


def cnt(c):
    return f"{c['k']} of {c['n']}"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]


HEAD_114 = ["No.", "Mean or count", "Standard deviation", "95 % interval", "Failures", "Date, video"]
HEAD_115 = ["No.", "Day and spot", "Soil name", "Wet mass (g)", "Dry mass (g)", "Water (%)", "Volume (mL)", "Density (g/mL)", "Simple strength", "Weather"]
ROWS_114 = ["0", "1a", "1b", "1c", "1d", "1e", "1f", "1g", "1h", "2a", "2b", "2c", "3a", "3b", "3c", "4a", "4b", "5a", "5b", "6", "7", "8", "9", "10", "11"]


def table_114(R):
    c = {}
    s_row = lambda s, unit, fail="", date="", more="": [f"{f3(s['mean'])} {unit}, n = {s['n']}{more}", f"{f3(s['sd'])} {unit}" if s["sd"] is not None else "", ci(s, " " + unit), fail, date]
    n_row = lambda k, date="", more="": [cnt(k) + more, "", f"{pct(k['wilson'])} (exact {pct(k['exact'])})", str(k["n"] - k["k"]), date]
    m = R["T0"].get("mass", {}).get("dart")
    if m:
        c["0"] = s_row(m, "g", "", m["date"])
    t = R["T8"]
    if t:
        w = t["two"]
        c["1a"] = [f"{f3(w['mean'])} J for 2 springs, n = {w['n']} runs; {t['k']:.3f} N/mm, first tension {t['f0']:.1f} N", f"{f3(w['sd'])} J" if w["sd"] is not None else "", ci(w, " J"), "", t["date"]]
    rope = lambda gs, n: next((g for want in ("yes", "no") for g in gs if g["springs"] == n and g["rope"] == want), None)
    for n, a, b in ((1, "1b", "1e"), (2, "1c", "1f"), (3, "1d", "1g")):
        for key, gs, u in ((a, R["T5"]["groups"], "m/s"), (b, R["T4"], "m")):
            g = rope(gs, n)
            if g:
                c[key] = s_row(g["size"], u, "", g["date"], "" if g["rope"] == "yes" else ", WITHOUT rope")
    nose = [g["nose"] for g in R["T4"] if g["nose"]["n"]]
    if nose:
        c["1h"] = n_row(count(sum(x["k"] for x in nose), sum(x["n"] for x in nose)), dates_join(R["T4"]))
    for how in ("launched", "placed"):
        g = next((g for g in R["T3"] if g["how"] == how), None)
        if g:
            more = "" if how == "launched" else ", LAID DOWN BY HAND, not landings"
            for key, kinds in (("2a", ("loam_settled", "bed_dug")), ("2b", ("sand_dry", "sand_damp"))):
                kind = next((k for k in kinds if k in g["soils"]), None)
                if kind and key not in c:
                    c[key] = n_row(g["soils"][kind], g["soils"][kind]["date"], (f", {SOIL[kind].upper()}" if kind == kinds[1] else "") + more)
            if g["s"] and "2c" not in c:
                s = g["s"]
                c["2c"] = [f"{f3(s['mean'])} s, median {f3(s['median'])} s, longest {f3(s['max'])} s, n = {s['n']}{more}", f"{f3(s['sd'])} s", ci(s, " s"), "", g["date"]]
    d = {(g["soil"], g["how"]): g for g in R["T1"]["dart"]}
    for key, how in (("3a", "slack"), ("3b", "gentle")):
        kind = next((k for k in ("loam_settled", "bed_dug") if (k, how) in d), None)
        if kind:
            c[key] = n_row(d[kind, how]["went"], d[kind, how]["date"], ", DUG BED" if kind == "bed_dug" else "")
    q = [(n, d["sand_dry", h]) for h, n in (("slack", "slack"), ("gentle", "with pull")) if ("sand_dry", h) in d]
    if q:
        c["3c"] = ["; ".join(f"{n}: {cnt(g['went'])}" for n, g in q), "", "; ".join(f"{n}: {pct(g['went']['wilson'])}" for n, g in q), "; ".join(str(g["went"]["n"] - g["went"]["k"]) for _, g in q), q[0][1]["date"]]
    for key, kind, dart in (("4a", "loam_settled", True), ("4b", "sand_dry", True), ("5a", "loam_settled", False), ("5b", "sand_dry", False)):
        gs = [g for g in R["T2"]["groups"] if g["soil"] == kind and (g["anchor"] == "dart") == dart and g["leg"] != "off" and g["rope"] == "low rope"]
        if gs:
            cells = [pull_cells(g) for g in gs]
            tag = [", ".join(([ANCHOR[g["anchor"]]] if not dart else []) + ([f"soil {g['soil_no']:.0f}"] if len(gs) > 1 else [])) for g in gs]
            tag = [t + ": " if t else "" for t in tag]
            c[key] = ["; ".join(t + x[i] for t, x in zip(tag, cells)) for i in range(4)] + [dates_join(gs)]
    fr = [g["free"] for g in R["T2"]["groups"] if g["free"] and g["free"]["n"]]
    if fr:
        c["6"] = n_row(count(sum(x["k"] for x in fr), sum(x["n"] for x in fr)), dates_join([g for g in R["T2"]["groups"] if g["free"]]))
    p = R["T6"].get("pull")
    if p:
        c["9"] = [f"{f3(p['k'])} N per ampere (full drum), n = {p['n']}", f"{f3(p['sd'])} N round the line", ci(p, " N per ampere"), "", p["date"]]
    return table(HEAD_114, [[k] + (c.get(k) or [""] * 5) for k in ROWS_114]), sorted(c, key=ROWS_114.index)


def inside_words(g):
    low, high = g["want"]["low"], g["want"]["high"]
    open_ = sum(h and v <= high for v, h in zip(g["x"], g["held"]))           # held to the limit: how much more it would have carried is not known
    return f"{sum(low <= v <= high and not h for v, h in zip(g['x'], g['held']))} of {len(g['x'])}" + (f", {open_} not known" if open_ else "")


def dates_join(gs):
    d = sorted({x for g in gs for x in re.findall(r"\d{4}-\d\d-\d\d", g["date"])})
    return "" if not d else d[0] if len(d) == 1 else f"{d[0]} to {d[-1]}"


def pull_cells(g):
    if not g["x"]:
        return ["no pull, the drills never went in", "", "", cnt(g["fail"])]

    def cells(o):
        z, h = o["size"], sum(o["held"])
        if not h:
            return [f"{f3(z['mean'])} N, smallest {f3(z['min'])} N, n = {z['n']}", f"{f3(z['sd'])} N" if z["sd"] is not None else "", ci(z, " N")]
        return [f"at least {f3(z['mean'])} N, smallest {f3(z['min'])} N, n = {z['n']}, {h} of them held to the end", "not known, some pulls ended at the limit", f"{pct(o['at_limit']['wilson'])} of the pulls hold the limit"]
    if g["two"]:
        return [f"before 5 cm {a}; up to 120 cm {b}" if a or b else "" for a, b in zip(cells(g), cells(g["whole"]))] + [cnt(g["fail"])]
    return cells(g) + [cnt(g["fail"])]


def table_115(R):
    r, stick = [], {q["soil_no"]: q for q in R["T9"]}
    for i, o in enumerate(R["T7"], 1):
        num = lambda k, f: f.format(o[k]) if k in o else ""
        name = SOIL[o["soil"]] + (f", jar: {o['texture']}" if "texture" in o else "")
        strength = o.get("rod_text", "") + (f" (about {o['rod_kpa']['mean']:.0f} kPa)" if "rod_kpa" in o else "")
        q = stick.get(o["soil_no"])
        if q:
            strength = "; ".join(filter(None, [strength, f"stick {q['stick']}: {'at least ' if any(q['held']) else ''}{f3(q['raw']['mean'])} N"]))
        r.append([str(i), f"{o['date']} {o['place']}".strip(), f"soil {o['soil_no']}: {name}", num("wet_g", "{:.0f}"), num("dry_g", "{:.0f}"), num("water", "{:.1f}"), num("ml", "{:.0f}"), num("density", "{:.2f}"), strength, o["weather"]])
    return table(HEAD_115, r or [[str(i)] + [""] * 9 for i in range(1, 5)])


def luck(p):
    n = 1000 * p
    return "less than once in 1000 times" if n < 1 else f"about {n:.0f} times in 1000" if n < 100 else f"about {100 * p:.0f} times in 100"


def compare_words(c):
    """What the rank test says about the dart and the other anchor, and what it does not say, for both numbers of T2 separately."""
    other = {"plough": "plough", "scoop": "scoop"}.get(c["other"], "plain anchor")
    o = ["", f"#### Dart against {ANCHOR[c['other']]}: soil {c['soil_no']:.0f}, {SOIL[c['soil']]}, {c['rope']}", ""]
    if any(n.get("test") for n in c["numbers"]):
        side = lambda n, i: f"over {n['middle'][i][0]:.1f}" if n["top"] is not None and n["middle"][i][1] >= n["top"] else f"{sum(n['middle'][i]) / 2:.1f}"
        o += table(["Number", "Dart, middle pull (N)", f"{other.capitalize()}, middle pull (N)", "The dart is higher in", "p", "In the top place, dart", f"In the top place, {other}", "No pull at all, dart"],
                   [["1, before 5 cm" if n["number"] == 1 else "2, up to 120 cm", side(n, 0), side(n, 1), f"{100 * n['test']['more']:.0f} of 100 pairs", "under 0.001" if n["test"]["p"] < 0.001 else f"{n['test']['p']:.3f}",
                     f"{n['at_top'][0]} of {n['n'][0]}", f"{n['at_top'][1]} of {n['n'][1]}", f"{n['zeros'][0]} of {n['n'][0]}"] for n in c["numbers"] if n.get("test")])
    for n in c["numbers"]:
        first, t = n["number"] == 1, n.get("test")
        name = "Number 1, before 5 cm" if first else "Number 2, up to 120 cm"
        if not t:
            why = (f"{n['not_known'][0]} pulls of the dart and {n['not_known'][1]} of the {other} have only one number, and they moved more than 5 cm. So their number 1 is not known. Leaving them out would cheat, they are the ones that slid."
                   if any(n["not_known"]) else f"Only {n['n'][0]} and {n['n'][1]} tries. It needs 3 of each at the very least, 10 are planned.")
            o.append(f"- **{name}: no test.** {why}")
            continue
        w = n["winner"]
        win, lose, up = ("dart", other, 1) if w == "dart" else (other, "dart", -1)
        m = n.get("more_n")
        q = MAIN.get((c["soil"], c["rope"], c["other"], n["number"]))
        s = [f"**{name}{f' (main question {q})' if q else ''}: " + {"none": "no clear difference", "too few": "too few pulls to tell"}.get(w, f"the {win} holds more") + ".**"]
        if w in ("dart", "other"):
            s.append((f"What it means: in this soil the {win} pulls harder than the {lose} as long as the anchor may only slip a few centimetres." if first else
                      f"What it means: in this soil the {win} reaches the higher pull when there is room to drag the anchor up to 120 cm.")
                     + f" If both were equally good, luck alone would give a difference like this {luck(t['p'])}.")
            s.append("What it does not mean: that it stays so after 5 cm. Number 2 looks at that." if first else "What it does not mean: that it holds like that from the start, or that a rover can give away 120 cm of line for it. Number 1 looks at the start.")
            s.append(f"How much more: {f3(up * m['diff'])} N on average (95 % interval {ci(dict(ci=sorted(up * v for v in m['ci'])))} N)." if m else
                     "How much more is not known, because some pulls ended at the limit or never began." if n["top"] is not None or sum(n["zeros"]) else "")
        elif w == "none":
            s.append("What it means: " + ("every pull shares the same place, so there is nothing to compare." if t["best_p"] == 1 else f"the pulls do not settle it. If both were equally good, luck alone would give a difference like this {luck(t['p'])}."))
            s.append(f"What it does not mean: that both are equally good. With {n['n'][0]} and {n['n'][1]} tries only a big difference can be seen."
                     + (f" The dart minus the {other}: {f3(m['diff'])} N on average (95 % interval {ci(m)} N)." if m else "") + " Do not go on pulling until it looks clear. A new round on a new day is a new test.")
        else:
            s.append("What it means: nothing yet. With so few tries, or so many equal ones, even the clearest order could be luck.")
            s.append("What it does not mean: that both are equally good.")
        if sum(n["at_top"]):
            s.append(f"{n['at_top'][0]} pulls of the dart and {n['at_top'][1]} of the {other} share the top place: they reached {n['top']:.1f} N, where the lowest pull was stopped at the limit. Which of them would have held more is not known.")
        if n["zeros"][0]:
            s.append(f"{n['zeros'][0]} tries of the dart never gave a pull (never went in, or arms not down). They count as 0 and share the last place.")
        if not first and c["stopped_early"]:
            s.append(f"**Careful:** {c['stopped_early']} pulls of the {other} come from the old sheet and were stopped before 120 cm. A plough holds most after a long drag, so number 2 may be unfair to it.")
        o.append("- " + " ".join(filter(None, s)))
    tested = [n["test"]["exact"] for n in c["numbers"] if n.get("test")]
    o += [""]
    if tested:
        o.append(f"The test only looks at which pull is higher (Mann-Whitney, {'exact, every possible order counted' if all(tested) else 'normal curve, corrected for ties'}). A difference counts as clear when p is under {CLEAR}. "
                 "The result is for this soil on this day." + (" The plough is our own print. The result says nothing about the published plough that held 75 N in dry sand." if c["other"] == "plough" else ""))
    if not c["same_days"]:
        o.append("**Careful:** the two anchors were not pulled on the same days. Then the weather may make the difference.")
    if all(c["mass"]):
        o.append(f"Mass: dart {c['mass'][0]:.0f} g, {other} {c['mass'][1]:.0f} g." + (f" **They may differ by 5 g at most, so the comparison is not fair.**" if abs(c["mass"][1] - c["mass"][0]) > 5 and c["other"] != "scoop" else "") + (" The scoop is pulled as it is, not filled up to the mass of the dart." if c["other"] == "scoop" else ""))
    return o


SHAPE = dict(scoop="scoop", plough="plough", plate="plate", block="block", small="small scoop", flat="flat scoop")
SMALL_WORDS = dict(few="too few pulls", digs="digs in", weak="digs too little", slides="slides", held="held", passed="passed", failed="not passed", open="cannot be seen, this point may only be pulled to 3 kg")
DOOR = dict(dry="Too dry to say. Water one spot (one can, two evenings before) and try again", ask="no door yet: was the ground dry or moist? Write it down for the tries with 1 kg", yes="Door YES, read PLAN_YES", half="Door HALF, read PLAN_HALF", no="Door NO, read PLAN_NO", few="too few tries for a door", hand="no door: turned the wrong way it went in nearly as deep, so the hand did it and not the thread", check="the numbers do not fit together: in at 150 g, but never at 1 kg. Look at the list again")


def small_report(R):
    """The small tests at home and in the garden."""
    o = []
    for a in R["S1"]:
        o += [f"### S1 The kitchen table, {a['material']}", ""]
        o += table(["Piece", "Pulls", "Middle (g)", "Lowest to highest (g)", "Slid on top", "Own guess (g)", "Predicted (g)", "Verdict"],
                   [[SHAPE[s["shape"]] + (" with a screw" if s["extra"] == "screw" else ""), s["size"]["n"], f"{s['size']['median']:.0f}", f"{s['size']['min']:.0f} to {s['size']['max']:.0f}", s["slid"], "" if s["guess"] is None else f"{s['guess']:g}",
                     f"{s['want'][0]:.0f} ({s['want'][1]:.0f} to {s['want'][2]:.0f})" if s["want"] else "", SMALL_WORDS[s["verdict"]]] for s in a["shapes"]])
        if a["big_kg"] is not None:
            o.append(f"- By length cubed the big scoop would hold about {a['big_kg']:.1f} kg in loose dry sand. That is a sum, good to about half to double, not a measurement.")
        if a["plough_over"] is not None:
            o.append(f"- Plough against scoop: {a['plough_over']:.2f} times." + (" The rival's shape is better." if a["plough_over"] > SMALL["plough_over"] else ""))
        if a["cubed"] is not None:
            o.append(f"- Scoop against small scoop: {a['cubed']:.2f} times. Length cubed says 2.7.")
        o.append("")
    b = R["S2"]
    if b["lines"]:
        o += ["### S2 One drill, turned by hand", "", f"**{DOOR[b['door']]}.**" + ({"A": " Road A.", "B": " Road B.", "open": " Road A or B: the dug bed is not finished."}.get(b["road"], "")), ""]
        o += table(["Round", "Ground", "Push (g)", "Degrees", "Yes", "Under 1 cm", "Middle depth (mm)", "Own guess", "Predicted yes of 3"],
                   [["three tries" if q["part"] == "first" else "ten more", q["ground"] + (", wrong way" if q["turned"] == "wrong" else ""), f"{q['push']:.0f}", f"{q['lean']:.0f}", f"{q['yes']} of {q['n']}", q["no"], f"{q['deep']['median']:.0f}", "" if q["guess"] is None else f"{q['guess']:g}", f"{q['want'][0]} to {q['want'][1]}" if q["want"] else ""] for q in b["lines"]])
        o += [f"- Pulled where it stopped, {q['ground']}, {q['push']:.0f} g: {', '.join(f'{x:g}' for x in q['pull'])} kg on the scale. One drill, not the dart." for q in b["lines"] if q["pull"]]
        o += (["- " + b["more"]] if b["more"] else []) + [""]
    for a in R["S3"]:
        o += [f"### S3 Three small screws by hand, soil {a['soil_no']:.0f}, {SOIL[a['soil']]}, for a rover of {a['rover']} kg", "", f"Pressed with {a['push']:g} kg, all that this rover can give. It has to hold {a['mark']:g} kg.", ""]
        o += table(["Point", "Held it", "Pull (kg)", "Depth (cm)", "To the limit", "Snapped", "Own guess (kg)", "Verdict"],
                   [[q["tip"], f"{q['held']['k']} of {q['held']['n']}", f"{q['size']['min']:.1f} to {q['size']['max']:.1f}", f"{q['depth']['min']:.0f} to {q['depth']['max']:.0f}", q["limit"], q["snapped"], "" if q["guess"] is None else f"{q['guess']:g}", SMALL_WORDS[q["verdict"]]] for q in a["tips"]])
        o.append("- " + dict(few="Too few screws yet.", slide="Passed. Print the slide.", slide_long="Passed with the long point. Print the slide, and use the long point.", long="Not passed with the short point. The same with the long point.", stop="Not passed. Stop here.")[a["next"]])
        o.append("")
    return o


HOUR = dict(few="Not all twelve tries are there yet.", ten="Two of three held: ten more with that push.", go="8 of 10 or more held it: go on.", cannot="Under 8 of 10: a rover of that size cannot set this screw in this soil.", hole="8 of 10 or more with the hole: \"hole first\" is worth a drawing.",
            nohole="Under 8 of 10 with the hole: not worth a drawing.", drop="A rover of 3 kg cannot set this screw in this soil, and the hole does not help: drop the small screw, and this machine with it.",
            wheel="At 0.9 kg most pulls lie between 1.5 and 2.5 kg: do the wheel test first. With the hole it did not hold either: drop the small screw, and this machine with it.", mixed="The three pulls at 0.9 kg lie in three classes, the sheet has no rule for that. With the hole it did not hold: drop the small screw.")
DROPS = dict(few="Fewer than ten drops yet.", dead="Dead: it lands badly.", again="6 or 7 of 10: ten more, and 15 of all 20 must be a yes.", passed="Passed: it lands well.")
WHEELS = dict(few="Fewer than eight whole rounds yet.", over="Rounds with 650 g or more are not in the sum. Send the numbers.", low="Turning does not help much. We were wrong.", two="Turning wheels really help, as much as an anchor twice as strong. First rule of every rescue.", helps="Turning wheels really help.",
              more="Not shown. Do eight more rounds on another day.", open="Not shown. Either it helps little, or the pulls scatter too much.")


RIBS = dict(helps="They help this cart.", wrong="Not farther: we were wrong.", easy="Both come 8 cm or more: too easy. Let the cart drag a full half litre bottle and start again.", open="Farther in most pairs, not in all. The sheet has no rule for that.")
STARTS = dict(air30="A, from 30 cm", hand="B, set down by hand", coins="C, by hand with 8 g of coins", coins30="E, from 30 cm with 8 g of coins (does not decide the print)", air100="from 1 m (decides nothing)")
TIPS = dict(yes="Weight stops the tipping: the big one gets 120 g of coins, flat on top of the blade, half on each side of the arm.", no="Weight alone does not stop the tipping.")
BITES = dict(few="Not decided: the next line is not finished. It ends at 8 bites or at 3 misses.", strong="A strong yes: print the big one.", lies="It bites, it only does not land well. Print the big one.", weak="A weak yes: you may print the big one.", no="Do not print the big one.")


def winch_report(R):
    o = []
    for a in R["S5"]:
        o += [f"### S5 The first hour with the small screw, soil {a['soil_no']:.0f}, {SOIL[a['soil']]}", ""]
        o += table(["Push (kg), hole", "Tries", "Depth (cm)", "Own guess (cm)", "Predicted (cm)", "Pull (kg)", "To the stop of 3 kg"],
                   [[q["key"].replace("|no", "").replace("|yes", ", hole first"), len(q["x"]), f"{q['depth']['median']:.1f}", "" if q["guess"] is None else f"{q['guess']:g}", "" if q["want"] is None else f"{q['want']:g}", ", ".join(f"{v:.1f}" for v in q["x"]), q["limit"]] for q in a["lines"]])
        o += ["- " + HOUR[a["next"]], f"- Over 200 g to turn: {a['hard']}. Key stuck: {a['stuck']}. Line wound up: {a['wound']}.", ""]
    if R["S6"]["n"]:
        a = R["S6"]
        o += ["### S6 The small scoop, dropped from 1 m", "", f"- The nose came down first in {a['k']} of {a['n']}" + ("" if a["guess"] is None else f" (own guess {a['guess']:g} of 10, predicted 7 of 10)") + ". " + DROPS[a["verdict"]], ""]
    for a in R["S7"]:
        o += [f"### S7 The wheel test at the table, {a['material']}", ""]
        if a["verdict"] == "few":                                       # before the planned number nothing shows a tendency
            o += [f"- {a['rounds']} of {SMALL['wheel_n']} rounds, go on, the answer comes after round {SMALL['wheel_n']}.", ""]
            continue
        if a["used"]:
            o += [f"- Blocked was higher in {a['wins']} of {a['used']} rounds. Middle of blocked divided by turning: {a['middle']:.2f} (predicted 2.0, 1.2 to 3.5). Wheel share, turning: {a['share']:.2f}."]
        o += ["- " + WHEELS[a["verdict"]], ""]
    if R["S8"]["n"]:
        a = R["S8"]
        o += ["### S8 Ribs on the wheels", "", f"- {a['n']} of {SMALL['rib_n']} pairs, go on, the answer comes after pair {SMALL['rib_n']}." if a["verdict"] == "few" else f"- Ribs came farther in {a['wins']} of {a['n']} pairs. Middle: smooth {a['smooth']['size']['median']:.1f} cm (predicted 0 to 4), ribs {a['ribs']['size']['median']:.1f} cm (predicted 6 to 10). " + RIBS[a["verdict"]], ""]
    for a in R["S9"]:
        o += [f"### S9 Does the small scoop bite? {a['material']}", ""] + [f"- {STARTS[q['start']]}: {q['say']}" + ("" if q["guess"] is None else f" (own guess {q['guess']:g} of 10)") + "." for q in a["lines"]] + ["- " + BITES[a["next"]]] + (["- " + TIPS[a["tips"]]] if a["tips"] else []) + [""]
    for a in R["S4"]:
        o += [f"### S4 The hand winch and the stuck cart, soil {a['soil_no']:.0f}, {SOIL[a['soil']]}", ""]
        o += table(["Pull", "Tries", "Highest pull (kg)", "Came out, anchor slipped under 10 cm", "Own guess (kg)", "Predicted (kg)"],
                   [[q["kind"], q["size"]["n"], f"{q['size']['min']:.1f} to {q['size']['max']:.1f}", "" if q["kind"] in ("tied", "floor") else f"{q['good']['k']} of {q['good']['n']}", "" if q["guess"] is None else f"{q['guess']:g}", f"{q['want'][0]:g} ({q['want'][1]:g} to {q['want'][2]:g})" if q["want"] else ""] for q in a["kinds"]])
        o += ["- " + dict(cure="The hand pushes the cart. The other pulls do not count until that is cured.", few="Too few pulls with free wheels and the stick yet.", works="It works.", fails="It does not work.", open="Open: five more pulls with free wheels and the stick.")[a["verdict"]] + ("" if a["hand"] else " The line was not yet tied to the cart itself, so nobody knows whether the hand pushes it."), ""]
    return o


def report(R, rows, notes, made_up, figs):
    o = ["# Results of the garden tests", ""]
    if made_up:
        o += ["> **MADE UP DATA. NOT MEASURED.** These numbers were invented to try out the program. Never copy them into the report.", ""]
    o += [f"Made by `testkit/analyse.py` on {datetime.date.today().isoformat()}. Do not edit, run it again.", "", "## 1. What was read", ""]
    t = []
    for k in sorted(rows):
        if rows[k]:
            lo = [r for r in rows[k] if r["left_out"] == "yes"]
            t.append([k, len(rows[k]) - len(lo), len(lo), "; ".join(sorted({r.get("why_left_out") or "no reason given" for r in lo}))])
    o += table(["Test", "Tries used", "Left out by hand", "Why"], t) if t else ["Nothing yet. Put the CSV or JSON files into `testkit/data`.", ""]
    if notes:
        o += ["Look at these:", ""] + [f"- {n}" for n in notes] + [""]
    lo = [r for k in rows for r in rows[k] if r["left_out"] == "yes"]
    if lo:
        turned = changed_by_spoiled(R["ends"])
        seen = sum(r.get("spoiled_when") != "before" for r in lo)
        o += [f"**{len(lo)} spoiled tries, {seen} of them marked after the number was seen** (or nobody knows when). " + ("**These answers are OPEN, they change when the spoiled tries count too:**" if turned else "No answer changes when they count too."), ""]
        o += [f"- {k.replace('|', ', ')}: without them \"{R['ends']['without'][k]}\", with them \"{R['ends']['with'][k]}\"" for k in turned] + ([""] if turned else [])
    t114, filled = table_114(R)
    o += ["## 2. Table 11.4 of the report, filled", "", "Copy it over the empty one. Lines without a measurement stay empty.", ""] + t114
    o += ["A count has the Wilson 95 % interval, and the exact one in brackets. A pull that ended at the limit is an \"at least\" value. The report has no line for a dug bed, damp sand and hard lawn. They stand in section 4, T2.", "", "## 3. Table 11.5 of the report, filled", ""] + table_115(R)

    o += ["## 4. The sums behind it", ""]
    z = R["T0"]
    if z:
        o += ["### T0 The tools", ""]
        for w in ("kitchen", "luggage"):
            if w in z:
                a = z[w]
                f = a["fit"]
                o.append(f"- {w.capitalize()} scale: {a['n']} loads, wrong by {f3(1000 * a['worst_kg'])} g at most." + (f" It shows {f['b']:.3f} times the true mass {f['a']:+.3f} kg." if f else " Fewer than 4 loads, so no line.")
                         + (" Every pull below is corrected with this line." if a["used"] else " Not used for a correction."))
        for fps, a in z.get("phone", {}).items():
            o.append(f"- Phone set to {fps:g} pictures a second: the ball says {f3(a['mean'])} ({ci(a)}). Used: {a['use']:.0f}.")
        for it, a in z.get("mass", {}).items():
            o.append(f"- Mass, {it}: {f3(a['mean'], 4)} g (n = {a['n']})." + (f" The drawing says {MODEL['dart_g']:.0f} g." if it == "dart" else ""))
        o.append("")
    t = R["T8"]
    if t:
        o += ["### T8 The springs", ""]
        o += table(["Spring", "Stiffness (N/mm)", "First tension (N)", "Pull at full draw (N)", "Energy of a shot (J)", "Worst point off the line (N)", "Grown (mm)"],
                   [[s["spring"], f"{s['k']:.4f}", f"{s['f0']:.2f}", f"{s['full_n']:.1f}", f"{s['e']:.2f}", f"{s['worst_n']:.2f}", f"{s['grown_mm']:.1f}"] for s in t["springs"]])
        o.append(f"The model used {MODEL['k_n_mm']} N/mm and {MODEL['f0_n']:g} N. Two springs give {f3(t['two']['mean'])} J, the model said {t['model_two']:.1f} J ({100 * (t['two']['mean'] / t['model_two'] - 1):+.0f} %)."
                 + (" Only one spring was measured, so it was counted twice." if t["one_only"] else ""))
        o.append("With these springs the hand sum gives " + ", ".join(f"{v:.2f} m/s with {n}" for n, v in t["speeds"].items()) + " (rope on). "
                 "For the launcher's own model put `k_n_per_mm`, `F0_n` and `measured=True` into `base/spec/params.py`.")
        for s in t["springs"]:
            if s["grown_mm"] > 2:
                o.append(f"**Spring {s['spring']} got longer by {s['grown_mm']:.1f} mm. Do not use it.**")
            if s["full_n"] > 41:
                o.append(f"**Spring {s['spring']} pulls with {s['full_n']:.0f} N at full draw, over the 41 N of our own strength sum (thinnest wire, base/physics/FINDINGS.md). Draw it less.**")
        o.append("")
    if R["T7"]:
        o += ["### T7 The soil", "", "Jar in percent of the height, so by volume and only roughly.", ""]
        o += table(["Soil", "Day", "Sand / silt / clay (%)", "Name", "Water (%)", "Density wet / dry", "Rod (kPa)", "Thumb", "Ribbon (mm)"],
                   [[a["soil_no"], a["date"], f"{a['sand']:.0f} / {a['silt']:.0f} / {a['clay']:.0f}" if "sand" in a else "", a.get("texture", ""), f"{a['water']:.1f}" if "water" in a else "",
                     (f"{a['density']:.2f}" + (f" / {a['dry_density']:.2f}" if "dry_density" in a else "")) if "density" in a else "", f"{a['rod_kpa']['mean']:.0f} ({a['rod_kpa']['min']:.0f} to {a['rod_kpa']['max']:.0f})" if "rod_kpa" in a else "",
                     THUMB.get(a["thumb"], ""), f3(a["ribbon_mm"]) if a.get("ribbon_mm") is not None else ""] for a in R["T7"]])
        o += ["The rod number is the energy of the drop divided by the depth and by the area of the rod. It compares soils, it is not the stickiness of the model.", ""]
    if R["T9"]:
        o += ["### T9 The stick", "", "Turned into a stick 20 mm thick and 100 mm deep, so that days and sticks can be compared.", ""]
        o += table(["Soil", "Your stick", "Pulls", "Mean (N)", "SD (N)", "95 % of the mean (N)", "Smallest to largest (N)", "Predicted (N)", "Verdict", "The dart may hold (N)"],
                   [[f"{a['soil_no']:.0f} {SOIL[a['soil']]}", a["stick"], a["size"]["n"], ("at least " if any(a["held"]) else "") + f3(a["size"]["mean"]), "" if any(a["held"]) or a["size"]["sd"] is None else f3(a["size"]["sd"]), "" if any(a["held"]) else ci(a["size"]),
                     f"{f3(a['size']['min'])} to {f3(a['size']['max'])}", f"{a['want'][1]:.0f} to {a['want'][2]:.0f}" if "want" in a else "", a.get("verdict", "" if a["usable"] else "stick too thin, thick, short or long to compare"),
                     f"{f3(a['dart'][1])} to {f3(a['dart'][2])}" if "dart" in a else ""] for a in R["T9"]])
        o += [f"**Soil {a['soil_no']:.0f}, {SOIL[a['soil']]}: the soil here is not what the sums took. Do not trust their pull for this ground, trust T2.**" for a in R["T9"] if a.get("soil_wrong")] + ["The last column is wide because it is a quarter of the stick to one and a half times the stick. The stick compares soils and days. It does not predict the dart; only pulls with both in the same soil do.", ""]
    t = R["T1"]
    if t["hand"] or t["dart"]:
        o += ["### T1 The drills", ""]
        if t["hand"]:
            o += table(["Soil", "Lean (degrees)", "Push (g)", "Went in", "95 % interval", "Predicted share", "Fits?", "Seconds, middle", "Depth, mean (mm)"],
                       [[f"{a['soil_no']:.0f} {SOIL[a['soil']]}", f"{a['lean']:.0f}", f"{a['push']:.0f}", cnt(a["went"]), pct(a["went"]["wilson"]), pct(a["want"]) if a["want"] else "", share_fits(a["went"], a["want"]) if a["want"] else "",
                         f3(a["s"]["median"]) if a["s"] else "", f3(a["depth"]["mean"]) if a["depth"] else ""] for a in t["hand"]])
        if t["dart"]:
            o += table(["Soil", "Rope", "Went in", "95 % interval", "Predicted share", "Fits?", "Seconds, middle", "Depth, mean (mm)"],
                       [[SOIL[a["soil"]], a["how"], cnt(a["went"]), pct(a["went"]["wilson"]), pct(a["want"]) if a["want"] else "", share_fits(a["went"], a["want"]) if a["want"] else "", f3(a["s"]["median"]) if a["s"] else "", f3(a["depth"]["mean"]) if a["depth"] else ""] for a in t["dart"]])
        if any(a["want"] for a in t["hand"] + t["dart"]):
            o += ["The predicted shares are words turned into numbers: hardly 0 to 50 %, about half 30 to 70 %, most 50 to 100 %, yes 80 to 100 %, no 0 to 10 %. No number means no prediction.", ""]
        for kind, p in t.get("slack_or_gentle", {}).items():
            o.append(f"{SOIL[kind].capitalize()}, slack rope against gentle pull: {'p < 0.001' if p < 0.001 else f'p = {p:.3f}'} (Fisher). " + ("The gentle pull makes a real difference." if p < 0.05 else "Not enough to say that they differ."))
        o.append("")
    t = R["T2"]
    if t["groups"]:
        o += ["### T2 The pull", "", "Number 1 is the highest pull before the anchor had moved 5 cm (P5 in the paper). Number 2 is the highest pull until it had moved 120 cm, came out or reached the limit (P120).", ""]
        def pull_row(g, z, name, first):
            who = [f"{g['soil_no']:.0f} {SOIL[g['soil']]}", ANCHOR[g["anchor"]], g["leg"], f"{g['rope']}, {g['deg']:.0f} degrees", g["n"]] if first else [""] * 5
            h = any(z["held"])
            sums = [("at least " if h else "") + f3(z["size"]["mean"]), "" if h else f3(z["size"]["sd"]), "" if h else ci(z["size"]), f3(z["size"]["min"]), cnt(z["at_limit"])] if z["x"] else [""] * 5
            return who + [name] + sums + ([cnt(g["fail"]), pct(g["fail"]["wilson"])] if first else ["", ""])
        body = []
        for g in t["groups"]:
            body.append(pull_row(g, g, "" if not g["x"] else "1, before 5 cm" if g["two"] else "one number (old sheet)" if g["number"] == 1 else "2, the whole pull", True))
            if g["two"] and g["x"]:
                body.append(pull_row(g, g["whole"], "2, up to 120 cm", False))
        o += table(["Soil", "Anchor", "Leg", "Rope", "Pulls", "Number", "Mean (N)", "SD (N)", "95 % of the mean (N)", "Smallest (N)", "Held to the limit", "Failures", "95 % interval of the failures"], body)
        if any(g["one_number"] for g in t["groups"]):
            o += [f"{sum(g['one_number'] for g in t['groups'])} pulls have one number only. They come from the old sheet. It counts as number 2, and as number 1 too when the anchor never moved more than 5 cm.", ""]
        m = [g for g in t["groups"] if g.get("want")]
        if m:
            o += ["**Measured against predicted.** The range was worked out and fixed before the first pull. It is held against number 1, or against the one number of the old sheet.", ""]
            o += table(["Soil", "Rope, leg", "Best estimate (N)", "Predicted range (N)", "Predicted from the stick (N)", "Measured mean (N)", "Smallest to largest (N)", "Pulls inside the range", "Verdict"],
                       [[f"{g['soil_no']:.0f} {SOIL[g['soil']]}", f"{g['rope']}, leg {g['leg']}", f3(g["want"]["best"], 2) if g["want"]["best"] else "none", f"{g['want']['low']:.0f} to {g['want']['high']:.0f}",
                         f"{f3(g['want']['from_stick'][1])} to {f3(g['want']['from_stick'][2])}" if "from_stick" in g["want"] else "", ("at least " if any(g["held"]) else "") + f3(g["size"]["mean"]), f"all over {f3(g['size']['min'])}" if all(g["held"]) else f"{f3(g['size']['min'])} to {'over ' if any(g['held']) else ''}{f3(g['size']['max'])}",
                         inside_words(g), g["want"]["verdict"]] for g in m])
        for g in t["groups"]:
            who = f"Soil {g['soil_no']:.0f}, {SOIL[g['soil']]}, {'the dart' if g['anchor'] == 'dart' else ANCHOR[g['anchor']]}{', leg off' if g['leg'] == 'off' else ''}, {g['rope']}{', number 1' if g['two'] else ''}"
            s = []
            if g.get("tolerance"):
                s.append(f"With 95 % certainty 90 % of all pulls in this soil hold {g['tolerance']:.1f} N (logarithms of the pulls taken as normal).")
            if g.get("weibull"):
                w = g["weibull"]
                s.append(f"Weibull fit: shape {w['shape']:.1f}, scale {w['scale']:.1f} N. 90 % hold {w['b10']:.1f} N; the lower 95 % bound of that is {w['b10_low']:.1f} N.")
            if g["x"] and len(g["x"]) >= 5:
                s.append(f"Without any formula: at least {100 * g['share_above_min']:.0f} % of all pulls are over the smallest one ({f3(g['size']['min'])} N), with 95 % certainty.")
            if g["x"] and len(g["x"]) < 5:
                s.append("Too few pulls for a lower bound.")
            m = g.get("want")
            if m:
                if m["reach"] is not None:
                    s.append(f"{sum(g['held'])} of {len(g['x'])} pulls ended at the limit of {m['reach']:.0f} N." + (f" The best estimate is {m['best']:.0f} N." if m["best"] else "") + " What the ground holds above the limit is not known.")
                if m["wrong"]:
                    s.append("**This was named before the first pull as the result that proves the sums wrong for this soil.** Correct the sums, then test again with new pulls.")
            if g["anchor"] == "dart" and g["nose"]["n"]:
                s.append(f"The nose came up first in {cnt(g['nose'])} pulls. The sums expect that nearly always" + (", so their picture of how it lets go is wrong." if g["nose"]["wilson"][1] < 0.5 else "."))
            if g["short"]:
                s.append(f"In {g['short']} of {g['n']} tries the arms did not come down to their stops. They count as failures.")
            if s:
                o.append(f"- **{who}.** " + " ".join(s))
        for c in t["compare"]:
            o += compare_words(c)
        if t["compare"]:
            o += ["", "**Two main questions were chosen before the first pull, both about number 2, the highest pull of the whole film.** Question 1: settled moist soil, dart against plough. Question 2, added on 24 December 2026: loose dry sand, dart against plough and dart against scoop. Both are reported, whatever comes out. Everything else is a side result. In 20 such comparisons luck alone makes about one look clear.", ""]
            have = {(c["soil"], c["rope"], c["other"], n["number"]) for c in t["compare"] for n in c["numbers"] if n.get("test")}
            o += [f"**Main question {q} has no answer yet:** {SOIL[k[0]]}, dart against {ANCHOR[k[2]]}." for k, q in MAIN.items() if k not in have] + [""]
        if t["winch"]:
            o += ["**Limit for the winch** (80 % of the lowest pull, number 1 where it is known, never over 40 N for the first pulls): " + "; ".join(f"soil {w['soil_no']:.0f}, {SOIL[w['soil']]}: {w['n']:.0f} N" + ("" if w["pulls"] >= 10 else f" (only {w['pulls']} pulls, do more)") for w in t["winch"]) + "."]
        o.append("")
    for g in R["T3"]:
        o += [f"### T3 Turning upright, {'laid down by hand' if g['how'] == 'placed' else 'after real shots'}", ""]
        o += table(["Start position", "Upright", "95 % interval"], [[k, cnt(v), pct(v["wilson"])] for k, v in g["pos"].items()] + [["all", cnt(g["upright"]), pct(g["upright"]["wilson"])]])
        s = g["s"]
        o.append((f"Time: middle {f3(s['median'])} s, longest {f3(s['max'])} s. The simulation said {MODEL['right_s'][0]} s and {MODEL['right_s'][1]} s. " if s else "")
                 + (f"Drilled in afterwards: {cnt(g['anchored'])}." if g["anchored"]["n"] else ""))
        if g["how"] == "placed":
            o.append("These were laid down by hand. They do not replace the 30 real landings of the report.")
        o.append("")
    if R["T6"]:
        t = R["T6"]
        o += ["### T6 The winch", ""]
        if "lift" in t:
            o.append("- By hand: " + ", ".join(f"{a['kg']:g} kg {cnt(a['ok'])}" for a in t["lift"]) + ".")
        if "speed" in t:
            f = t["speed"]["fit"]
            o.append(f"- Speed: {f3(t['speed']['size']['min'])} to {f3(t['speed']['size']['max'])} cm/s" + (f", {f['b']:+.2f} cm/s for each kg more" if f else "") + f". The model says {MODEL['winch_cm_s'][0]} to {MODEL['winch_cm_s'][1]} cm/s without a load.")
        if "pull" in t:
            p = t["pull"]
            o.append(f"- Current: {p['k']:.1f} N per ampere with a full drum ({ci(p)}), offset kept at {MODEL['winch_off_n']} N. The model guessed {MODEL['winch_n_a']}. The points lie {p['sd']:.1f} N round the line, {p['worst']:.1f} N at worst."
                     f" Send to the launcher: `{{\"id\":8,\"cmd\":\"set\",\"key\":\"k_n_per_a\",\"val\":{p['k']:.1f}}}`")
            if p["screen"]:
                o.append(f"- The screen showed {p['screen']['mean']:+.1f} N more than the scale on average ({p['screen']['min']:+.1f} to {p['screen']['max']:+.1f} N).")
        o.append("")
    if R["T5"]["groups"] or R["T5"]["bad"]:
        o += ["### T5 The speed", ""]
        o += table(["Springs", "Rope", "What", "Shots", "Mean (m/s)", "SD", "95 % interval", "Model (m/s)", "Energy in flight (J)"],
                   [[g["springs"], g["rope"], g["body"], g["size"]["n"], f"{g['size']['mean']:.2f}", f3(g["size"]["sd"]), ci(g["size"]), f"{g['model']:.2f}", f"{g['energy_j']:.2f}"] for g in R["T5"]["groups"]])
        o.append("The model has the rope on. Without a rope a little more speed is right.")
        o += [f"- {b}: pictures not in rising order, not used." for b in R["T5"]["bad"]] + [""]
    if R["T4"]:
        o += ["### T4 The distance", "", f"Counted from under the main shaft, as the model does: {100 * MODEL['deck_edge_m']:.0f} cm were added to your number from the edge of the deck.", ""]
        o += table(["Springs", "Rope", "What", "Shots", "Mean (m)", "SD along (cm)", "Mean to the side (cm)", "SD to the side (cm)", "Half of the shots within", "Model (m)", "No air, no rope, model speed (m)", "No air, no rope, your speed (m)"],
                   [[g["springs"], g["rope"], g["body"], g["size"]["n"], f"{g['size']['mean']:.2f}", f3(100 * g["size"]["sd"]) if g["size"]["sd"] is not None else "", f"{100 * g['side']['mean']:+.0f}", f3(100 * g["side"]["sd"]) if g["side"]["sd"] is not None else "",
                     f"{100 * g['half_in_m']:.0f} cm of the middle", f"{g['model']:.1f}", f"{g['free_model_m']:.2f}", f"{g['free_own_m']:.2f}" if "free_own_m" in g else ""] for g in R["T4"]])
        for g in R["T4"]:
            if "lost" in g:
                o.append(f"- {g['springs']} spring{'s' if g['springs'] > 1 else ''}, rope {g['rope']}: the real distance is {100 * g['lost']:.0f} % shorter than the same speed would give without air and rope.")
            if g["damage"]["k"]:
                o.append(f"- **{g['springs']} spring{'s' if g['springs'] > 1 else ''}: something cracked or came loose in {cnt(g['damage'])} shots.**")
        o.append("")
    o += small_report(R) + winch_report(R)
    if figs:
        o += ["## 5. Figures", ""] + [f"![{n}]({n})" for n in figs] + [""]
    o += ["## 6. What this does not show", "", "- Other soils, other weather, slopes, roots and stones.", "- Anything in table 11.4 that is still empty.",
          "- If the same data were used to change a model, they cannot test that model any more. Take new data for that.", ""]
    return "\n".join(o), filled


# ================================================================================================ figures
def figures(R, out, made_up):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    plt.rcParams.update({"font.family": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11, "axes.titlelocation": "left",
                         "axes.axisbelow": True, "figure.dpi": 100, "svg.hashsalt": "grappstar"})
    import logging
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    done = []

    def save(fig, name):
        if made_up:
            fig.suptitle("MADE UP DATA, NOT MEASURED", fontsize=10, weight="bold")
        fig.savefig(os.path.join(out, name), dpi=160)
        plt.close(fig)
        done.append(name)

    def rows_of_dots(ax, labels, xs, held=None, model=None, jitter=0.16, band=None):
        """One line for each group: every try as a dot, the mean with its 95 % interval below it."""
        rng = np.random.default_rng(0)
        n = len(labels)
        for i, x in enumerate(xs):
            y0, x = n - 1 - i, np.asarray(x, float)
            h = np.asarray(held[i], bool) if held else np.zeros(len(x), bool)
            y = y0 + 0.12 + rng.uniform(-jitter, jitter, len(x)) * (len(x) > 1)
            ax.plot(x[~h], y[~h], "o", ms=5.5, mfc="black", mec="white", mew=0.6)
            ax.plot(x[h], y[h], ">", ms=6.5, mfc="white", mec="black", mew=1.1)
            s = size(x)
            if s and s["ci"] and not h.any():
                ax.plot(s["ci"], [y0 - 0.24] * 2, "-", lw=1.6, color="0.35")
                ax.plot([s["mean"]] * 2, [y0 - 0.32, y0 - 0.16], "-", lw=2.4, color="0.0")
            if band and band[i]:
                ax.fill_betweenx([y0 - 0.42, y0 + 0.42], band[i][0], band[i][1], color="0.88", lw=0, zorder=0)
            if model and model[i]:
                ax.plot([model[i]] * 2, [y0 - 0.36, y0 + 0.36], "--", lw=1.4, color="0.0")
        ax.set_yticks(range(n - 1, -1, -1), labels)
        ax.set_ylim(-0.6, n - 0.4)
        ax.grid(axis="x", color="0.9")
        ax.tick_params(axis="y", length=0)

    key = "dot: one try.  bar: mean and its 95 % interval.  dashed: the model."
    bands = "dot: one try.  bar: mean and its 95 % interval.\ngrey: predicted range.  dashed: best estimate before the test."
    if R["T9"]:
        fig, ax = plt.subplots(figsize=(7.4, 1.7 + 0.72 * len(R["T9"])), layout="constrained")
        rows_of_dots(ax, [f"{SOIL[a['soil']]} ({a['soil_no']:.0f})\n{a['date']}" for a in R["T9"]], [a["x"] for a in R["T9"]], [a["held"] for a in R["T9"]], [a["want"][0] if "want" in a else None for a in R["T9"]],
                     band=[a["want"][1:] if "want" in a else None for a in R["T9"]])
        ax.set_xlim(0, None)
        ax.set_xlabel("pull at the ground, for a stick 20 mm thick and 100 mm deep (N)\n" + bands + ("\narrow: held to the limit, so at least this much." if any(any(a["held"]) for a in R["T9"]) else ""))
        ax.set_title("How strong is the soil?")
        save(fig, "T9_stick.png")
    gs = [g for g in R["T2"]["groups"] if g["x"]]
    if gs:
        lines = []                                                     # (group, its numbers, words): one line for each of the two numbers
        for g in gs:
            lines += [(g, g, ", before 5 cm" if g["two"] else "")] + ([(g, g["whole"], ", up to 120 cm")] if g["two"] else [])
        fig, ax = plt.subplots(figsize=(7.4, 1.5 + 0.72 * len(lines)), layout="constrained")
        rows_of_dots(ax, [f"{SOIL[g['soil']]} ({g['soil_no']:.0f}), {g['rope']}\n{ANCHOR[g['anchor']]}{', leg off' if g['leg'] == 'off' else ''}{w}" for g, _, w in lines], [z["x"] for _, z, _ in lines], [z["held"] for _, z, _ in lines],
                     [(z.get("want") or {}).get("best") for _, z, _ in lines], band=[(z["want"]["low"], z["want"]["high"]) if z.get("want") else None for _, z, _ in lines])
        ax.set_xlim(0, None)
        ax.set_xlabel("pull along the rope (N)\n" + bands + ("\narrow: held to the limit, so at least this much." if any(any(g["held"]) for g in gs) else ""))
        ax.set_title("How hard can you pull, before 5 cm and up to 120 cm?")
        save(fig, "T2_pull.png")
    if R["T5"]["groups"]:
        g5 = R["T5"]["groups"]
        fig, ax = plt.subplots(figsize=(7.4, 1.5 + 0.72 * len(g5)), layout="constrained")
        rows_of_dots(ax, [f"{g['springs']} spring{'s' if g['springs'] > 1 else ''}, {g['body']}\n{'rope on' if g['rope'] == 'yes' else 'no rope'}" for g in g5], [g["x"] for g in g5], None, [g["model"] for g in g5])
        ax.set_xlabel("speed at the end of the rail (m/s)\n" + key[:-1] + " with the rope on.")
        ax.set_title("How fast does it leave?")
        save(fig, "T5_speed.png")
    if R["T4"]:
        n = len(R["T4"])
        fig, axs = plt.subplots(n, 1, figsize=(7.4, 0.7 + 2.5 * n), squeeze=False, layout="constrained")
        for ax, g in zip(axs[:, 0], R["T4"]):
            x, y = np.array(g["xy"]).T
            ax.plot(x, y, "o", ms=6, mfc="black", mec="white", mew=0.6)
            ax.plot([x.mean()], [y.mean()], "+", ms=14, mew=1.8, color="black")
            ax.axhline(0, color="0.6", lw=0.8)
            ax.axvline(g["model"], ls="--", lw=1.4, color="black")
            ax.set_xlim(0, max(x.max(), g["model"]) * 1.12)
            w = max(0.3, 1.4 * np.abs(y).max())
            ax.set_ylim(w, -w)                                         # seen from above: right is below when the shot goes to the right
            ax.set_ylabel("left (-), right (+) (m)")
            ax.grid(color="0.93")
            ax.set_title(f"{g['springs']} spring{'s' if g['springs'] > 1 else ''}, {g['body']}, {'rope on' if g['rope'] == 'yes' else 'no rope'}: seen from above, launcher on the left")
        axs[-1, 0].set_xlabel("distance from under the main shaft (m)\ndot: one shot.  cross: the middle.  dashed: the model.")
        save(fig, "T4_distance.png")
    t = R["T8"]
    if t:
        fig, ax = plt.subplots(figsize=(7.4, 4.4), layout="constrained")
        full = MODEL["pre_mm"] + MODEL["stroke_mm"]
        xx = np.array([0, full])
        ax.plot(xx, MODEL["f0_n"] + MODEL["k_n_mm"] * xx, "--", color="black", lw=1.4, label="data sheet, used in the model")
        for s, mk, sh in zip(t["springs"], "osD^vP<>*", ("0.0", "0.4", "0.65") * 3):
            ax.plot(xx, s["f0"] + s["k"] * xx, "-", color=sh, lw=1.2)
            ax.plot(s["x"], s["y"], mk, ms=6, mfc=sh, mec="white", mew=0.6, label=f"spring {s['spring']}: {s['k']:.3f} N/mm, first tension {s['f0']:.1f} N")
        for x, w in ((MODEL["pre_mm"], "at rest in\nthe launcher"), (full, "fully drawn")):
            ax.axvline(x, color="0.75", lw=0.9)
            ax.text(x - 3, 0.5, w, ha="right", va="bottom", fontsize=9)
        ax.set_xlim(-28, full + 6)
        ax.set_ylim(0, None)
        ax.set_xlabel("stretch (mm)")
        ax.set_ylabel("force (N)")
        ax.legend(frameon=False, loc=(0.42, 0.1))
        ax.set_title("How stiff are the springs?")
        save(fig, "T8_springs.png")
    p = R["T6"].get("pull")
    if p:
        fig, ax = plt.subplots(figsize=(7.4, 4.2), layout="constrained")
        x, y = np.array(p["x"]), np.array(p["y"])
        xx = np.array([0, x.max() * 1.05])
        ax.plot(x, y, "o", ms=6, mfc="black", mec="white", mew=0.6, label="one pull")
        ax.plot(xx, p["k"] * xx + MODEL["winch_off_n"], "-", lw=1.6, color="black", label=f"best line: {p['k']:.1f} N per ampere")
        ax.plot(xx, MODEL["winch_n_a"] * xx + MODEL["winch_off_n"], "--", lw=1.4, color="black", label=f"the model: {MODEL['winch_n_a']} N per ampere")
        ax.set_xlim(0, None)
        ax.set_ylim(0, None)
        ax.set_xlabel("motor current above the loose rope, as if the drum were full (A)")
        ax.set_ylabel("pull on the scale (N)")
        ax.legend(frameon=False, loc="upper left")
        ax.grid(color="0.93")
        ax.set_title("What does the motor's current say about the pull?")
        save(fig, "T6_winch.png")
    names = dict(belly="belly", lean="leaning left", left="left side", right="right side", back="back", back_slope="back, nose down")
    for g in R["T3"]:
        if g["points"]:
            pos = [k for k in names if k in g["pos"]]
            fig, ax = plt.subplots(figsize=(7.4, 1.4 + 0.6 * len(pos)), layout="constrained")
            rows_of_dots(ax, [f"{names[k]}\n{cnt(g['pos'][k])} upright" for k in pos], [[s for a, s in g["points"] if a == k] for k in pos])
            ax.set_xlim(0, None)
            ax.set_xlabel("seconds until upright\ndot: one try that worked.  bar: mean and its 95 % interval.")
            ax.set_title("Turning upright, " + ("laid down by hand" if g["how"] == "placed" else "after real shots"))
            save(fig, f"T3_{g['how']}.png")
    d = [(f"{SOIL[a['soil']]}\none drill, {a['push']:.0f} g, {a['lean']:.0f} degrees", a["went"], a["want"]) for a in R["T1"]["hand"]] + [(f"{SOIL[a['soil']]}\nwhole dart, {a['how']}", a["went"], a["want"]) for a in R["T1"]["dart"]]
    if d:
        fig, ax = plt.subplots(figsize=(7.4, 1.3 + 0.52 * len(d)), layout="constrained")
        for i, (_, c, want) in enumerate(d):
            y = len(d) - 1 - i
            if want:
                ax.fill_betweenx([y - 0.38, y + 0.38], 100 * want[0], 100 * want[1], color="0.88", lw=0, zorder=0)
            ax.plot([100 * v for v in c["wilson"]], [y, y], "-", lw=1.6, color="0.35")
            ax.plot(100 * c["k"] / c["n"], y, "o", ms=8, mfc="black", mec="white", clip_on=False)
            ax.text(103, y, cnt(c), va="center")
        ax.set_yticks(range(len(d) - 1, -1, -1), [a for a, _, _ in d], fontsize=9)
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.6, len(d) - 0.4)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="0.9")
        ax.set_xlabel("went in (%)\nbar: where the true rate lies with 95 % certainty.  grey: predicted.")
        ax.set_title("Do the drills bite?")
        save(fig, "T1_bite.png")
    return sorted(done)


def conclude(R):
    """The answers of a day, one word each: {what: answer}. Compared with and without the spoiled tries. The same names as in enter_sums.js."""
    o, n = {}, lambda x: f"{x:.0f}"
    side = lambda v: "limit" if "limit" in v else "in" if v.startswith(("inside", "fits")) else "out" if v.startswith("outside") else "unclear" if v else ""
    for a in R["S1"]:
        for s in a["shapes"]:
            o[f"S1|{a['material']}|{s['shape']}|{s['extra']}"] = s["verdict"]
    if R["S2"]["lines"]:
        o["S2|door"] = (R["S2"]["door"] + " " + R["S2"]["road"]).strip()
    for a in R["S3"]:
        o[f"S3|{n(a['soil_no'])}|{a['soil']}|{a['rover']}|next"] = a["next"]
    for a in R["S5"]:
        o[f"S5|{n(a['soil_no'])}|{a['soil']}|next"] = "few" if a["next"] == "ten" else a["next"]
    if R["S6"]["n"]:
        o["S6|drops"] = R["S6"]["verdict"]
    for a in R["S7"]:
        o[f"S7|{a['material']}|wheels"] = a["verdict"]
    if R["S8"]["n"]:
        o["S8|ribs"] = R["S8"]["verdict"]
    for a in R["S9"]:
        o[f"S9|{a['material']}|bites"] = a["next"]
    for a in R["S4"]:
        o[f"S4|{n(a['soil_no'])}|{a['soil']}|works"] = a["verdict"]
    for a in R["T9"]:
        o[f"T9|{n(a['soil_no'])}|{a['soil']}|stick"] = side(a.get("verdict", ""))
    for g in R["T2"]["groups"]:
        if g["rope"] == "low rope" and g.get("want") and g["leg"] == "on":
            o[f"T2|{n(g['soil_no'])}|{g['soil']}|dart"] = side(g["want"]["verdict"])
    for c in R["T2"]["compare"]:
        if c["rope"] == "low rope":
            o[f"T2|{n(c['soil_no'])}|{c['soil']}|{c['other']}"] = {"too few": "few"}.get(c["numbers"][1].get("winner"), c["numbers"][1].get("winner")) or "few"
    for part in ("hand", "dart"):
        for a in R["T1"][part]:
            if a["want"]:
                o[f"T1|{part}|" + (f"{n(a['soil_no'])}|{a['soil']}|{n(a['lean'])} {n(a['push'])}" if part == "hand" else f"{a['soil']}|{a['how']}")] = side(share_fits(a["went"], a["want"]))
    return o


def changed_by_spoiled(ends):
    """Answers that turn round when the spoiled tries are counted too. "few" is no answer yet, so it can not turn round."""
    a, b = ends["without"], ends["with"]
    return [k for k in a if a[k] not in ("few", "") and b.get(k, "") not in ("few", "", a[k])]


def analyse(folder):
    rows, notes, made_up = read_all(folder)
    R = all_sums(rows)
    every = {t: [dict(q, left_out="no") for q in rs if not q.get("incomplete")] for t, rs in rows.items()}
    R["ends"] = {"without": conclude(R), "with": conclude(all_sums(every))}
    return R, rows, notes, made_up


def all_sums(rows):
    t0 = do_t0(rows["T0"])
    t5, t9 = do_t5(rows["T5"], t0), do_t9(rows["T9"], t0)
    R = dict(T0=t0, T1=do_t1(rows["T1"]), T2=do_t2(rows["T2"], t0, t9), T3=do_t3(rows["T3"]), T4=do_t4(rows["T4"], t5), T5=t5, T6=do_t6(rows["T6"], t0), T7=do_t7(rows["T7"]), T8=do_t8(rows["T8"]), T9=t9,
             S1=do_s1(rows["S1"]), S2=do_s2(rows["S2"]), S3=do_s3(rows["S3"], t0), S4=do_s4(rows["S4"], t0),
             S5=do_s5(rows["S5"], t0), S6=do_s6(rows["S6"]), S7=do_s7(rows["S7"]), S8=do_s8(rows["S8"]), S9=do_s9(rows["S9"]))
    return R


def main(argv=None):
    ap = argparse.ArgumentParser(description="sums for the garden tests")
    ap.add_argument("--data", default=os.path.join(HERE, "data"))
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args(argv)
    R, rows, notes, made_up = analyse(a.data)
    if made_up and os.path.abspath(a.out) == os.path.join(HERE, "results"):
        sys.exit("The data are marked MADE UP. They do not go into testkit/results. Choose another folder with --out.")
    os.makedirs(a.out, exist_ok=True)
    figs = [] if a.no_figures else figures(R, a.out, made_up)
    text, filled = report(R, rows, notes, made_up, figs)
    open(os.path.join(a.out, "RESULTS.md"), "w", encoding="utf-8").write(text)
    json.dump(dict(made_up=made_up, notes=notes, results=R), open(os.path.join(a.out, "results.json"), "w", encoding="utf-8"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v))
    used = sum(len(use(v)) for v in rows.values())
    print(f"{used} tries used, {sum(map(len, rows.values())) - used} left out by hand, {len(notes)} notes. Lines filled in table 11.4: {', '.join(filled) or 'none'}.")
    if figs is None:
        print("No figures: matplotlib is missing. kedge/.venv/bin/python has it.")
    print("Written: " + os.path.join(a.out, "RESULTS.md"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
