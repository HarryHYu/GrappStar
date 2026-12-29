import subprocess, os
from concurrent.futures import ThreadPoolExecutor
B = "d=5 v=.08 angle=50 rope=5 mu=.5 mur=.125 stop=.2 floor=10".split(); M = "coh=36000"; J = {}
for k in (1, 2, 3): J[f"moist_same_noheal_s{k}"] = f"{M} heal=0 pack=p5_{k}.bin"
for k in (2, 3): J[f"moist_same_heal_s{k}"] = f"{M} heal=1 pack=p5_{k}.bin"
J["sand_same_s1"] = "coh=0 pack=p5_1.bin way=.02"
for h in (0, 1): J[f"moist_fresh_drilled_{'heal' if h else 'noheal'}_s1"] = f"{M} heal={h} pack=p5_1.bin first=1 cycles=1 stop=0 way=.02"
J["moist_same_60_heal_s1"] = f"{M} heal=1 pack=p5_1.bin part2=.6"
for x in (50, 100, 150): J[f"moist_move{x}_noheal_s1"] = f"{M} heal=0 pack=pl_1.bin Lx=.38 Ly=.10 H=.095 move={x} way2=.016"
def go(q):
    n, a = q; r = subprocess.run(["./cycle", *B, *a.split(), f"out=cyc/{n}", f"snap=cyc/snap_{n}"], capture_output=True, text=True); open(f"cyc/{n}.log", "w").write(a + "\n" + r.stdout + r.stderr)
with ThreadPoolExecutor(4) as p: list(p.map(go, sorted(J.items(), key=lambda q: "Lx" not in q[1])))
