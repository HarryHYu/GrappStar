"""The other small tests: how often does the hand (or the scale, or the helper) alone change the answer?   python others.py > others.txt     CALCULATED, all hands GUESSED (written beside each)
Each imagined student is compared with a perfect hand on the same spots of the same garden."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H, p)) for p in ("../set_before/machine", "../soil_hardness")]; sys.dont_write_bytecode = True
import numpy as np, math, statistics as st, holds, model as mo
from multiprocessing import Pool
N = 4000; per = lambda f: f"{100 * np.mean(f):3.0f}"
def nail():
    """old limits of page 6 (at 60 mm: 0.5 and 1 kg on the 8 mm rod) and the new ones (at 30 mm: under 1 kg, 1 to 3, over 3; nail: a quarter)"""
    print("NAIL, page 6. Kitchen scale and board together weigh 0.4 to 0.9 kg (guess). Verdict from the middle of 10 spots.")
    print("Hand: reads 8 % off for good, 12 % from spot to spot, presses a bit askew 5 %, tape ring early or late 5 %. Rubbing 10 to 40 % of the push, measured at 3 spots, 15 % off. Spots differ 30 %.")
    for z, tag, L8 in ((.06, "OLD limits, 60 mm", (.5, 1.)), (.03, "NEW limits, 30 mm", (1., 3.))):
        for d, L in ((8, L8), (4, tuple(x / 4 for x in L8))):
            for g in ("settled loam", "dug bed"):
                for cup in (False, True):
                    r = np.random.default_rng(3); T, F = [], []; say = lambda x: "goes in" if x < L[0] else "between" if x < L[1] else "no"
                    for so, _ in mo.soils(g, rng_q=mo.BOOKS[g], N=800, seed=9):
                        own, share, b = r.uniform(.4, .9), r.uniform(.1, .4), r.normal(0, .08); m = b + abs(r.normal(0, .05)); net = float(mo.q_at(so, z)) / 1e6 * np.exp(r.normal(0, .3, 10)) * math.pi * d * d / 4 / 9.81; tot = net / (1 - share)
                        read = tot * np.exp(m + r.normal(0, .12, 10)) * (1 + r.normal(0, .05, 10)); read = np.minimum(read, 4.5 + own) if cup else np.clip(read, own, 4.5 + own); t = say(np.median(net)); T.append(t); F.append(say(np.median(read) * (1 - share * math.exp(r.normal(0, .15)))) != t)
                    T, F = np.array(T), np.array(F); print(f"  {tag}, {d} mm, {g:12s} {'with the cup when it sinks by itself' if cup else 'as on the page':37s}: another answer {per(F)} of 100 | " + ", ".join(f"truth '{k}' {np.sum(T == k)}, of these wrong {np.sum(F[T == k])}" for k in ("goes in", "between", "no")))
P = (.3, .45, .6, .75, .9, 1.1, 1.3, 1.5, 1.9, 2.4)
def grid(a): return [x[4] for x in holds.go(("settled loam", 68, a[0] * 9.81, .5, 0, .3, a[1]))[1]]
def screw(p):
    T = np.array(p.map(grid, [(q, w) for w in (0, 1) for q in P], chunksize=1)).reshape(2, len(P), -1) / 9.81
    print("\nSMALL SCREW, first hour. Door: 2 of 3 at 0.9 kg hold 2.5 kg, or 2 of 3 at 0.6 kg hold 1.8 = go on; else most pulls at 0.9 between 1.5 and 2.5 = wheel test first; else no. Settled garden soil, 480 gardens x 8 students")
    def door(h6, h9): return "go on" if (h9 >= 2.5).sum() >= 2 or (h6 >= 1.8).sum() >= 2 else "wheels first" if (h9 >= 1.5).sum() >= 2 else "no"
    for n, bias, tr, up, jerk in (("as guessed: push 12 % off for good, 8 % each try, 10 % too hard at its hardest moment, pull read 8 % off or jerked", .12, .08, .10, .08), ("does not learn the push again: 25 % off for good", .25, .12, .15, .08), ("jerks the scale: 20 % too high", .12, .08, .10, .2), ("careful, half of it", .06, .04, .05, .04), ("RULE: a water bottle on the key presses (4 % off, 4 % each try, 3 % at the hardest moment), pull as guessed", .04, .04, .03, .08), ("the bottle, and the pull read well (3 %)", .04, .04, .03, .03)):
        r = np.random.default_rng(4); f = []; v = {}; up_ = []
        for w in (0, 1):
            for k in range(T.shape[2]):
                for _ in range(8):
                    sp, s2 = np.exp(r.normal(0, .2, (2, 3))), np.exp(r.normal(0, .15, (2, 3))); H_ = lambda q, l, b: np.interp(q * b / sp[l], P, T[w, :, k]) * sp[l] * s2[l]; t = door(H_(.6, 0, 1), H_(.9, 1, 1)); e = r.normal(0, bias)
                    x = [np.exp(e + r.normal(0, tr, 3)) * (1 + up) for _ in "ab"]; j = 1 + abs(r.normal(0, jerk, (2, 3))); a = door(H_(.6, 0, x[0]) * j[0], H_(.9, 1, x[1]) * j[1]); f.append(a != t); v[t] = v.get(t, 0) + 1; up_.append(a == "go on" != t)
        print(f"  {n:118s}: another door {per(f)} of 100, wrongly go on {per(up_)}   (perfect hand: " + ", ".join(f"{k} {100 * c // len(f)}" for k, c in sorted(v.items())) + ")")
def sand():
    print("\nTURNED WHEELS, sand morning: T + the helper's push, under 2.1 possible, over 2.9 none. Truth 1.7 kg (0.7 to 4.2), six pulls. Same pulls, once with the helper's true push, once with the page's number. Pushes and pulls guessed as in ../which_ground/turned_decides.py")
    for n, psd, slow, two in (("helper as guessed there: pushes 0.7 kg (0.3 to 1.1); turns 10 cm of rim, 20 % more or less", .31, .2, 0), ("turns always exactly 10 cm", .31, 0, 0), ("turns 40 % more or less", .31, .4, 0), ("same turning, pushes twice as unevenly", .62, .2, 0), ("RULE: half of the six pulls with a second scale on the cross stick's cord, reads the push 0.15 kg off", .31, .2, 1)):
        r = np.random.default_rng(5); f = []; worst = []; sure = []; far = []
        for _ in range(N):
            T = 1.7 * math.exp(r.normal(0, .7)); p = max(0, r.normal(.7, psd)); F = min(5.5, max(1.5, r.normal(3.5, 1.4))); D = 1.5 * math.exp(r.normal(0, .2)); S = D * (1 + p / F); q = lambda x: st.median(round(x * r.normal(1, .05), 1) for _ in "abc"); d, s = q(D), q(S); own = (max(0, 4 * (s - d) / d) + .7) / 2; noise = np.exp(r.normal(0, .235, 6))
            slip = 1 - 4 / (10 * math.exp(r.normal(0, slow))); pulls = max(0, T - p) * noise; say = lambda x: "possible" if x < 2.1 else "too close" if x <= 2.9 else "none"
            t = say(np.median(pulls) + p); a = say(np.median(np.round(np.maximum(0, pulls - 5 * .22 * (slip - .6)), 1)) + (max(0, p + r.normal(0, .15)) if two else own)); f.append(a != t); worst.append({a, t} == {"possible", "none"}); sure.append(a != t and a != "too close"); x = np.median(np.round(np.maximum(0, pulls - 5 * .22 * (slip - .6)), 1)) + own; b = "possible" if x < 1.8 else "none" if x > 3.2 else "too close"; far.append((b != t and b != "too close", b != "too close"))
        print(f"  {n:100s}: another answer {per(f)} of 100, straight from possible to none or back {100 * np.mean(worst):.1f}, a sure answer that is wrong {100 * np.mean(sure):.1f}; with 0.3 kg more room on both sides {100 * np.mean([q[0] for q in far]):.1f}, and a sure answer at all in {100 * np.mean([q[1] for q in far]):.0f}")
def slip():
    print("\nBROOMSTICK, slip live: under 30 % ROLLS, from 70 % STUCK, over the last two turns. Free way really 0 to 8 % slip, held really 100. Hand: 12 degrees off at each quarter turn, up to a quarter turn late at one end, string creeps 0 to 5 %")
    r = np.random.default_rng(6); e = lambda: (r.normal(0, 12) - r.normal(0, 12) + r.uniform(-90, 90) * (r.random() < .3)) / 720; free = [1 - (1 - r.uniform(0, .08)) * (1 + e()) * (1 - r.uniform(0, .05)) >= .3 for _ in range(N)]; held = [1 - 0 * (1 + e()) < .7 for _ in range(N)]
    print(f"  another word: free way {100 * np.mean(free):.1f}, held {100 * np.mean(held):.1f} of 100")
def drops():
    print("\nFIRST DROPS of the black dart: hole under 5 mm = bed too hard, dig again. Hole 10 mm (6 to 17) from 0.5 m, grows with the height to the power 0.6. Hand: height 5 cm off, hangs 5 degrees askew, hole read 1.5 mm off, one of 3 drops counts by its middle")
    r = np.random.default_rng(7); f = []
    for _ in range(N): h = 10 * math.exp(r.normal(0, .4)); sp = np.exp(r.normal(0, .15, 3)); t = np.median(h * sp) < 5; a = np.median(h * sp * (np.maximum(.3, .5 + r.normal(0, .05, 3)) / .5) ** .6 * np.cos(np.radians(r.normal(0, 5, 3))) + r.normal(0, 1.5, 3)) < 5; f.append(a != t)
    print(f"  another answer {per(f)} of 100")
if __name__ == "__main__":
    nail()
    with Pool(4) as p: screw(p)
    sand(); slip(); drops()
