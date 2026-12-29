"""Second, independent calculation of the planned sand experiment (model only; nothing was measured).
Height question: exact (day factor by Gauss-Hermite, then binomial sums over all a, b).
Wheel question: simulated experiments; permutation test by full enumeration up to 10 per group,
otherwise by fresh random re-labellings. Writes second_program.csv and second_program_free.csv."""
import csv, itertools, math, os, time
import numpy as np

AXLE, BEHIND, RADIUS, DAY = 0.22, 0.11, 0.046, 0.10
HEIGHT = dict(low=0.23, middle=0.8, high=1.8)
WORLDS = dict(set1=(0.67, 1.49), set2=(1.57, 3.22), set3=(1.00, 1.49), paper_wrong=(1.0, 1.0))
PLANS = {'A': (15, 15, 10, .3), 'B': (8, 8, 10, .3), **{f'n{k}': (k, k, k, .3) for k in (4, 5, 6, 8, 10, 12)},
         'B50': (8, 8, 10, .5)}                      # low+turning, low+taped, high+turning, sd per try
EQUAL_CHANCE = dict(acc05=0.95, acc10=0.90, acc20=0.80)   # height only: low and high equally often free
CASE_EFFECT = dict(case_effect='paper_wrong', case_effect_set1='set1', case_effect_set2='set2', case_effect_set3='set3')
CASE_SD, LEAST_SD = 0.15, 0.03                       # factor on N of one whole case; floor for sd of the logs
Z = 1.959963984540054
EXPERIMENTS, RELABELLINGS, BLOCK = 20000, 10000, 250
NODES, WEIGHTS = np.polynomial.hermite_e.hermegauss(60)
WEIGHTS = WEIGHTS / WEIGHTS.sum()


def tip_median(line, world):
    return math.inf if world == 'paper_wrong' else BEHIND / (HEIGHT[line] * AXLE - 0.4 * RADIUS)

def free_given_day(line, taped, world, sd):
    """P(N <= T) at every node of the day factor: ln N - ln T is normal with sd*sqrt(2)."""
    gap = math.log(tip_median(line, world)) - math.log(WORLDS[world][taped]) - DAY * NODES
    return np.array([0.5 * math.erfc(-g / (2 * sd)) for g in gap])

def fisher(a, n, b, m):
    """One-sided p: a or more of the a+b free tries in the first group."""
    k = a + b
    return sum(math.comb(n, i) * math.comb(m, k - i) for i in range(a, min(n, k) + 1)) / math.comb(n + m, k)

def wilson(a, n):
    p, q = a / n, Z * Z / n
    half = Z * math.sqrt(p * (1 - p) / n + q / (4 * n))
    return (p + q / 2 - half) / (1 + q), (p + q / 2 + half) / (1 + q)

def newcombe(a, n, b, m):
    (l1, u1), (l2, u2), p, r = wilson(a, n), wilson(b, m), a / n, b / m
    return p - r - math.hypot(p - l1, u2 - r), p - r + math.hypot(u1 - p, r - l2)

def height_verdict(a, n, b, m):
    return 0 if fisher(a, n, b, m) <= 0.025 else 1 if newcombe(a, n, b, m)[1] < 0.35 else 2

def height(n, m, p, r, w):
    """Exact P(holds, WRONG, open); p, r = free shares per day node, w = node weights."""
    pa = np.array([math.comb(n, a) * p**a * (1 - p)**(n - a) for a in range(n + 1)])
    pb = np.array([math.comb(m, b) * r**b * (1 - r)**(m - b) for b in range(m + 1)])
    joint, out = np.einsum('ad,bd,d->ab', pa, pb, w), np.zeros(3)
    for a, b in np.ndindex(joint.shape):
        out[height_verdict(a, n, b, m)] += joint[a, b]
    return out

def t_table():
    """Two-sided 95 % t values on a grid of degrees of freedom (Simpson integration, bisection)."""
    grid = np.linspace(2, 30, 281)
    weight = np.ones(2001)
    weight[1:-1:2], weight[2:-1:2] = 4, 2
    def inside(t, f):
        x = np.linspace(0, t, 2001)
        c = math.exp(math.lgamma((f + 1) / 2) - math.lgamma(f / 2)) / math.sqrt(f * math.pi)
        return 2 * c * (weight * (1 + x * x / f) ** (-(f + 1) / 2)).sum() * t / 6000
    values = []
    for f in grid:
        lo, hi = 1.9, 4.5
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inside(mid, f) < 0.95 else (lo, mid)
        values.append(lo)
    return grid, np.array(values)

T_GRID, T_VALUES = t_table()

def welch_top(x, y):
    """Upper end of the two-sided 95 % Welch interval of mean(y) - mean(x), sd at least LEAST_SD."""
    n, m = x.shape[1], y.shape[1]
    u, v = (np.maximum(g.var(1, ddof=1), LEAST_SD**2) / g.shape[1] for g in (x, y))
    dof = (u + v)**2 / (u * u / (n - 1) + v * v / (m - 1))
    return y.mean(1) - x.mean(1) + np.interp(dof, T_GRID, T_VALUES) * np.sqrt(u + v)

