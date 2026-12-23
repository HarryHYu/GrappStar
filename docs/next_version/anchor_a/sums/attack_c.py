"""Attack on team C's sums, with THEIR simulation and soils. Needs their folder: ../../anchor_c or the variable ANCHOR_C. python attack_c.py part
skin: their stickiness acts in full from 4 mm of cover, also on a face that looks up. Here a lid of soil only presses in full from 50 mm on."""
import sys, os, re, importlib.util, types, numpy as np
C = os.environ.get("ANCHOR_C", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "anchor_c")); sys.path.insert(0, C)
SKIN = "skin" in sys.argv
if SKIN:
    src = open(os.path.join(C, "dragsim.py")).read(); old = "kc=5.-2.5*e"; assert src.count(old) == 1
    src = src.replace(old, "kc=(5.-2.5*e)*np.exp(e*np.log(max(.02,min(1.,z/.05))))").replace("cache=True", "cache=False"); m = types.ModuleType("dragsim"); exec(compile(src, "dragsim_skin", "exec"), m.__dict__); sys.modules["dragsim"] = m
from compare import *; import design
def mine():
    """my wide head as faces for their simulation: blade 144 mm, 194 cm2, 37 degrees, arm 228 mm, 32 g nose, 16 g at the eye, edge 0.5 mm"""
    a = fixed(L=.144, W=.220, ang=37, Ls=.228, hs=.012, ts=.005, t=.0022, back=12/144, rear=.2, tip=.02, ballast=.032, horn=0, edge=.0005); a.m = (a.m[0]+.016, (a.m[0]*a.m[1]+.016*.17)/(a.m[0]+.016), a.m[2], a.m[3]); return a
def heavier(a, g):
    """g kg more at the eye"""
    import copy; b = copy.copy(a); x = a.eye[0]-.008; b.m = (a.m[0]+g, (a.m[0]*a.m[1]+g*x)/(a.m[0]+g), a.m[2], a.m[3]); return b
def case(a, nm, hard, n=24, sink=.002, height=.12, stop=100., flat=False):
    g = []; way = []
    for k in range(n):
        S, _ = draw(nm, k, hard)
        r = simulate(a, S, .61, start=(.002, 0., 0.) if flat else on_ground(a, sink), dist=3., height=height, step=.0015, stop=stop); g.append(r["T"][-1] >= 38); f = np.nonzero(r["T"] >= 77)[0]; way.append(r["pull"][f[0]]*100 if len(f) else np.nan)
    return f"{100*np.mean(g):3.0f} %" + (f" ({np.nanmedian(way):2.0f} cm)" if np.isfinite(way).any() else " (never)")
if __name__ == "__main__":
    A = ours(SIZES["large"]); J = [("as they have it", A, {}), ("hardness x 2", A, dict(hard=2.)), ("nose 0.5 mm deep", A, dict(sink=.0005)), ("nose 10 mm deep", A, dict(sink=.010)), ("line leaves 55 cm high", A, dict(height=.55)), ("MY wide head", mine(), {}), ("MY wide head, hardness x 2", mine(), dict(hard=2.)), ("lying flat, eye in the air", A, dict(flat=True)), ("16 g more at the eye", heavier(A, .016), {}), ("16 g more, lying flat", heavier(A, .016), dict(flat=True)), ("MIDDLE size", ours(SIZES["middle"]), {}), ("nose 25 mm deep, hardness x 2", A, dict(sink=.025, hard=2.))]
    print("share that holds 38 N at 60 cm (way to 77 N)", list(R5)) if sys.argv[1] == "0" else 0
    for i, (n, a, k) in enumerate(J):
        if i % 4 == int(sys.argv[1]): k = dict(k); h = k.pop("hard", 1.); print(("SKIN MENDED " if SKIN else "their sum   ")+f"{n:30}", " | ".join(case(a, nm, h, **k) for nm in R5), flush=True)
