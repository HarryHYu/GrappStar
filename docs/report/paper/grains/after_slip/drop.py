"""which rule sees the slip early? uses the finished pulls of the job hold"""
import numpy as np, glob, os
def load(n):
    r = np.genfromtxt(f"runs/{n}.csv", delimiter=",", names=True); w = np.arange(.1, 25.8, .1); T = np.interp(w, r["way_mm"], r["rope_N"]); k = 5; T = np.convolve(np.r_[np.zeros(k), T, np.full(k, T[-1])], np.ones(2*k+1)/(2*k+1), "valid"); return w, T
G = dict(moist50=[f"moist_a50_p100_r5_s{k}" for k in (1,2,3)] + ["moist_a50_p100_r0_s1","moist_a50_p100_r10_s1","moist_a50_p100_r20_s1","moist_a50_p100_r30_s1","moist_a50_p100_r5_small33","moist_a50_p100_r5_small25"], moisthalf=[f"moist_a50_p50_r5_s{k}" for k in (1,2,3)], moist3570=[f"moist_a{a}_p100_r5_s{k}" for a in (35,45,70) for k in (1,2,3)], bed=["bed_a50_p100_r5"], damp=["damp_a50_p100_r5"], sand50=[f"sand_a50_p100_r5_s{k}" for k in (1,2,3)] + ["sand_a50_p100_r0_s1","sand_a50_p100_r10_s1","sand_a50_p100_r20_s1","sand_a50_p100_r30_s1","sand_a50_p100_r5_small33","sand_a50_p100_r5_small25"], loose=["loose_a50_p100_r5"], dense=["dense_a50_p100_r5"])
if __name__ == "__main__":
    for g, L in G.items():
        S = []; 
        for n in L:
            w, T = load(n); i = T.argmax(); a = [T[np.argmin(abs(w - x))] / T[i] for x in (1, 2, 5)]; b = [T[min(i + int(x * 10), len(T) - 1)] / T[i] for x in (1, 2, 5)]; S.append(a + b + [w[i]])
        S = np.array(S); print(f"{g:10s} share of top at way 1,2,5 mm:", S[:, :3].mean(0).round(2), "| 1,2,5 mm after the top:", S[:, 3:6].mean(0).round(2), "lowest", S[:, 3:6].min(0).round(2), "highest", S[:, 3:6].max(0).round(2), "| top at", S[:, 6].mean().round(1))
    print("rule: above 10 N, stop when the pull (mean over 1 mm) is x under the highest of the last y mm. seen: mm after the top, pull left as share of the top")
    for x, y in ((.1, 3), (.15, 3), (.2, 3), (.2, 5), (.3, 5)):
        o = f"x {x:.2f} y {y}: "
        for g, L in G.items():
            r = []
            for n in L:
                w, T = load(n); h = int(y * 10); s = [i for i in range(30, len(T)) if T[i] < (1 - x) * T[max(0, i - h):i + 1].max() and T[max(0, i - h):i + 1].max() > 10]
                if s: r.append((w[s[0]] - w[T.argmax()], T[s[0]] / T.max(), T[:s[0]].max() / T.max()))
            o += f"{g} {len(r)}/{len(L)} " + (f"+{np.mean([q[0] for q in r]):.1f} mm left {np.mean([q[1] for q in r]):.2f} (lowest {min(q[1] for q in r):.2f}) false {sum(q[2] < .97 for q in r)}; " if r else "; ")
        print(o)
