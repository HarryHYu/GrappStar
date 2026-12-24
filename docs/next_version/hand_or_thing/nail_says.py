"""Does the nail say the same as the drill in the same garden?   python nail_says.py > nail_says.txt      CALCULATED: soils and drill from drill_hand.py (perfect hand, one drill, 40 turns), nail = hardness x area of its end
Page 6 says: rod 8 mm under 0.5 kg = the drills will probably go in, from 1 kg on they do not."""
from drill_hand import *; import model as mo
def one(a):
    g, s, k = a; S = soil((g, s, k)); so = next(x[0] for i, x in enumerate(draws(g, s)) if i == k); w = np.ones(200); return g, s, *(float(mo.q_at(so, z)) / 1e6 * math.pi * 16 / 9.81 for z in (.03, .06)), depth(S, 150, 45, 1., w)[0], depth(S, 50, 20, 1., w)[0], depth(S, 1000, 45, 1., w)[0]
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, [(g, s, k) for g in ("settled loam", "dug bed", "firm lawn") for s in (0, 1) for k in range(160)], chunksize=8)
    for i, nm in ((4, "150 g leaning"), (5, "50 g flat"), (6, "1 kg leaning")):
        for s in (0, 1):
            q = [r for r in R if r[1] == s]; print(f"\n{nm}, sum {'AB'[s]}: past 2 cm, of 100 places, by what the 8 mm rod says at 30 mm (kg after own weight and rubbing)")
            for lo, hi in ((0, 1), (1, 3), (3, 30), (0, .5), (.5, 1), (1, 2), (2, 3), (3, 4), (4, 6), (6, 30)):
                x = [r[i] > 20 for r in q if lo <= r[2] < hi]; print(f"   {lo:3} to {hi:3} kg: {100 * np.mean(x) if x else float('nan'):3.0f}   ({len(x)} places)")
    y = [r for r in R if r[0] == "settled loam" and r[4] > 20]; print(f"\nOrdinary ground where the drill goes past 2 cm with 150 g: {len(y)} of 320. There the rod shows {np.percentile([r[2] for r in y], 10):.1f} to {np.percentile([r[2] for r in y], 90):.1f} kg at 30 mm, {np.percentile([r[3] for r in y], 10):.1f} to {np.percentile([r[3] for r in y], 90):.1f} at 60 mm. Page 6 would say 'they do not go in' (at 60 mm) in {sum(r[3] >= 1 for r in y)}")
