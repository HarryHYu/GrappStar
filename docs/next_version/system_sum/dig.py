"""How much does the scoop hold after how much digging? Same simulated dry sands as light_launcher/round2/way.py (its two sums C and A), read the other way round:
way.py asks "after how many cm does it hold what is needed", here "what does it hold after 20, 40, 66, 90, 120 cm". 66 cm is all that is left to dig after a 2.1 m throw,
if the rover must move 0.5 m: 2.14+.01-.07-.12 = 1.96 m of line, minus 0.8 m stop, minus 0.5 m.  python dig.py"""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../light_launcher/round2'); from way import *
CM = (.2, .4, .66, .9, 1.2)
if __name__ == '__main__':
    out = {}
    with Pool(4) as pool:
        for s, name in ((.6, '69 g'), (.7, '104 g')):
            p, e = var(s, 'keel 1.5 x')
            for sim, n in (('C', 60), ('A', 11)):
                R = pool.map(J, [(sim, dict(p), i, e) for i in range(n)], chunksize=3); T = np.array([[max(T[w <= x], default=0) for x in CM] for w, T in R]); q = np.percentile(T, (25, 50, 75), axis=0).round().tolist(); out[f'{name} {sim}'] = q
                print(f'{name:6s} sum {sim}, highest pull so far, N: '+' | '.join(f'{100*x:.0f} cm: {q[1][i]:.0f} ({q[0][i]:.0f} to {q[2][i]:.0f})' for i, x in enumerate(CM))+' | share of sands with 25 N by 66 cm %.0f %%, 33 N %.0f %%' % (100*np.mean(T[:, 2] >= 25), 100*np.mean(T[:, 2] >= 33)), flush=True)
    json.dump(out, open(H+'/dig.json', 'w'))
