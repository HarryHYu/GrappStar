"""Is the dry run for the helper's push worth it? The door "turned + push under 2.5 kg", imagined mornings. CALCULATED from guesses, nothing measured.   python push_needed.py > push_needed.txt
Truth: whole pull 1.7 kg (0.7 to 4.2 in 8 of 10), helper's push 0.7 (0.3 to 1.1). The middle of six pulls scatters 12 %. The dry run: the scale steps 0.1 kg, every reading is a few % off, middle of three. The factor 4 of the formula is really "1.5 to 5.5"."""
import random, math, statistics as st
N = 60000; HOW = ("left out", "0.7 for all", "formula", "half way")
def run(noise=.05, fmid=3.5, fsd=1.4, pmid=.7, psd=.31, seed=1):
    R = random.Random(seed); w = {k: [0, 0] for k in HOW}; r1 = lambda x: round(x, 1)
    for _ in range(N):
        p = max(0., R.gauss(pmid, psd)); tot = 1.7 * math.exp(R.gauss(0, .70)); f = min(5.5, max(1.5, R.gauss(fmid, fsd))); D = 1.5 * math.exp(R.gauss(0, .2)); S = D * (1 + p / f)
        m = max(0., (tot - p) * math.exp(R.gauss(0, .12))); rd = lambda x: st.median(r1(x * R.gauss(1, noise)) for _ in range(3)); d, s = rd(D), rd(S); own = max(0., 4 * (s - d) / d)
        for k, a in zip(HOW, (0, .7, own, (own + .7) / 2)):
            if (m + a < 2.5) != (tot < 2.5): w[k][tot < 2.5] += 1
    return {k: (100 * (a + b) / N, 100 * a / N, 100 * b / N) for k, (a, b) in w.items()}
if __name__ == "__main__":
    print("wrong answers of 100 (says possible though not / says none though possible)\n" + " " * 44 + "".join(f"{k:>22s}" for k in HOW))
    for n, k in (("as we guess", {}), ("scale read better, 2 %", dict(noise=.02)), ("scale read worse, 8 %", dict(noise=.08)), ("the factor is really 4, 3 to 5", dict(fmid=4, fsd=.6)), ("the same, and read better", dict(fmid=4, fsd=.6, noise=.02)), ("the factor is really 2.5", dict(fmid=2.5, fsd=.6)),
                 ("helpers differ twice as much", dict(psd=.6)), ("helpers push 1.3 instead of 0.7", dict(pmid=1.3)), ("helpers push 1.3, factor 4, read better", dict(pmid=1.3, fmid=4, fsd=.6, noise=.02)), ("helpers push 0.3", dict(pmid=.3, psd=.2))):
        o = run(**k); print(f"{n:44s}" + "".join(f"{a:9.1f} ({b:4.1f}/{c:4.1f})" for a, b, c in o.values()))
