"""Runs the landings on all cores:   python run.py FOLDER trial | trial2 | main | VARIANT        FOLDER holds the models and the program ./landings; results in FOLDER/csv. Finished pieces are skipped."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
F, what = sys.argv[1:3]; os.makedirs(F + "/csv", exist_ok=True)
CHANGES = {"today": "today", "leg105": "leg105", "leg145": "leg145", "square": "square", "eye_top": "eye_top", "eye_belly": "eye_belly", "brake3": "today brake=3,0.1", "brake8": "today brake=8,0.1", "brake3long": "today brake=3,0.25",
           "leg90": "leg90", "leg105_top": "leg105_top"}
TRIAL = {0: 100, 1: 100, 2: 100, 3: 100, 4: 60}; MAIN = {0: 1000, 1: 1200, 2: 1200, 3: 1000, 4: 800}; START = 1000      # throws of the trial: 0 to 99; of the main runs: 1000 and up, never seen in the trial


def jobs(names, N, start, piece):
    return [(v, c, start + a, start + min(a + piece, N[c])) for v in names for i in range(0, max(N.values()), piece) for c in N for a in [i] if a < N[c]]


def one(j):
    v, c, a, b = j; f = f"{F}/csv/{v}_{c}_{a:05d}_{b:05d}.csv"
    if os.path.exists(f): return
    var, *opt = CHANGES[v].split(); r = subprocess.run([f"{F}/landings", F, var, str(c), str(a), str(b), *opt], capture_output=True, text=True, timeout=5400)
    body = "\n".join(q for q in r.stdout.splitlines() if not q.startswith("n,")) + "\n"; open(f + ".part", "w").write(body); os.rename(f + ".part", f)


J = jobs([v for v in CHANGES if v not in ("leg90", "leg105_top")], TRIAL, 0, 20) if what == "trial" else jobs(["leg90", "leg105_top"], TRIAL, 0, 20) if what == "trial2" else jobs(["today"] if what == "main" else [what], MAIN, START, 25)
with ThreadPoolExecutor(int(os.environ.get("CORES", os.cpu_count()))) as ex: list(ex.map(one, J))
print("done", what, len(J), "pieces")
