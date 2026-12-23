"""Runs the team's own chain model (round2/line_path.py, unchanged) with more layings, and with one more way: the line has slipped off the right edge of the rail beside the red bar.
    LIGHT=.../round2 python more_layings.py <number of layings> [way ...]      needs parts.py's numbers only; cadquery is replaced by an empty stand-in"""
import os, sys, types, time, numpy as np
sys.modules.setdefault("cadquery", types.ModuleType("cadquery")); B = os.environ["LIGHT"]; sys.path[:0] = [B, B+"/../../one_scoop"]
src = open(B+"/line_path.py").read()
a = '    else: path = [eye, (eye[0]+30, -35, 40)'; assert src.count(a) == 1
src = src.replace(a, '''    elif way == "slipped off beside the bar": path = [eye, (lead-60, -5, 125), (lead-5, -34, 50), (lead+15, -42+g.uniform(-4, 4), -6), (S_-30, -44+g.uniform(-4, 4), -20), (S_+30, -44, -16), (P.X1+4, g.uniform(-20, 0), 4)]
'''+a)
i = src.index('         ("leg", (A-4'); j = src.index('("hooks"', i)                      # the model still has the arm with the notch that the drawing no longer has
if os.environ.get("REAL_LEG", "1") == "1": src = src[:i]+'         ("leg", (A-4, -27, -40), (A+4, 27, -4)), ("leg", (A-4, -34, -110), (A+4, 34, -40)), ("leg", (A-4, -42, -190), (A+4, 42, -110)), '+src[j:]
src = src.split('if __name__ == "__main__":')[0]; g = {"__name__": "line_model", "__file__": B+"/line_path.py"}; exec(compile(src, "line_path.py", "exec"), g); run = g["run"]
def job(q):
    try: r = run(q); return q[0], q[1], r[3], r[4]
    except Exception as e: return q[0], q[1], ["ERROR "+repr(e)[:60]], 0
if __name__ == "__main__":
    import multiprocessing as mp
    n = int(sys.argv[1]); W = sys.argv[2:] or ["over the top, then right of the bar", "over the top", "slipped off beside the bar"]
    J = [(w, s, 100+k, ()) for k in range(n) for w in W for s in (.6, .7)]; t = time.time(); R = []
    with mp.get_context("fork").Pool(4) as p:
        for r in p.imap_unordered(job, J):
            R.append(r)
            if time.time()-t > float(os.environ.get("MAX_S", 95)): p.terminate(); break
    print("draw", os.environ.get("STROKE", "163"))
    for w in W:
        r = [x for x in R if x[0] == w]; b = [x for x in r if x[2] or x[3] > 1.3]; print(f"  {w:38s} hangs in {len(b):2d} of {len(r):3d}, on {sorted(set(sum((x[2] for x in r), [])))}, most stretched {max((x[3] for x in r), default=0):.2f}")
