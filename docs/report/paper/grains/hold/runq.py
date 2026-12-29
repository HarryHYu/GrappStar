"""runs a list of pulls, 4 at a time. queue.py LIST ; a line = name key=value ..."""
import subprocess, sys, os, time
from concurrent.futures import ThreadPoolExecutor
SOIL = dict(sand="mu=.5 mur=.125 coh=0", moist="mu=.5 mur=.125 coh=36000", bed="mu=.5 mur=.125 coh=12000", damp="mu=.5 mur=.125 coh=5200", moistsmooth="mu=.35 mur=.05 coh=36000")
def go(l):
    n, *a = l.split(); a = " ".join(SOIL.get(q, q) for q in a).split(); out = f"runs/{n}.csv"
    if os.path.exists(f"runs/{n}.log"): return
    t = time.time(); r = subprocess.run(["./hold", f"out={out}", *a], capture_output=True, text=True); open(f"runs/{n}.log", "w").write(" ".join(a) + "\n" + r.stdout + f"{time.time()-t:.0f} s\n")
W = int(sys.argv[2]) if len(sys.argv) > 2 else 4
with ThreadPoolExecutor(W) as p: list(p.map(go, [l for l in open(sys.argv[1]).read().splitlines() if l.strip()]))
