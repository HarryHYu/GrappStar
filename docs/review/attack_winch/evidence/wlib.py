"""The hand winch of BOOK 1 in the drum's own frame: z along the shaft (0 = middle of the machine, crank at small z, round plate at large z), x forward to the rail, -y up.
The parts are the repository's print meshes; same.py proves that the files 11a and 11b hold the same shapes. Needs base/ (manifold3d, trimesh, shapely). GRAPPSTAR_BUILD=D51"""
import os, sys, math, warnings; warnings.filterwarnings("ignore")
os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H+"/../../../.."); os.chdir(ROOT+"/base"); sys.path[:0] = [ROOT+"/base", ROOT+"/base/cad/parts"]
import numpy as np, manifold3d as m3
from cad.lib import prim, tf
from tools import after_each_plate as AP
m = AP.model(); W, D, w, n, A = m["W"], m["D"], m["w"], m["n"], m["A"]; L, _ = AP._parts()
WD = tf.mul(tf.T(W.U_D, -n["Y0"], w["w_d"]), tf.Rx(-90)); INV = tf.inv(WD)
def loc(k): return prim.place(L[k][0], tf.mul(INV, L[k][1]))
NAMES = dict(frame="winch_frame", shaft="winch_shaft", drum="winch_drum", plate="winch_bushing", cin="collar_in", cout="collar_out", crank="winch_crank", fdrum="finger_drum", fcol="finger_collar")
S = {k: loc(v) for k, v in NAMES.items()}
def bb(s): b = s.bounding_box(); return [round(q, 1) for q in b]
def ov(a, b): return (a ^ b).volume()
def Rz(s, a): return s.rotate((0, 0, a))
if __name__ == "__main__":
    for k, s in S.items(): print(k, bb(s), round(s.volume()))
    ks = list(S)
    for i, a in enumerate(ks):
        for b in ks[i+1:]:
            if {a, b} == {"cin", "cout"}: continue
            v = ov(S[a], S[b]); g = S[a].min_gap(S[b], 12.) if v < .01 else 0
            if v > .01 or g < 1.5: print(f"  {a}-{b}: overlap {v:.1f} mm3, gap {g:.2f}")
    print({k: [round(q, 1) for q in v] if isinstance(v, tuple) else round(v, 1) for k, v in W._cheeks(m["P"]).items()}); print({k: ([round(float(q), 1) for q in v] if isinstance(v, (tuple, list)) else round(float(v), 1)) for k, v in w["y"].items()})
