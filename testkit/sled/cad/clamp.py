#!/usr/bin/env python3
"""The clamp that holds the launcher on a plain board: three equal cross bars under the deck and six flat wedges. No hole in the board.

    kedge/.venv/bin/python testkit/sled/cad/clamp.py            writes the STL files and the plate, checks them, slices the plate
    ... clamp.py --no-slice                                     without the slicer

How it works. Each bar is screwed to the deck from above through the deck's own holes, with the M3 x 8 screws (5 mm come out below the deck
and cut their thread in the bar, no brass inserts needed; INSERTS = True makes the holes for them). Cord runs along both sides of each bar
under the deck, round the board and back. A wedge between cord and board edge pulls it tight. Two more cords run lengthwise through the
small cross holes and round both ends of the board: they stop the launcher from sliding.

All sizes in mm. Frame of the launcher: x forward, y left, zero on the main shaft (docs/rover/sums/holes.json has the hole list)."""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SLED = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(SLED))
sys.path.insert(0, os.path.join(ROOT, "base"))
import numpy as np                                     # noqa: E402
from cad.lib import prim, fasteners as fa              # noqa: E402
from tools import stage_kit as sk                      # noqa: E402

INSERTS = False
BAR_W, BAR_H, END = 24.0, 18.0, 12.0                    # width of the end blocks, height, length of the end blocks
BAR_Y = (-78.5, 191.5)                                 # just inside the deck's right and left edge (-83 and 196)
GROOVE_W, GROOVE_D = 5.0, 6.0                          # cord up to 4 mm thick, or several turns of a thinner one
RIB = 10.0                                             # the beam between the grooves, it carries the screws
ROUND = 6.0                                            # the cord bends round this at the ends
BAR_X = dict(front=43.5, middle=-27.0, rear=-175.5)    # middle line of each bar
HOLES_Y = (-73.0, 45.0, 74.0, 121.0, 159.0, 186.0)     # every bar gets all of them, so the three bars are the same part
USE = dict(front=(-73.0, 74.0, 159.0), middle=(121.0, 159.0), rear=(-73.0, 45.0))       # the 7 holes that can be reached with the electronics box on
TAP_DEEP = 8.0
CORD_HOLE, CORD_HOLE_Z = 5.0, 5.0
CORD_HOLE_Y = (6.5, 106.5)
W_LEN, W_HIGH, W_THIN, W_THICK = 50.0, 10.0, 3.0, 8.0
N_WEDGE = 6
PRINT = dict(layer_height=0.28, top_solid_layers=4, bottom_solid_layers=4)      # 4 walls and 10 % lines stand below
DECK_BOT = -173.0


def bar():
    """top at z 0, bottom at -BAR_H, x across, y as on the launcher"""
    y0, y1 = BAR_Y
    s = prim.box(-RIB / 2, RIB / 2, y0, y1, -BAR_H, 0) + prim.box(-BAR_W / 2, BAR_W / 2, y0, y0 + END, -BAR_H, 0) + prim.box(-BAR_W / 2, BAR_W / 2, y1 - END, y1, -BAR_H, 0)
    k = math.sqrt(0.5)                                 # 1 mm off the two long lower edges
    for x in (-BAR_W / 2, BAR_W / 2):
        s = s - prim.box(-k, k, y0 - 1, y1 + 1, -k, k).rotate((0, 45, 0)).translate((x, 0, -BAR_H))
    for side in (-1, 1):
        xa = side * RIB / 2; xb = xa + side * GROOVE_W
        s = s - prim.box(xa, xb, y0 - 1, y1 + 1, -GROOVE_D, 1)
        for end, d in ((y0, 1), (y1, -1)):             # round the groove's floor at the ends
            c = prim.box(xa, xb, end - d, end + d * ROUND, -GROOVE_D - ROUND, -GROOVE_D + 0.01)
            s = s - (c - prim.cylX(ROUND, xa - 1 * side, xb + side, y=end + d * ROUND, z=-GROOVE_D - ROUND, seg=96))
    for y in HOLES_Y:
        s = s - (fa.m3_insert(screw_below=3.0) if INSERTS else fa.m3_tap(TAP_DEEP)).translate((0, y, 0))
    for y in CORD_HOLE_Y:
        s = s - prim.cylX(CORD_HOLE / 2, -BAR_W, BAR_W, y=y, z=-BAR_H + CORD_HOLE_Z)
    return s


