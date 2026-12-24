"""WHEELS_IN_SAND_calculator.html: the same sum as the sheet, for a phone.   python calculator.py   (after a change in sums.py)"""
import json
from sums import *
def ten(v): return [ten(x) for x in v] if isinstance(v, list) else float(f"{v:.10g}") if isinstance(v, float) else v   # ten digits: the last ones differ between two processors
def html():
    c = [[f, *map(float, S[f])] for S in (C, LESS) for f in ("root", "log")]; e = max(abs(push(C[f], f, r[1], r[2], r[3]/r[1], r[4])-r[5]) for f in C for r in NEW); L = lambda r: r[4]/9.81/(r[2]/100*(r[1]/100)**2)
    t = [[min(map(L, q))-.01, max(map(L, q))+.05] for q in ([r for r in NEW if not r[3]], [r for r in NEW if r[3]])]
    s = open(os.path.join(H, "one_page/calculator.template.html"), encoding="utf-8").read()
    for k, v in (("FITS", c), ("SAND", W.load(1000, 1000, 1)**-1), ("TESTED", t), ("ERR", round(e, 3))): s = s.replace(f"[[{k}]]", json.dumps(ten(v)))
    return s
if __name__ == "__main__": open(os.path.join(H, "one_page/WHEELS_IN_SAND_calculator.html"), "w", encoding="utf-8").write(html())