def pulls(rng, size, medians, tip, sd, case_sd=0):
    """Log measured pulls and tipped flags for groups [(median, n), ...] with one shared day factor."""
    day = DAY * rng.standard_normal((size, 1))
    res = []
    for med, n in medians:
        need = math.log(med) + day + sd * rng.standard_normal((size, n))
        if case_sd:
            need += case_sd * rng.standard_normal((size, 1))
        limit = math.log(tip) + sd * rng.standard_normal((size, n))
        res.append((np.minimum(need, limit), need > limit))
    return res

def perm_p(rng, x, y):
    """p per row (y higher). With fixed group sizes the difference of means rises with the sum of y."""
    n, m = x.shape[1], y.shape[1]
    both = np.hstack([y, x]).astype(np.float32)
    both -= both.mean(1, keepdims=True)
    seen = both[:, :m].sum(1, keepdims=True) - 1e-5
    if n + m <= 20:
        picks = np.array(list(itertools.combinations(range(n + m), m)))
        mask = np.zeros((len(picks), n + m), np.float32)
        np.put_along_axis(mask, picks, 1, 1)
        return np.concatenate([(both[i:i + BLOCK] @ mask.T >= seen[i:i + BLOCK]).mean(1)
                               for i in range(0, len(both), BLOCK)])
    p = []
    for i in range(0, len(both), BLOCK):
        order = rng.random((RELABELLINGS, n + m), np.float32).argpartition(m - 1, 1)[:, :m]
        mask = np.zeros((RELABELLINGS, n + m), np.float32)
        np.put_along_axis(mask, order, 1, 1)
        p.append((1 + (both[i:i + BLOCK] @ mask.T >= seen[i:i + BLOCK]).sum(1)) / (1 + RELABELLINGS))
    return np.concatenate(p)

def wheels(rng, n, m, med, tip, sd, case_sd=0, size=EXPERIMENTS):
    (x, tx), (y, ty) = pulls(rng, size, [(med[0], n), (med[1], m)], tip, sd, case_sd)
    holds = perm_p(rng, x, y) <= 0.025
    few_tipped = (5 * tx.sum(1) <= n) & (5 * ty.sum(1) <= m)
    wrong = ~holds & (welch_top(x, y) < math.log(1.5)) & few_tipped
    return np.array([holds.mean(), wrong.mean(), 1 - holds.mean() - wrong.mean()])

def check():
    assert math.isclose(fisher(3, 4, 1, 4), 17 / 70) and math.isclose(fisher(4, 4, 0, 4), 1 / 70)
    w = Z * Z / (8 + Z * Z)                          # by hand: Wilson 8/8 = (1-w, 1), 0/8 = (0, w)
    assert np.allclose(newcombe(8, 8, 0, 8), (1 - math.sqrt(2) * w, 1))
    assert np.allclose(newcombe(8, 8, 8, 8), (-w, w))
    assert np.allclose(newcombe(56, 70, 48, 80), (0.0524, 0.3339), atol=6e-5)   # Newcombe 1998, method 10
    p = perm_p(None, np.array([[1., 2, 3], [1, 2, 4]]), np.array([[4., 5, 6], [3, 5, 6]]))
    assert np.allclose(p, (1 / 20, 2 / 20))          # by hand: best, second best of the 20 splits

    for f, t in ((2, 4.302653), (6, 2.446912), (14, 2.144787), (28, 2.048407)):   # printed t tables
        assert abs(np.interp(f, T_GRID, T_VALUES) - t) < 1e-5
    flat = np.zeros((1, 8))                          # zero spread: sd 0.03 each, 14 degrees of freedom
    assert np.allclose(welch_top(flat, flat), 2.144787 * 0.03 / 2, atol=1e-6)

def main():
    check()
    start, here, rows = time.time(), os.path.dirname(os.path.abspath(__file__)), []
    def add(plan, world, question, result):
        rows.append([plan, world, question] + [f'{abs(100 * v):.1f}' for v in result])
        print(*rows[-1], flush=True)
    for i, (plan, (n, taped, m, sd)) in enumerate(PLANS.items()):
        for j, (world, med) in enumerate(WORLDS.items()):
            add(plan, world, 'height', height(n, m, free_given_day('low', 0, world, sd),
                                              free_given_day('high', 0, world, sd), WEIGHTS))
            add(plan, world, 'wheels', wheels(np.random.default_rng([2024, i, j]), n, taped, med,
                                              tip_median('low', world), sd))
        if plan in ('A', 'B'):
            for world, p in EQUAL_CHANCE.items():
                add(plan, world, 'height', height(n, m, np.array([p]), np.array([p]), np.ones(1)))
            for j, (world, base) in enumerate(CASE_EFFECT.items()):
                add(plan, world, 'wheels', wheels(np.random.default_rng([2025, i, j]), n, taped, WORLDS[base],
                                                  tip_median('low', base), sd, CASE_SD))
    free = [[world, f'{line}_{("turning", "taped")[t]}', f'{100 * WEIGHTS @ free_given_day(line, t, world, .3):.1f}']
            for world in WORLDS for line, t in (('low', 0), ('low', 1), ('middle', 0), ('high', 0))]
    for name, head, body in (('second_program.csv', 'plan,world,question,holds,wrong,open', rows),
                             ('second_program_free.csv', 'world,case,free', free)):
        with open(os.path.join(here, name), 'w', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows([head.split(',')] + body)
    print(f'{time.time() - start:.0f} s')

if __name__ == '__main__':
    main()
