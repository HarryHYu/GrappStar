"""Two slips swapped in the garden, and rain between the two mornings: what do they do to the verdict?   python3 swap_and_rain.py > swap_and_rain.txt   (some minutes, fixed seeds)
INVENTED gardens with a known truth, through the real program (from_phone.decide()). Nothing was measured.
A swap: in one round the slips of two pieces are the wrong way round, so their two kilos stand under the wrong names. The same garden is worked out with and without it.
Rain: cohesion of six loamy Danish plough soils at three amounts of water, undisturbed samples, S 2176 (1991), Appendix 12, https://dcapub.au.dk/pub/S_beretning_2176_1991.pdf . 30 hPa of suction = very wet, water still running down; 100 = drained, about field capacity; 300 = moist, drier. Friction shows no clear trend there. The pull comes from the same sums as our guesses (anchor_tests/predict.py), only with the cohesion changed by these factors."""
import copy, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../next_version/anchor_tests")]
import whole_way as W
F = W.F; COH = dict(Borris=(25.3, 44.5, 68.9), Tystofte=(18.9, 34.9, 59.1), Aarslev=(32.1, 56.6, 98.6), Roskilde=(44.4, 62.3, 92.9), Ronhave=(33.7, 58.2, 76.9), Silstrup=(33.4, 77.3, 43.9))          # kPa at 30, 100, 300 hPa
def verdict(P):
    good = lambda v: [p for p in v if p["end"] in ("out", "limit")]; F.TWO[0] = 7; one = [p for p in P if p["round"] <= 12]; Q, kind, *_ = F.decide(good(one), one)
    if kind == "muddle": Q, kind, *_ = F.decide(good(P), P)
    return Q, kind
def garden(r, st, sm, sd, day2=(1., 1., 1.), read=1.):
    """20 rounds, clean. day2: what the second and third morning do to thick stick, screw, middle stick. read: a reader who sees the piece reads the screw so many times too high"""
    T = {"thick stick": 5 * sm / st, "long screw": 5 * sm, "middle stick": 5.}; P = []
    for n in [*range(1, 13), *range(41, 49)]:
        for j, (p, k) in enumerate(T.items()): kg = k * math.exp(sd * r.standard_normal()) * (day2[j] if n > 6 else 1) * (read if j == 1 else 1); P.append(dict(soil="settled soil", round=n, piece=p, kg=min(kg, 15.), end="limit" if kg >= 15 else "out", note="", typed=None))
    return P
def swapped(r, P, n):
    P = copy.deepcopy(P)
    for rnd in r.choice(np.arange(1, 13), n, replace=False): q = [p for p in P if p["round"] == rnd]; i, j = r.choice(3, 2, replace=False); (q[i]["kg"], q[i]["end"]), (q[j]["kg"], q[j]["end"]) = (q[j]["kg"], q[j]["end"]), (q[i]["kg"], q[i]["end"])
    return P
def swaps(st, sm, sd, n, N=2000, seed=3):
    """of 100 gardens: the verdict is another one with n swaps, a false sentence without, a false sentence with"""
    r = np.random.default_rng(seed); o = np.zeros(3)
    for _ in range(N): P = garden(r, st, sm, sd); (Q, k), (Q2, k2) = verdict(P), verdict(swapped(r, P, n)); o += k != k2, W.false(Q, st, sm), W.false(Q2, st, sm)
    return 100 * o / N
def pulls(factor, n=60, method="hansen"):
    """middle pull (kg) of thick stick, screw, middle stick in settled soil when the cohesion is so many times as big. method hansen: the screw holds with its whole width; core: only with its core"""
    import predict as A; S = [(c * factor, p, g) for c, p, g in A.ST.soils("loam_settled", n)]; o = []
    for q in ("thick_stick", "middle_stick"): f = A.Q.outline(q); L = A.Q.UP[q]["deep"] / 1e3; o.append(float(np.median([A.balance(L, lambda z: 2e-3 * f(z * 1e3), s, method, 24)[0] for s in S])) / 9.81)
    return o
def share(st, sm, sd, day2, N=2000, seed=4, read=1.):
    """of 100 gardens: a false sentence, not decided"""
    r = np.random.default_rng(seed); o = np.zeros(2)
    for _ in range(N): Q, k = verdict(garden(r, st, sm, sd, day2, read)); o += W.false(Q, st, sm), k in ("stop", "muddle")
    return 100 * o / N
if __name__ == "__main__":
    print("INVENTED GARDENS, nothing was measured. Of 100 gardens, 2000 for each line.\n\n1. SLIPS SWAPPED IN THE GARDEN, one pull scatters by 28 %\n" + f"{'truth (screw / thick, screw / middle)':50s} swapped rounds   verdict changes   false without   false with")
    for name, st, sm in W.TRUTH:
        for n in (1, 2, 3): v = swaps(st, sm, .28, n); print(f"{name + f' ({st:.2f}, {sm:.2f})':50s} {n:8d} {v[0]:18.0f} {v[1]:15.1f} {v[2]:12.1f}", flush=True)
    print("\n2. IF THE READER SEES OR HEARS THE PIECE and reads the screw a little too high (that is what the slip numbers are for). Screw = thick stick, 28 %")
    for b in (1., 1.05, 1.1, 1.2): v = share(1., 1.21, .28, (1, 1, 1), read=b); print(f"   {100 * (b - 1):3.0f} % too high: false {v[0]:.1f}")
    print("\n3. RAIN. Cohesion very wet / drained: " + ", ".join(f"{k} {a / b:.2f}" for k, (a, b, c) in COH.items())); wet = [a / b for a, b, c in COH.values()]; dry = [c / b for a, b, c in COH.values()]; print("   moist, drier / drained: " + ", ".join(f"{k} {c / b:.2f}" for k, (a, b, c) in COH.items()))
    for m in ("hansen", "broms"):
        base = pulls(1., method=m); print(f"   Method {m}: drained thick stick {base[0]:.1f} kg, middle stick {base[1]:.1f} kg, one through the other {base[0] / base[1]:.3f}")
        for t, f in (("very wet, lowest", min(wet)), ("very wet, middle", float(np.median(wet))), ("very wet, highest", max(wet)), ("moist, drier, middle", float(np.median(dry)))): v = pulls(f, method=m); print(f"      {t:22s} cohesion x {f:.2f}: thick x {v[0] / base[0]:.2f}, middle x {v[1] / base[1]:.2f}, one through the other {v[0] / v[1]:.3f}")
    print("\n   What rain does to the verdict, scatter 28 %: day two weaker for all three alike, and also when the wet hits the sticks and the screw differently")
    for name, st, sm in (W.TRUTH[2], W.TRUTH[3], W.TRUTH[4]):
        for t, d in (("no rain", (1, 1, 1)), ("all x 0.7", (.7, .7, .7)), ("all x 0.5", (.5, .5, .5)), ("sticks x 0.7, screw x 0.65", (.7, .65, .7)), ("sticks x 0.7, screw x 0.6", (.7, .6, .7))): v = share(st, sm, .28, d); print(f"   {name:32s} {t:28s} false {v[0]:4.1f}   not decided {v[1]:.0f}", flush=True)