def wedge():
    """lies flat: x long, z thickness 3 to 8, y the height on the board's edge"""
    import manifold3d as m3
    p = m3.CrossSection([[(0, 0), (W_LEN, 0), (W_LEN, W_THICK - 1.5), (W_LEN - 1.5, W_THICK), (0.8, W_THIN), (0, W_THIN - 0.8)]])
    return p.extrude(W_HIGH).rotate((90, 0, 0)).translate((0, W_HIGH, 0))


def plate():
    b, w = bar(), wedge()
    p = sk.Plate("sled_clamp_PLA", "PLA", [sk.Item("cross_bar", b, np.eye(4), qty=3), sk.Item("wedge", w, np.eye(4), qty=N_WEDGE)], infill="10 %")
    gap, q = 3.0, []
    for i in range(3):                                 # the bars on the diagonal of the bed
        s = b.translate((0, -sum(BAR_Y) / 2, BAR_H)).translate(((i - 1) * (BAR_W + gap), 0, 0)).rotate((0, 0, 45)).translate((128, 128, 0))
        q.append((f"cross_bar_{i + 1}", p.items[0], s))
    for k in range(N_WEDGE):                           # three wedges in each free corner
        c, j = divmod(k, 3)
        d = 3 * BAR_W / 2 + gap * 2 + 5 + j * (W_HIGH + 4)
        s = w.translate((-W_LEN / 2, -W_HIGH / 2, 0)).rotate((0, 0, 135)).translate((0, 0, 0))
        u = np.array([math.cos(math.radians(45)), math.sin(math.radians(45))]) * (d + W_HIGH / 2) * (1 if c else -1)
        q.append((f"wedge_{k + 1}", p.items[1], s.translate((128 + u[0], 128 + u[1], 0))))
    return p, q


def main():
    p, q = plate()
    out = {}
    for it in p.items:
        out[it.name] = r = sk.print_checks(it)
        r["fails"] = [f for f in r["fails"] if not f.startswith("does not fit the bed")]      # the bars lie on the diagonal, checked below
        assert not r["fails"], r["fails"]
        m = prim.to_trimesh(sk.posed(it)); m.merge_vertices()
        m.export(os.path.join(HERE, it.name + ".stl"))
        print(it.name, r["size"], "watertight", r["watertight"], "shells", r["shells"], "fails", r["fails"], "steep", r["overhang_mm2"])
    lo = np.min([prim.bbox(s)[0] for *_, s in q], axis=0); hi = np.max([prim.bbox(s)[1] for *_, s in q], axis=0)
    print("plate from", lo.round(1), "to", hi.round(1)); assert lo[0] > 4 and lo[1] > 4 and hi[0] < 252 and hi[1] < 252
    for i in range(len(q)):
        for j in range(i):
            assert (q[i][2] ^ q[j][2]).volume() < 1e-6, (q[i][0], q[j][0])
    from tools.pack import write_3mf
    fn = os.path.join(SLED, p.name + ".3mf"); ms = []
    for nm, _, s in q:
        m = prim.to_trimesh(s); m.merge_vertices(); ms.append((nm, m))
    write_3mf(fn, ms)
    if "--no-slice" not in sys.argv:
        sk.SLICE_CFG.update(PRINT)                     # only in this run
        out["slice"] = r = sk.slice_3mf(fn, "PLA", p.infill, supports=False, walls=4, pattern="rectilinear")
        assert r["ok"] and not r["supports_used"] and r["time_h"] < 3, r
        print("slice", r)
    out["plate_box"] = [lo.round(1).tolist(), hi.round(1).tolist()]
    json.dump(out, open(os.path.join(HERE, "clamp_checks.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
