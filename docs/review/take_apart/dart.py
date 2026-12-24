#!/usr/bin/env python3
"""The dart taken apart in the order of its own sheets: does a hand or a tool get hold of every part?   PY dart.py [out39|out37] > out_dart.txt        (kedge/check37.py --slides plays the ways themselves)"""
import json
import multiprocessing as mp
import os
import sys

import manifold3d as m3
import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from grips import grips, words  # noqa: E402

ONLY = sys.argv[2:]
O = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("out") else "out39"
K = os.path.join(H, "..", "..", "..", "kedge", O)
# every screw is out before its part is tried; meshes are made 0.05 mm coarser for speed
PP = {p["name"]: p for p in json.load(open(os.path.join(K, "parts.json")))["parts"]}


def solid(n):
    z = np.load(os.path.join(K, n + ".npz"))
    at, q = np.zeros(3), PP[n]
    while q:
        at, q = at + np.array(q["pos"], float), PP.get(q.get("parent"))
    return m3.Manifold(m3.Mesh(np.asarray(z["v"] + at, np.float32), np.asarray(z["f"], np.uint32))).simplify(0.05)


PODS = [[f"drill_leg_{s}" + e for e in ("", "_auger", "_motor", "_shaft", "_nut", "_wire", "_lead")] for s in "LR"]
D2 = ["deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao", "antenna", "xiao_antenna"]
D1 = ["deck", "vtx", "bno085", "ina219"]
LEADS = [n for n in PP if n.startswith("drill_lead")]
X, Y, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
neg = lambda a: tuple(-q for q in a)
# in this order; what is gone stays gone. (words, parts, direction)
ORDER = [("ON plug with its key", ["jst_plug", "on_key"], X), ("rope", ["tow_line"], X), ("soft nose", ["nose", "ballast"], neg(X)),
         ("pod cap left (screw out)", ["cap_L"], Y), ("six-sided piece left", ["leg_coupler_L"], Y), ("pod cap right (screw out)", ["cap_R"], neg(Y)), ("six-sided piece right", ["leg_coupler_R"], neg(Y)),
         ("leg", ["righting_leg"], Z_), ("arm with its drill, left", PODS[0], Y), ("arm with its drill, right", PODS[1], neg(Y)), ("wires", LEADS, Y),
         ("tail cover (2 screws out)", ["tail_plate"], X), ("belly cover", ["cover_belly"], X), ("top cover", ["cover_top"], X), ("leg motor's holder (screw out)", ["leg_carrier", "n20_leg", "leg_shaft"], neg(Z_)),
         ("lid, 4 mm back, then up", ["hatch"], X), ("round shaft left", ["coupler_L"], Y), ("round shaft right", ["coupler_R"], neg(Y)), ("arm motor", ["n20_deploy", "deploy_shaft"], Z_),
         ("upper tray", D2, X), ("lower tray", D1, X), ("soft clamp 1", ["cell_pad_1"], neg(Y)), ("soft clamp 2", ["cell_pad_2"], Y), ("cell 1", ["cell_1", "cell_ring_1"], Z_), ("cell 2", ["cell_2", "cell_ring_2"], Z_), ("middle strip", ["contacts_mid_strip"], Z_),
         ("soft bridge with its plate", ["contact_bridge", "contacts_rear_plate"], neg(X)), ("spring", ["contacts_front_spring"], X), ("spring's soft collar", ["spring_collar"], X),
         ("charge socket", ["jst_charge"], X), ("plug socket", ["jst_loop"], X), ("battery board", ["bms_2s"], Z_), ("capacitor", ["capacitor"], Z_), ("camera dummy (nose off)", ["camera_dummy"], neg(X))]
SMALL = [("drill off its arm, paperclip out", ["drill_leg_L_auger", "drill_leg_L_shaft", "drill_leg_L_nut"], None, ["drill_leg_L", "drill_leg_L_motor"]),
         ("paperclip, its tail first", ["drill_leg_L_wire"], None, ["drill_leg_L", "drill_leg_L_auger"]),
         ("drill motor out of the arm's front", ["drill_leg_L_motor"], None, ["drill_leg_L"]),
         ("leg motor out of its holder", ["n20_leg"], Z_, ["leg_carrier"])]
S = {}


def one(j):
    i, t, mv, d, th = j
    if ONLY and not any(w in t for w in ONLY):
        return i, None
    for n in (*mv, *th):
        if n not in S:
            S[n] = solid(n)
    Q = S[mv[0]]
    for n in mv[1:]:
        Q = Q + S[n]
    if d is None:                                                       # along the drill, away from the arm / to the front
        a, b = np.array(S["drill_leg_L"].bounding_box()), np.array(S["drill_leg_L_auger"].bounding_box())
        d = np.zeros(3)
        c = (b[:3] + b[3:] - a[:3] - a[3:]) / 2
        d[np.argmax(np.abs(c))] = np.sign(c[np.argmax(np.abs(c))])
    g = grips(Q, [S[n] for n in th], d, n=400)
    return i, f"{'FEW GRIPS' if max(g.values()) < 4 else '         '} {t}: {words(g)}"


def jobs(dry):
    E = {n for n in PP if PP[n].get("material") is None and n not in ("screws", "inserts")} - {"tow_line"} if dry else set()
    out, there = [], [n for n in PP if n not in E and n not in ("inserts", "camera", "screws")]
    for t, mv, d in ORDER:
        mv = [n for n in mv if n in there]
        if mv:
            there = [n for n in there if n not in mv]
            out.append((len(out), t, mv, d, there))
    for t, mv, d, th in SMALL:
        mv, th = [n for n in mv if n in PP and n not in E], [n for n in th if n in PP and n not in E]
        if mv:
            out.append((len(out), t, mv, d, th))
    return out


if __name__ == "__main__":
    for dry in (True, False):
        J = jobs(dry)
        print(f"\n== {O}, " + ("only the printed parts (first and second build)" if dry else "with everything inside (third build)"))
        with mp.Pool(4) as p:
            for _, w in p.imap(one, J):
                if w:
                    print(w, flush=True)
