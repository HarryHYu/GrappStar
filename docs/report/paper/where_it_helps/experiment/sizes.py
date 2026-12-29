"""How many tries? The experiment played thousands of times in the computer. SIMULATED.  python sizes.py -> sizes.txt"""
import os; from common import *
def play(need, n, r, spread=.3, day=.1, flat=False):
    """one experiment, n tries for each case: dict case -> (pulls, freed?). flat: a world in which the height does not matter (nothing tips)"""
    e = {}; k = math.exp(day*r.standard_normal())
    for h, w in CASES:
        N = need[w == "taped"]*k*np.exp(spread*r.standard_normal(n)); T = np.full(n, 99.) if flat else tips(h)*np.exp(spread*r.standard_normal(n)); e[h, w] = np.minimum(N, T), N <= T
    return e


def judge(e, r):
    lo, hi = e["low", "turning"], e["high", "turning"]; return verdict_height(int(lo[1].sum()), len(lo[1]), int(hi[1].sum()), len(hi[1])), verdict_wheels(lo[0], e["low", "taped"][0], r, 1-min(lo[1].mean(), e["low", "taped"][1].mean()))


if __name__ == "__main__":
    r = np.random.default_rng(3); X = 1500; o = ["SIMULATED. The car: 2 kg, axles 22 cm apart. Every single try spreads by 30 %, the need and the tipping pull each, the whole day by 10 %. TURNING = the wheels roll freely, no motor.", "", "Tipping pull as a share of the weight: "+", ".join(f"{h} line ({100*HEIGHTS[h]*BASE:.0f} cm) {tips(h):.2f}" for h in HEIGHTS), "", "Comes free (does not tip), of 100 tries:"+"".join(f"{h+' '+w:>16s}" for h, w in CASES)]
    for s, need in NEED.items(): e = play(need, 40000, r, day=0); o.append(f"  {s:44s}"+"".join(f"{100*e[c][1].mean():12.0f}    " for c in CASES))
    o.append("\nCHANCE THAT THE EXPERIMENT SAYS 'holds', in %: height of the line / turning against taped wheels"); N = (4, 5, 6, 8, 10, 12, 15, 20); o.append(f"  {'tries for each case':44s}"+"".join(f"{n:>11d}" for n in N))
    for s, need in NEED.items():
        row = []
        for n in N: v = [judge(play(need, n, r), r) for _ in range(X)]; row.append(f"{100*np.mean([a == 'holds' for a, _ in v]):4.0f} /{100*np.mean([b == 'holds' for _, b in v]):4.0f}")
        o.append(f"  {s:44s}"+"".join(f"{q:>11s}" for q in row))
    o.append("\nIF THE PAPER IS WRONG (nothing ever tips; wheels make no difference): says 'WRONG' / wrongly says 'holds', in %"); no = []; nw = []
    for n in N:
        v = [judge(play((1., 1.), n, r, flat=True), r) for _ in range(X)]; no.append(f"{100*np.mean([a == 'WRONG' for a, _ in v]):4.0f} /{100*np.mean([a == 'holds' for a, _ in v]):4.0f}"); nw.append(f"{100*np.mean([b == 'WRONG' for _, b in v]):4.0f} /{100*np.mean([b == 'holds' for _, b in v]):4.0f}")
    o += [f"  {'height does not matter':44s}"+"".join(f"{q:>11s}" for q in no), f"  {'turning the wheels does not matter':44s}"+"".join(f"{q:>11s}" for q in nw), "\nIF THE PAPER IS RIGHT, how often would we call it wrong, in %"]
    for s, need in NEED.items():
        row = []
        for n in N: v = [judge(play(need, n, r), r) for _ in range(X)]; row.append(f"{100*np.mean([a == 'WRONG' for a, _ in v]):4.1f} /{100*np.mean([b == 'WRONG' for _, b in v]):4.1f}")
        o.append(f"  {s:44s}"+"".join(f"{q:>11s}" for q in row))
    o.append("\nTHE SAME CAR WITH SLOW MOTORS that help (as in the paper): chance to say 'holds', in %")
    for s, need in DRIVEN.items(): o.append(f"  {s:44s}"+"".join(f"{q:>11s}" for q in [f"{100*np.mean([a == 'holds' for a, _ in v]):4.0f} /{100*np.mean([b == 'holds' for _, b in v]):4.0f}" for v in ([judge(play(need, n, r), r) for _ in range(X)] for n in N)]))
    open(os.path.dirname(os.path.abspath(__file__))+"/sizes.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
