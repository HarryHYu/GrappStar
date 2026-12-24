"""What does each fault of a printed garden piece do to the pull?   python faults.py   writes faults.json (about a minute). Needs scipy, manifold3d, trimesh.
CALCULATED with the project's own soil sums (anchor_tests/predict.py) and strength sums (anchor_tests/hands/hands.py). GUESSED there: PLA breaks at 25 MPa across the layers. Nothing was printed, broken or pulled."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "../../anchor_tests"); sys.dont_write_bytecode = True; sys.path[:0] = [A, A + "/hands"]
import predict as P, pieces as Q, stick as ST
import hands as HD
SOILS = ("bed_dug", "sand_damp", "loam_settled"); S = {k: ST.soils(k, 60, 11) for k in SOILS}; L = Q.DEEP / 1e3
O, C = Q.outline("long_screw"), Q.core("long_screw"); full = lambda z: 2e-3 * O(z * 1e3)
def med(w=full, deep=L, e=P.E, f="hansen", k="bed_dug"): return float(np.median([P.balance(deep, w, s, f, 60, e)[0] for s in S[k]]))
def gap(a, b): return lambda z: 2e-3 * (C if a <= z * 1e3 <= b else O)(z * 1e3)
WAYS = {"cord through the hole in the head, 14.5 mm above the ground, not 5": dict(e=(Q.GROUND - 7.0) / 1e3),
        "cord pushed up to the edge of the head, 7 mm above the ground": dict(e=.007),
        "point 3 mm shorter": dict(deep=L - .003), "point 5 mm shorter": dict(deep=L - .005), "point 10 mm shorter": dict(deep=L - .01), "whole point gone, 18 mm": dict(deep=L - .018),
        "one turn of the thread missing": dict(w=gap(30, 40)), "three turns of the thread missing": dict(w=gap(30, 60)), "no thread at all": dict(w=gap(0, 80))}
def pulls():
    """percent of the pull of a good long screw, lowest and highest of three soils and both formulas"""
    o = {}
    for n, a in WAYS.items():
        v = [100 * med(k=k, f=f, **a) / med(k=k, f=f) for k in SOILS for f in ("hansen", "broms")]; o[n] = [round(min(v)), round(max(v))]
    return o
def breaks(wall=None):
    """kg at which each piece breaks: [push grows with depth, even push]. wall = None: full. 0.84: two printed walls, the filling not counted"""
    g = dict(__file__=HD.__file__, __name__="x"); t = open(HD.__file__, encoding="utf-8").read()
    if wall: assert t.count("1.7") == 2, "hands.py has changed"; t = t.replace("1.7", str(wall))
    exec(compile(t, HD.__file__, "exec"), g); o = {}
    for n in ("thick_stick", "long_screw", "middle_stick"):
        a = g["upright"](n, Q.upright(n), bool(wall)); o[n] = [round(g["ACROSS"] / a[0][0] * 15, 1), round(g["ACROSS"] / g["EARTH"][n] * 15, 1)]
    return o
def step(D, d):
    """a step sideways of d mm in a round bar: how much of its bending strength the part that still overlaps has"""
    c = Q.CS.circle(D / 2, 256); w = lambda q: (lambda s: s[1] / s[2])(HD.section(q)); return round(w(c ^ c.translate((d, 0))) / w(c), 2)
# cm3 of plastic that the real program lays down for each piece (its own E numbers, rim left out, sliced 24 December 2026): the file as it is, and opened as shapes only
LAID = dict(thick_stick=(39.8, 12.5), long_screw=(27.9, 10.8), middle_stick=(20.9, 7.8), red_screw=(5.8, 3.5), key=(10.6, 5.0)); PLA = 1.24
def weight():
    """grams per cm3 of the whole piece: over 1 it sinks, under 1 it floats"""
    import trimesh; o = {}
    for f, names in (("01a_garden_first_three", None), ("02_small_screw_and_key", None)):
        for m in trimesh.load(f"{H}/../print_these_next/{f}.3mf").dump():
            v = m.volume / 1e3; n = min(LAID, key=lambda q: abs(LAID[q][0] - v)); a, b = LAID[n]; o[n] = dict(cm3=round(v, 1), full=round(a * PLA / v, 2), hollow=round(b * PLA / v, 2), grams=round(a * PLA))
    return o
def thumbs(kg=5, span=75):
    """both thumbs press kg in the middle, fingers hold the ends: MPa in the core of 18 mm, with the 1.3 for the thread of hands.py"""
    return round(kg * 9.81 * span / 4 / (math.pi * 18 ** 3 / 32) * 1.3, 1)
if __name__ == "__main__":
    r = dict(note="made by faults.py, calculated, nothing measured", pull_percent=pulls(), breaks_at_kg=dict(full=breaks(), nearly_hollow=breaks(.84)), step_keeps={f"{d} mm": step(18, d) for d in (.5, 1, 2)}, water=weight(), thumbs_5_kg_MPa=thumbs())
    json.dump(r, open(H + "/faults.json", "w"), indent=1); print(json.dumps(r, indent=1))
