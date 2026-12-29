"""Method (b) for ONE drill turned in by hand at 50 degrees, cord on it at the ground, pulled level toward the side the point looks to. Four at a time, about an hour. Speed matters: at 0.12 m/s and 100 g the shallow drills held 5 times too much (inertia); 0.03 and 0.015 m/s with 30 g agree."""
import subprocess, os, concurrent.futures as cf
G = {"dry sand": [(0, 30, 14.5), (0, 34, 15.5), (.3, 39, 16.8)], "damp sand": [(.5, 33, 16.5), (1.25, 35, 17), (2, 37, 17.5)], "dug bed": [(1, 26, 11.5), (2, 28, 12.5), (3, 30, 13.5)], "settled garden soil": [(3, 28, 15), (5, 30, 16), (8, 32, 17)]}   # low, middle, high: cohesion kPa, friction angle, weight kN/m3
J = [(f"{g.replace(' ', '_')}_{k}_{L}", f"c={c} phi={p} gam={w} in={L}") for k in (1, 0, 2) for L in (50, 40, 60, 30) for g, S in G.items() for c, p, w in [S[k]]]
def go(j):
    f = f"one/{j[0]}.json"
    if os.path.exists(f) and os.path.getsize(f) > 50: return
    with open(f + ".tmp", "w") as o: subprocess.run(["./mpm", "kind=2", "th=50", "rope=0", "dx=4", "v=.03", "grams=30", "way=12", "every=0", *j[1].split()], stdout=o)
    os.replace(f + ".tmp", f); print(j[0], flush=True)
if __name__ == "__main__":
    os.makedirs("one", exist_ok=True)
    with cf.ThreadPoolExecutor(4) as x: list(x.map(go, J))
    print("ALL DONE")
