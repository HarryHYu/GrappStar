"""Round 11: the drill's sleeve over the paperclip groove, how thick? The reviewer's own 3D sum (docs/review/attack_dart/evidence/hub_ring.py) with other
groove depths. The stress does not depend on the plastic; what it can take does. CALCULATED.   kedge/.venv/bin/python kedge/round11/checks/ring_wall.py (top folder)"""
import sys, io, contextlib; from multiprocessing import Pool
sys.path.insert(0, "docs/review/attack_dart/evidence"); import hub_ring as H
def one(a):
    rg, P = a; H.RG = rg
    with contextlib.redirect_stdout(io.StringIO()): r = H.run(2.89e3 * P / 75 / 78, 78.)
    return a, r["hoop"], r["across"]
if __name__ == "__main__":
    J = [(rg, P) for rg in (8.74, 8.60, 8.50, 8.45) for P in (40, 75)]
    with Pool(3) as p: R = p.map(one, J, chunksize=1)
    print("wall over the groove | rope pull | round the ring MPa | across the layers MPa"); [print("  %.2f mm            | %3d N     | %5.1f              | %5.1f" % (9.35 - a[0], a[1], h, x)) for a, h, x in R]
