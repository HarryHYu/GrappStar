"""Puts core.js, app.js and the prediction into one file: python3 build.py -> ENTER_PULLS.html"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = lambda f: open(os.path.join(H, f), encoding="utf-8").read()
sys.path.insert(0, os.path.dirname(H)); from analyse import prediction
P = prediction(); cut = lambda q: {k: q[k] for k in ("best", "low", "high")}
P = {k: {a: {s: cut(v) for s, v in b.items()} for a, b in P[k].items()} for k in ("pieces", "ratios")}
t = R("page.html").replace("/*CORE*/", R("core.js")).replace("/*PREDICTION*/", json.dumps(P, separators=(",", ":"))).replace("/*APP*/", R("app.js"))
open(os.path.join(H, "ENTER_PULLS.html"), "w", encoding="utf-8").write(t); print("ENTER_PULLS.html", round(len(t) / 1024), "kB")
