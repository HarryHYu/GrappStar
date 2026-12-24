"""pictures of what is new in round 11, straight from out39.  kedge/.venv/bin/python kedge/round11/pics.py"""
import os, sys, json, numpy as np, trimesh, manifold3d as m3
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); sys.path.insert(0, K); os.chdir(K)
from round11 import draw as D, small_plate as SP
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PP = {p["name"]: p for p in json.load(open("out39/parts.json"))["parts"]}
C = dict(frame="#8a93a3", tail_plate="#5f6876", cover_belly="#a9c7e8", cell_1="#7fb77e", cell_2="#9fcf8f", contact_bridge="#f0932b", cell_ring_1="#e84393", spring_collar="#f0932b", cell_ring_2="#e84393", contacts_front_spring="#c9c9c9", contacts_rear_plate="#f5f5f5",
         contacts_mid_strip="#f5f5f5", on_key="#f2c200", jst_plug="#c0392b", jst_loop="#fafafa", jst_charge="#fafafa", camera_dummy="#f0932b", nose="#d8d8d8", capacitor="#334488", cell_pad_1="#333333", cell_pad_2="#333333", bms_2s="#57a773",
         drill_leg_L="#8a93a3", drill_leg_L_auger="#b23a48", drill_leg_L_motor="#c9c9c9", drill_leg_L_wire="#f2c200", drill_leg_L_nut="#f2c200", drill_leg_L_shaft="#dddddd")
def M(n, b=None):
    z = np.load(f"out39/{n}.npz"); t = trimesh.Trimesh(z["v"], z["f"], process=True)
    if b: t = SP.back(SP.mf(t) ^ SP.box(*b))
    return t
BAY = (50, 145, -14, 14, -21, 4); B2 = ((54, -13, -21), (142, 13, 4)); N = "frame spring_collar cell_1 cell_2 contact_bridge cell_ring_1 cell_ring_2 contacts_front_spring contacts_rear_plate contacts_mid_strip capacitor bms_2s cell_pad_1 cell_pad_2".split()
TL = "frame tail_plate cover_belly on_key jst_plug jst_loop jst_charge".split(); DR = "drill_leg_L drill_leg_L_auger drill_leg_L_motor drill_leg_L_wire drill_leg_L_nut drill_leg_L_shaft".split()
J = {"battery bay, cut down the middle": (N, BAY, (-90, 0), ("y", .01), 1, B2), "battery bay from above, no trays": (N, BAY, (-60, 50), None, 1, B2), "the empty bay: seat with the spring's pocket (left), pocket of the bridge (right)": (["frame"], BAY, (-52, 48), None, 1, B2),
     "the hard seat, seen from the tail": (["frame", "contacts_front_spring", "spring_collar"], (50, 66, -14, 14, -21, 4), (28, 28), None, 1, ((54, -13, -21), (66, 13, 4))), "rear wall, bridge and plate, seen from the nose": (["frame", "contact_bridge", "contacts_rear_plate"], (132, 146, -14, 14, -21, 4), (208, 28), None, 1, ((132, -13, -21), (142, 13, 4))),
     "tail with the key in": (TL, (140, 172, -22, 22, -22, 8), (18, 10), None, 1, ((150, -16, -21), (168, 16, 6))), "tail, cut level through the key": (TL, (140, 172, -22, 22, -22, 8), (0, 90), ("z", -13.6), -1, ((144, -15, -21), (168, 15, 6))),
     "nose with the dummy, cut": (["nose", "frame", "camera_dummy"], (0, 34, -30, 30, -30, 30), (-90, 0), ("y", .01), 1, ((0, -20, -21), (32, 20, 21))), "drill sleeve on its arm, cut": (DR, (4, 48, -15, 15, -15, 15), (-90, 0), ("y", .01), 1, ((4, -10, -11), (46, 10, 11)))}
def go(k): n, b, v, c, keep, bx = J[k]; return D.shade([(M(q, b if q in ("frame", "tail_plate", "cover_belly", "nose", "drill_leg_L_auger", "drill_leg_L_shaft") else None), C[q]) for q in n], v, (900, 620), cut=c, keep=keep, box=bx)
if __name__ == "__main__":
    with Pool(4) as p: R = dict(zip(J, p.map(go, J, chunksize=1)))
    f, a = plt.subplots(3, 3, figsize=(24, 17)); a = a.ravel()
    for x, k in zip(a, J): x.imshow(R[k]); x.set_title(k, fontsize=15); x.axis("off")
    plt.tight_layout(); plt.savefig(H + "/pics/new_in_round11.png", dpi=75); print("ok")
