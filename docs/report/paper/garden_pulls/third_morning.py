"""Twelve rounds ended "not decided". What are the odds that the eight rounds of a third morning decide?   python3 third_morning.py > third_morning.txt   (about 20 seconds, fixed seed)
A garden is drawn: the whole width counts, half way, or only the core counts, each in one of three. One pull scatters by 20, 28 or 40 %. Only gardens that step 1 left undecided are counted.
"right" = the answer that fits the garden (half way: yes, no and between all count as wrong or half right, so they are shown apart)."""
import math
import numpy as np
import two_steps as TS
TRUTH = (("whole width counts", TS.THICK, 0), ("half way", TS.THICK ** .5, None), ("only the core counts", 1., 1)); SCATTER = (.20, .28, .40); TRIES = 60000
def gardens(screw, sd, seed):
    """for undecided gardens: how near step 1 came (0 = not at all, 1 = at the mark), the scatter it saw, the answer of step 2 (0 yes, 1 no, 2 between, 3 not decided)"""
    r = np.random.default_rng(seed); x = r.standard_normal((TRIES, TS.N2, 3)) * sd + np.log([TS.THICK, screw, 1.]); D = x[:, :, 1:2] - x[:, :, [0, 2]]
    def look(n): d = D[:, :n]; m = d.mean(1); w = TS.t_mark(n) * d.std(1, ddof=1) / n ** .5; less, more = -m[:, 0] / w[:, 0], m[:, 1] / w[:, 1]; return np.where((less > 1) & (more > 1), 2, np.where(more > 1, 0, np.where(less > 1, 1, 3))), np.maximum(less, more)
    a, near = look(TS.N1); b, _ = look(TS.N2); s = x[:, :TS.N1].std(1, ddof=1); s = np.sqrt((s ** 2).mean(1)); k = a == 3; return near[k], s[k], b[k], 100 * float(k.mean())
def odds():
    """{(truth, scatter): (chance that the third morning decides, chance that it decides right, share that needs it)}"""
    o = {}
    for i, (n, q, good) in enumerate(TRUTH):
        for j, sd in enumerate(SCATTER): near, s, b, need = gardens(q, sd, 100 + 10 * i + j); o[n, sd] = (100 * float((b != 3).mean()), None if good is None else 100 * float((b == good).mean()), need)
    return o
BINS = ((-9, .25), (.25, .5), (.5, .75), (.75, 1.)); SEEN = ((0, .24), (.24, .34), (.34, 9))
def table(key="near"):
    """all gardens in one pot: chance of a decision, by how near step 1 came or by the scatter it saw"""
    G = [gardens(q, sd, 100 + 10 * i + j) for i, (_, q, _) in enumerate(TRUTH) for j, sd in enumerate(SCATTER)]; near, s, b = (np.concatenate([g[k] for g in G]) for k in range(3)); v, B = (near, BINS) if key == "near" else (s, SEEN); return [(lo, hi, 100 * float(((v >= lo) & (v < hi)).mean()), 100 * float((b[(v >= lo) & (v < hi)] != 3).mean())) for lo, hi in B]
if __name__ == "__main__":
    print("Undecided after 12 rounds. Of 100 such gardens, 8 more rounds"); print(f"{'':28s}decide   decide right   (gardens of 100 that get here)")
    for (n, sd), (d, g, need) in odds().items(): print(f"{n:22s}{100*sd:3.0f} % {d:6.0f}   {'  -' if g is None else f'{g:3.0f}'}            {need:.0f}")
    print("\nHow near did step 1 come? 1 = the range just touches 1. Share of the undecided gardens | the third morning decides"); [print(f"   {max(lo, 0):.2f} to {hi:.2f}: {a:3.0f} | {d:.0f}") for lo, hi, a, d in table()]
    T = table(); low, up = T[:2], T[2:]; w = lambda v: sum(a for *_, a, _ in v); c = lambda v: sum(a * d for *_, a, d in v) / w(v); print(f"   under half way: {w(low):.0f} | {c(low):.0f}\n   half way or more: {w(up):.0f} | {c(up):.0f}   of all decisions of a third morning {100 * w(up) * c(up) / (w(up) * c(up) + w(low) * c(low)):.0f} of 100 lie here")
    print("Scatter of one pull seen in step 1. Share | decides"); [print(f"   {100*lo:.0f} to {min(100*hi, 99):.0f} %: {a:3.0f} | {d:.0f}") for lo, hi, a, d in table("scatter")]
    print("\nWhat the third morning buys without a decision: the ratio is known to a factor of (12 / 20 rounds)"); [print(f"   scatter {100*sd:.0f} %: {math.exp(TS.t_mark(12)*sd*2**.5/12**.5):.2f} / {math.exp(TS.t_mark(20)*sd*2**.5/20**.5):.2f}") for sd in SCATTER]
