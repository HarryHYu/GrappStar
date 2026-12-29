"""Set 1 (our guesses) against set 2 (a grain simulation), and the hard test load. Rules: RULES2.md. NOTHING TESTED.  python two_sets.py -> two_sets.txt, needs.csv, map_two.csv, chain_two.csv"""
import csv
from chain import *
from helps import KIT
def write(f, h, r): f = open(H+"/"+f, "w", newline=""); c = csv.writer(f); c.writerow(h.split(",")); c.writerows(r); f.close()
if __name__ == "__main__":
    n = 40000; o = ["CALCULATED FROM GUESSES (set 1) OR FROM A ROUGH GRAIN SIMULATION (set 2). Nothing tested.", "", "NEEDED PULL, level, share of the weight, middle: set 1 | set 2 | times", "  kg    d   blocked S                turning X = D - T"]; R = []
    for kg in (5., 7., 10., 30.):
        for d in (.4, .6, .8, 1., 1.25):
            t = float(np.clip((d-.3)/.7, 0, 1))**1.5; big = 1+max(d-1, 0)/.5; f = (5/kg)**.15; s1 = max(.72, (.72+(1.3*f-.72)*t)*big); x1 = (.125+(.65-.125)*t)*big-.22; S, F, X = grain(kg, d); B = .25*max(d-.8, 0)/.7; R.append([int(kg), d, round(s1, 2), round(float(S)+B, 2), round(x1, 2), round(float(X)+B, 2)]); r = R[-1]
            o.append(f"{int(kg):4d} {d:4.2f}   {r[2]:5.2f} | {r[3]:5.2f} | x{r[3]/r[2]:.1f}      {r[4]:5.2f} | {r[5]:5.2f} | "+(f"x{r[5]/r[4]:.1f}" if r[4] > .02 else "set 1: drives on by itself"))
    write("needs.csv", "kg,d,blocked_set1,blocked_set2,turning_set1,turning_set2", R)
    o.append("\nMAP, dry sand, as in the first study (anchor laid well, sits in 85 of 100, rope low, one try, no alarm): of 100 stuck rovers free only because of the anchor.  set 1 | set 2, then level ground only"); R = []
    for kg in (5., 7., 10., 15., 20., 30.):
        for size in (40, 75, 200, 1000):
            row = []
            for lv in (1., 1e-9):
                for two in (False, True):
                    w = rovers(n, 5, dict(P, slope=lv), (kg,), two); m = KIT[size][0]+(KIT[size][1]-KIT[size][0])*w["um"]; W = (kg+m)*G; c, s = np.cos(w["b"]), np.sin(w["b"]); S, D, T = ground(w, w["d"]); L = .3*(kg/5)**(1/3); hold = np.where(w["us"][:, 0] < .85, size*np.exp(.55*w["z1"]), .1*size)*(1-np.tan(w["b"])/np.tan(np.radians(35)))
                    sunk = w["d"]*.06*(kg/5)**.29; lev = np.maximum((.15+.35*w["ux"])*L-sunk, 0)+.6*sunk; tip = W*(.5*L*c+.35*L*s)/lev*2/3; F = np.where(m <= kg/3, np.minimum(np.minimum(hold, 1.25*size), tip), -1); A = W*(S*c+s); N = np.where(w["dead"], A, np.minimum(A, W*((D-T)*c+s))); own = ~w["dead"] & ((w["k"]*D-T)*c-s <= 0); row.append(round(100*float(((F >= N) & ~own).mean()), 1))
            R.append([int(kg), size]+row); o.append(f"{int(kg):4d} kg {size:5d} N   {row[0]:4.0f} | {row[1]:4.0f}      level {row[2]:4.0f} | {row[3]:4.0f}")
    write("map_two.csv", "kg,anchor_N,set1,set2,set1_level,set2_level", R); R = []
    for two in (False, True, "T1"):
        no = {False: "1", True: "2", "T1": "2 with the push of set 1"}[two]; w = rovers(n, 1, P, two=two); o.append(f"\nCHAIN, SET {no}: out in all | by the anchor | stays out | gives up. Test: none / 5 N per kg / hard (1.5 times the need)"); o.append(f"  without any anchor, alarm and back out: {good(pc(play(w, P, 'B2', (0, 0), 80., 3, True, anchor=False))):.0f}; back out without alarm: {good(pc(play(w, P, 'B2', (0, 0), 80., 3, True, alarm=False, anchor=False))):.0f}")
        for nm, m in M.items():
            row = []
            for test in ((False, True, "hard") if m["test"] else (False,)):
                t = pc(play(w, P, **dict(m, test=test))); R.append([no, nm, {False: "none", True: "5 N per kg"}.get(test, test)]+[round(x, 1) for x in (good(t), t["anchor"], t.get("stays out, safe", 0), t["gives up, no anchor passed the test"], t["would tip over"], t["pull too weak"]+t["anchor does not sit"])]); row.append(f"{good(t):3.0f} | {t['anchor']:4.1f} | {t.get('stays out, safe', 0):3.0f} | {t['gives up, no anchor passed the test']:3.0f}")
            o.append(f"  {nm:36s}"+"   /   ".join(row))
    write("chain_two.csv", "set,machine,test,out_all,out_by_anchor,stays_out,gives_up,would_tip,too_weak_or_not_sitting", R); open(H+"/two_sets.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
