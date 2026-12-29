"""Which cheap measurement narrows the forecast for one drill most? A drawing game with 40,000 imagined spots. CALCULATED, and the spreads marked GUESS are guesses.
Truth of a spot: ground (four, equally likely), strength rank inside the ground (0 weak, 1 strong), hold from method (b) at 50 mm. The error of the method itself is NOT in here."""
import numpy as np, json
rng = np.random.default_rng(3); N = 40000
def b_values(L=50):
    R = json.load(open("one_b.json")); return [R[f"{g}|{L}"] for g in ("dry sand", "damp sand", "dug bed", "settled garden soil")]
MED = (.24, .37, .40, 1.05)                    # MPa, "hardness, books, middle", docs/next_version/soil_hardness/HARDNESS.md
SPREAD, LINK, ERR = .55, .6, .15               # GUESS: spread of hardness inside a ground (ln), how far hard also means strong, reading error of the stick (testkit/push_test)
HAND = np.array([[.95, .04, .005, .005], [.03, .77, .10, .10], [.01, .14, .60, .25], [.01, .14, .25, .60]])        # GUESS: what the hand print says (dry and runs / damp and gritty / crumbly lump / firm lump)
JAR = np.array([[.95, .05], [.95, .05], [.10, .90], [.10, .90]])                                                  # GUESS: jar test says sand / earth
DUG = np.array([[.9, .1], [.9, .1], [.05, .95], [.95, .05]])                                                      # GUESS: owner or eyes: not dug / dug lately
def play(B):
    g = rng.integers(0, 4, N); z = rng.standard_normal(N); u = np.clip(.5 + z / 2.563, 0, 1); hold = np.array([np.exp(np.interp(a, (0, .5, 1), np.log(np.maximum(B[k], .05)))) for a, k in zip(u, g)])
    q = np.array(MED)[g] * np.exp(SPREAD * (LINK * z + np.sqrt(1 - LINK**2) * rng.standard_normal(N))) * np.exp(ERR * rng.standard_normal(N)); pick = lambda T: np.array([rng.choice(T.shape[1], p=T[k]) for k in g])
    lb = np.digitize(q, np.exp(np.linspace(np.log(.08), np.log(3.5), 16))); M = dict(nothing=np.zeros(N, int), jar=pick(JAR), dug=pick(DUG), hand=pick(HAND), stick=lb); M["hand + dug"] = M["hand"] * 2 + M["dug"]; M["stick + hand"] = lb * 4 + M["hand"]; M["stick + dug"] = lb * 2 + M["dug"]; M["stick + hand + dug"] = M["stick + hand"] * 2 + M["dug"]
    out = {}
    for n, m in M.items():
        w = right = 0
        for v in np.unique(m):
            s = m == v
            if s.sum() < 20: continue
            a, b = np.percentile(hold[s], (10, 90)); w += s.sum() * np.log(b / a); c = np.bincount(g[s], minlength=4); right += c.max()
        out[n] = (float(np.exp(w / N)), float(right / N))
    return out, q, g
if __name__ == "__main__":
    o, q, g = play(b_values()); print("what is known        8 of 10 spots: strongest / weakest hold     ground named right")
    for n, (r, p) in o.items(): print(f"  {n:20s} {r:5.1f} times      {p*100:.0f} of 100")
    print("stick at 5 cm: settled soil more likely than the other three together from", end=" ")
    for t in np.arange(.2, 2, .02):
        s = abs(np.log(q / t)) < .1
        if (g[s] == 3).mean() > .5: print(f"{t:.2f} MPa = {t * 38.5 / 9.81:.1f} kg on a 7 mm stick"); break
    keep = HAND.copy(); base = LINK, SPREAD
    for w, a in (("hand print much worse (half way to a blind guess)", .5),): HAND[:] = keep * a + .25 * (1 - a); print(" ", w, {n: round(v[0], 1) for n, v in play(b_values())[0].items() if n in ("hand", "stick")}); HAND[:] = keep
    LINK, SPREAD = .9, .3; print("  stick much better (hardness follows strength closely)", {n: round(v[0], 1) for n, v in play(b_values())[0].items() if n in ("hand", "stick")}); LINK, SPREAD = base
    json.dump({k: v for k, v in o.items()}, open("which_measure.json", "w"))
